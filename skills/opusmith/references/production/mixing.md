# 混音與母帶：先分工，再處理

## Gain staging 與頻率遮蔽

先讓個別 stem 不削波，總線保留約6dB headroom 作為起點。32-bit float 可暫存超過0dBFS，
但輸出 PCM 不可以；helper 對 stem 削波直接失敗。不要用每軌 peak normalize 破壞相對平衡。
Kick/bass 問題先看 note length、register、onset 與相位，再上 EQ。

實作例：kick 主體55Hz，bass A1=55Hz 長鳴，兩者衝突時可把 bass 改 A2、移起音到反拍、
縮短 release 或讓其中一個轉移主能量；EQ notch 與 ducking 是選項，不是同頻永遠錯。
Pad HP 150–250Hz、lead 的 lower-mid 稍讓位，可降低濁感；不要讓所有樂器使用同一預設 EQ。

## Dynamics、transient、sidechain

壓縮 threshold -18dB、ratio 2:1、attack 8ms、release 100ms 是可測起點；
先 level-match bypass，觀察 attack 是否吞 transient。底鼓需 punch 時加長 attack，密集 bass 太長
release 可能連續壓住。Parallel compression 保存乾音，wet/dry 比例與 gain 都要記錄。
Transient processing 可用 attack/release 包絡與音量曲線，或成熟 transient shaper；
不要只有把 WAV 放大卻在報告寫「transient enhancement」。

`Effects(sidechain_from='kick', duck_db=5, duck_release=.18)` 是 MIDI onset 觸發的指數回復 duck；
它不聆測實際 kick 音量。對人聲／自由音訊 sidechain 請用 audio detector compressor 或另寫 DSP。
Duck 後再聽是否 bass groove 被削弱；不必每軌同深度。

## 空間與 stereo

Delay 同步：四分=60/BPM，附點八分=.75×60/BPM；feedback 應避免每段都堆積。
Reverb 用前後景：前景 dry 音保留 attack，pad 較 wet；低頻 reverb 可高通，snare 可用短 plate。
Layering 中不同 detune/pan 不等於越寬越好；低頻可維持 mono。檢查 L/R correlation、mid/side RMS
與 mono fold-down，相關係數偏低不一定錯，但負相關的主體可能抵消。
平行處理與多 mic/sample 的 phase 要以對齊、極性和頻譜確認，不能只靠相關係數推論一切。

## Genre 策略

House/Trance：kick/bass 緊密、lead 寬而有呼吸；break 與 drop 有亮度差但保持主題音量可辨識。
Dubstep/Neurofunk：sub 與中頻 bass 拆開，失真後高低通，讓 snare 的瞬態有位置。
Techno：共振尖峰與低頻 rumble 特別檢查；細節可用較窄空間提高焦點。
Ambient：長尾音不過早截斷，檢查慢變 DC/低頻累積，保留較大動態。
Lo-fi：飽和、降取樣是美學選擇，仍需避免意外削波、過大底噪與頻段完全遮蔽。

## Master 與量測

分清 sample peak、estimated true peak、RMS、LUFS integrated。LUFS 是聽感相關量測，
不是主觀音樂品質。目標依用途決定；-14 LUFS/-1dBTP 不是所有發行平台永遠不變的要求。
不要承諾每首都同響度，也不要固定追求最大音量。
production=true 使用群組壓縮、動態等化、三頻段壓縮、軟削峰與前瞻限制。render.json 的 dynamics 與 buses 記錄實際減益。檢查成片壓縮後的峰值。同組修改會影響共享增益。
舊版處理用 pyloudnorm 量 LUFS、4x SciPy 過取樣估峰值，採固定增益保留瞬態；
若峰值先碰 ceiling，實際 LUFS 可能低於目標，render.json 明確記錄。
使用其他母帶處理時，保留參數與量測。
只有實際使用時才在報告聲稱 limiting。MP3 編碼可能增加峰值，WAV 是交付權威。

交付前檢查：非靜音、無NaN/Inf、無 PCM clipping、DC、實際長度、stereo/mono、尾音、
stems alignment、未修訂軌 hash、音源與授權、報告對照 score。沒有聆聽時明說，不以波形取代耳朵。
