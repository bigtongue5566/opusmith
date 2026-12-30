"""Measured mix suggestions. These are soft production targets, never listening scores."""
import re

import numpy as np


def profiles(score):
    style = " ".join(score.genres).casefold()
    modes = []
    if re.search(r"\bedm\b|house|trance|dubstep|電子舞曲", style):
        modes.append("edm")
    if re.search(r"lo[ _-]?fi|低傳真", style):
        modes.append("lofi")
    if re.search(r"\bepic\b|orchestral|史詩", style):
        modes.append("epic")
    if score.purpose in ("stream", "game", "focus", "report"):
        modes.append(score.purpose)
    return modes or ["neutral"]


def evaluate(score, audio, sr, cues, bands, rate, span, buses):
    criteria, motion = [], []
    # Compare a rendered accent against the preceding 150 ms. A MIDI onset may be inaudible.
    for cue in cues:
        if "motion_sec" not in cue:
            continue
        stamp = cue["motion_sec"]
        if not cue["start_sec"] <= stamp < cue["end_sec"]:
            raise ValueError("motion outside scene")
        i = round(stamp*sr)
        pre = audio[max(0, i-round(.15*sr)):i]
        post = audio[i:i+round(.15*sr)]
        delta = None
        if len(pre) and len(post):
            delta = round(float(10*np.log10((np.mean(post**2)+1e-12)/(np.mean(pre**2)+1e-12))), 2)
        motion.append(dict(sec=stamp, change_db=delta, quiet=bool(cue.get("quiet"))))

    def criterion(mode, metric, value, limit, weight, advice):
        # Always show actual values and the reason even when no penalty applies.
        criteria.append(dict(profile=mode, metric=metric, actual=round(value, 3), upper=limit,
                             cost=round(min(1., max(0., value-limit)*weight), 3), advice=advice))

    modes = profiles(score)
    for mode in modes:
        if mode == "lofi":
            criterion(mode, "above_3500", bands["above_3500"], .12, 4, "soften upper percussion")
            criterion(mode, "attacks/s", rate, 1.8, .3, "leave breath between replies")
        elif mode == "edm":
            criterion(mode, "below_100", bands["below_100"], .40, 4, "separate kick and sub")
            hits = [m["change_db"] for m in motion if not m["quiet"] and m["change_db"] is not None]
            if hits:
                criterion(mode, "weak_motion_fraction", sum(v < .5 for v in hits)/len(hits),
                          .6, .5, "check rhythmic accents at picture changes")
        elif mode == "epic":
            if len(cues) > 1:
                criterion(mode, "scene_contrast_shortfall_db", max(0., 3-span), 0, .15,
                          "let the return rise above the preceding passage")
            criterion(mode, "above_3500", bands["above_3500"], .22, 3, "check sustained high layers")
        elif mode in ("stream", "focus", "game", "report"):
            limit = {"stream": 4, "focus": 5, "game": 8, "report": 7}[mode]
            criterion(mode, "scene_range_db", span, limit, .12, "smooth background transitions")
            local = [v[2] for v in buses.get("front", {}).get("windows", [])
                     if v[2] is not None and v[3]]
            if local:
                criterion(mode, "quiet_front_p90_db", float(np.percentile(local, 90)), -2, .12,
                          "hold back exposed foreground during reading")
    return {"profiles": modes, "criteria": criteria, "motion": motion,
            "cost": round(sum(c["cost"] for c in criteria), 3)}
