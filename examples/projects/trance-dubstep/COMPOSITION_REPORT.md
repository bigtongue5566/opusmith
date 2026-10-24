# 弧光斷層 · Arc Fault — 作品構成報告

音樂時間 96.000 秒；含尾音 WAV 99.000 秒。
140 BPM；調性標籤：B minor（創作者標註，非自動判定）；4/4 拍。

風格標籤：Uplifting Trance, Dubstep, Hybrid（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 螺旋引子 | 0.00–13.71 | 上升螺旋, 加法弦樂質地 |
| 四拍飛行 | 13.71–34.29 | 合成底鼓, 合成小鼓, 高頻打擊, Trance 脈衝低音, 弧光主題, 上升螺旋, 加法弦樂質地, 漸亮氣流 |
| 失重 | 34.29–48.00 | 加法弦樂質地, 漸亮氣流 |
| 半拍斷層 | 48.00–75.43 | 合成底鼓, 合成小鼓, 高頻打擊, Trance 脈衝低音, 破裂 Reese, 弧光主題, 加法弦樂質地, 漸亮氣流 |
| 融合再現 | 75.43–89.14 | 合成底鼓, 合成小鼓, 高頻打擊, Trance 脈衝低音, 弧光主題, 上升螺旋, 加法弦樂質地 |
| 著陸 | 89.14–96.00 | 加法弦樂質地 |

## 音符、音源與處理

### 合成底鼓 (kick)

128 個音符；音域 MIDI 36–36；音高類別 C。
前 12 個實際音符（拍:音高/長度）：32:36/0.3, 33:36/0.3, 34:36/0.3, 35:36/0.3, 36:36/0.3, 37:36/0.3, 38:36/0.3, 39:36/0.3, 40:36/0.3, 41:36/0.3, 42:36/0.3, 43:36/0.3
音源 `kick`；可重現參數：
```json
{"engine": "kick", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -8 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 合成小鼓 (snare)

56 個音符；音域 MIDI 38–38；音高類別 D。
前 12 個實際音符（拍:音高/長度）：33:38/0.2, 35:38/0.2, 37:38/0.2, 39:38/0.2, 41:38/0.2, 43:38/0.2, 45:38/0.2, 47:38/0.2, 49:38/0.2, 51:38/0.2, 53:38/0.2, 55:38/0.2
音源 `snare`；可重現參數：
```json
{"engine": "snare", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -13 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 高頻打擊 (hat)

288 個音符；音域 MIDI 42–42；音高類別 F#。
前 12 個實際音符（拍:音高/長度）：32:42/0.1, 32.5:42/0.1, 33:42/0.1, 33.5:42/0.1, 34:42/0.1, 34.5:42/0.1, 35:42/0.1, 35.5:42/0.1, 36:42/0.1, 36.5:42/0.1, 37:42/0.1, 37.5:42/0.1
音源 `hat`；可重現參數：
```json
{"engine": "hat", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.07, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### Trance 脈衝低音 (pulse)

128 個音符；音域 MIDI 19–26；音高類別 D, G, A, B。
前 12 個實際音符（拍:音高/長度）：32.5:23/0.3, 33.5:23/0.3, 34.5:23/0.3, 35.5:23/0.3, 36.5:23/0.3, 37.5:23/0.3, 38.5:23/0.3, 39.5:23/0.3, 40.5:19/0.3, 41.5:19/0.3, 42.5:19/0.3, 43.5:19/0.3
音源 `pluck`；可重現參數：
```json
{"engine": "pluck", "attack": 0.008, "decay": 0.2, "sustain": 0.55, "release": 0.12, "cutoff_hz": 1400.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -12 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 28.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 破裂 Reese (fracture)

32 個音符；音域 MIDI 31–38；音高類別 D, G, A, B。
前 12 個實際音符（拍:音高/長度）：112.5:38/0.9, 114.75:38/0.55, 116.5:38/0.9, 118.75:38/0.55, 120.5:33/0.9, 122.75:33/0.55, 124.5:33/0.9, 126.75:33/0.55, 128.5:35/0.9, 130.75:35/0.55, 132.5:35/0.9, 134.75:35/0.55
音源 `reese`；可重現參數：
```json
{"engine": "reese", "attack": 0.008, "decay": 0.2, "sustain": 0.7, "release": 0.12, "cutoff_hz": 2200.0, "resonance": 0.7, "detune_cents": 9.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.7, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -14 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 95.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.04, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 6.0, "duck_release": 0.18}`

### 弧光主題 (theme)

128 個音符；音域 MIDI 62–95；音高類別 D, E, F#, A, B。
前 12 個實際音符（拍:音高/長度）：32:78/0.65, 32.75:81/0.65, 33.5:83/1, 35:81/0.7, 36:78/0.7, 37:76/0.7, 38:74/0.6, 39:78/0.75, 40:78/0.65, 40.75:81/0.65, 41.5:83/1, 43:81/0.7
音源 `supersaw`；可重現參數：
```json
{"engine": "supersaw", "attack": 0.008, "decay": 0.2, "sustain": 0.55, "release": 0.5, "cutoff_hz": 6700.0, "resonance": 0.7, "detune_cents": 13.0, "voices": 7, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -16 dB，Pan 0；0 CC、3 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.22, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 上升螺旋 (spiral)

224 個音符；音域 MIDI 67–83；音高類別 C#, D, E, F#, G, A, B。
前 12 個實際音符（拍:音高/長度）：0:71/0.25, 0.5:74/0.25, 1:78/0.25, 1.5:81/0.25, 2:78/0.25, 2.5:74/0.25, 3:71/0.25, 3.5:78/0.25, 4:71/0.25, 4.5:74/0.25, 5:78/0.25, 5.5:81/0.25
音源 `fm`；可重現參數：
```json
{"engine": "fm", "attack": 0.008, "decay": 0.18, "sustain": 0.55, "release": 0.25, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 1.0, "fm_index": 1.6, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -21 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.22, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 加法弦樂質地 (strings)

112 個音符；音域 MIDI 55–71；音高類別 C#, D, E, F#, G, A, B。
前 12 個實際音符（拍:音高/長度）：0:59/7.8, 0:62/7.8, 0:66/7.8, 0:69/7.8, 8:55/7.8, 8:59/7.8, 8:62/7.8, 8:66/7.8, 16:57/7.8, 16:62/7.8, 16:66/7.8, 16:69/7.8
音源 `additive`；可重現參數：
```json
{"engine": "additive", "attack": 0.3, "decay": 0.2, "sustain": 0.55, "release": 1.2, "cutoff_hz": 3200.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.38, 0.2, 0.1, 0.06, 0.03]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.22, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 漸亮氣流 (lift)

3 個音符；音域 MIDI 60–60；音高類別 C。
前 12 個實際音符（拍:音高/長度）：76:60/7.9, 104:60/7.9, 172:60/7.9
音源 `noise`；可重現參數：
```json
{"engine": "noise", "attack": 1.5, "decay": 0.2, "sustain": 0.8, "release": 0.3, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -25 dB，Pan 0；0 CC、0 Pitch Bend、1 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- 同一 B 小調兩小節主題在四拍 Trance 與半拍 Dubstep 之間連續發展。
- Dubstep 段落刪去部分主題音符讓 Reese 回應；再現段提高主題前半句八度。
- strings 是加法合成質地，沒有宣稱使用真實管弦樂採樣。
- 局部修訂：第 45–46 小節主題降八度，保留其他音軌與區段。

外部／本地素材紀錄 0 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 9.34 dB；LUFS 目標達成：False。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

所有音源皆為本地確定性合成或已核對素材，無外部生成模型。

- 2026-10-24T17:56:27.999831+00:00 · 初始化 · agent-authored demo · 創作一首完整的 trance-dubstep 電子音樂短篇，具有主題發展、段落對比、轉場與結尾。完全離線，不使用外部素材；輸出可編輯多軌 MIDI、真實 WAV/MP3、Stems 與報告。
- 2026-10-24T17:56:28.131247+00:00 · v001 · agent · 依本專案初始 Brief 製作並輸出第一版。
- 2026-10-24T18:00:39.552675+00:00 · v002 · agent-authored acceptance case · 只將第 45–46 小節的主題降八度，其餘內容保持原樣。
- 2026-10-24T18:10:57.077219+00:00 · v003 · agent · 以現有 Score 原樣重新渲染。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
