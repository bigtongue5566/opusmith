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
  "rms_dbfs": -17.137641096703103,
  "sample_peak_dbfs": -1.0055268993431872,
  "estimated_true_peak_dbfs": -0.9999991282414125,
  "integrated_lufs": -16.29294012956351,
  "clipped_samples": 0,
  "dc_offset": [
    3.279555312474258e-05,
    3.3493903174530715e-05
  ],
  "stereo_correlation": 0.9991890068971405,
  "mid_rms_dbfs": -17.139403328081926,
  "side_rms_dbfs": -51.05490711735545,
  "active_fraction": 0.9384203480589023,
  "subjective_listening": "未進行；訊號分析不能代替聆聽。"
}
```

4 倍過取樣峰值為估計值，非認證 true-peak meter；MP3 有損編碼可能增加峰值。

## 主觀音樂品質

未進行；訊號分析不能代替聆聽。
