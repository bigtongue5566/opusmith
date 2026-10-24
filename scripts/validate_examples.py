"""Inspect real song artifacts and emit an honest, measured release inventory."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import soundfile as sf

from opusmith import Score
from opusmith.audio import analyze
from opusmith.midi import read_midi
from opusmith.project import sha, verify_history

ROOT = Path(__file__).resolve().parents[1]
VERSION = json.loads((ROOT/"plugin.json").read_text(encoding="utf-8"))["version"]
RELEASE = "https://github.com/bigtongue5566/opusmith/releases/download/v"+VERSION


def validate(root=ROOT):
    rows = []
    for song in sorted((root/"examples/projects").iterdir()):
        if not (song/"CURRENT.json").exists():
            continue
        current = json.loads((song/"CURRENT.json").read_text())["path"]
        version = song/current
        score = Score.load(version/"score.json")
        imported = read_midi(version/"multitrack.mid")
        assert sum(len(t.notes) for t in score.tracks) == sum(len(t.notes) for t in imported.tracks)
        assert len(score.tracks) == len(imported.tracks)
        assert abs(score.seconds-imported.seconds) < .002
        verify_history(song)
        manifest = json.loads((version/"version.json").read_text(encoding="utf-8"))
        assert manifest["status"] == "complete"
        for path, digest in manifest["sha256"].items():
            assert sha(version/path) == digest, f"version file modified: {version/path}"
        audio, sr = sf.read(version/"audio/master.wav", dtype="float32", always_2d=True)
        stats = analyze(audio, sr)
        assert stats["non_silent"] and stats["clipped_samples"] == 0
        assert stats["estimated_true_peak_dbfs"] <= score.ceiling_db+.02
        assert abs(len(audio)/sr-score.seconds-score.tail_seconds) <= 1/sr
        premaster, _ = sf.read(version/"audio/premaster.wav", dtype="float32", always_2d=True)
        total = np.zeros_like(premaster)
        for track in score.tracks:
            stem, srate = sf.read(version/f"audio/stems/{track.id}.flac", dtype="float32", always_2d=True)
            assert srate == sr and stem.shape == audio.shape
            total += stem
        assert np.max(np.abs(total-premaster)) < 2e-6
        rows.append({"project": song.name, "title": score.title, "version": version.name,
                     "genres": score.genres, "tracks": len(score.tracks),
                     "notes": sum(len(t.notes) for t in score.tracks), "sections": len(score.sections),
                     "commercial_ready": manifest.get("commercial_ready", True),
                     "bpm": score.bpm, "master": stats,
                     "mp3": (version/"audio/master.mp3").relative_to(root).as_posix(),
                     "wav": (version/"audio/master.wav").relative_to(root).as_posix()})
    hybrid = root/"examples/projects/trance-dubstep"
    first = Score.load(hybrid/"versions/v001/score.json")
    second = Score.load(hybrid/"versions/v002/score.json")
    unchanged = []
    for a, b in zip(first.tracks, second.tracks, strict=True):
        if a.id != "theme":
            assert a == b
            assert sha(hybrid/f"versions/v001/audio/stems/{a.id}.flac") == sha(
                hybrid/f"versions/v002/audio/stems/{b.id}.flac")
            unchanged.append(a.id)
        else:
            assert [n for n in a.notes if not 176 <= n.start < 184] == [
                n for n in b.notes if not 176 <= n.start < 184]
    result = {"projects": rows, "revision": {"project": "trance-dubstep", "beats": [176, 184],
              "unchanged_stems_with_identical_sha256": unchanged},
              "subjective_listening": "未進行主觀聽覺評估"}
    (root/"docs/examples-validation.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# 真實作品索引", "", "所有曲目皆為 Agent 寫作的驗收示範；並非使用者實際歌曲委託。",
             "音訊已真正渲染、解碼與量測；未進行主觀聽覺評估。五種風格完全離線合成；雨後花園另含核對素材。",
             "", "| 作品 | 風格 | WAV秒數 | 音軌／音符 | LUFS | 試聽 |", "|---|---|---:|---:|---:|---|"]
    for row in rows:
        status = "（僅供非商業評估）" if not row["commercial_ready"] else ""
        lines.append(f"| {row['title']}{status} | {', '.join(row['genres'])} | {row['master']['duration_seconds']:.2f} | "
                     f"{row['tracks']}/{row['notes']} | {row['master']['integrated_lufs']:.2f} | "
                     f"[MP3]({RELEASE}/opusmith-{row['project']}-{VERSION}.mp3) · "
                     f"[完整作品 ZIP]({RELEASE}/opusmith-project-{row['project']}-{VERSION}.zip) |")
    lines += ["", "每首資料夾的 CURRENT.json 指向最近成功版本，包含 Score、MIDI、來源程式、Brief、報告及 Stems。",
              "曲式、和弦／音符、patch 與實際效果見各作品的 COMPOSITION_REPORT.md。", "",
              "Git 僅保存 MIDI、Score、來源程式、紀錄與報告；WAV、MP3、Stems 及素材完整收錄於上列作品 ZIP。", "",
              f"混合曲局部修改176–184拍後，{len(unchanged)}條無關 Stems 的 SHA-256 完全一致。",
              "詳細量測與限制：[examples-validation.json](examples-validation.json)。"]
    (root/"docs/EXAMPLES.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(json.dumps({"validated_songs": len(rows), "unchanged_revision_stems": len(unchanged)}, indent=2))


if __name__ == "__main__":
    validate()
