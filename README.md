# Rime_Taigi_POJ

這是一個基於 Rime (中州韻) 框架開發的台語白話字 (POJ) 輸入方案。本專案整合了經人工整理的字典，並持續開發具備功能性的詞典，旨在提供一個具備教學意義與高效率的台語輸入工具。

A Rime-based input schema for Taiwanese Pe̍h-ōe-jī (POJ). This project integrates curated dictionaries and functional lexicons to provide an educational and efficient input tool for the Taiwanese language.

Download: https://rime.im

---

## 核心特色 Core Features

### 1. 以 POJ 為核心的輸出機制 (POJ-Centric Output)
* **POJ 優先**：主要輸出媒介為白話字 (POJ)，而非傳統類似 Macro Language 的漢字。
* **漢羅支援**：雖支援漢羅輸出，但其並非主要功能，專注於純羅馬字書寫。
* **POJ First**: The primary output is Pe̍h-ōe-jī (POJ) rather than Han characters or macro-language-like implementations.
* **Han-Lo Support**: While Han-Lo output is supported, the focus remains on pure Romanization.

### 2. 教學型輸入體驗 (Educational Input Experience)
* **雙重提示**：輸入過程中會同步顯示編碼 (POJ 拼音) 與對應漢字，協助使用者邊打邊記，降低學習門檻。
* **記憶強化**：透過視覺回饋，將輸入行為轉化為對 POJ 拼寫與語義的深度記憶。
* **Dual Display**: Displays both POJ spelling and corresponding Han characters during input to assist learners.
* **Memory Reinforcement**: Uses visual feedback to help users internalize POJ orthography and semantics.

### 3. 強化的選字邏輯 (Enhanced Selection Logic)
* **多樣化輸入**：完整支援全拼、簡拼以及聲調加強選字。
* **模糊拼音 (Fuzzy Pinyin)**：相較於信望愛等系統，本方案的拼音邏輯較為模糊且具備彈性，有利於不同口音或快速輸入。
* **Versatile Input**: Full support for full-spelling, initials-only (Jianpin), and tone-assisted selection.
* **Fuzzy Pinyin**: Offers more flexible pinyin logic compared to traditional systems like FHL, accommodating various accents and rapid typing.

### 4. 語料詞頻與整句選字 (Corpus-Based Ranking)
* **語料詞頻**：用白話字語料（台灣教會公報、iCorpus 臺華平行新聞）重算詞頻，並加入常連在一起的詞組，整句連打更準。
* **簡拼挑整句**：只打聲母或全拼、簡拼混打時（例如 `goabk`），用語料的詞頻與「詞接詞」頻率挑出最像句子的結果（góa beh khì）。全拼、帶調照舊交給字典，不受影響。
* **Corpus Frequencies**: Word weights recalculated from POJ corpora (Taiwan Church News, iCorpus), plus common multi-word phrases for better sentence input.
* **Abbreviation Sentences**: Initials-only or mixed input (e.g. `goabk`) is resolved into whole sentences (góa beh khì) using corpus word and word-pair frequencies.

### 5. 輔助查詢 (Lookup Helpers)
* **注音反查**：打 `~` 用注音（大千鍵位）打華語，得到台語說法。
* **外語反查**：打 `` ` `` 再打英文或日文羅馬拼音，得到台語外來語（`` `download `` → táng-ló͘）。
* **俗諺首字母**：打每個字的首字母叫出俗諺（`aatl` → Ah-á thiaⁿ lûi.）。
* **Bopomofo / Foreign-word Lookup** and **Proverb Initials** are also supported.

---

## 安裝說明 Installation

1. 下載本倉庫全部檔案（含 `lua/` 資料夾）。
2. 將檔案放入 Rime 的用戶資料夾 (User Data)，`lua/` 整個資料夾一起放：
   - Windows: `%AppData%\Rime`
   - macOS: `~/Library/Rime`
   - Linux: `~/.config/ibus/rime`
3. 在 Rime 選單中點擊「重新部署」(Deploy)。
4. 切換至本輸入方案即可使用。

| 檔案 | 用途 |
| :--- | :--- |
| `taigi_poj.schema.yaml`／`taigi_poj.dict.yaml` | 主方案與主字典 |
| `taigi_poj_abbr.txt`、`lua/taigi_poj_abbr.lua` | 簡拼／混打挑整句（3.7 新增） |
| `lua/taigi_poj_*.lua` | 分詞補空格、漢字模式、萬用字元、大小寫、注音反查 |
| `taigi_poj_extra.*` | 俗諺＋整詞首字母 |
| `taigi_goalaigi.dict.yaml`、`taigi_goalaigi_eng.*` | 外來語詞典與外語反查 |
| `taigi_eng_cmu.dict.yaml` | 英文→POJ 反查：CMU 常用 3 萬字，依 poj_translit v4 音譯規則轉出，由 `taigi_goalaigi_eng.dict.yaml` 掛入 |
| `default.custom.yaml` | 方案清單、記住漢字／POJ 輸出開關 |
| `squirrel.custom.yaml` | 鼠鬚管（macOS）外觀，非必要 |

**注意 Notes**

* 需要支援 Lua 的 Rime（鼠鬚管 1.0 以上、小狼毫 0.15 以上）。舊版的 `rime.lua` 已不需要，請刪掉。
* 注音反查用的是 `iridium_bpmf`（銥注音）方案與 `iridium_bpmf_ext` 詞庫，本倉庫沒有附；沒有裝的話其他功能照常，只是 `~` 反查不能用。`default.custom.yaml` 的方案清單也列了 `iridium_bpmf`，沒有的話刪掉那一行。
* `squirrel.custom.yaml` 的字型設為粉圓 (Huninn)，因為蘋方等系統字型沒有 o͘ 的點（U+0358），會顯示成方框。請先到 [justfont/open-huninn-font](https://github.com/justfont/open-huninn-font) 或 Google Fonts 下載安裝粉圓。

1. Download all files, including the `lua/` folder.
2. Place them in your Rime User Data folder.
3. Click "Deploy" in the Rime menu.
4. Select this schema to start.

Requires a Lua-enabled Rime build. Bopomofo lookup depends on the `iridium_bpmf` schema (not included). The Squirrel theme uses the Huninn font, which includes U+0358 for o͘.

---

## POJ 輸入法快速上手指南 (Methods)

本輸入法採用「**先打拼音、後加調號**」的邏輯，就像打英文一樣簡單！

### 1. 基本打法
直接輸入拼音字母，隨後接著 **數字 (1-9)** 定調。

* **範例**：想打「台灣」，輸入 `tai5oan5`。
* **效果**：編輯區即時顯示 `tâi oân`，候選欄出現對應字供選擇。

### 2. 聲調對應（1-9 數字鍵）

| 數字 | 1 | 2 | 3 | 4 | 5 | 7 | 8 | 9 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **標誌** | a | á | à | a | â | ā | a̍ | ă |

*目前第九調大多詞典都不收錄，所以根據使用狀況再看要不要寫入。

### 3. 三大核心按鍵
* **【空格 Space】**：**選字推送**。例如 `tai5oan5` → 出現候選表「1.tâi-oân /2. 台灣」，透過方向鍵+空格推送。
* **【輸入 Enter】**：**直接輸出羅馬字**。例如 `tai5oan5` + `Enter` → 輸出 `tâi oân` (**不需詞典有詞**)。
* **【Shift + 數字】**：**強制選字**。若要選第 2 個候選字，按 `Shift + 2`（避免與聲調數字衝突）。

### 4. 進階技巧
* **切換大小寫**：**`control`** + **`shift`** + **`Z`** for Abc / **`X`** for ABC。
* **翻頁**：使用鍵盤上的 **`[`** 與 **`]`** (中括號)前後換頁 或 **`Tab`**依序換頁。
* **簡拼**：支援聲母縮寫。例如輸入 `t o` `t5 o5` `tai o` `t oan` `tai o5` `t5 oan` `tai oan` 全都能找到「台灣」，輸入愈完整，過濾愈精確。
* **刪除修正**：若打錯調號，可按 **左右方向鍵** 回頭修改特定音節，不必整串刪除。
* **漢字／POJ 輸出切換**：**`control`** + **`shift`** + **`H`**，切成「漢字 (POJ)」輸出，部署後會記住上次的選擇。
* **萬用字元**：`?` 代一個音節（`chiah?pa` → chia̍h-pá 類的詞），`0` 代任意聲調（`chin0ho` → chin-hó）。
* **手動切音節**：`-` 或 `'`，例如 `goa-beh`。
* **臺羅拼法**：`ts`、`ua`、`ue`、`ing`、`ik` 也打得進去，輸出仍是 POJ。
* **注音反查**：`~` 開頭打注音，`'` 結束。例：`~2u04su3`（ㄉㄧㄢˋㄋㄠˇ）→ tiān-náu。
* **外語反查**：`` ` `` 開頭打英文或日文羅馬拼音，`'` 結束。例：`` `banana `` → ba-ná-nah。

---

## 授權條款與致謝 License & Credits

本專案採用 **MIT License** 授權。

### 開源致謝與聲明 (Acknowledgements)
本專案為衍生作品，主架構與功能參考並修改自多個現有 Rime 方案。

* **架構參考**：參考自多位多語種開發者的 Rime 基礎配置，自行編寫而成。
* **資料來源**：詞庫參考並整合了 PhahTaigi、信望愛台語文資料及多方公開字典。
* **詞頻與語料**：寫台文 (PhahTaiBun) 詞頻、台灣教會公報白話字文獻 (Taiwanese-Corpus/Khin-hoan_2010_pojbh)、iCorpus 臺華平行新聞語料、ChhoeTaigi 整理的辭典資料（甘字典、台華線頂對照典、教育部臺灣閩南語常用詞辭典）、iTaigi、教育部臺灣閩南語推薦用字。
* **修改說明**：本版本已針對主架構進行深度調整，並發生顯著的功能性變化與優化。

MIT License 只適用於本倉庫的程式與設定（`.lua`、`.schema.yaml`、`.custom.yaml`）。字典與語料衍生的資料（`.dict.yaml`、`taigi_poj_abbr.txt`）依各來源的授權，其中部分為 CC BY-NC-SA／CC BY-ND，**僅供個人非商業使用**。

This project is a derivative work under the MIT License.

* **Architecture**: Based on various multilingual Rime configurations with significant custom modifications.
* **Data Sources**: Integrated from FHL Taiwanese data, PhahTaiBun, Taiwan Church News POJ corpus, iCorpus, ChhoeTaigi dictionaries, iTaigi and various public dictionaries.
* The MIT License covers code and configuration only. Dictionary and corpus-derived data keep their original licenses (some CC BY-NC-SA / CC BY-ND): personal, non-commercial use only.

---

## 版本說明 Changelog

### 3.7.1（2026-12）
* **英文→POJ 反查**：新增 `taigi_eng_cmu.dict.yaml`（常用 3 萬字，去人名地名），`taigi_goalaigi_eng.dict.yaml` 加 `import_tables`。原形在 CMU 有兩個讀音時，選與複數／變化形一致的那個（例：mascot、mascots 都是 mé-s-ka̍t），變化形本身不改寫。

### 3.7（2026-12）
* **簡拼／混打挑整句**：新增 `lua/taigi_poj_abbr.lua` 與 `taigi_poj_abbr.txt`。只在輸入沒辦法整串切成完整音節時啟動，全拼、帶調、臺羅結果不變。擬真測試（常用 300 詞打簡拼）首選正確率 11.0% → 18.3%，全縮短句 5.0% → 13.7%。
* 選過的整句會記進使用者詞庫，下次排最前。

### 3.5（2026-12）
* **語料常用詞組**：加入 4.8 萬個常連在一起的 2～3 詞組，長句全拼首選正確率 23.6% → 41.6%。
* 修「伊」等單字排序（部分 1、4 調詞條缺調號），依教育部推薦用字 700 字表補讀音。
* 全詞庫校正 o͘、ⁿ 寫法（`oo` → `o͘`、點的位置錯）。
* 組字區 o͘ 顯示修正；鼠鬚管字型改粉圓。
* 漢字模式下修正學習到的漢羅黏詞（如「遺kóng」）。

### 3.4
* 用白話字語料（教會公報＋iCorpus）重算詞頻，補 890 個常用詞。

### 3.3
* 萬用字元：`?` 代一個音節、`0` 代任意調。
* 檔案結構精簡：Lua 全部搬進 `lua/`，俗諺與首字母合成 `taigi_poj_extra`，不再需要 `rime.lua`；`taigi_giku` 併入主字典。

### 3.0～3.2
* 字典加入詞頻，整句組字可用。
* 漢字／POJ 輸出切換（Ctrl+Shift+H）、注音反查、外語反查、外來語詞典。
* 臺羅拼法也能輸入；`-`、`'` 手動切音節；打錯字母不再把候選一起送出。
* 補詞 2.7 萬條（台華線頂對照典、教育部辭典）。

## 未來展望 Roadmap
*還有一些小bug，但rime切分字功能有限，請使用者全拼確保輸入正確。
*尊重字典，有些詞匯可能是百年前的讀音或用法，不予以修正，有限加入當代用法。(眼睛吃不消)

- [ ] 持續擴充功能性詞典 (Expand functional lexicons).
- [x] 優化模糊輸入的權重 (Optimize fuzzy input weighting).
- [ ] 口語語料（目前語料偏書面，日常口語句子的簡拼進步較少）。
