"""Read actual vocal sources, PCM, MIDI and immutable manifests for release evidence."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import soundfile as sf

from opusmith import Score
from opusmith.audio import analyze
from opusmith.midi import read_midi
from opusmith.project import sha, verify_history
from opusmith.vocals import verify_vocals

ROOT = Path(__file__).resolve().parents[1]


def main():
    rows = []
    for name in ("seams-of-dawn", "qixuan-study"):
        root = ROOT/"examples/projects"/name
        current = root/json.loads((root/"CURRENT.json").read_text())["path"]
        score = Score.load(current/"score.json")
        manifest = json.loads((current/"version.json").read_text(encoding="utf-8"))
        vocals = verify_vocals(current, score, commercial=manifest["commercial_ready"])
        verify_history(root)
        for version in (root/"versions").glob("v*"):
            contents = json.loads((version/"version.json").read_text(encoding="utf-8"))
            assert contents["status"] == "complete"
            assert all(sha(version/p) == digest for p,digest in contents["sha256"].items())
        midi = read_midi(current/"multitrack.mid")
        for original, imported in zip(score.tracks, midi.tracks, strict=True):
            assert [(n.pitch, n.start, n.lyric) for n in original.notes] == [
                (n.pitch, n.start, n.lyric) for n in imported.notes]
        audio, sr = sf.read(current/"audio/master.wav", dtype="float32", always_2d=True)
        stats = analyze(audio, sr)
        assert stats["non_silent"] and stats["clipped_samples"] == 0
        rows.append({"project":name,"version":current.name,"tracks":len(score.tracks),
            "vocal_notes":sum(len(v["notes"]) for v in vocals),
            "commercial_ready":manifest["commercial_ready"],"master":stats,
            "voices":[{"track":v["track_id"],"renderer":v["renderer"],
                       "license":v["license"],"raw_audio":v["audio"]} for v in vocals]})
    root = ROOT/"examples/projects/seams-of-dawn"
    score = Score.load(root/"score.json")
    lead = next(t for t in score.tracks if t.id == "lead")
    receipt = json.loads((root/lead.vocal.receipt).read_text(encoding="utf-8"))
    source = (root/lead.vocal.file).parent
    old, sr = sf.read(source/"base/dry.wav")
    new, _ = sf.read(source/"dry.wav")
    first, last = receipt["revision"]["replaced_samples"]
    assert np.array_equal(old[:first], new[:first]) and np.array_equal(old[last:], new[last:])
    proof = json.loads((root/"REVISION_PROOF.json").read_text(encoding="utf-8"))
    assert all(proof["untouched_stems_identical"].values()) and proof["untouched_vocal_notes_identical"]
    result = {"projects":rows,"revision":proof,
        "replaced_dry_seconds":[first/sr,last/sr],"untouched_dry_pcm_identical":True,
        "subjective_listening":"未進行主觀聽覺評估；亦未以訊號活性冒充咬字或自然度驗收。"}
    (ROOT/"docs/vocal-validation.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"vocal_projects":len(rows),"untouched_dry_pcm_identical":True}))


if __name__ == "__main__":
    main()
