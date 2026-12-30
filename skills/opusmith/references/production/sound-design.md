# 可重現 Sound Design

所有數值是起點，先以 gain-match A/B 比較，再依曲子調整。Patch 與 automation 保存在 Score；
取樣後保留原 patch、加工來源與 hash。下列 Patch 可直接使用 `opusmith.Patch(**params)`。

| 目標 | 可執行參數 | 原理／可調整方向 |
|---|---|---|
| Trance Supersaw | engine=supersaw, voices=7, detune_cents=12, attack=.015, decay=.3, sustain=.65, release=.45, cutoff_hz=7000 | PolyBLEP saw 疊加、分散聲像；減 detune 保留輪廓，HP 約180Hz 留 bass |
| House Pluck Bass | engine=pluck, attack=.003, decay=.18, sustain=.2, release=.09, cutoff_hz=1100, drive=1.2 | 短振幅包絡與 saw+sin；cutoff 開到1800 增 presence，低通需隨樂句變化 |
| Acid Techno Bass | engine=acid, attack=.003, decay=.14, sustain=.4, release=.06, cutoff_hz=2300, resonance=10, drive=2 | 共振 ladder filter；accent 音符提升 velocity，filter envelope 與 cut-off 曲線塑造語句 |
| Dubstep Wobble/Growl | engine=wobble, fm_ratio=1.5, fm_index=3.5, lfo_hz=2.33, cutoff_hz=3500, drive=1.6, release=.1 | FM 諧波＋saw，LFO 低通；在140 BPM 2.33Hz 為每拍一次，4.67Hz 為八分細分 |
| D&B Reese | engine=reese, detune_cents=7, cutoff_hz=1800, drive=1.5, attack=.008, release=.13 | 兩個反向 detune saw 產生 beating，低頻另分 sin；不是合成的 sample loop |
| Ambient Evolving Pad | engine=pad, voices=7, detune_cents=5, attack=2.5, decay=3, sustain=.8, release=4, cutoff_hz=2600 | 慢起落 saw/sin，跨段 cutoff 400→3000→700Hz；留長尾音 |
| Riser | engine=noise, attack=1.5, decay=.5, sustain=.9, release=.3, cutoff_hz=12000 | 在8拍 note 上 automate cutoff 400→12000 與 gain；可另加 pitch-shift tonal riser |
| Impact | engine=kick, attack=.001, sustain=1, release=.3；加一軌 noise | 低頻指數 pitch drop 加短噪音；高低頻各自 control，短尾音避免遮 bass |

## 合成方法與實際語意

- Subtractive：harmonic-rich saw/square → filter → amp；調 Q 會改振幅，drive 後重新量峰值。
- Additive：`engine='additive', partials=[1,.4,.2,.1]`，各 partial 是基音倍頻振幅；
  `[0,1,.1,.4]` 可偏泛音。超 Nyquist partial 需抑制，並非所有波形都能忽略 aliasing。
- FM：`sin(phase + index*sin(ratio*phase))`；非整數 ratio 增金屬感；index 隨時間減衰可做 bell。
- Wavetable：`engine='wavetable', wavetable=[...]`，傳入8–65536個一周期樣本；
  helper 提供單 table 內插與2x oversampling，沒有內建多 frame morph，進階 morph 自寫來源。
- Oscillator 頻率與 phase 決定 pitch／相位；Unison/Detune 產生寬度與 beating，不是免費的音質提升。
- ADSR 單位秒，note duration 是 gate；release 在 note-off 後持續。太短 attack 會 click，太長會吞 groove。
- LFO 用於 cutoff/pan/pitch 等；BPM 同步 Hz = BPM/60 × 每拍周期數。極快 LFO 已接近 audio-rate。
- Saturation/Distortion 產生新諧波，也可能 alias；先 oversample、再濾波並量測。

## Automation 實作

```python
from opusmith.model import Automation
track.automation = [
    Automation(parameter='cutoff_hz', points=[(0,500),(16,2400),(31,6500),(32,800)]),
    Automation(parameter='gain_db', points=[(0,-22),(16,-15),(32,-18)]),
]
```

helper 的 cutoff 每1024 samples 更新，適合音樂 LFO，不是 sample-accurate audio-rate modulation。
Pitch bend 為連續事件間 sample-and-hold，需密集事件畫滑音，且固定 ±2 半音。
短音 sample 會隨 note gate 裁切，不自動變成 sustain loop；要自己定 loop 與 crossfade。

## Sampling / Resampling

原始 sample→crop→pitch/time→filter/distort→resample，保存每一步。
`process_asset` 使用 FFmpeg crop/asetrate/atempo/highpass，回傳實際 filter chain；
加工後在素材帳本記錄 output hash、來源及使用位置。不要以 MP3 預覽冒充無損原檔。
也可以先 bounce 一段自己的 FM/growl，再切片重排；記錄「本地合成 resampling」，勿虛構外部來源。

## 畫面配樂的動態音色

- felt 使用兩條微量失諧的振弦、隨力度變化的擊弦瞬態和逐階縮短的泛音尾音。試用 attack=.005、decay=.68、sustain=.58、release=.52、detune_cents=4。
- chamber 為各聲部獨立分配相位和聲像，延遲引入揉弦，以力度控制泛音。試用 voices=3、detune_cents=4、attack=.078、release=.35。長音與伴奏可分別設計起音。
- 兩者皆為程序合成。不要以原聲錄音或真實演奏描述。使用這兩種音色時，讀取樂譜的工具需支援 0.2.3 的引擎列舉。
