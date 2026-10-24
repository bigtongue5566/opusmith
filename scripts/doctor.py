"""Verify actual local audio production, without any model or network request."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from opusmith import Note, Patch, Score, Section, Track
from opusmith.audio import render
from opusmith.midi import read_midi, write_midi


def main():
    score = Score(title="Opusmith 音訊檢查", bpm=120, length_beats=4,
                  sections=[Section(name="檢查", start=0, end=4)],
                  tracks=[Track(id="bell", name="FM 鐘", patch=Patch(engine="fm"),
                                notes=[Note(pitch=p, start=i, duration=.6)
                                       for i, p in enumerate([60, 64, 67, 72])]),
                          Track(id="bass", name="低音", patch=Patch(engine="pluck"),
                                notes=[Note(pitch=36, start=0, duration=3)])])
    with TemporaryDirectory(prefix="opusmith-doctor-") as temp:
        root = Path(temp)
        write_midi(score, root/"test.mid")
        assert len(read_midi(root/"test.mid").tracks) == 2
        result = render(score, root, root/"audio", sample_rate=22050)
        assert result["master"]["non_silent"] and not result["master"]["clipped_samples"]
        print(json.dumps({"status": "ok", "real_audio": result["master"],
                          "dependencies": result["dependencies"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
