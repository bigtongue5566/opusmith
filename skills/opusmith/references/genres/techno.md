# Techno

常為 4/4，約 125–145 BPM；四拍 kick 與機械／人性微時差形成張力。
旋律可極少，核心是音色、重音與時間的發展；小調、半音、調式 drone 都適用。
根音 bass 與 kick rumble 分頻；不要把低頻混響堆成不可辨識的長尾。

| 子流派 | 節奏／音高 | 聲音與結構 |
|---|---|---|
| Minimal | 120–135；稀疏、切分、留白；3/5 步重音穿越四拍 | 少層數，細節變化清楚；自動化與空間形成長程發展 |
| Acid | 125–145；連續 1/16、accent、連音滑音、單音 motif | 共振低通、包絡調變、drive；不是任意把 cutoff 固定拉高 |

實作：五步 [C2,C2,G2,Eb2,Bb2] 在每 .25 拍前進，每小節不重設 index，形成 5 對 16 位移。
每四小節改一個休止或重音；第八小節抽掉一拍 kick，回歸時保持 groove 可辨識。
Acid Patch: saw/square → 24dB low-pass，cutoff 300–4000Hz、Q 漸增、filter decay 80–180ms、
amp decay 100–250ms。Accent 同時改 velocity 與 envelope amount；需要 slide 時要真的連續改頻率，
本地 helper 的 pitch bend 可表現局部滑音，不能把 staccato 宣稱 legato。

排列可循長混音 intro→累積→抽空→共振高峰→退場，亦可用不對稱段落。
音高移動不多時，以音色曲線、重音週期和殘響長度產生敘事。
低頻保留 headroom，並列聽 kick 與 rumble 的相位；小鼓可乾，金屬打擊可長 reverb 後高通。
常見誤區：把完全不變的 16 步直接複製四分鐘、共振產生刺耳尖峰、失真後忘記重做低頻管理。
