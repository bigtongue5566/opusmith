# 品質報告

## 工程正確性

Score 已通過範圍／段落／引用驗證；MIDI、真實 WAV、Stems 與版本快照已產生。
WAV 非靜音：True；有限數值：True；削波樣本：0。

## 使用者需求符合度

未由訊號分析器判定。請逐項對照 ORIGINAL_PROMPT.txt 與 Prompt History。

## 音訊技術量測

```json
{
  "duration_seconds": 158.83873015873016,
  "sample_rate": 44100,
  "channels": 2,
  "finite": true,
  "non_silent": true,
  "rms_dbfs": -18.52743150931775,
  "sample_peak_dbfs": -1.0222623863932363,
  "estimated_true_peak_dbfs": -0.9999979664602403,
  "integrated_lufs": -14.35337954072676,
  "clipped_samples": 0,
  "dc_offset": [
    3.738254463314661e-06,
    3.402241418370977e-06
  ],
  "stereo_correlation": 0.958410951456919,
  "mid_rms_dbfs": -18.619172397133777,
  "side_rms_dbfs": -35.32544940268061,
  "active_fraction": 0.9861548143486469,
  "subjective_listening": "未進行；訊號分析不能代替聆聽。"
}
```

4 倍過取樣峰值為估計值，非認證 true-peak meter；MP3 有損編碼可能增加峰值。

## 主觀音樂品質

未進行；訊號分析不能代替聆聽。
