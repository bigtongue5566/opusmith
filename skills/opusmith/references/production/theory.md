# 從樂理到音符

## 音階、調式、功能與色彩

用半音集合表示：major [0,2,4,5,7,9,11]；natural minor [0,2,3,5,7,8,10]；
Dorian [0,2,3,5,7,9,10]；Phrygian [0,1,3,5,7,8,10]；Lydian [0,2,4,6,7,9,11]。
根音 D=62 時 D Dorian 是 [62,64,65,67,69,71,72]。音階外音可作經過、鄰音或張力；
不要把 scale membership 當作所有音符的硬性驗收。重拍／長音與和聲關係往往比集合更重要。

三和弦 major [0,4,7]、minor [0,3,7]、diminished [0,3,6]；maj7 [0,4,7,11]、
m7 [0,3,7,10]、dominant7 [0,4,7,10]。add9=[0,4,7,14] 與 sus2=[0,2,7] 不同：
前者保留三音。功能和聲可用 tonic→predominant→dominant→tonic；EDM/modal 常以 pedal 或
循環維持重心，不必硬套 V–I。非功能和聲也應描述共同音、色彩與根音移動。

## Voice leading：真的改 voicing

Cmaj7 [60,64,67,71] → Am7 [60,64,67,69] → Dm7 [60,62,65,69] → G7 [59,62,65,67]。
與每次 root-position 全部平移相比，這組保留共同音、減少內聲部跳進。
Bass 可分軌 [36,33,38,31]，內聲部不必重複根音。檢查聲部交叉、相鄰聲部間距、低音區密集。
可用 `scipy.optimize.linear_sum_assignment` 對候選 voicing 計算半音距離配對；
若加入最大跳進、共同音與音域條件，請用明確 cost，不要宣稱距離最小即藝術最佳。

## 轉調與和聲發展

C major→G major：Am7 可作 ii/G，D7 引出 F#，再解到 G。保留 G/D 共同音使轉場可聽。
A minor→C major 可藉 Am–Dm–G7–C 重解釋；同主大小調借用 F minor 色彩，需記錄實際音符 Ab。
提高高潮不必永遠升半音；可改 inversion、harmonic rhythm、pedal、register 或 tension notes。
在前段每兩小節換和弦，後段每小節換，再以延長 tonic 解決，能建立張力／釋放。

## Counterpoint 與進階和聲

主旋律上行，對旋律可反向、較長值，避免同節奏同音域。強拍優先穩定 3/6 度，
弱拍 passing/suspension 可不協和後解決；聲部獨立比每音協和更重要。
若刻意採古典二聲部，另檢查平行 5/8 度及未解懸掛；電子 riff 不應自動被此規則否定。
Upper structure：C bass 下的 D major 三和弦形成 9/#11/13，可在 Lydian 色彩使用；
伴隨 B 與 E 時注意和聲密度，必要時省五音。重和聲可保留旋律 G，將 Cmaj7→Ebmaj7(#11)
作色彩轉換，檢查 bass 與內聲部的移動，而非僅改和弦標籤。

## Rhythm & meter

score beat 是四分音符。3/4 每小節 3；6/8 每小節 3，但重音 [0,1.5] 形成兩個附點四分拍。
5/4 可分 3+2 或 2+3；不要只改 MIDI time_signature 而保持全部 4/4 強拍。
Swing 是兩細分的比例，例如 58:42；先移每對的第二個 onset，再保留原本強拍錨點。
Polyrhythm 3:2 可在同一 2 拍內分別放 [0,2/3,4/3] 與 [0,1]；polymeter 是不同長度重音週期。

## 分析可驗證程度

報告可直接計算 pitch-class histogram、音程序列、onset 密度、共同音及低音走向。
和弦／調性分析可用 music21 並保留不確定性；長 pedal、鼓組與 chromatic bass 會影響判斷。
不要僅根據 score.key 標籤宣稱已分析實際調性。描述「標註 D 小調」與「實際含 C#」可同時成立。
