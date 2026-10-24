# 迴轉晶格 · Rotating Lattice — 作品構成報告

音樂時間 71.642 秒；含尾音 WAV 74.642 秒。
134 BPM；調性標籤：C minor / chromatic（創作者標註，非自動判定）；4/4 拍。

風格標籤：Acid Techno, Minimal Techno（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 輪廓 | 0.00–14.33 | 合成底鼓, 高頻打擊, 五步酸性低音, 單音地平線 |
| 相位錯位 | 14.33–28.66 | 合成底鼓, 合成小鼓, 高頻打擊, 五步酸性低音, 非整數 FM 敲擊 |
| 抽空 | 28.66–35.82 | 合成小鼓, 高頻打擊, 五步酸性低音, 非整數 FM 敲擊, 單音地平線 |
| 共振展開 | 35.82–57.31 | 合成底鼓, 合成小鼓, 高頻打擊, 五步酸性低音, 非整數 FM 敲擊, 單音地平線 |
| 殘響退場 | 57.31–71.64 | 合成底鼓, 合成小鼓, 高頻打擊, 五步酸性低音, 非整數 FM 敲擊, 單音地平線 |

## 音符、音源與處理

### 合成底鼓 (kick)

136 個音符；音域 MIDI 36–36；音高類別 C。
前 12 個實際音符（拍:音高/長度）：0:36/0.3, 1:36/0.3, 2:36/0.3, 3:36/0.3, 4:36/0.3, 5:36/0.3, 6:36/0.3, 7:36/0.3, 8:36/0.3, 9:36/0.3, 10:36/0.3, 11:36/0.3
音源 `kick`；可重現參數：
```json
{"engine": "kick", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -8 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 合成小鼓 (snare)

14 個音符；音域 MIDI 38–38；音高類別 D。
前 12 個實際音符（拍:音高/長度）：39:38/0.15, 47:38/0.15, 55:38/0.15, 63:38/0.15, 71:38/0.15, 79:38/0.15, 87:38/0.15, 95:38/0.15, 103:38/0.15, 111:38/0.15, 119:38/0.15, 127:38/0.15
音源 `snare`；可重現參數：
```json
{"engine": "snare", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.12, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -13 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 高頻打擊 (hat)

248 個音符；音域 MIDI 42–42；音高類別 F#。
前 12 個實際音符（拍:音高/長度）：16:42/0.1, 16.5:42/0.1, 17:42/0.1, 17.5:42/0.1, 18:42/0.1, 18.5:42/0.1, 19:42/0.1, 19.5:42/0.1, 20:42/0.1, 20.5:42/0.1, 21:42/0.1, 21.5:42/0.1
音源 `hat`；可重現參數：
```json
{"engine": "hat", "attack": 0.008, "decay": 0.2, "sustain": 1.0, "release": 0.07, "cutoff_hz": 6000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -20 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 五步酸性低音 (acid)

468 個音符；音域 MIDI 36–58；音高類別 C, D#, G, A#。
前 12 個實際音符（拍:音高/長度）：8:43/0.23, 8.25:39/0.15, 8.5:46/0.15, 8.75:36/0.15, 9:36/0.15, 9.25:43/0.23, 9.75:46/0.15, 10:36/0.15, 10.25:36/0.15, 10.5:43/0.23, 10.75:39/0.15, 11:46/0.15
音源 `acid`；可重現參數：
```json
{"engine": "acid", "attack": 0.008, "decay": 0.2, "sustain": 0.4, "release": 0.07, "cutoff_hz": 2300.0, "resonance": 10.0, "detune_cents": 12.0, "voices": 5, "lfo_hz": 3.3, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 2.1, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -13 dB，Pan 0；0 CC、3 Pitch Bend、1 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 32.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.08, "reverb_mix": 0.035, "reverb_size": 0.5, "sidechain_from": "kick", "duck_db": 3.0, "duck_release": 0.18}`

### 非整數 FM 敲擊 (metal)

72 個音符；音域 MIDI 67–71；音高類別 G, A, B。
前 12 個實際音符（拍:音高/長度）：48.75:67/0.12, 50.25:67/0.12, 51.75:67/0.12, 52.75:69/0.12, 54.25:69/0.12, 55.75:69/0.12, 56.75:71/0.12, 58.25:71/0.12, 59.75:71/0.12, 60.75:67/0.12, 62.25:67/0.12, 63.75:67/0.12
音源 `fm`；可重現參數：
```json
{"engine": "fm", "attack": 0.008, "decay": 0.06, "sustain": 0.15, "release": 0.15, "cutoff_hz": 7000.0, "resonance": 0.7, "detune_cents": 12.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 3.47, "fm_index": 6.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -22 dB，Pan -0.28；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 700.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.12, "reverb_mix": 0.28, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

### 單音地平線 (drone)

4 個音符；音域 MIDI 24–24；音高類別 C。
前 12 個實際音符（拍:音高/長度）：0:24/15.8, 64:24/15.8, 80:24/15.8, 128:24/15.8
音源 `reese`；可重現參數：
```json
{"engine": "reese", "attack": 0.4, "decay": 0.2, "sustain": 0.55, "release": 1.2, "cutoff_hz": 550.0, "resonance": 0.7, "detune_cents": 6.0, "voices": 5, "lfo_hz": 2.0, "fm_ratio": 2.0, "fm_index": 2.0, "drive": 1.0, "sample": null, "root_note": 60, "partials": [1.0, 0.4, 0.2, 0.1]}
```
增益 -25 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- 五音 contour 以連續十六分步序列跨越小節，重音週期與四拍底鼓相互錯位。
- 只用少量音高素材；藉共振、密度及局部八度變化形成發展。

外部／本地素材紀錄 0 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 6.19 dB；LUFS 目標達成：False。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

所有音源皆為本地確定性合成或已核對素材，無外部生成模型。

- 2026-10-24T17:53:41.227051+00:00 · 初始化 · agent-authored demo · 創作一首完整的 techno 電子音樂短篇，具有主題發展、段落對比、轉場與結尾。完全離線，不使用外部素材；輸出可編輯多軌 MIDI、真實 WAV/MP3、Stems 與報告。
- 2026-10-24T17:53:41.334678+00:00 · v001 · agent · 依本專案初始 Brief 製作並輸出第一版。
- 2026-10-24T18:09:52.734790+00:00 · v002 · agent · 以現有 Score 原樣重新渲染。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
