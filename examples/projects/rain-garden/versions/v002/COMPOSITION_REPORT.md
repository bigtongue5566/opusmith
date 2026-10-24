# 雨後花園 · Rain Garden — 作品構成報告

音樂時間 80.000 秒；含尾音 WAV 85.000 秒。
72 BPM；調性標籤：E Dorian / extended harmony（創作者標註，非自動判定）；4/4 拍。

風格標籤：Atmospheric Ambient（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 霧面 | 0.00–20.83 | 緩變雲層, 不規則鐘石, 低音地景, 濾波呼吸, 加工雨聲質地 |
| 浮游 | 20.83–44.17 | 緩變雲層, 不規則鐘石, 低音地景, 濾波呼吸, 遠處泛音, 加工雨聲質地 |
| 潮線 | 44.17–61.67 | 緩變雲層, 不規則鐘石, 低音地景, 濾波呼吸, 遠處泛音, 加工雨聲質地 |
| 消散 | 61.67–80.00 | 不規則鐘石, 遠處泛音 |

## 音符、音源與處理

### 緩變雲層 (horizon)

21 個音符；音域 MIDI 52–71；音高類別 C#, D, E, F#, G, A, B。
前 12 個實際音符（拍:音高/長度）：0:52/14, 0.17:59/13.83, 0.34:62/13.66, 0.51:66/13.49, 0.68:69/13.32, 12:57/15, 12.17:61/14.83, 12.34:64/42.66, 12.51:71/14.49, 25:55/17, 25.17:59/16.83, 25.51:66/16.49
音源 `pad`；可重現參數：
```json
{"engine": "pad", "attack": 2.8, "decay": 3.0, "sustain": 0.8, "release": 3.4, "cutoff_hz": 2600.0, "resonance": 0.7, "detune_cents": 5.0, "voices": 7, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -16 dB，Pan 0；0 CC、0 Pitch Bend、2 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 130.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.13, "reverb_mix": 0.4, "reverb_size": 0.82, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 不規則鐘石 (stones)

13 個音符；音域 MIDI 74–86；音高類別 D, E, F#, A, B。
前 12 個實際音符（拍:音高/長度）：3.02831:83/2, 7.4543:78/1, 14.2153:76/3, 22.0478:81/1.6, 31.5033:78/2.5, 35.0119:74/2, 46.0367:76/3, 50.7166:81/2, 58.9887:83/2, 62.9952:86/2, 74.5061:83/3, 81.0165:78/2
音源 `fm`；可重現參數：
```json
{"engine": "fm", "attack": 0.008, "decay": 1.2, "sustain": 0.08, "release": 2.0, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.006, "fm_index": 1.8, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 130.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.13, "reverb_mix": 0.4, "reverb_size": 0.82, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 低音地景 (ground)

5 個音符；音域 MIDI 28–33；音高類別 E, A。
前 12 個實際音符（拍:音高/長度）：0:28/14, 12:33/15, 25:28/17, 40:33/15, 53:28/40
音源 `additive`；可重現參數：
```json
{"engine": "additive", "attack": 1.3, "decay": 0.2, "sustain": 0.55, "release": 2.2, "cutoff_hz": 500.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.12, 0.05]}
```
增益 -19 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 30.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.08, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 濾波呼吸 (breath)

4 個音符；音域 MIDI 60–60；音高類別 C。
前 12 個實際音符（拍:音高/長度）：9:60/9, 28:60/9, 48:60/9, 72:60/9
音源 `noise`；可重現參數：
```json
{"engine": "noise", "attack": 2.0, "decay": 3.0, "sustain": 0.3, "release": 2.0, "cutoff_hz": 1500.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -30 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 130.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.13, "reverb_mix": 0.4, "reverb_size": 0.82, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 遠處泛音 (distant)

5 個音符；音域 MIDI 69–74；音高類別 D, A, B。
前 12 個實際音符（拍:音高/長度）：27:71/5.5, 39:69/5.5, 55:74/5.5, 67:71/5.5, 78:69/5.5
音源 `additive`；可重現參數：
```json
{"engine": "additive", "attack": 0.7, "decay": 0.2, "sustain": 0.55, "release": 2.4, "cutoff_hz": 4800.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [0.0, 1.0, 0.1, 0.4]}
```
增益 -24 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 130.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.13, "reverb_mix": 0.4, "reverb_size": 0.82, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 加工雨聲質地 (rain)

3 個音符；音域 MIDI 60–60；音高類別 C。
前 12 個實際音符（拍:音高/長度）：0:60/18, 33:60/18, 65:60/18
音源 `sample`；可重現參數：
```json
{"engine": "sample", "attack": 1.5, "decay": 0.2, "sustain": 1.0, "release": 2.0, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": "assets/rain-processed.wav", "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -25 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 550.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.15, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- 無鼓組；不等長且部分交疊的延伸和聲，以共同音 E/B/F# 串連。
- 鐘石節奏不對齊每小節；局部音域擴展後回到 E，保留長尾音與留白。
- 雨聲為已核對 CC0 的 Freesound 522129 壓縮預覽；僅作背景，來源與加工記於帳本。
- 修訂同音高音符邊界：低音縮短相鄰起音，Ambient 共同音明確連結。

外部／本地素材紀錄 2 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 16.81 dB；LUFS 目標達成：False。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

所有音源皆為本地確定性合成或已核對素材，無外部生成模型。

- 2026-10-24T17:57:45.714642+00:00 · 初始化 · agent-authored asset demo · 創作一首有主題及和聲發展的 Ambient 短篇，加入已核對授權的雨聲片段並加工，保存來源與署名。
- 2026-10-24T17:57:58.374312+00:00 · v001 · agent · 完成短段雨聲加工，融入原創 Ambient 並產生授權署名。
- 2026-10-24T18:08:27.726631+00:00 · v002 · agent · 修正 SMF 同 channel 同音高 note-off 歧義，保留音樂方向。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
