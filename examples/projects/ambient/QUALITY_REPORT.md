# 品質報告

## 工程正確性

Score 已通過範圍／段落／引用驗證；MIDI、真實 WAV、Stems 與版本快照已產生。
WAV 非靜音：True；有限數值：True；削波樣本：0。

## 使用者需求符合度

未由訊號分析器判定。請逐項對照 ORIGINAL_PROMPT.txt 與 Prompt History。

## 音訊技術量測

```json
{
  "duration_seconds": 85.0,
  "sample_rate": 44100,
  "channels": 2,
  "finite": true,
  "non_silent": true,
  "rms_dbfs": -14.240092840619562,
  "sample_peak_dbfs": -1.0055280618641174,
  "estimated_true_peak_dbfs": -1.0000002900227403,
  "integrated_lufs": -14.735979268064762,
  "clipped_samples": 0,
  "dc_offset": [
    -2.614183181037788e-08,
    -3.5389337682545374e-08
  ],
  "stereo_correlation": 0.9176900939796796,
  "mid_rms_dbfs": -14.426206133357633,
  "side_rms_dbfs": -28.012899482964364,
  "active_fraction": 0.9658823529411765,
  "subjective_listening": "未進行；訊號分析不能代替聆聽。"
}
```

4 倍過取樣峰值為估計值，非認證 true-peak meter；MP3 有損編碼可能增加峰值。

## 主觀音樂品質

未進行；訊號分析不能代替聆聽。
