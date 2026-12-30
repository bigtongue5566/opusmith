"""Bounded phrase edits and note-level comparison for Studio."""
from collections import defaultdict
from itertools import groupby
from typing import Literal

import numpy as np
from pydantic import Field, StrictInt

from .model import Automation, Model, Note, Score


def _events(score, beats, melodic):
    result = defaultdict(list)
    for track in score.tracks:
        if melodic and track.is_drum:
            continue
        for n in track.notes:
            result[track.is_drum, n.pitch].append(n.start if beats else n.start*60/score.bpm)
    origin = min((min(times) for times in result.values()), default=0.) if beats else 0.
    return {key: sorted(time-origin for time in times) for key, times in result.items()}


def _matches(left, right, shift, tolerance):
    count = 0
    for (drum, pitch), a in left.items():
        b = right.get((drum, pitch if drum else pitch+shift), ())
        i = j = 0
        while i < len(a) and j < len(b):
            if abs(a[i]-b[j]) <= tolerance:
                count += 1
                i += 1
                j += 1
            elif a[i] < b[j]:
                i += 1
            else:
                j += 1
    return count


def similarity(a: Score, b: Score):
    """One-to-one matching, independent of track order, timbre and dynamics."""
    result = {}
    for melodic in (False, True):
        best = 0
        for beats in (False, True):
            left, right = (_events(s, beats, melodic) for s in (a, b))
            counts = [sum(map(len, events.values())) for events in (left, right)]
            if not sum(counts):
                break
            tolerance = .08 if beats else .05
            best = max(best, max(_matches(left, right, shift, tolerance)
                                 for shift in range(-12, 13)))
        if not sum(counts):
            continue
        ratio = 2*best/sum(counts)
        # At a new tempo the picture may cut off the last repetitions of a loop.
        contained = (a.bpm != b.bpm and best >= 6 and best >= .98*min(counts)
                     and min(counts) >= .65*max(counts))
        result["pitched" if melodic else "all"] = {
            "overlap": round(ratio, 5), "matched": best,
            "near": ratio >= .9 or contained or (best >= 2 and max(counts)-best <= 1)}
    # A shared drum loop alone must not veto a new melody.
    result["near"] = all(row["near"] for row in result.values())
    return result


class Phrase(Model):
    track: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")
    start_sec: float = Field(ge=0)
    end_sec: float = Field(gt=0)
    # Replacement offsets and gates use beats relative to start_sec.
    notes: list[tuple[float, StrictInt, float, StrictInt]] | None = Field(default=None, max_length=256)
    velocity: tuple[float, float] = Field(default=(1., 1.))
    articulation: Literal["normal", "legato", "detached"] = "normal"
    breath_ms: float = Field(default=0, ge=0, le=300)
    lean_ms: float = Field(default=0, ge=-24, le=24)
    gain_db: float = Field(default=0, ge=-15, le=6)

    def apply(self, track, bpm, seconds):
        if not .01 <= self.end_sec-self.start_sec or self.end_sec > seconds or not all(
                .25 <= v <= 2 for v in self.velocity):
            raise ValueError("check phrase window and velocity multipliers (0.25–2)")
        lo, hi = self.start_sec*bpm/60, self.end_sec*bpm/60
        chosen = [n for n in track.notes if lo <= n.start < hi]
        if self.notes is not None:
            if any(not 0 <= at < hi-lo or gate < .002 or at+gate > hi-lo+1e-7
                   for at, _, gate, _ in self.notes):
                raise ValueError("replacement must fit the window")
            track.notes = [n for n in track.notes if not lo <= n.start < hi]
            chosen = [Note(start=lo+at, pitch=p, duration=d, velocity=v)
                      for at, p, d, v in self.notes]
            track.notes.extend(chosen)
        if len(track.notes) > 2400:
            raise ValueError("too many notes after edits")
        if not track.notes:
            raise ValueError("empty track after edit")
        if not self.gain_db and self.notes is None and self.velocity == (1., 1.) and (
                self.articulation == "normal" and not self.lean_ms and not self.breath_ms):
            raise ValueError("specify a phrase change")
        groups = [list(g) for _, g in groupby(sorted(chosen, key=lambda n: n.start),
                                               key=lambda n: n.start)]
        if not groups and not self.gain_db and self.notes is None:
            raise ValueError("no attack in phrase")
        for i, chord in enumerate(groups):
            x = i/max(1, len(groups)-1)
            # A shared arch keeps chord tones aligned and both ends anchored.
            shift = 4*x*(1-x)*self.lean_ms*bpm/60000
            for n in chord:
                n.start += shift
                n.velocity = int(np.clip(round(n.velocity*np.interp(x, [0, 1], self.velocity)), 1, 127))
        for i, chord in enumerate(groups):
            next_start = groups[i+1][0].start if i+1 < len(groups) else hi
            for n in chord:
                if not lo <= n.start < next_start <= hi:
                    raise ValueError("reduce timing change")
                if self.articulation == "legato" and i+1 < len(groups):
                    n.duration = min(next_start-n.start, n.duration*1.5)
                if self.articulation == "detached":
                    n.duration *= .7
                if i+1 == len(groups) and self.breath_ms:
                    n.duration = min(n.duration, hi-n.start)-self.breath_ms*bpm/60000
                if self.lean_ms:
                    n.duration = min(n.duration, hi-n.start)
                if n.duration < .002:
                    raise ValueError("reduce breath or timing change")
        track.notes.sort(key=lambda n: (n.start, n.pitch))
        ends = {}
        for n in track.notes:
            if n.start < ends.get(n.pitch, 0)-1e-7:
                raise ValueError("edit overlaps a same-pitch note")
            ends[n.pitch] = n.start+n.duration
        if self.gain_db:
            lane = next((a for a in track.automation if a.parameter == "gain_db"), None)
            points = lane.points if lane else [(0., track.gain_db)]
            ramp = min((hi-lo)/3, .08*bpm/60)
            knots = [lo, lo+ramp, hi-ramp, hi]
            times = sorted({t for t, _ in points} | set(knots))
            base = np.interp(times, *zip(*points))
            delta = np.interp(times, knots, [0, self.gain_db, self.gain_db, 0])
            edited = Automation(parameter="gain_db", points=list(zip(times, base+delta)))
            track.automation = [a for a in track.automation if a.parameter != "gain_db"]+[edited]
