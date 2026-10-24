# 折光航線 · Refraction — 作品構成報告

音樂時間 91.429 秒；含尾音 WAV 94.429 秒。
126 BPM；調性標籤：A minor（創作者標註，非自動判定）；4/4 拍。

風格標籤：Progressive House（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 引入 | 0.00–15.24 | 合成底鼓, 合成小鼓, 高頻打擊, 延展和弦 |
| 主題 | 15.24–30.48 | 合成底鼓, 合成小鼓, 高頻打擊, 短包絡低音, 延展和弦, 折光主題, 噪音轉場 |
| 懸浮 | 30.48–45.71 | 延展和弦, 玻璃分解和弦, 噪音轉場 |
| 回歸與展開 | 45.71–76.19 | 合成底鼓, 合成小鼓, 高頻打擊, 短包絡低音, 延展和弦, 折光主題, 玻璃分解和弦 |
| 收束 | 76.19–91.43 | 合成底鼓, 合成小鼓, 高頻打擊, 短包絡低音, 延展和弦, 折光主題, 玻璃分解和弦, 噪音轉場 |

## 音符、音源與處理

### 合成底鼓 (kick)

144 個音符；音域 MIDI 36–36；音高類別 C。
前 12 個實際音符（拍:音高/長度）：0:36/0.3, 1:36/0.3, 2:36/0.3, 3:36/0.3, 4:36/0.3, 5:36/0.3, 6:36/0.3, 7:36/0.3, 8:36/0.3, 9:36/0.3, 10:36/0.3, 11:36/0.3
音源 `kick`；可重現參數：
```json
{"engine": "kick", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -8 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 合成小鼓 (snare)

64 個音符；音域 MIDI 38–38；音高類別 D。
前 12 個實際音符（拍:音高/長度）：17:38/0.2, 19:38/0.2, 21:38/0.2, 23:38/0.2, 25:38/0.2, 27:38/0.2, 29:38/0.2, 31:38/0.2, 33:38/0.2, 35:38/0.2, 37:38/0.2, 39:38/0.2
音源 `snare`；可重現參數：
```json
{"engine": "snare", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -13 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 高頻打擊 (hat)

128 個音符；音域 MIDI 42–42；音高類別 F#。
前 12 個實際音符（拍:音高/長度）：16.5:42/0.12, 17.5:42/0.12, 18.5:42/0.12, 19.5:42/0.12, 20.5:42/0.12, 21.5:42/0.12, 22.5:42/0.12, 23.5:42/0.12, 24.5:42/0.12, 25.5:42/0.12, 26.5:42/0.12, 27.5:42/0.12
音源 `hat`；可重現參數：
```json
{"engine": "hat", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.07, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 短包絡低音 (bass)

140 個音符；音域 MIDI 29–36；音高類別 C, F, G, A。
前 12 個實際音符（拍:音高/長度）：32.5:33/0.28, 33.5:33/0.28, 34.5:33/0.28, 35.25:33/0.18, 35.5:33/0.28, 36.5:33/0.28, 37.5:33/0.28, 38.5:33/0.28, 39.25:33/0.18, 39.5:33/0.28, 40.5:29/0.28, 41.5:29/0.28
音源 `pluck`；可重現參數：
```json
{"engine": "pluck", "attack": 0.008, "decay": 0.22, "sustain": 0.25, "release": 0.25, "cutoff_hz": 1100.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -10 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 28.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 5.0, "duck_release": 0.18}`

### 延展和弦 (chords)

96 個音符；音域 MIDI 55–71；音高類別 C, D, E, G, A, B。
前 12 個實際音符（拍:音高/長度）：0:57/7.7, 0:60/7.7, 0:64/7.7, 0:71/7.7, 8:57/7.7, 8:60/7.7, 8:64/7.7, 8:69/7.7, 16:55/7.7, 16:59/7.7, 16:64/7.7, 16:67/7.7
音源 `pad`；可重現參數：
```json
{"engine": "pad", "attack": 0.18, "decay": 0.2, "sustain": 0.55, "release": 0.8, "cutoff_hz": 3200.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -17 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.12, "reverb_mix": 0.19, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 折光主題 (theme)

104 個音符；音域 MIDI 72–93；音高類別 C, D, E, G, A。
前 12 個實際音符（拍:音高/長度）：32:76/0.75, 33:79/0.4, 33.5:81/0.85, 35:79/0.5, 36:76/0.7, 37:74/0.45, 37.75:72/0.75, 39:74/0.65, 40:76/0.75, 41:79/0.4, 41.5:81/0.85, 43:79/0.5
音源 `supersaw`；可重現參數：
```json
{"engine": "supersaw", "attack": 0.008, "decay": 0.2, "sustain": 0.55, "release": 0.32, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 9.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -14 dB，Pan 0；2 CC、0 Pitch Bend、1 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.12, "reverb_mix": 0.19, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 玻璃分解和弦 (arp)

169 個音符；音域 MIDI 67–83；音高類別 C, D, E, G, A, B。
前 12 個實際音符（拍:音高/長度）：64:69/0.3, 64.5:76/0.3, 65:72/0.3, 65.5:83/0.3, 66:76/0.3, 66.5:72/0.3, 67:83/0.3, 67.5:76/0.3, 68:69/0.3, 68.5:76/0.3, 69:72/0.3, 69.5:83/0.3
音源 `fm`；可重現參數：
```json
{"engine": "fm", "attack": 0.008, "decay": 0.17, "sustain": 0.55, "release": 0.25, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 1.1, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -21 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.12, "reverb_mix": 0.19, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 4.0, "duck_release": 0.18}`

### 噪音轉場 (air)

3 個音符；音域 MIDI 60–60；音高類別 C。
前 12 個實際音符（拍:音高/長度）：60:60/3.9, 92:60/3.9, 172:60/3.9
音源 `noise`；可重現參數：
```json
{"engine": "noise", "attack": 1.2, "decay": 0.2, "sustain": 0.55, "release": 0.3, "cutoff_hz": 9000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -25 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- A–F–C–G 根音搭配七／九音和弦；同一兩小節動機在高八度展開。
- Break 抽掉底鼓，FM 分解和弦接續主題；合成器均由參數重建。
- 修訂同音高音符邊界：低音縮短相鄰起音，Ambient 共同音明確連結。

外部／本地素材紀錄 0 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 9.16 dB；LUFS 目標達成：False。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

所有音源皆為本地確定性合成或已核對素材，無外部生成模型。

- 2026-10-24T17:43:09.057496+00:00 · 初始化 · agent-authored demo · 創作一首完整的 progressive-house 電子音樂短篇，具有主題發展、段落對比、轉場與結尾。完全離線，不使用外部素材；輸出可編輯多軌 MIDI、真實 WAV/MP3、Stems 與報告。
- 2026-10-24T17:43:09.337524+00:00 · v001 · agent · 依本專案初始 Brief 製作並輸出第一版。
- 2026-10-24T17:43:37.308583+00:00 · v002 · agent · 修正 MIDI 中文編碼後重新輸出。
- 2026-10-24T17:43:49.112474+00:00 · v003 · agent · 修正表情控制數值型別後重新輸出。
- 2026-10-24T18:06:46.088680+00:00 · v004 · agent · 修正 SMF 同 channel 同音高 note-off 歧義，保留音樂方向。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
