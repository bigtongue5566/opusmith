"""Five authored studies, not a natural-language generator or mandatory song templates.

Run with uv. The agent should write new source for new commissions, using these only
as executable musical references. Each function makes distinct form/material decisions.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from opusmith.midi import humanize, replace_region
from opusmith.model import Automation, Bend, Control, Effects, Note, Patch, Score, Section, Track
from opusmith.project import create_project, publish, snapshot_runtime


def n(track, pitch, beat, duration, velocity=90, articulation="normal"):
    track.notes.append(Note(pitch=pitch, start=beat, duration=duration, velocity=velocity,
                            articulation=articulation))


def instrument(id, name, engine, gain=-12, **patch):
    return Track(id=id, name=name, patch=Patch(engine=engine, **patch), gain_db=gain)


def drums():
    kick = instrument("kick", "合成底鼓", "kick", -8, release=.12, sustain=1)
    snare = instrument("snare", "合成小鼓", "snare", -13, release=.12, sustain=1)
    hat = instrument("hat", "高頻打擊", "hat", -20, release=.07, sustain=1)
    for t in (kick, snare, hat):
        t.is_drum = True
        t.role = "percussion"
    return kick, snare, hat


def spatial(track, *, reverb=.15, delay=.1, highpass=150, duck=0):
    track.effects = Effects(highpass_hz=highpass, reverb_mix=reverb, delay_mix=delay,
                            sidechain_from="kick" if duck else None, duck_db=duck)


def progressive_house():
    """48 bars: a theme gains an answering phrase and returns in expanded register."""
    kick, snare, hat = drums()
    bass = instrument("bass", "短包絡低音", "pluck", -10, cutoff_hz=1100, decay=.22, sustain=.25)
    pad = instrument("chords", "延展和弦", "pad", -17, attack=.18, release=.8, cutoff_hz=3200)
    lead = instrument("theme", "折光主題", "supersaw", -14, voices=5, detune_cents=9, release=.32)
    arp = instrument("arp", "玻璃分解和弦", "fm", -21, fm_ratio=2, fm_index=1.1, decay=.17)
    transition = instrument("air", "噪音轉場", "noise", -25, attack=1.2, release=.3, cutoff_hz=9000)
    for t in (pad, lead, arp):
        spatial(t, reverb=.19, delay=.12, duck=4)
    spatial(bass, reverb=0, delay=0, highpass=28, duck=5)
    progression = [(45, [57, 60, 64, 71]), (41, [57, 60, 64, 69]),
                   (48, [55, 59, 64, 67]), (43, [55, 57, 62, 69])]
    motif = [(0, 76, .75), (1, 79, .4), (1.5, 81, .85), (3, 79, .5),
             (4, 76, .7), (5, 74, .45), (5.75, 72, .75), (7, 74, .65)]
    for bar in range(48):
        beat = bar*4
        root, chord = progression[(bar//2) % 4]
        if bar < 16 or 24 <= bar < 44:
            for off in range(4):
                n(kick, 36, beat+off, .3, 112 if off == 0 else 102)
            if bar >= 4:
                for off in (1, 3):
                    n(snare, 38, beat+off, .2, 90)
                for off in (.5, 1.5, 2.5, 3.5):
                    n(hat, 42, beat+off, .12, 72+(bar % 3)*5)
            if bar >= 8:
                for off in (.5, 1.5, 2.5, 3.25, 3.5):
                    n(bass, root-12, beat+off, .18 if off == 3.25 else .28, 94)
        if bar % 2 == 0:
            for pitch in chord:
                n(pad, pitch, beat, 7.7, 70)
        if 8 <= bar < 16 or 26 <= bar < 44:
            if bar % 2 == 0:
                for off, pitch, duration in motif:
                    # Expanded second statement, followed by a cadential variation.
                    shift = 0 if bar < 32 else (12 if off < 3 else 0)
                    n(lead, pitch+shift, beat+off, duration, 88 if off % 4 else 105)
            if bar in (30, 38, 42):
                for off, pitch in [(2.5, 79), (3, 76), (3.5, 72)]:
                    n(arp, pitch, beat+off, .2, 83)
        if 16 <= bar < 24 or 32 <= bar < 44:
            for step in range(8):
                n(arp, chord[[0, 2, 1, 3, 2, 1, 3, 2][step]]+12,
                  beat+step*.5, .3, 68+step*2)
    for beat in (60, 92, 172):
        n(transition, 60, beat, 3.9, 80)
    lead.automation = [Automation(parameter="cutoff_hz", points=[(0, 1400), (32, 3400),
                        (60, 7000), (96, 2700), (140, 8200), (176, 2500), (192, 500)])]
    lead.controls = [Control(beat=32, number=11, value=95), Control(beat=104, number=11, value=120)]
    return Score(title="折光航線 · Refraction", bpm=126, key="A minor", length_beats=192,
                 genres=["Progressive House"], tracks=[kick, snare, hat, bass, pad, lead, arp, transition],
                 sections=[Section(name=name, start=a, end=b) for name, a, b in
                           [("引入", 0, 32), ("主題", 32, 64), ("懸浮", 64, 96),
                            ("回歸與展開", 96, 160), ("收束", 160, 192)]],
                 decisions=["A–F–C–G 根音搭配七／九音和弦；同一兩小節動機在高八度展開。",
                            "Break 抽掉底鼓，FM 分解和弦接續主題；合成器均由參數重建。"])


def techno():
    """40 bars: five-step acid contour rotates against four-beat metric accents."""
    kick, snare, hat = drums()
    acid = instrument("acid", "五步酸性低音", "acid", -13, cutoff_hz=2300,
                      resonance=10, sustain=.4, drive=2.1, release=.07, lfo_hz=3.3)
    metal = instrument("metal", "非整數 FM 敲擊", "fm", -22, fm_ratio=3.47, fm_index=6,
                       decay=.06, sustain=.15, release=.15, cutoff_hz=7000)
    drone = instrument("drone", "單音地平線", "reese", -25, attack=.4, release=1.2,
                       cutoff_hz=550, detune_cents=6)
    spatial(acid, reverb=.035, delay=.08, highpass=32, duck=3)
    spatial(metal, reverb=.28, delay=.12, highpass=700)
    metal.pan = -.28
    contour = [36, 36, 43, 39, 46]
    for bar in range(40):
        beat = bar*4
        if not 16 <= bar < 20 and bar < 38:
            for off in range(4):
                n(kick, 36, beat+off, .3, 112 if off == 0 else 106)
        if 4 <= bar < 36:
            for step in range(8):
                if bar % 4 == 3 and step == 7:
                    continue
                n(hat, 42, beat+step*.5, .10, 53 if step % 2 == 0 else 81)
        if 8 <= bar < 36 and bar % 2 == 1:
            n(snare, 38, beat+3, .15, 72)
        if 2 <= bar < 38:
            for step in range(16):
                if step in (6, 13) or (16 <= bar < 20 and step % 3):
                    continue
                pitch = contour[(bar*16+step) % 5]
                n(acid, pitch+(12 if bar >= 28 and step in (3, 11) else 0),
                  beat+step*.25, .15 if step % 5 else .23,
                  73 if step % 5 else 115, "accent" if step % 5 == 0 else "normal")
        if 12 <= bar < 36:
            for off in (.75, 2.25, 3.75):
                n(metal, 67+(bar % 3)*2, beat+off, .12, 67)
    for beat in (0, 64, 80, 128):
        n(drone, 24, beat, 15.8, 70)
    acid.automation = [Automation(parameter="cutoff_hz", points=[(0, 350), (48, 1700),
                        (64, 3800), (78, 500), (80, 1100), (124, 6500), (150, 1800), (160, 300)])]
    acid.bends = [Bend(beat=111.5, value=0), Bend(beat=111.7, value=4096), Bend(beat=112, value=0)]
    return Score(title="迴轉晶格 · Rotating Lattice", bpm=134, key="C minor / chromatic",
                 length_beats=160, genres=["Acid Techno", "Minimal Techno"],
                 tracks=[kick, snare, hat, acid, metal, drone],
                 sections=[Section(name=name, start=a, end=b) for name, a, b in
                           [("輪廓", 0, 32), ("相位錯位", 32, 64), ("抽空", 64, 80),
                            ("共振展開", 80, 128), ("殘響退場", 128, 160)]],
                 decisions=["五音 contour 以連續十六分步序列跨越小節，重音週期與四拍底鼓相互錯位。",
                            "只用少量音高素材；藉共振、密度及局部八度變化形成發展。"])


def melodic_dubstep():
    kick, snare, hat = drums()
    sub = instrument("sub", "正弦次低頻", "additive", -11, partials=[1, .06],
                     attack=.012, release=.15, cutoff_hz=160)
    growl = instrument("growl", "FM 咆哮回應", "wobble", -15, fm_ratio=1.5, fm_index=3.5,
                       cutoff_hz=3200, sustain=.6, drive=1.5, release=.1)
    lead = instrument("theme", "遠光旋律", "supersaw", -15, attack=.018, release=.6,
                      detune_cents=11, voices=7, cutoff_hz=6500)
    pad = instrument("pad", "懸置和聲", "pad", -20, attack=.4, release=1.2, cutoff_hz=2400)
    bell = instrument("bell", "鋼玻璃音", "fm", -19, fm_ratio=3, fm_index=2.3, decay=.5,
                      sustain=.12, release=.8)
    for t in (sub, growl):
        spatial(t, reverb=0, delay=0, highpass=25 if t is sub else 170, duck=5)
    for t in (pad, lead, bell):
        spatial(t, reverb=.23, delay=.16, duck=3)
    roots = [38, 34, 41, 36]
    chords = [[62, 65, 69, 72], [62, 65, 69, 70], [60, 65, 69, 72], [60, 64, 67, 74]]
    phrase = [(0, 81, 1.4), (1.5, 77, .4), (2, 76, .75), (3, 74, .7),
              (4, 77, .8), (5, 81, .8), (6, 84, .7), (7, 81, .75)]
    for bar in range(48):
        beat = bar*4
        ci = (bar//2) % 4
        root = roots[ci]
        if bar % 2 == 0:
            for p in chords[ci]:
                n(pad, p, beat, 7.8, 73)
        drop = 16 <= bar < 28 or 36 <= bar < 44
        if drop:
            for off in ([0, 1.5, 3.25] if bar % 2 == 0 else [0, 2.75]):
                n(kick, 36, beat+off, .3, 113)
                n(sub, root-12, beat+off, .42, 103)
            n(snare, 38, beat+2, .25, 115)
            for step in range(8):
                n(hat, 42, beat+step*.5, .09, 55 if step % 2 == 0 else 76)
            for off, dur in [(0.5, .7), (2.5, .45), (3.5, .4)]:
                n(growl, root, beat+off, dur, 90+(bar % 3)*6)
        if 8 <= bar < 16:
            for step in range(4 if bar < 14 else 8):
                n(snare, 38, beat+step*(1 if bar < 14 else .5), .15,
                  min(105, 42+(bar-8)*7+step*2))
        if bar % 2 == 0 and (bar < 28 or 36 <= bar < 44):
            for off, pitch, duration in phrase:
                if bar >= 36:
                    pitch = {81: 84, 77: 81, 76: 79, 74: 77, 84: 86}[pitch]
                n(lead if drop else bell, pitch, beat+off, duration, 93 if off == 0 else 79)
        if 28 <= bar < 36:
            for i, off in enumerate((.5, 1.75, 3)):
                n(bell, chords[ci][i]+12, beat+off, .8, 71)
    growl.automation = [Automation(parameter="lfo_hz", points=[(0, 2.33), (64, 2.33),
                           (80, 4.66), (96, 1.165), (144, 3.5), (176, 2.33)])]
    lead.controls = [Control(beat=64, number=1, value=15), Control(beat=144, number=1, value=50)]
    return Score(title="遠光之後 · Afterglow", bpm=140, key="D minor", length_beats=192,
                 genres=["Melodic Dubstep"], tracks=[kick, snare, hat, sub, growl, lead, pad, bell],
                 sections=[Section(name=name, start=a, end=b) for name, a, b in
                           [("玻璃引子", 0, 32), ("聚集", 32, 64), ("半拍主體", 64, 112),
                            ("橋段", 112, 144), ("高音域再現", 144, 176), ("餘光", 176, 192)]],
                 decisions=["D 小調下行根音 D–Bb–F–C；旋律先由 FM Bell 陳述，再交給 Supersaw。",
                            "次低頻與中頻 growl 分軌，growl 高通 170 Hz；第二次主題改寫音程輪廓。"])


def ambient():
    pad = instrument("horizon", "緩變雲層", "pad", -16, attack=2.8, decay=3,
                     sustain=.8, release=3.4, cutoff_hz=2600, voices=7, detune_cents=5)
    bell = instrument("stones", "不規則鐘石", "fm", -20, fm_ratio=2.006, fm_index=1.8,
                      decay=1.2, release=2, sustain=.08)
    low = instrument("ground", "低音地景", "additive", -19, partials=[1, .12, .05],
                     attack=1.3, release=2.2, cutoff_hz=500)
    air = instrument("breath", "濾波呼吸", "noise", -30, attack=2, decay=3,
                     release=2, sustain=.3, cutoff_hz=1500)
    counter = instrument("distant", "遠處泛音", "additive", -24, partials=[0, 1, .1, .4],
                         attack=.7, release=2.4, cutoff_hz=4800)
    for t in (pad, bell, air, counter):
        spatial(t, reverb=.4, delay=.13, highpass=130)
        t.effects.reverb_size = .82
    spatial(low, reverb=.08, delay=0, highpass=30)
    harmonies = [(0, 14, [52, 59, 62, 66, 69]), (12, 15, [57, 61, 64, 71]),
                 (25, 17, [55, 59, 64, 66]), (40, 15, [54, 61, 64, 69]),
                 (53, 18, [52, 59, 62, 66, 71]), (69, 24, [52, 59, 64, 66])]
    for i, (beat, duration, pitches) in enumerate(harmonies):
        for j, pitch in enumerate(pitches):
            n(pad, pitch, beat+j*.17, duration-j*.17, 61+j*3)
        n(low, 28+(5 if i in (1, 3) else 0), beat, duration, 76)
    for beat, pitch, duration in [(3, 83, 2), (7.5, 78, 1), (14.25, 76, 3),
                                  (22, 81, 1.6), (31.5, 78, 2.5), (35, 74, 2),
                                  (46, 76, 3), (50.75, 81, 2), (59, 83, 2),
                                  (63, 86, 2), (74.5, 83, 3), (81, 78, 2), (88, 76, 4)]:
        n(bell, pitch, beat, duration, 70)
    for beat, pitch in [(27, 71), (39, 69), (55, 74), (67, 71), (78, 69)]:
        n(counter, pitch, beat, 5.5, 67)
    for beat in (9, 28, 48, 72):
        n(air, 60, beat, 9, 66)
    # Common tones are tied across changing harmonies rather than sent as overlapping
    # same-pitch note-ons, which SMF cannot represent as independent voices.
    for track in (pad, low):
        tied = []
        active = {}
        for note in sorted(track.notes, key=lambda n: (n.start, n.pitch)):
            prior = active.get(note.pitch)
            if prior is not None and prior.start+prior.duration >= note.start:
                prior.duration = max(prior.start+prior.duration, note.start+note.duration)-prior.start
            else:
                tied.append(note)
                active[note.pitch] = note
        track.notes = tied
    pad.automation = [Automation(parameter="cutoff_hz", points=[(0, 450), (28, 2200),
                       (48, 950), (65, 3300), (96, 380)]),
                      Automation(parameter="pan", points=[(0, -.25), (32, .2), (64, -.2), (96, .1)])]
    bell.notes = humanize(bell.notes, seed=809, timing=.07, velocity=8, end=96)
    return Score(title="潮間無時 · Tidal Suspension", bpm=72, key="E Dorian / extended harmony",
                 length_beats=96, genres=["Atmospheric Ambient"], tail_seconds=5,
                 tracks=[pad, bell, low, air, counter],
                 sections=[Section(name=name, start=a, end=b) for name, a, b in
                           [("霧面", 0, 25), ("浮游", 25, 53), ("潮線", 53, 74), ("消散", 74, 96)]],
                 decisions=["無鼓組；不等長且部分交疊的延伸和聲，以共同音 E/B/F# 串連。",
                            "鐘石節奏不對齊每小節；局部音域擴展後回到 E，保留長尾音與留白。"])


def trance_dubstep():
    kick, snare, hat = drums()
    bass = instrument("pulse", "Trance 脈衝低音", "pluck", -12, cutoff_hz=1400, release=.12)
    reese = instrument("fracture", "破裂 Reese", "reese", -14, detune_cents=9,
                       cutoff_hz=2200, drive=1.7, sustain=.7, release=.12)
    theme = instrument("theme", "弧光主題", "supersaw", -16, voices=7,
                       detune_cents=13, release=.5, cutoff_hz=6700)
    arp = instrument("spiral", "上升螺旋", "fm", -21, fm_ratio=1, fm_index=1.6, decay=.18)
    pad = instrument("strings", "加法弦樂質地", "additive", -20,
                     partials=[1, .38, .2, .1, .06, .03], attack=.3, release=1.2, cutoff_hz=3200)
    rise = instrument("lift", "漸亮氣流", "noise", -25, attack=1.5, sustain=.8, release=.3)
    for t in (theme, arp, pad):
        spatial(t, reverb=.22, delay=.16, duck=4)
    spatial(bass, reverb=0, delay=0, highpass=28, duck=4)
    spatial(reese, reverb=.04, delay=0, highpass=95, duck=6)
    roots = [35, 31, 38, 33]
    chords = [[59, 62, 66, 69], [55, 59, 62, 66], [57, 62, 66, 69], [57, 61, 64, 71]]
    statement = [(0, 78, .65), (.75, 81, .65), (1.5, 83, 1), (3, 81, .7),
                 (4, 78, .7), (5, 76, .7), (6, 74, .6), (7, 78, .75)]
    for bar in range(56):
        beat = bar*4
        ci = (bar//2) % 4
        if bar % 2 == 0:
            for p in chords[ci]:
                n(pad, p, beat, 7.8, 70)
        trance = 8 <= bar < 20 or 44 <= bar < 52
        dub = 28 <= bar < 44
        if trance:
            for step in range(4):
                n(kick, 36, beat+step, .3, 108)
                n(bass, roots[ci]-12, beat+step+.5, .3, 100)
            for off in (1, 3):
                n(snare, 38, beat+off, .2, 86)
        elif dub:
            for off in (0, 1.75, 3.5):
                n(kick, 36, beat+off, .3, 114)
                n(bass, roots[ci]-12, beat+off, .35, 102)
            n(snare, 38, beat+2, .25, 112)
            for off, dur in [(.5, .9), (2.75, .55)]:
                n(reese, roots[ci], beat+off, dur, 96)
        if trance or dub:
            for step in range(8):
                n(hat, 42, beat+step*.5, .1, 55 if step % 2 == 0 else 74)
        if bar < 20 or 44 <= bar < 52:
            for step in range(8):
                n(arp, chords[ci][[0, 1, 2, 3, 2, 1, 0, 2][step]]+12,
                  beat+step*.5, .25, 71+step)
        if bar % 2 == 0 and (8 <= bar < 20 or 28 <= bar < 52):
            for off, pitch, dur in statement:
                if dub and off in (.75, 5):
                    continue  # Leave a response slot for Reese; do not just add a bass layer.
                n(theme, pitch+(12 if bar >= 44 and off < 3 else 0), beat+off, dur,
                  96 if off == 0 else 82)
    for beat in (76, 104, 172):
        n(rise, 60, beat, 7.9, 77)
    rise.automation = [Automation(parameter="cutoff_hz", points=[(0, 400), (76, 500),
                        (84, 12000), (104, 500), (112, 14000), (172, 500), (180, 12000), (224, 500)])]
    theme.bends = [Bend(beat=118, value=0), Bend(beat=118.2, value=-2048), Bend(beat=118.5, value=0)]
    return Score(title="弧光斷層 · Arc Fault", bpm=140, key="B minor", length_beats=224,
                 genres=["Uplifting Trance", "Dubstep", "Hybrid"],
                 tracks=[kick, snare, hat, bass, reese, theme, arp, pad, rise],
                 sections=[Section(name=name, start=a, end=b) for name, a, b in
                           [("螺旋引子", 0, 32), ("四拍飛行", 32, 80), ("失重", 80, 112),
                            ("半拍斷層", 112, 176), ("融合再現", 176, 208), ("著陸", 208, 224)]],
                 decisions=["同一 B 小調兩小節主題在四拍 Trance 與半拍 Dubstep 之間連續發展。",
                            "Dubstep 段落刪去部分主題音符讓 Reese 回應；再現段提高主題前半句八度。",
                            "strings 是加法合成質地，沒有宣稱使用真實管弦樂採樣。"])


BUILDERS = {"progressive-house": progressive_house, "techno": techno,
            "melodic-dubstep": melodic_dubstep, "ambient": ambient, "trance-dubstep": trance_dubstep}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("examples/projects"))
    parser.add_argument("--style", choices=[*BUILDERS, "all"], default="all")
    parser.add_argument("--rerender", type=Path)
    parser.add_argument("--revise", type=Path)
    args = parser.parse_args()
    if args.rerender:
        root = args.rerender.resolve()
        out = publish(root, Score.load(root/"score.json"), request="以現有 Score 原樣重新渲染。")
        print(out)
        return
    if args.revise:
        root = args.revise.resolve()
        score = Score.load(root/"score.json")
        notes = [Note(pitch=n.pitch-12, start=n.start, duration=n.duration, velocity=n.velocity)
                 for n in score.tracks[5].notes if 176 <= n.start < 184]
        revised = replace_region(score, "theme", 176, 184, notes)
        revised.decisions.append("局部修訂：第 45–46 小節主題降八度，保留其他音軌與區段。")
        out = publish(root, revised, request="只將第 45–46 小節的主題降八度，其餘內容保持原樣。",
                      author="agent-authored acceptance case")
        print(out)
        return
    styles = BUILDERS if args.style == "all" else [args.style]
    repository = Path(__file__).resolve().parents[1]
    for style in styles:
        score = BUILDERS[style]()
        root = args.output.resolve()/style
        prompt = (f"創作一首完整的 {style} 電子音樂短篇，具有主題發展、段落對比、轉場與結尾。"
                  "完全離線，不使用外部素材；輸出可編輯多軌 MIDI、真實 WAV/MP3、Stems 與報告。")
        brief = (f"# {score.title} — Creative Brief\n\n"
                 f"本提示詞由 Opusmith 開發 Agent 為驗收撰寫，並非原始使用者歌曲委託。\n\n"
                 f"明確條件：{style}、離線合成、多段落、可重建多軌輸出。\n\n"
                 f"Agent 推定：{score.bpm} BPM、{score.key}、4/4、約 {score.seconds:.1f} 秒。\n\n"
                 f"曲式：{' → '.join(s.name for s in score.sections)}。\n\n"
                 +"\n\n".join(score.decisions)+"\n\n外部素材：不需要。\n")
        create_project(root, prompt, brief, source=Path(__file__), author="agent-authored demo")
        snapshot_runtime(root, repository)
        out = publish(root, score, request="依本專案初始 Brief 製作並輸出第一版。",
                      assumptions=[f"BPM={score.bpm}", f"key={score.key}", f"duration={score.seconds:.1f}s"])
        print(json.dumps({"style": style, "output": str(out)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
