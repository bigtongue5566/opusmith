# 動機、樂句與曲式的程式化應用

以動機 M = [(0,62,.75),(1,65,.5),(1.75,69,1),(3,67,.75)] 表示 onset/MIDI/duration。
先選能辨識的節奏或輪廓，再發展；不是先把整個 scale 隨機洗牌。

## 可直接轉成 Python 的變形

```python
M = [(0,62,.75), (1,65,.5), (1.75,69,1), (3,67,.75)]
transpose = [(b,p+5,d) for b,p,d in M]             # 移調 P4
inversion = [(b,2*62-p,d) for b,p,d in M]          # 以 D4 為軸的半音轉位
augmentation = [(2*b,p,2*d) for b,p,d in M]        # 擴張，檢查段落長度
displacement = [(b+.5,p,d) for b,p,d in M]         # 弱拍移位
fragment = M[:2]                                 # 取首兩音發展
answer = [(0,67,.5),(1,65,.75),(2,64,.5),(3,62,1)]
```

轉位可能離調；若要 diatonic inversion，先以音階級數反射再映回 MIDI，而非把結果硬塞最近音。
節奏變奏可以保留 D–F–A–G 輪廓，改起音 [.5,1.25,2,3.5]，尾音拉長到下一個弱拍。
旋律擴張可先把最高音 A4 延後到第 6 拍，再以鄰音 Bb4 接近，創造較長的 8 拍句子。

## Phrasing、Contour、Call and response

問句結尾停 dominant／非根音並保留休止；答句改末兩音解到 tonic。
四小節旋律不必每拍有音；把最高音與最強和聲變化分配到不同時點可避免持續過滿。
Call 由 lead 演奏，response 可由 bass 的 timbre rhythm 或 percussion 填入，不必另寫同音域旋律。
Countermelody 優先用不同節奏密度、反向走向與 register，檢查主旋律的呼吸是否仍可辨識。

## Repetition、Variation、Tension、Release

一次只改一至兩個可聽維度：先節奏、再音域、再和聲，讓聽者追蹤主題。
可以在再現中改末句、縮短前句或把 A 的兩個音擴成 sequence；不必每次加更多 layer。
張力來源包括音程、register、syncopation、密度、harmonic rhythm、filter brightness、空間；
釋放應在其中幾個維度有明確回應，不能只拉大音量。

## Form 不等於固定小節表

A–B–A'、verse/chorus、through-composed、rondo、漸進 texture 皆可。
先決定每段的音樂作用，然後寫事件；段落長度由呼吸、委託長度與 genre 使用情境決定。
電子長篇可用 16/32-bar 能量弧，Ambient 可用不等長和聲，短 cue 可直接從主題開始。
例：A 的上行 M，在 B 用反向回答；A' 增長末句並讓 bass 改步進。這種關係比「加一段 drop」具體。

## 驗證與修改

計算 interval contour／rhythm fingerprint、主題出現區間、音域變化與段落音軌清單，
用來驗證報告，不用來強迫每首達到同一個變奏分數。
局部修改前先記錄其他軌 JSON／PCM hash。改旋律後檢查和聲、樂句邊界與碰撞，
保留原始 Score 和重建程式，不要只修改已 bounce 的 MP3。
