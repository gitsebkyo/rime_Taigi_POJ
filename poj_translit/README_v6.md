# poj_translit v6（2026-12-17）：相對 v5 的改動與討論紀錄

只改英文的母音收尾與韻尾；日文與其他規則同 v4／v5。規則檔：`ipa_to_poj_core_v6.json`（核心對照）、`eng_to_poj_deterministic_v4.json`（英文，同 v5）、`kana_to_poj_standard_v4.json`（日文，不變）。

## 這一版的討論脈絡
1. **起點**：acid é-sek、acids é-sek-s、acidic ā-sí-tek、acidity ā-sí-tā-tì 開頭不同。查 CMU：acid 是 AE1（重讀 æ）、acidic 是 AH0（弱化 ə），是重音位置換了，不是 ə 寫法不一致，規則照音走，所以不統一。
2. **CMU 版本**：cmudict 1.1.3 與 GitHub cmusphinx/cmudict 最新的 cmudict.dict 內容相同（126,052 詞，只差註解）。
3. **v5**（ə 規則，使用者選保守 A）：ə 只在 CMU 另一讀音於同音節位置標 IH0 才寫 i、標 UW0/UH0 才寫 u；其餘維持 a。ə 在 p、b 前不弱化成 ɪ（update a̍p-té-t）。
4. **檢視人為規則與 IPA 的衝突**，使用者決定 v6 處理四件事（其餘衝突保留，因為是有意識的取捨）：

## v6 規則
1. **ɪ 用合法 POJ 韻、保住部位**：ɪp／ɪt／ɪm／ɪn → ip／it／im／in，ɪk／ɪŋ → ek／eng（POJ 的 ek／eng 本來唸 [ɪk ɪŋ]）。bit pi̍t、him hím、begin pī-kín。**acid 因此變 é-sit**（原基準 é-sek）。
2. **鼻音後的塞音只補一種**：ng + k 補成單一裸子音 k（think théng-k、bank páng-k、pink phéng-k），因為 k 是 [ŋ] 的環境，不寫會變 thíng。其他一律不補：band pén、signed sáin、act a̍k、fact fa̍k（英語不除阻，沒有人在過去式唸 -t）。
3. **成音節 n 取消**：不再把 -ən／-ɪn 寫成 ng 或裸子音 n，照 CMU 的「母音＋n」寫（button pat-tàn、season sí-jàn、insulin ín-sā-làn、melatonin me-lā-thó͘-lìn；n 因去鼻化變 l）。-tion 仍是 siùⁿ。
4. **裸子音一個位置不寫成多子音**（使用者原則）：不引入 -ngk、-kst 之類組合；這版沒有新增任何多子音裸子音。

## 試過但沒採用
- ɛ／æ + k／ng 改寫 e 加裸子音（back pé-k、bank pé-k）：ng 會丟，不採用；ɛ／æ + k／ng 另案處理，這版維持 v5。
- 補過去式與 -nd 的 t、act 寫 a̍k-t、-kst：使用者指出英美母語者不會唸，不採用。
- 韓國 외래어 표기법的做法：短母音後的詞尾 p／t／k 當收尾，其餘子音補 으 單獨成音節（button 버튼）；日文也是補母音。這是我們要避免的寫法，只當參考。

## 已知限制（說明用）
- pen／pan 同寫 phén：POJ 的 e 與 a 沒有 [ɛ]／[æ] 的區別。
- r 不寫、ɚ 寫 o͘：POJ 沒有尾音 r 與捲舌韻母。
- 上標 ⁿ 是母音鼻化，不是舌尖鼻音 n。
- 與 v5 相比 4,031 個字不同（見 `taigi_eng_cmu_v6/v6前後對照.tsv`）。
