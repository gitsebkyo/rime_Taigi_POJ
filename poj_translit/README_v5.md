# poj_translit v5（2026-12-17）：弱化 ə 的改動（相對 v4）

其他規則同 v4（README.md）。三處改動，全是人定規則，使用者 2026-12-17 確認（選 A）：

1. **CMU 另有讀音才改**：CMU 辭典該字的另一個讀音，在同一個音節位置標 IH0，ə 寫 i（medical met-tī-khò͘、president phlé-jī-ten、capital khep-phī-tò͘）；標 UW0／UH0，寫 u（education e-chū-khé-siùⁿ、document tá-khiū-bèn，全辭典 27 個位置，都是 [ju]）。其他 ə 維持 a（family fé-mā-lì、possible phá-sā-pò͘、upon ā-phán）。不看拼寫，所以拼寫對不上的字也適用。
2. **ə 在 p、b 前不弱化成 ɪ**：舊規則會寫成 ek，把 p 丟掉（update e̍k-té-t）。現在 update a̍p-té-t、upset a̍p-se̍t、upgrade a̍p-klé-t。
3. **ɪ + p 寫 ip**（原為 ek）：ship 原本寫成 se̍k。

acid é-sek 與 acidic ā-sí-tek 的開頭不同，是因為 CMU 的重音位置不同（AE1 與 AH0），不是 ə 寫法不一致。
環境變數 SCHWA_MODE=B 可切回「i／y 拼寫一律寫 i」的另一版（council 等 -il 詞會多一個音節，未採用）。
