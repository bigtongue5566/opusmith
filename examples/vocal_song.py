"""An authored 80-bar vocal production, not a template for unrelated commissions.

uv run python examples/vocal_song.py --settings <ritsu-kire-settings.json>
Use --revise for the demonstrated local lyric/tuning revision.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import opusmith

from opusmith import Note, Patch, Score, Section, Track
from opusmith.model import Effects, json_write
from opusmith.project import create_project, publish, sha, snapshot_runtime
from opusmith.vocals import (attach_vocal, edit_notes, load_ustx, make_ustx,
                             render_revision, render_vocal, save_ustx)

REPOSITORY = Path(opusmith.__file__).resolve().parents[2]
PROMPT = "Opusmith 人聲驗收示範：創作一首 2–3 分鐘的原創日文 Progressive House 歌曲，含主唱、和聲、完整段落、可編輯調聲及離線重新渲染。此提示由 Agent 為測試撰寫，非使用者逐字委託。"
BRIEF = """# 光の縫い目 — Creative Brief

示範要求：2–3 分鐘、原創日文歌詞、Progressive House、主唱與和聲、可編輯。
Agent 決定：124 BPM、D minor、4/4、80 小節；夜色中把破碎願望重新縫起的意象。
前奏 8、主歌 16、推進 8、副歌 16、橋段 8、末副歌 16、尾奏 8 小節。
主歌以三度動機與下行收句，副歌擴張至八度，橋段暫緩鼓組後經 A7 回 Dm。
波音リツ傳統 VCV 主唱，末副歌另作短句和聲；非神經網路歌聲。
伴奏以低音 pluck、寬 pad、附點琶音與節制的 supersaw 回應組成；副歌增加節奏密度。
歌詞與音符由當前 Agent 撰寫；不呼叫外部 LLM 或整曲生成服務，不搜尋外部素材。
聲庫與 OpenUtau 首次安裝需下載；安裝後渲染不需網路。插畫不使用。
混音保留乾聲，歌聲高通、輕壓縮、短延遲及混響；母帶採量測後固定增益。
未進行主觀聽覺評估；工程與訊號檢查不能代表歌唱自然度或藝術品質。
"""


def compose() -> Score:
    score = Score(title="光の縫い目 — Seams of Dawn", bpm=124, key="D minor", length_beats=320,
        seed=731, tail_seconds=4, genres=["Progressive House", "Vocal electronic"],
        sections=[Section(name=n, start=a, end=b, intent=i) for n,a,b,i in [
            ("前奏",0,32,"由琶音與 pad 引出主唱音型"), ("主歌",32,96,"低密度敘事"),
            ("推進",96,128,"句尾上行，開啟節奏"), ("副歌",128,192,"八度動機與完整鼓組"),
            ("橋段",192,224,"Gm–Bb–Eø–A7，拉開空間"),
            ("末副歌",224,288,"變化歌詞與末段和聲"), ("尾奏",288,320,"逐層收束")]],
        tracks=[
            Track(id="kick",name="四拍低鼓",is_drum=True,gain_db=-18,patch=Patch(engine="kick")),
            Track(id="snare",name="拍手與背拍",is_drum=True,gain_db=-24,patch=Patch(engine="snare")),
            Track(id="hat",name="開閉鈸的流動",is_drum=True,gain_db=-30,pan=.12,patch=Patch(engine="hat")),
            Track(id="bass",name="低頻支點",gain_db=-19,patch=Patch(engine="pluck",cutoff_hz=620,decay=.2,sustain=.22,release=.09)),
            Track(id="pad",name="和聲織面",gain_db=-28,patch=Patch(engine="pad",attack=.4,release=1.4,cutoff_hz=1700,voices=3)),
            Track(id="arp",name="光點琶音",gain_db=-30,pan=-.25,patch=Patch(engine="fm",fm_ratio=2,fm_index=1.6,decay=.24,sustain=.15,release=.18)),
            Track(id="answer",name="句尾回應",gain_db=-29,pan=.25,patch=Patch(engine="supersaw",voices=5,detune_cents=8,cutoff_hz=3200,attack=.03,release=.25)),
            Track(id="lead",name="波音リツ 主唱",role="lead vocal",gain_db=-13,patch=Patch(engine="fm")),
            Track(id="harmony",name="波音リツ 和聲",role="harmony vocal",gain_db=-20,pan=.3,patch=Patch(engine="fm"))],
        decisions=["原創日文歌詞及旋律；主歌三度動機在副歌擴張，尾奏只留下器樂回應。",
                   "鼓組僅由合成器產生，歌聲採本地 OpenUtau / WORLDLINE 與免費可商用波音リツ聲庫。",
                   "USTX 為歌聲調音的權威來源；MIDI 保留基礎音高與歌詞，不能容納全部原生調聲。"])
    tracks={t.id:t for t in score.tracks}
    def add(id,p,start,dur,vel=90,lyric=None):
        tracks[id].notes.append(Note(pitch=p,start=start,duration=dur,velocity=vel,lyric=lyric))
    chords=[(38,[62,65,69,72]),(34,[62,65,70,74]),(41,[60,65,69,72]),(36,[60,64,67,74])]
    bridge=[(31,[62,65,67,70]),(34,[62,65,70,74]),(40,[62,64,67,70]),(33,[61,64,67,69])]
    rng=np.random.default_rng(731)
    for bar in range(80):
        b=bar*4
        root, voicing=(bridge if 48<=bar<56 else chords)[(bar//2)%4]
        chorus=32<=bar<48 or 56<=bar<72
        drums=8<=bar<48 or 56<=bar<76
        if drums:
            for beat in range(4):
                add("kick",36,b+beat,.28,104 if chorus else 91)
            for beat in (1,3):
                add("snare",38,b+beat,.22,91 if chorus else 76)
            for i in range(8 if chorus else 4):
                add("hat",42,b+i*(.5 if chorus else 1)+.25,.12,int(rng.integers(63,91)))
        if 4<=bar<76:
            for i,offset in enumerate([0,.75,1.5,2,2.75,3.5] if chorus else [0,1.5,2.75]):
                add("bass",root+(12 if chorus and i%3==2 else 0),b+offset,.35,92 if i%2==0 else 77)
        if bar%2==0:
            for p in voicing:
                add("pad",p,b,7.8,72)
        if bar<32 or chorus or bar>=72:
            for i in range(8):
                add("arp",voicing[(i+bar)%4]+12,b+i*.5,.28,75 if i%2 else 91)
        if chorus and bar%4==3 or bar>=72 and bar%2:
            for i,p in enumerate([74,72,69,65]):
                add("answer",p,b+2+i*.5,.42,78)
    # Each line has its own contour and cadence; rests separate sung phrases.
    lines=[
        (32,"よるのまちにひかり",[62,65,69,67,65,64,62,65,64]),
        (48,"とおいあしたをえがく",[65,67,69,72,69,67,65,64,62,64]),
        (64,"こわれたゆめをあつめ",[62,64,65,69,67,65,64,62,60,62]),
        (80,"いまはここからうたう",[65,67,69,67,65,64,62,64,65,69]),
        (96,"そらにのばしたこえ",[65,67,69,72,74,72,69,67,69]),
        (112,"あさのとびらひらけ",[67,69,72,74,72,69,67,69,73]),
        (128,"ひかりをぬいあわせ",[69,72,74,72,69,67,65,67,69]),
        (144,"あたらしいそらへゆく",[65,69,72,74,72,69,67,65,64,65]),
        (160,"はなれたゆめもいま",[69,67,65,67,69,72,74,72,69]),
        (176,"きみのこえとひびく",[67,69,72,69,67,65,64,65,62]),
        (196,"しずかなよるをこえ",[67,70,69,67,65,64,62,64,65]),
        (212,"もういちどこのてで",[64,67,69,73,72,69,67,64,61]),
        (224,"ひかりをぬいあわせ",[69,72,74,72,69,67,65,67,69]),
        (240,"あたらしいそらへゆく",[65,69,72,74,72,69,67,65,64,65]),
        (256,"こぼれたゆめもいま",[69,67,65,67,69,72,74,72,69]),
        (272,"きみとあさをうたう",[67,69,72,74,72,69,67,65,62])]
    for index,(start,text,pitches) in enumerate(lines):
        for i,char in enumerate(text):
            add("lead",pitches[i%len(pitches)],start+i,2.8 if i==len(text)-1 else 1,92 if i%3==0 else 83,char)
        if start>=224:
            # Delayed answer, diatonic thirds selected from the actual D-minor scale.
            scale=[57,58,60,62,64,65,67,69,70,72,74,76,77]
            for i,char in enumerate(text[-4:]):
                p=pitches[(len(text)-4+i)%len(pitches)]
                below=max(x for x in scale if x<=p-3)
                add("harmony",below,start+len(text)-4+i,2.6 if i==3 else 1,72,char)
    for id in ("pad","arp","answer"):
        tracks[id].effects=Effects(reverb_mix=.22,delay_mix=.12,delay_seconds=60/124*.75,
            highpass_hz=140,sidechain_from="kick",duck_db=3)
    for id in ("lead","harmony"):
        tracks[id].effects=Effects(highpass_hz=105,lowpass_hz=11000,compressor_db=-24,ratio=2.5,
            reverb_mix=.16,delay_mix=.10,delay_seconds=60/124*.75)
    return Score.model_validate(score.model_dump())


def produce(root: Path, settings: dict, revise=False):
    paths={k:Path(settings[k]) for k in ("engine","dotnet","singers","bank","data")}
    if revise:
        score=Score.load(root/"score.json")
        original=load_ustx(root/"vocals/lead-v1/project.ustx")
        changed=edit_notes(original,part=0,start_tick=256*480,end_tick=268*480,
            transform=lambda n:n.update(lyric="わ") if n["position"]==257*480 else None)
        # A local expressive change; no other vocal notes/curves are regenerated.
        changed=edit_notes(changed,part=0,start_tick=256*480,end_tick=268*480,
            transform=lambda n:n["vibrato"].update(depth=28) if n["duration"]>480 else None)
        source=root/"lead-revised.ustx"
        save_ustx(source,changed)
        revision=2
        while (root/f"vocals/lead-v{revision}").exists():
            revision+=1
        rendered=root/f"vocals/lead-v{revision}"
        receipt=render_revision(root/"vocals/lead-v1",source,rendered,start_tick=256*480,end_tick=268*480,
            **paths,license_record=settings["license_record"])
        attach_vocal(score,"lead",root,rendered)
        before=root/json.loads((root/"CURRENT.json").read_text())["path"]
        (root/"LYRICS.md").write_text("# 原創歌詞（修訂版）\n\n"+"\n".join("".join(n.lyric or "" for n in score.tracks[-2].notes if start<=n.start<start+16) for start in range(32,288,16))+"\n",encoding="utf-8")
        out=publish(root,score,request="示範局部修訂：末副歌第 257 拍「ぼ」改為「わ」（こぼれた→こわれた），該句長音顫音改 28 cents；其餘歌詞、旋律、和聲與伴奏保持。",author="agent")
        preserved={p.stem:sha(p)==sha(out/"audio/stems"/p.name) for p in (before/"audio/stems").glob("*.flac") if p.stem!="lead"}
        assert all(preserved.values()),preserved
        unchanged=[a==b for a,b in zip(original["voice_parts"][0]["notes"],changed["voice_parts"][0]["notes"]) if not 256*480<=a["position"]<268*480]
        assert all(unchanged)
        json_write(root/"REVISION_PROOF.json",{"untouched_stems_identical":preserved,
                   "untouched_vocal_notes_identical":all(unchanged),
                   "untouched_dry_pcm_identical":receipt["revision"]["untouched_dry_pcm_identical"],
                   "retained_dry_base":"lead-v1","before":before.name,"after":out.name})
        return out
    create_project(root,PROMPT,BRIEF,source=Path(__file__),author="agent-demo")
    snapshot_runtime(root,REPOSITORY)
    score=compose()
    catalog=json.loads((REPOSITORY/"skills/opusmith/references/vocals/voicebanks.json").read_text(encoding="utf-8"))
    bank=catalog["banks"]["ritsu-kire"]
    (root/"LYRICS.md").write_text("# 原創歌詞\n\n"+"\n".join("".join(n.lyric or "" for n in score.tracks[-2].notes if start<=n.start<start+16) for start in range(32,288,16))+"\n",encoding="utf-8")
    for id in ("lead","harmony"):
        native=make_ustx(score,id,singer=bank["folder"],phonemizer=bank["phonemizer"])
        for n in native["voice_parts"][0]["notes"]:
            if n["duration"]>480:
                n["vibrato"].update(length=40,depth=20,period=185)
            n["pitch"]["data"][0]["y"]=-1.8
        source=root/(id+".ustx")
        save_ustx(source,native)
        destination=root/f"vocals/{id}-v1"
        render_vocal(source,destination,**paths,license_record=settings["license_record"])
        attach_vocal(score,id,root,destination)
    out=publish(root,score,request="首版完整人聲製作；原創日文主唱、末副歌和聲及八十小節伴奏。",author="agent")
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--settings",type=Path)
    parser.add_argument("--rerender",type=Path,help="只重新混音凍結歌聲；不需要 OpenUtau 或 settings")
    parser.add_argument("--output",type=Path,default=REPOSITORY/"examples/projects/seams-of-dawn")
    parser.add_argument("--revise",action="store_true")
    args=parser.parse_args()
    if args.rerender:
        print(publish(args.rerender,Score.load(args.rerender/"score.json"),
                      request="依現有 Score 與凍結歌聲離線重新混音",author="agent"))
    else:
        if args.settings is None:
            parser.error("new singing/revision requires --settings")
        print(produce(args.output,json.loads(args.settings.read_text(encoding="utf-8")),args.revise))
