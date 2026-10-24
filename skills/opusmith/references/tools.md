# 可執行工具與可移植作品

以下 Python 都以 `uv run --project "<plugin-root>" python ...` 執行。
API 是選用 Helpers；Agent 可直接使用 mido、music21、NumPy、SciPy、Pedalboard 等。
不需要將創作塞進固定 CLI。安裝 `uv sync --locked`，驗證 `uv run pytest`。

## 最小可發聲專案

```python
from pathlib import Path
from opusmith import Score, Section, Track, Note, Patch
from opusmith.project import create_project, snapshot_runtime, publish

work = Path('/absolute/path/to/new-song')
plugin = Path('/absolute/path/to/opusmith')
prompt = '實際使用者原文，逐字保存，不要使用這段佔位文字。'
create_project(work, prompt, '# 創作理念\n\n明確條件與推定分別記錄。', source=Path(__file__))
snapshot_runtime(work, plugin)
s = Score(title='鐘石習作', bpm=90, length_beats=16, key='D minor',
    sections=[Section(name='問句', start=0, end=8), Section(name='答句', start=8, end=16)],
    tracks=[Track(id='bell', name='FM 鐘', gain_db=-12,
        patch=Patch(engine='fm', fm_ratio=2.01, fm_index=2.5), notes=[
        Note(pitch=p, start=b, duration=d, velocity=v) for b,p,d,v in
        [(0,74,1,96),(1.5,77,.5,80),(3,81,2,88),(8,79,1,90),(10,77,1,82),(12,74,3,74)]])])
publish(work, s, request='依初始 Brief 輸出第一版。')
```

這是 API 使用範例，並不等於一首已完成的完整委託歌曲。

## 單位與語意

- 一拍永遠是四分音符；6/8 每小節是 3 個 score beats。時間 = beat × 60/BPM。
- MIDI note: C4=60、A4=69；program 為 0–127。SMF type 1、960 PPQ、UTF-8 軌名。
- Note 包含 start/duration/velocity/articulation。staccato 發聲長度乘 .55；accent velocity 加 10。
- Track gain_db/pan；Patch ADSR 時間是秒。Automation 為有序、唯一拍點，線性插值。
- 支援 gain_db、pan、cutoff_hz、lfo_hz。CC11 表情、CC7 音量、CC1 輕微振幅調變；
  其他 CC 只保存在 MIDI。Pitch Bend 明訂 ±2 半音。不要宣稱 GM program 等於合成 patch。
- 合成、效果、Automation 的 JSON 為音訊權威來源；標準 MIDI 不包含自訂合成器或效果。
- 同軌同音高重疊可能在 DAW 產生 note-off 歧義；分軌／改寫聲部後再匯出。

## 編輯與匯入

```python
from opusmith.midi import read_midi, replace_region, humanize
score = read_midi(Path('input.mid'))
# 檢查預設 FM 試聽音色，依需求重新配器；不要假裝恢復了原 synth。
new = replace_region(score, 'midi-1-0', 16, 24, [Note(pitch=67,start=16,duration=2)])
# humanize 可限定區間，避免推到前後段落；已量化鼓組不必全部隨機。
notes = humanize(new.tracks[0].notes, seed=91, timing=.008, velocity=4)
```

第一版 renderer 使用**固定 tempo/meter**。匯入器遇到變速／變拍、SMPTE、type 2、
延音踏板、未結束或同音高重疊音符、中途 program change 會拒絕，不會靜默簡化。
要保留這些內容可改用 pretty_midi/music21 或自行撰寫渲染來源；原始 MIDI 永遠保留。
SMF 限制為 15 個獨立旋律 channel；鼓組共用 channel 10，勿套互相衝突的 drum CC。

## 音訊輸出

以 NumPy PolyBLEP 振盪器、兩倍過取樣、SciPy 重取樣與 Pedalboard/JUCE DSP 產生音訊。
每軌種子由 score.seed 與 track ID 決定，其他軌不因新增／重排音軌改變。
Patch 提供 supersaw、pluck、acid、wobble、reese、pad、fm、additive、wavetable、
kick、snare、hat、noise、sample。sample 不支援連續 pitch bend；需另寫重取樣處理。
wavetable 由使用者提供一周期陣列；不是預訓練模型。

個別軌使用高低通、壓縮、Delay、Reverb，可依另一音軌的 MIDI onset 做 event ducking；
這個 ducking 並非 audio detector sidechain。Master 使用 LUFS 量測與固定增益，
以估計過取樣峰值限制增益，不是 brickwall limiter；不保證達到目標 LUFS。
Stems 是 24-bit FLAC，含處理、同起點及尾音；相加可重建浮點 premaster。
Master WAV 是 24-bit PCM；MP3 192 kbps（FFmpeg）；MP3 峰值未認證，交付 WAV 為準。

```
song/
  ORIGINAL_PROMPT.txt   PROMPT_HISTORY.jsonl   project.json
  CREATIVE_BRIEF.md     score.json             CURRENT.json
  source.py            assets.json            assets/
  rebuild/             # Python source + pyproject + uv.lock，無 venv
  versions/v001/
    score.json  source.py  CREATIVE_BRIEF.md  assets.json
    multitrack.mid  version.json
    COMPOSITION_REPORT.md  QUALITY_REPORT.md  ASSET_CREDITS.md
    audio/master.wav  audio/master.mp3  audio/premaster.wav
    audio/render.json  audio/stems/*.flac
```

在另一台機器解壓後：`uv sync --project song/rebuild --locked`，
`uv run --project song/rebuild python song/source.py --rerender song`。
這個 `--rerender` 是示範 source.py 的選項，新作品可自行設計重建入口；始終以編輯後 Score 為準。
下載依賴後，`uv run --offline ...` 可在完全離線情況下渲染。
位元級重現只在相同依賴／平台與取樣設定下驗證；跨架構允許浮點差異。

## 額外音源（可選）

FluidSynth 可用已合法取得 SF2 渲染 MIDI；保存 SF2 來源、license、hash 與 bank/program。
例如 `fluidsynth -ni approved.sf2 multitrack.mid -F raw.wav -r 44100`。
sfizz 使用 SFZ，Surge XT 使用開源 synth patch；需在當地安裝對應 renderer/VST3，
不要在 Plugin 內附帶大型音色庫。Pedalboard `load_plugin(path)` 可載入支援的 VST3
instrument 並以有 timestamp 的 mido bytes 渲染；先確認插件 is_instrument、參數及授權。
本版沒有把上述外部二進位當作必要依賴，也不宣稱它們在所有平台已測試。
