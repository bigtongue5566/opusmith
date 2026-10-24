# Dubstep

通常標為 138–150 BPM，聽感約半拍；4/4，snare 常在每小節第 3 拍（score offset 2）。
Kick 切分，sub 與中頻 bass 分軌；句法可由不同音色問答，而非只由音高構成。

| 子流派 | 旋律／節奏 | Sound Design／曲式 |
|---|---|---|
| Classic | 稀疏半拍、syncopation、dub 和聲碎片 | 深 sub、delay/reverb、暗色空間，鼓與低音的空隙是主體 |
| Brostep | 密集 bass call/response、突發停頓 | growl、FM/wavetable、重采樣、強中頻；要把高峰分成句子 |
| Melodic | 延伸和弦、可唱主題，柔段與強段對比 | supersaw 與 growl 交替；break 的主題在 drop 有實質發展 |

可實作鼓：kick offsets [0,1.5,3.25]，snare [2]；下小節改 [0,2.75]。
Dm–Bb–F–C 的旋律先奏 A5–F5–E5–D5，再回答 F5–A5–C6–A5；
第二次改 contour 或讓一半音符由 growl 的節奏回應，避免 synth wall 覆蓋主題。
Bass LFO 可在 1/8、1/16、附點間切換。不要只做均速正弦 wobble 整段不變。

Sub 正弦／少量二次諧波，約 30–100Hz，中央；中頻 growl 高通 120–200Hz 起步。
FM carrier:modulator 1:1.5 或 1:2，index 1–6 隨包絡改變；distortion 後再 EQ。
每次 bass onset 留 5–20ms attack 降低突波；小鼓 body 與 noise 高頻分工。
Drop 可每 2/4 小節留空或切換聲部；intro/build/drop/bridge/reprise 是可選框架，不是唯一答案。
常見誤區：sub stereo widening、每層都全頻失真、loudness 取代動態、旋律與 growl 從不停頓。
