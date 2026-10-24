# 遠光之後 · Afterglow — 作品構成報告

音樂時間 82.286 秒；含尾音 WAV 85.286 秒。
140 BPM；調性標籤：D minor（創作者標註，非自動判定）；4/4 拍。

風格標籤：Melodic Dubstep（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 玻璃引子 | 0.00–13.71 | 懸置和聲, 鋼玻璃音 |
| 聚集 | 13.71–27.43 | 合成小鼓, 懸置和聲, 鋼玻璃音 |
| 半拍主體 | 27.43–48.00 | 合成底鼓, 合成小鼓, 高頻打擊, 正弦次低頻, FM 咆哮回應, 遠光旋律, 懸置和聲 |
| 橋段 | 48.00–61.71 | 懸置和聲, 鋼玻璃音 |
| 高音域再現 | 61.71–75.43 | 合成底鼓, 合成小鼓, 高頻打擊, 正弦次低頻, FM 咆哮回應, 遠光旋律, 懸置和聲 |
| 餘光 | 75.43–82.29 | 懸置和聲 |

## 音符、音源與處理

### 合成底鼓 (kick)

50 個音符；音域 MIDI 36–36；音高類別 C。
前 12 個實際音符（拍:音高/長度）：64:36/0.3, 65.5:36/0.3, 67.25:36/0.3, 68:36/0.3, 70.75:36/0.3, 72:36/0.3, 73.5:36/0.3, 75.25:36/0.3, 76:36/0.3, 78.75:36/0.3, 80:36/0.3, 81.5:36/0.3
音源 `kick`；可重現參數：
```json
{"engine": "kick", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -8 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 合成小鼓 (snare)

60 個音符；音域 MIDI 38–38；音高類別 D。
前 12 個實際音符（拍:音高/長度）：32:38/0.15, 33:38/0.15, 34:38/0.15, 35:38/0.15, 36:38/0.15, 37:38/0.15, 38:38/0.15, 39:38/0.15, 40:38/0.15, 41:38/0.15, 42:38/0.15, 43:38/0.15
音源 `snare`；可重現參數：
```json
{"engine": "snare", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -13 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 高頻打擊 (hat)

160 個音符；音域 MIDI 42–42；音高類別 F#。
前 12 個實際音符（拍:音高/長度）：64:42/0.09, 64.5:42/0.09, 65:42/0.09, 65.5:42/0.09, 66:42/0.09, 66.5:42/0.09, 67:42/0.09, 67.5:42/0.09, 68:42/0.09, 68.5:42/0.09, 69:42/0.09, 69.5:42/0.09
音源 `hat`；可重現參數：
```json
{"engine": "hat", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.07, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 正弦次低頻 (sub)

50 個音符；音域 MIDI 22–29；音高類別 C, D, F, A#。
前 12 個實際音符（拍:音高/長度）：64:26/0.42, 65.5:26/0.42, 67.25:26/0.42, 68:26/0.42, 70.75:26/0.42, 72:22/0.42, 73.5:22/0.42, 75.25:22/0.42, 76:22/0.42, 78.75:22/0.42, 80:29/0.42, 81.5:29/0.42
音源 `additive`；可重現參數：
```json
{"engine": "additive", "attack": 0.012, "decay": 0.2, "sustain": 0.55, "release": 0.15, "cutoff_hz": 160.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.06]}
```
增益 -11 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 5.0, "duck_release": 0.18}`

### FM 咆哮回應 (growl)

60 個音符；音域 MIDI 34–41；音高類別 C, D, F, A#。
前 12 個實際音符（拍:音高/長度）：64.5:38/0.7, 66.5:38/0.45, 67.5:38/0.4, 68.5:38/0.7, 70.5:38/0.45, 71.5:38/0.4, 72.5:34/0.7, 74.5:34/0.45, 75.5:34/0.4, 76.5:34/0.7, 78.5:34/0.45, 79.5:34/0.4
音源 `wobble`；可重現參數：
```json
{"engine": "wobble", "attack": 0.008, "decay": 0.2, "sustain": 0.6, "release": 0.1, "cutoff_hz": 3200.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 1.5, "fm_index": 3.5, "drive": 1.5, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -15 dB，Pan 0；0 CC、0 Pitch Bend、1 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 170.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 5.0, "duck_release": 0.18}`

### 遠光旋律 (theme)

80 個音符；音域 MIDI 74–86；音高類別 C, D, E, F, G, A。
前 12 個實際音符（拍:音高/長度）：64:81/1.4, 65.5:77/0.4, 66:76/0.75, 67:74/0.7, 68:77/0.8, 69:81/0.8, 70:84/0.7, 71:81/0.75, 72:81/1.4, 73.5:77/0.4, 74:76/0.75, 75:74/0.7
音源 `supersaw`；可重現參數：
```json
{"engine": "supersaw", "attack": 0.018, "decay": 0.2, "sustain": 0.55, "release": 0.6, "cutoff_hz": 6500.0, "resonance": 0.7, "detune_cents": 11.0, "voices": 7, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -15 dB，Pan 0；2 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.23, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 3.0, "duck_release": 0.18}`

### 懸置和聲 (pad)

96 個音符；音域 MIDI 60–74；音高類別 C, D, E, F, G, A, A#。
前 12 個實際音符（拍:音高/長度）：0:62/7.8, 0:65/7.8, 0:69/7.8, 0:72/7.8, 8:62/7.8, 8:65/7.8, 8:69/7.8, 8:70/7.8, 16:60/7.8, 16:65/7.8, 16:69/7.8, 16:72/7.8
音源 `pad`；可重現參數：
```json
{"engine": "pad", "attack": 0.4, "decay": 0.2, "sustain": 0.55, "release": 1.2, "cutoff_hz": 2400.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.23, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 3.0, "duck_release": 0.18}`

### 鋼玻璃音 (bell)

88 個音符；音域 MIDI 72–84；音高類別 C, D, E, F, G, A。
前 12 個實際音符（拍:音高/長度）：0:81/1.4, 1.5:77/0.4, 2:76/0.75, 3:74/0.7, 4:77/0.8, 5:81/0.8, 6:84/0.7, 7:81/0.75, 8:81/1.4, 9.5:77/0.4, 10:76/0.75, 11:74/0.7
音源 `fm`；可重現參數：
```json
{"engine": "fm", "attack": 0.008, "decay": 0.5, "sustain": 0.12, "release": 0.8, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 3.0, "fm_index": 2.3, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -19 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 150.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.16, "reverb_mix": 0.23, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 3.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- D 小調下行根音 D–Bb–F–C；旋律先由 FM Bell 陳述，再交給 Supersaw。
- 次低頻與中頻 growl 分軌，growl 高通 170 Hz；第二次主題改寫音程輪廓。

外部／本地素材紀錄 0 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 9.65 dB；LUFS 目標達成：False。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

所有音源皆為本地確定性合成或已核對素材，無外部生成模型。

- 2026-10-24T17:56:09.414344+00:00 · 初始化 · agent-authored demo · 創作一首完整的 melodic-dubstep 電子音樂短篇，具有主題發展、段落對比、轉場與結尾。完全離線，不使用外部素材；輸出可編輯多軌 MIDI、真實 WAV/MP3、Stems 與報告。
- 2026-10-24T17:56:09.611566+00:00 · v001 · agent · 依本專案初始 Brief 製作並輸出第一版。
- 2026-10-24T18:10:08.481514+00:00 · v002 · agent · 以現有 Score 原樣重新渲染。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
