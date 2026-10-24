# 人聲製作與 OpenUtau

作詞、旋律與調聲由目前 Agent 自主設計。OpenUtau 是本地歌唱樂器，不是另一個作曲 Agent。
不建立新的 Agent Runtime，不呼叫外部 LLM，也不要求每首歌採固定作曲流程。

## 啟用與聲庫

需要 `uv`、.NET SDK 10、官方 OpenUtau 0.1.576、合法聲庫。本版 Windows x64 已實測。
使用者的 OpenUtau 設定不會被覆寫；橋接使用獨立 Data/Cache/Singers 設定。
首次下載後可離線工作。模型與原始聲庫不隨 Plugin 或作品 ZIP 發佈。

```powershell
uv run scripts/setup_vocals.py --bank ritsu-kire --dotnet "<dotnet.exe>"
uv run --offline python examples/vocal_song.py --settings "<ritsu-kire-settings.json>" --output "<新作品資料夾>"
```

傳統預設：波音リツ・キレ連續音，日語 VCV，WORLDLINE-R；作者現行條款允許免費商用。
它是免費可商用的獨立聲庫，不是 CC0。角色插畫另外授權，本套件不使用插畫。
範例的署名是自願附加，勿誤稱聲庫強制署名。

綺萱 2.7.0 是已實際渲染的 OpenVPI/DiffSinger 選項，支援語言依原聲庫及 phonemizer。
聲庫明文允許不限額商用輸出，要求「绮萱」「DiffSinger」及醒目的 AI 合成揭露。
其 PC-NSF-HiFiGAN 聲碼器權重另採 CC BY-NC-SA；未取得權利人對商業推理／輸出範圍的
明確補充前，本版**僅供非商業評估**。不要把權重 NC 直接斷言為輸出必然禁商用，
也不要只看聲庫條款便宣告整條鏈已核准。正式商用先選波音リツ傳統音源。

```powershell
uv run scripts/setup_vocals.py --bank qixuan --evaluation --dotnet "<dotnet.exe>"
uv run --offline python examples/vocal_study.py --settings "<qixuan-settings.json>" --output "<新作品資料夾>"
```

[聲庫目錄](vocals/voicebanks.json) 保存官方網址、封存檔 SHA256、授權核對日及理由。
其他 UTAU/DiffSinger 聲庫可自行下載，查原作者條款後傳入 `render_vocal` 的路徑及
`license_record`。商用、修改模型、再分發、角色圖、署名是不同權利，逐項核對。
未知來源、NC/ND/條款不明不預設核准。不得只將布林旗標改成 true 代替實際授權核對。

## 寫作與調聲

先寫可唱的歌詞、音節與旋律；逐音設定 `Note.lyric`。日語 VCV 優先假名、中文 DiffSinger
可用聲庫詞典支援的拼音。英語及其他語言須選對應 phonemizer／詞典，不能假定跨語言可用。
延音與連音使用聲庫及原生 phonemizer 支援的符號；勿把歌詞全部塞入單一音符。
以休止規劃換氣，檢查子音連接、重音與長母音；用實際聲庫舒適音域設計，必要時換八度。

```python
from opusmith.vocals import make_ustx, save_ustx, load_ustx, edit_notes
native = make_ustx(score, "lead", singer="波音リツ・キレ音源Ver1.0",
    phonemizer="OpenUtau.Plugin.Builtin.JapaneseVCVPhonemizer")
save_ustx(work / "lead.ustx", native)
```

原生 USTX 為調聲的權威來源，MIDI 僅保存基礎音符、歌詞與一般 MIDI 表情。
以 round-trip YAML 1.2 讀寫，保留原生曲線、音素 override、未知欄位與註解。
輔助匯出器採 USTX 0.10、每四分音符 480 ticks；不要將舊文件 0.6 當成當前唯一版本。

- `pitch.data`：x 為相對音符起點的毫秒，y 每單位 10 cents；shape 使用 OpenUtau 原生值。
  例如前點 `x=-40,y=-2` 到後點 `x=60,y=0` 為 20-cent 的入音滑升。
- `vibrato`：length 是音符比例百分比、period 是毫秒、depth 是 cents。
  可在長音末段以 length=35、period=185、depth=20 起試，再依音樂意圖調整。
- `phoneme_expressions`：如 `abbr=vol` 的音量值、`vel` 的子音時長控制，並非同一概念。
  `index` 是音符內音素索引；可用項目依聲庫／引擎而異。
- `phoneme_overrides` 與 part curves：保留原生參數，不用有損的通用模型覆寫。
  DiffSinger 氣聲等控制須由聲庫配置明示支援，沒有設定便不要報告有使用。

```python
revised = edit_notes(load_ustx(work / "lead.ustx"), part=0,
    start_tick=32*480, end_tick=36*480,
    transform=lambda n: n["vibrato"].update(depth=25))
save_ustx(work / "lead-revised.ustx", revised)
```

半開區間修改拒絕跨界音符，讓創作者明確決定是否切分。它只修改所選音符，
不重建全部曲線、其他聲部或音素設定。需要改曲線時直接編輯原生對應範圍，另行比較其餘資料。
`render_revision(base_dir, revised_ustx, output_dir, start_tick=..., end_tick=..., **options)`
保留原始乾聲，只以新渲染替換受影響歌句及預設前後 0.5 秒，邊緣交叉淡化 40 毫秒。
範圍外原生資料必須一致，範圍外 PCM 逐樣本一致；原乾聲、USTX 與收據一併保存。
選擇完整樂句及兩側休止，讓子音提前量和尾音落在替換區域。不要直接拼接半個連續音素。

## 真實渲染及混音

```python
from pathlib import Path
from opusmith.vocals import render_vocal, attach_vocal
paths = {k: Path(settings[k]) for k in ("engine", "dotnet", "singers", "bank", "data")}
render_vocal(work/"lead.ustx", work/"vocals/lead-v1", **paths,
             license_record=settings["license_record"])
attach_vocal(score, "lead", work, work/"vocals/lead-v1")
# publish(work, score, ...) 會核對乾聲、USTX、MIDI 歌詞與授權狀態後混音。
```

每次輸出為新目錄，保留 `dry.wav`、`project.ustx`、實際音素清單及 `receipt.json`。
收據記錄聲庫完整內容、引擎與橋接 SHA256、依賴、步數、乾聲取樣率／峰值與授權。
空白、非有限值、削波、缺聲庫、音素錯誤或逾時都視為失敗。錯誤不能降級成空白音訊成功。
一次處理一條人聲軌；各聲部獨立渲染，保留原始檔並比較未修改聲部的 hash。

橋接直接重用 OpenUtau `Ustx.Load`、原生 phonemizers 與 `PlaybackManager.RenderToFiles`。
原生乾聲為 44.1kHz、mono、16-bit；最終混音可為 24-bit，這不會提升原始乾聲精度。
`Track.vocal` 覆蓋該軌的試聽 patch，乾聲按原時間對齊，套用 track gain/pan/automation 與效果。
`attach_vocal` 同步 MIDI 基礎音符與歌詞；不會把原生音高曲線誤稱可完整保存於 MIDI。

建議從高通 80–120Hz、輕壓縮、節拍 delay 與短混響起試，再依作品調整。
和聲設計獨立線條及自然音域，不要只疊完全相同的乾聲製造假立體感。
`publish` 保存原生專案／乾聲／收據，混音 Stems 含效果，且所有 Stems 對齊可加總成 premaster。
DiffSinger 可能有模型／平台差異；保留凍結乾聲可確保未修改聲部穩定，不能保證所有環境
重新推理的 waveform 每個 bit 相同。CPU 推理已測，GPU 和其他 OS 尚未實機驗收。

## 驗收與診斷

對照歌詞、音節、音符、音素清單及實際音訊長度，檢查漏字、異常音素與裁切。
訊號非靜音不能證明咬字正確。未聆聽時必須說明，不能宣稱自然、人聲無瑕或已完成美學驗收。
既有專案交換時使用同一 `score.json`、`vocals/`、USTX、歷史與 `rebuild/`，
兩個平台都使用相同 Python 格式，不依賴私有對話記憶。

`Invalid phonemes`：核對原生 phonemizer 類別、詞典、歌詞與音域，不自製假聲填洞。
缺少 vocoder：核對 `dsconfig.yaml` 的名稱與獨立 runtime/Dependencies 目錄。
引擎 API 變更：此橋接只保證 0.1.576，更新前重新建置與真實渲染測試。
隔離 Data/Cache 目前使用上游 PathManager 的 private setters；這是版本相依點，失敗時應明確報錯。
