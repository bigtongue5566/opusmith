# 明天的光 — DiffSinger 非商業技術評估 — 作品構成報告

音樂時間 8.571 秒；含尾音 WAV 10.571 秒。
112 BPM；調性標籤：C minor（創作者標註，非自動判定）；4/4 拍。

風格標籤：Vocal study（創作意圖，非分類器驗證）。

## 實際段落

| 段落 | 起訖秒 | 音軌（有音符起點） |
|---|---|---|
| 留白與歌句 | 0.00–8.57 | 绮萱 DiffSinger |

## 音符、音源與處理

### 绮萱 DiffSinger (voice)

8 個音符；音域 MIDI 60–67；音高類別 C, D, D#, F, G。
前 12 個實際音符（拍:音高/長度）：4:60/1, 5:62/1, 6:63/1, 7:67/1, 8:65/1, 9:63/1, 10:62/1, 11:60/2
音源 `OpenUtau`；可重現參數：
```json
{"file": "vocals/voice-v1/dry.wav", "ustx": "vocals/voice-v1/project.ustx", "receipt": "vocals/voice-v1/receipt.json"}
```
增益 -10 dB，Pan 0；0 CC、0 Pitch Bend、0 Automation lanes。
實際 DSP 設定：`{"highpass_hz": 25.0, "lowpass_hz": 18000.0, "compressor_db": -18.0, "ratio": 2.0, "delay_seconds": 0.375, "delay_mix": 0.0, "reverb_mix": 0.0, "reverb_size": 0.5, "sidechain_from": null, "duck_db": 0.0, "duck_release": 0.18}`

## 創作決策與版本

以下為創作者註記；可觀測音樂資料以上方音符及 score.json 為準。

- 實際神經網路歌聲；明確標示 AI 合成、绮萱及 DiffSinger。
- 本範例商業用途尚未核准；不重新分發任何聲庫或聲碼器權重。

外部／本地素材紀錄 0 筆；詳 ASSET_CREDITS.md。

母帶：LUFS 量測後施加固定增益，以 4 倍過取樣峰值限制增益，無動態 limiter。
實際母帶增益 19.05 dB；LUFS 目標達成：True。

Stems 為同起點、含個別效果及 ducking 的 24-bit FLAC；相加對應浮點 premaster，Master 另施加 render.json 記載的固定增益。

音源由 score.json 記載；附有 vocal 的音軌使用本地 OpenUtau 歌聲渲染，其聲庫、引擎、授權與原始乾聲詳 vocals.json 及對應 receipt.json。其餘音軌使用本地合成或已核對素材。未呼叫外部作曲／音訊生成服務。

- 2026-10-24T19:27:02.361731+00:00 · 初始化 · agent-demo · DiffSinger 技術驗收：原創八音中文歌句「明天的光照亮前方」，使用綺萱聲庫；僅供非商業評估。此測試提示由 Agent 撰寫。
- 2026-10-24T19:27:15.983962+00:00 · v001 · agent · 完成非商業 DiffSinger 技術評估；綺萱歌聲為 AI 技術合成。

## 未完成／評估限制

未進行；訊號分析不能代替聆聽。
未自動驗證風格辨識、藝術感染力或全部自然語言條件；需由目前 Agent 對照原始提示詞。
