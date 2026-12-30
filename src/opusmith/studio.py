"""Declarative, bounded arrangements. No scripts, dynamic imports or external assets in a plan."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import soundfile as sf
from pydantic import Field, StrictInt, model_validator

from .editorial import evaluate
from .phrasing import Phrase, similarity
from .audio import render
from .directions import lookup, purpose_id, references
from .midi import write_midi
from .instruments import SAMPLED
from .model import Bus, Automation, Effects, Model, Note, Patch, Score, Section, Track


Events = list[tuple[float, StrictInt, float, StrictInt]]


class Clip(Model):
    at: float = Field(ge=0)
    length: float = Field(gt=0)
    repeat: int = Field(default=1, ge=1, le=128)
    # Relative quarter-note beat, MIDI pitch, gate, velocity.
    notes: Events = Field(default_factory=list, max_length=256)
    motif: str | None = Field(default=None, pattern=r"^[a-z][a-z0-9_]{0,31}$")
    stretch: float = Field(default=1, ge=.25, le=4)
    velocity_scale: float = Field(default=1, gt=0, le=2)
    transpose: int = Field(default=0, ge=-48, le=48)
    swing: float = Field(default=0, ge=-.22, le=.22)

    def events(self, end, motifs=None):
        if bool(self.notes) == bool(self.motif):
            raise ValueError("clip needs either notes or one named motif")
        source = self.notes or (motifs or {}).get(self.motif)
        if not source:
            raise ValueError("unknown or empty motif")
        for offset, pitch, duration, velocity in source:
            if not 1 <= velocity <= 127 or not 0 <= pitch <= 127:
                raise ValueError("invalid note velocity or pitch")
            offset *= self.stretch
            duration *= self.stretch
            velocity = max(1, min(127, round(velocity*self.velocity_scale)))
            if not 0 <= offset < self.length or duration <= 0:
                raise ValueError("clip needs 0 <= offset < length and duration > 0")
            shift = self.swing if abs(offset % 1 - .5) < 1e-6 else 0
            for i in range(self.repeat):
                start = self.at + i*self.length + offset + shift
                if start >= end-1e-7:
                    break
                yield Note(start=start, pitch=pitch+self.transpose,
                           duration=min(end-start, duration), velocity=velocity)


class Part(Model):
    id: str = Field(pattern=r"^[a-z][a-z0-9_-]{0,47}$")
    bus: Bus = "auto"
    role: str = Field(min_length=1, max_length=48)
    gain_db: float = Field(ge=-60, le=0)
    pan: float = Field(default=0, ge=-1, le=1)
    program: int = Field(default=0, ge=0, le=127)
    patch: Patch
    effects: Effects = Field(default_factory=Effects)
    automation: dict[str, list[tuple[float, float]]] = Field(default_factory=dict)
    timing_ms: float = Field(default=0, ge=0, le=24)
    velocity_jitter: int = Field(default=0, ge=0, le=12)
    clips: list[Clip] = Field(min_length=1, max_length=64)

    @model_validator(mode="after")
    def bounded(self):
        p = self.patch
        if p.engine == "sample" or p.sample is not None:
            raise ValueError("file-backed instruments require a local asset project")
        if p.engine in SAMPLED and self.automation.keys() & {"cutoff_hz", "lfo_hz"}:
            raise ValueError("use gain_db or pan automation for sampled instruments")
        if p.release > 3 or len(p.wavetable) > 512 or len(p.partials) > 20:
            raise ValueError("reduce release to <=3 s, wavetable to <=512 or partials to <=20")
        if not self.automation.keys() <= {"gain_db", "pan", "cutoff_hz", "lfo_hz", "morph"}:
            raise ValueError("unsupported automation lane")
        if any(len(points) > 64 for points in self.automation.values()):
            raise ValueError("reduce automation points")
        return self


def perform(part, notes, bpm, end):
    """Bake reproducible microtiming and dynamics into the score and exported MIDI."""
    if not (part.timing_ms or part.velocity_jitter):
        return notes
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(part.id.encode()).digest()[:4], "big"))
    moves = {}
    last = {}
    for n in sorted(notes, key=lambda n: (n.start, n.pitch)):
        if n.start not in moves:
            shift = rng.uniform(-1, 1)*part.timing_ms*bpm/60000
            moves[n.start] = n.start if n.start == 0 else min(end-.002, max(0, n.start+shift))
        original = n.start
        if n.pitch in last:
            prior, previous_end = last[n.pitch]
            if original < previous_end-1e-7:
                raise ValueError(f"{part.id}: overlapping same-pitch notes")
            if moves[original] <= prior.start+.002:
                raise ValueError(f"{part.id}: reduce timing_ms for fast notes")
            prior.duration = min(prior.duration, moves[original]-prior.start)
        last[n.pitch] = n, original+n.duration
        n.start = moves[original]
        n.duration = min(n.duration, end-n.start)
        change = rng.integers(-part.velocity_jitter, part.velocity_jitter+1)
        n.velocity = int(np.clip(n.velocity+change, 1, 127))
    return notes


class Arrangement(Model):
    production: bool = False
    picture_mix: bool = False
    reading_windows: list[tuple[float, float]] = Field(default_factory=list, max_length=64)
    phrases: list[Phrase] = Field(default_factory=list, max_length=32)
    motifs: dict[str, Events] = Field(default_factory=dict, max_length=32)
    title: str = Field(min_length=1, max_length=100)
    purpose: str = Field(default="", max_length=60)
    style: str = Field(min_length=1, max_length=100)
    intent: str = Field(min_length=1, max_length=600)
    bpm: float = Field(ge=30, le=300)
    meter: tuple[int, int] = (4, 4)
    key: str = Field(default="unspecified", max_length=60)
    sections: list[tuple[float, str]] = Field(min_length=1, max_length=40)
    tracks: list[Part] = Field(min_length=1, max_length=12)

    def score(self, seconds: float, target_lufs=-18) -> Score:
        if not .5 <= seconds <= 180:
            raise ValueError("duration outside preview budget")
        if any(not 1 <= len(m) <= 256 for m in self.motifs.values()):
            raise ValueError("use 1–256 events per motif")
        end = seconds*self.bpm/60
        starts = [beat for beat, _ in self.sections]
        if starts[0] != 0 or starts != sorted(set(starts)) or starts[-1] >= end:
            raise ValueError(f"section starts must increase from beat 0 to below {end}")
        sections = [Section(name=name, start=beat, end=stop)
                    for (beat, name), stop in zip(self.sections, starts[1:]+[end])]
        tracks, total, work = [], 0, 0.
        for part in self.tracks:
            patch = part.patch
            notes = []
            cost = {"prism": 2*patch.voices, "chamber": 3*patch.voices, "supersaw": patch.voices, "pad": patch.voices,
                    "drift": patch.voices, "felt": 4, "additive": max(1, len(patch.partials)/4)}.get(patch.engine, 1)
            base_work = work
            for clip in part.clips:
                if clip.at >= end:
                    raise ValueError(f"{part.id}: clip starts beyond beat {end}")
                for note in clip.events(end, self.motifs):
                    if note.duration < .002:
                        raise ValueError(f"{part.id}: note shorter than .002 beat")
                    total += 1
                    work += cost * (note.duration * 60 / self.bpm + patch.release)
                    if total > 2400 or work > max(800, seconds*100):
                        raise ValueError("reduce note count, voices, length or release")
                    notes.append(note)
            if not notes:
                raise ValueError(f"{part.id}: no notes within picture")
            notes = perform(part, notes, self.bpm, end)
            tracks.append(Track(id=part.id, name=part.id, bus=part.bus, role=part.role, program=part.program,
                                is_drum=patch.engine in ("kit", "clubkit", "kick", "snare", "hat"),
                                gain_db=part.gain_db, pan=part.pan, patch=patch, effects=part.effects,
                                automation=[Automation(parameter=k, points=v)
                                            for k, v in part.automation.items()],
                                notes=sorted(notes, key=lambda n: (n.start, n.pitch))))
            if self.phrases:
                for edit in self.phrases:
                    if edit.track == part.id:
                        edit.apply(tracks[-1], self.bpm, seconds)
                work = base_work + cost*sum(n.duration*60/self.bpm + patch.release
                                            for n in tracks[-1].notes)
                if work > max(800, seconds*100):
                    raise ValueError("reduce phrase render cost")
        if any(e.track not in {p.id for p in self.tracks} for e in self.phrases):
            raise ValueError("unknown phrase track")
        if sum(len(t.notes) for t in tracks) > 2400:
            raise ValueError("too many notes after edits")
        return Score(title=self.title, production=self.production,
                     picture_mix=self.picture_mix, reading_windows=self.reading_windows, purpose=purpose_id(self.purpose) if self.purpose else "",
                     genres=[self.style], decisions=[self.intent],
                     key=self.key, bpm=self.bpm, meter=self.meter, length_beats=end,
                     sections=sections, tracks=tracks, target_lufs=target_lufs,
                     ceiling_db=-1.8, tail_seconds=.35)


def distinct(a: Score, b: Score) -> bool:
    """Ignore titles, labels, gain, transposition and track order."""
    return not similarity(a, b)["near"]


def inspect_mix(score: Score, wav: Path, stats: dict, cues: list[dict]) -> dict:
    """Measure the actual audio over the picture, including quiet and motion cues."""
    audio, sr = sf.read(wav, always_2d=True)
    if not cues or abs(cues[-1]["end_sec"]-score.seconds) > .001:
        raise ValueError("cues must cover the score")
    frames = round(score.seconds*sr)
    if len(audio) < frames:
        raise ValueError("short master")
    audio = audio[:frames]
    size = sr//10
    blocks = audio[:frames//size*size].reshape(-1, size, 2)
    powers = np.mean(blocks**2, axis=(1, 2))
    spectrum = np.mean(abs(np.fft.rfft(blocks*np.hanning(size)[None, :, None], axis=1))**2,
                       axis=(0, 2))
    freq = np.fft.rfftfreq(size, 1/sr)
    low = float(spectrum[freq < 100].sum()/max(spectrum.sum(), 1e-15))
    high = float(spectrum[freq >= 3500].sum()/max(spectrum.sum(), 1e-15))
    bands = {"below_100": round(low, 4), "above_3500": round(high, 4)}
    roles = {t.id: t.role for t in score.tracks}
    stems = {t["id"]: round(t["rms_dbfs"], 1) for t in stats["tracks"]}
    flags, levels, sync = [], [], []
    cost = 0.
    if low > .48:
        flags.append("sub-heavy: check kick/bass lengths and register")
        cost += 6*(low-.48)
    if high > .28:
        flags.append("check bright layers and high hats")
        cost += 5*(high-.28)
    if np.mean(powers < 1e-6) > .15:
        flags.append("check extended silence")
        cost += 2
    lead = [level for name, level in stems.items() if roles[name] in ("lead", "theme")]
    bed = [level for name, level in stems.items() if roles[name] in ("chords", "pad", "harmony")]
    # Editorial guidance, not hard genre requirements. Keep the legacy mix for old projects.
    margin = {"stream": 1, "focus": 2, "report": 4, "game": 5, "dance": 9, "trailer": 10}.get(score.purpose, 7)
    # Avoid comparing unconnected solos and pads that play in different scenes.
    def active(roles):
        return {i for t in score.tracks if t.role in roles for n in t.notes
                for i in range(int(n.start*60/score.bpm*10),
                               int((n.start+n.duration)*60/score.bpm*10)+1)}
    coincident = not score.purpose or (lead and bed and
                  active(("lead", "theme")) & active(("chords", "pad", "harmony")))
    if coincident and lead and bed and max(lead) > max(bed)+margin:
        flags.append(f"foreground exceeds harmony by >{margin} dB; review gain and sustain")
        cost += (max(lead)-max(bed)-margin)*.35
    # Flag relentless short calls in competing foreground parts. A warning, not a genre rule.
    phrases = [t for t in score.tracks if t.role in ("lead", "theme", "counter", "pulse")
               and not t.is_drum]
    busy = {t.id: sum(n.pitch >= 57 and n.duration*60/score.bpm <= .36 for n in t.notes)
            for t in phrases}
    if len([n for n in busy.values() if n >= score.seconds*.6]) >= 2 and sum(busy.values()) > score.seconds*2:
        flags.append("competing short foreground notes; try rests or one sustained layer")
        cost += 2
    # Count simultaneous notes as a single gesture. Measure events, not perceived speech masking.
    attacks = {round(n.start*60/score.bpm, 2) for t in phrases for n in t.notes}
    rate = len(attacks)/score.seconds
    limit = {"stream": 1., "focus": .8, "report": 1.6}.get(score.purpose)
    if limit and rate > limit:
        flags.append("frequent foreground attacks for this use; leave space between phrases")
        cost += min(2., (rate-limit)*.8)
    previous = 0
    onsets = [n.start*60/score.bpm for t in score.tracks for n in t.notes]
    for cue in cues:
        start, end = cue["start_sec"], cue["end_sec"]
        if start != previous or not start < end or end > score.seconds+.001:
            raise ValueError("invalid picture timeline")
        previous = end
        x = audio[round(start*sr):round(end*sr)]
        if not len(x):
            raise ValueError("empty picture interval")
        levels.append(round(float(10*np.log10(max(np.mean(x*x), 1e-12))), 1))
        if "motion_sec" in cue:
            sync.append(round(min(abs(t-cue["motion_sec"]) for t in onsets), 3))
    action = [v for v, c in zip(levels, cues) if not c.get("quiet")]
    quiet = [v for v, c in zip(levels, cues) if c.get("quiet")]
    if action and quiet:
        contrast = float(np.mean(action)-np.mean(quiet))
        cost += max(0., 2-contrast, contrast-9)*.3
        if not 2 <= contrast <= 9:
            flags.append("check reading contrast against the picture")
    if min(levels) <= -50:
        flags.append("uncovered scene")
    span = max(levels)-min(levels)
    if score.purpose in ("stream", "focus") and len(levels) >= 2 and span > 7:
        flags.append("large scene level changes; check steady background under speech or reading")
        cost += min(1., (span-7)*.15)
    master = stats["master"]
    lufs = master["integrated_lufs"]
    if lufs is None or abs(lufs-score.target_lufs) > 4:
        flags.append("check transient peaks and target loudness")
    sections = []
    for section in score.sections:
        times = [n.start for t in score.tracks for n in t.notes
                 if section.start <= n.start < section.end]
        sections.append([section.name[:24], round(section.start*60/score.bpm, 2), len(times)])
    chain = stats["mastering"]
    buses = chain.get("buses", {})
    editorial = evaluate(score, audio, sr, cues, bands, rate, span, buses)
    return dict(section_events=sections, dynamics=chain.get("dynamics", {}),
                editorial=editorial, front_windows=buses.get("front", {}).get("windows", []),
                picture_reduction_db={k: v["picture_db"] for k, v in buses.items() if "picture_db" in v},
                bus_reduction_db={k: v["max_reduction_db"] for k, v in chain.get("buses", {}).items()},
                purpose=score.purpose, style=score.genres, foreground_attacks_per_s=round(rate, 2),
                scene_range_db=round(span, 1), short_foreground_notes=busy, stem_rms_db=stems, scene_rms_db=levels, motion_onset_gap_s=sync,
                spectral_fraction=bands, lufs=None if lufs is None else round(lufs, 2),
                peak_db=round(master["estimated_true_peak_dbfs"], 2),
                warnings=flags, penalty=round(cost, 3), subjective="not_listened")


def audition(plan: dict, folder: Path, cues: list[dict]):
    """Real half-rate draft, including export validation. Never overwrite another take."""
    if not cues:
        raise ValueError("missing cues")
    score = Arrangement.model_validate(plan).score(cues[-1]["end_sec"])
    folder.mkdir(parents=True, exist_ok=False)
    score.save(folder/"score.json")
    write_midi(score, folder/"multitrack.mid")
    stats = render(score, folder, folder/"audio", sample_rate=22050, mp3=False)
    return inspect_mix(score, folder/"audio/master.wav", stats, cues)


def guide(topic: str) -> str:
    """Only read bundled music documentation, never a caller-supplied path."""
    result = lookup(topic)
    if result is not None:
        return result
    base = references()
    options = {"studio": base/"studio.md"}
    for category in ("genres", "production"):
        options.update({p.stem: p for p in (base/category).glob("*.md")})
    if topic not in options:
        raise ValueError("available guides: " + ", ".join(sorted(options)))
    return options[topic].read_text(encoding="utf-8")
