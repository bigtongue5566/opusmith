"""An original ambient study with a separately verified CC0 field-recording texture.

The caller supplies a reviewed candidate, not unverified Openverse search metadata.
The original recording is retained and a cropped/pitched/stretched derivative is logged.
"""

import argparse
import json
import shutil
from pathlib import Path

from opusmith import Note, Patch, Score, Track
from opusmith.assets import download
from opusmith.audio import process_asset
from opusmith.model import json_write
from opusmith.project import create_project, now, publish, sha, snapshot_runtime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path)
    parser.add_argument("--output", type=Path, default=Path("examples/projects/rain-garden"))
    parser.add_argument("--rerender", type=Path)
    args = parser.parse_args()
    if args.rerender:
        root = args.rerender.resolve()
        print(publish(root, Score.load(root/"score.json"), request="以現有素材與 Score 離線重渲染。"))
        return
    if not args.record:
        parser.error("--record must point to an independently reviewed candidate JSON")
    # The original source lives next to compose.py; a copied project retains composition.py.
    try:
        from composition import ambient
    except ImportError:
        from compose import ambient
    score = ambient()
    score.title = "雨後花園 · Rain Garden"
    root = args.output.resolve()
    prompt = "創作一首有主題及和聲發展的 Ambient 短篇，加入已核對授權的雨聲片段並加工，保存來源與署名。"
    brief = ("# 雨後花園 — Creative Brief\n\n此為 Agent 撰寫的外部素材驗收委託。\n\n"
             "明確條件：原創 Ambient、多段落、核對雨聲授權與加工帳本。\n\n"
             "推定：72 BPM、E Dorian 色彩、約80秒；慢變和聲與稀疏 FM 鐘石；雨聲只作背景質地。\n\n"
             "雨聲使用短段落裁切、降五半音、獨立時間伸縮與高通，不將整首現成音樂當創作。\n")
    create_project(root, prompt, brief, source=Path(__file__), author="agent-authored asset demo")
    repository = Path(__file__).resolve().parents[1]
    shutil.copyfile(Path(__file__).with_name("compose.py"), root/"composition.py")
    snapshot_runtime(root, repository)
    record = json.loads(args.record.read_text(encoding="utf-8"))
    original = download(record, root, "assets/rain-preview.mp3")
    original["used_by_tracks"] = []
    transformation = process_asset(root/original["file"], root/"assets/rain-processed.wav",
                                   start=4, duration=12, semitones=-5, tempo=.8, highpass=550)
    transformation["source"] = original["file"]
    transformation["output"] = "assets/rain-processed.wav"
    derivative = {**original, "title": original["title"]+" — processed texture",
                  "file": "assets/rain-processed.wav", "sha256": sha(root/"assets/rain-processed.wav"),
                  "derived_from_sha256": original["sha256"], "processed_at": now(),
                  "processing": transformation,
                  "modifications": ["裁切4–16秒；降5半音；tempo=.8獨立伸縮；高通550Hz；20ms fade-in"],
                  "used_by_tracks": ["rain"]}
    json_write(root/"assets.json", [original, derivative])
    track = Track(id="rain", name="加工雨聲質地", gain_db=-25, role="field texture",
                  patch=Patch(engine="sample", sample=derivative["file"], root_note=60,
                              attack=1.5, sustain=1, release=2),
                  notes=[Note(pitch=60, start=b, duration=18, velocity=86) for b in (0, 33, 65)])
    track.effects.highpass_hz = 550
    track.effects.reverb_mix = .15
    score.tracks.append(track)
    score.decisions.append("雨聲為已核對 CC0 的 Freesound 522129 壓縮預覽；僅作背景，來源與加工記於帳本。")
    print(publish(root, score, request="完成短段雨聲加工，融入原創 Ambient 並產生授權署名。"))


if __name__ == "__main__":
    main()
