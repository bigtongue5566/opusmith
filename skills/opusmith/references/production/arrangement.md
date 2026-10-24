# 編曲、配器與演奏

## 角色與音域

先給每條聲部清楚工作：脈搏、低音、和聲、主題、回答、質地、轉場。
常用電子分工：sub 30–100Hz 中央；bass harmonics 約 120–1200Hz；和聲中區；
lead 有清楚 presence；air/hat 避免與 lead 的齒音頻段全部重疊。這些是起點，不是硬切頻率。
Layer 需補足 transient/body/air 或不同 register，不要每層複製同樣音色只加大增益。

同一 Cmaj9 可奏 bass C2、內聲部 B3–D4–E4、上層 G5，避免 C2–D2–E2 密集互撞。
高頻 pad 可少根音；低音與 kick 是否同時出現應由 groove 決定，再用處理協助。

## Groove 與 bassline

Kick 是時間錨點時，percussion 可以後移 3–12ms 或 velocity 漸變；sub 不必一起隨機漂移。
切分 bass 以根音維持重心，句尾用五音或半音 approach 接下一根音；
先測試 note length 與 kick 包絡，再加 sidechain。四拍反拍低音與半拍斷奏的 phrase 語法不同。
Humanization 要可重現且在段落內；勿把量化 synth arp 當真人演奏而任意擾亂。

## 密度、能量與轉場

能量不是 active track count。可改音符速率、register、和聲張力、transient、空間與頻譜。
Break 可保留一個共同音與 motif 碎片；回歸時用原主題的回答承接，避免段落無關。
轉場技巧：提前半拍 pickup、延長和弦懸掛、鼓 fill、reverse/resample、silence、riser。
Riser 長度、filter 開啟與實際重拍要對齊，impact 後留 headroom；不要每次轉場用全部效果。

## 演奏限制（擴充至真實配器）

以下為常用概略可奏區域，實際由樂器、奏者與音源決定：

| 樂器 | 常用音域／限制 | 實作檢查 |
|---|---|---|
| Violin | G3 起，常用到 E7 | 弓向、弦間跳躍、長句換弓；不要把長弓與 pizz 同時當同一奏法 |
| Cello | C2 起，常用到 C6 | 低音快跳進與雙音需審查，低區留空間 |
| Flute | C4–C7 常用 | 呼吸點、低音弱、高音亮；不要無限長吹奏 |
| Clarinet | D3–Bb6 常用實音 | 換區音色不同；移調樂器要分實音與譜面音 |
| Trumpet | F#3–C6 常用實音 | 呼吸、耐力與高音強度；別連續滿力度超高音 |
| Guitar | E2–E6 常用 | 六弦、fret/voicing、同弦重疊與滑音；piano cluster 未必可奏 |
| Piano | A0–C8 | 手距、踏板、觸鍵；延音踏板應在音訊與 MIDI 都實際處理 |

合成器沒有呼吸生理限制，但有聲部數、包絡、頻譜與注意力限制。
Articulation 若只在報告寫 staccato，實際 note length 未變，就不算實作。
CC 表情與 velocity 不等價：前者可連續改長音，後者常影響 attack／音色。
配器報告只列實際音源；synth strings 可以寫「弦樂質地」，不能寫已錄製管弦樂團。
