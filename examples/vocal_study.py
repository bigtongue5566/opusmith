"""Real Chinese DiffSinger evaluation, with explicit unresolved commercial status."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import opusmith
from opusmith import Note, Patch, Score, Section, Track
from opusmith.project import create_project, publish, snapshot_runtime
from opusmith.vocals import attach_vocal, make_ustx, render_vocal, save_ustx

ROOT = Path(opusmith.__file__).resolve().parents[2]


def produce(root: Path, settings: dict):
    create_project(root,
        "DiffSinger 技術驗收：原創八音中文歌句「明天的光照亮前方」，使用綺萱聲庫；僅供非商業評估。此測試提示由 Agent 撰寫。",
        "# Creative Brief\n\n112 BPM，C minor，4/4，四小節；四拍留白後以八音上行再回到主音。\n"
        "綺萱 / DiffSinger 中文音素，使用原版權重與官方 PC-NSF-HiFiGAN。\n"
        "歌詞為明天的光照亮前方；USTX 使用逐音拼音，MIDI 保留同一文字。\n"
        "只有本機神經網路歌聲推理；作詞作曲由目前 Agent 完成，不呼叫其他模型。\n"
        "聲庫准許輸出商用，但聲碼器商業鏈未獲明確確認，本範例僅供非商業技術評估，不使用角色圖片。\n"
        "未進行主觀聽覺評估。\n", source=Path(__file__),author="agent-demo")
    snapshot_runtime(root,ROOT)
    score=Score(title="明天的光 — DiffSinger 非商業技術評估",bpm=112,key="C minor",
        length_beats=16,tail_seconds=2,genres=["Vocal study"],
        sections=[Section(name="留白與歌句",start=0,end=16)],
        tracks=[Track(id="voice",name="绮萱 DiffSinger",gain_db=-10,patch=Patch(engine="fm"),
            notes=[Note(pitch=p,start=4+i,duration=1 if i<7 else 2,velocity=90,lyric=lyric)
                   for i,(p,lyric) in enumerate(zip([60,62,63,67,65,63,62,60],
                        "ming tian de guang zhao liang qian fang".split()))])],
        decisions=["實際神經網路歌聲；明確標示 AI 合成、绮萱及 DiffSinger。",
                   "本範例商業用途尚未核准；不重新分發任何聲庫或聲碼器權重。"])
    catalog=json.loads((ROOT/"skills/opusmith/references/vocals/voicebanks.json").read_text(encoding="utf-8"))
    bank=catalog["banks"]["qixuan"]
    source=root/"voice.ustx"
    save_ustx(source,make_ustx(score,"voice",singer=bank["folder"],phonemizer=bank["phonemizer"],renderer=bank["renderer"]))
    render_vocal(source,root/"vocals/voice-v1",
        **{k:Path(settings[k]) for k in ("engine","dotnet","singers","bank","data")},
        license_record=settings["license_record"],evaluation=True)
    attach_vocal(score,"voice",root,root/"vocals/voice-v1")
    return publish(root,score,request="完成非商業 DiffSinger 技術評估；綺萱歌聲為 AI 技術合成。",
                   author="agent",commercial_ready=False)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings",type=Path)
    parser.add_argument("--rerender",type=Path)
    parser.add_argument("--output",type=Path,default=ROOT/"examples/projects/qixuan-study")
    args=parser.parse_args()
    if args.rerender:
        print(publish(args.rerender,Score.load(args.rerender/"score.json"),
                      request="依凍結綺萱歌聲重新混音，維持非商業技術評估",author="agent",
                      commercial_ready=False))
    else:
        if args.settings is None:
            parser.error("new singing requires --settings")
        print(produce(args.output,json.loads(args.settings.read_text(encoding="utf-8"))))
