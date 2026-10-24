# 品質報告

## 工程正確性

Score 已通過範圍／段落／引用驗證；MIDI、真實 WAV、Stems 與版本快照已產生。
WAV 非靜音：True；有限數值：True；削波樣本：0。

## 使用者需求符合度

未由訊號分析器判定。請逐項對照 ORIGINAL_PROMPT.txt 與 Prompt History。

## 音訊技術量測

```json
{
  "duration_seconds": 74.64179138321995,
  "sample_rate": 44100,
  "channels": 2,
  "finite": true,
  "non_silent": true,
  "rms_dbfs": -17.287128985358883,
  "sample_peak_dbfs": -1.0192042574556068,
  "estimated_true_peak_dbfs": -1.0000002900227403,
  "integrated_lufs": -16.459512525959493,
  "clipped_samples": 0,
  "dc_offset": [
    3.145642767776735e-05,
    3.2172265491681173e-05
  ],
  "stereo_correlation": 0.9992090743771301,
  "mid_rms_dbfs": -17.288847578404045,
  "side_rms_dbfs": -51.31358777384547,
  "active_fraction": 0.9384203480589023,
  "subjective_listening": "未進行；訊號分析不能代替聆聽。"
}
```

4 倍過取樣峰值為估計值，非認證 true-peak meter；MP3 有損編碼可能增加峰值。

## 主觀音樂品質

未進行；訊號分析不能代替聆聽。
