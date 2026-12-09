# 英文、日文 → 白話字（POJ）音譯規則 v4

## 目的與宗旨

這套規則用來把外來語標準化，有兩個用途：

1. 讓台灣人可以用 POJ 和外國人溝通。
2. 新詞、專業詞彙出現時，馬上就有寫法。

所以它和傳統「照台灣既有唸法」的外來語不同，也刻意避開日式唸法，例如英語重音消失、每個子音都補一個母音。

**宗旨：只要唸得出來，就盡量符合原文發音。** POJ 的字母照原本的音值使用；傳統 POJ 沒有、但唸得出來的組合（ep、en、ot、ain…）照寫，不因為台語以前沒有就改掉（2026-12-09 起）。 同一個字母會因為重音、在詞頭、詞中或詞尾而唸法不同，所以不是字母一對一的轉寫。

英日文轉台語目前沒有共識，所以這套規則**不模仿任何既有寫法**。教育部外來語表和專案的外來語詞典只拿來對照，不當成答案。每一條規則都是從國際音標（IPA）推出來的。

```
英文字 ──CMU 發音辭典──▶ 英語 IPA ─┐
                                  ├─▶ 共用 IPA→POJ 規則 ─▶ POJ ＋ Rime 數字碼
假名 ──Wikipedia 日語 IPA 表──▶ 日語 IPA ─┘
```

下面的規則依主題分節。不同意某一點的人，只要改那一節提到的 JSON 設定就好，不用看完整個討論歷程。

## 檔案與用法

| 檔案 | 內容 |
|---|---|
| `ipa_to_poj_core_v4.json` | 英日共用：每個 IPA 音對應的 POJ 字母、合法韻母清單、不合法韻母的修法。 |
| `eng_to_poj_deterministic_v4.json` | 英文：ARPAbet→IPA、送氣、音節切分、重音→聲調、各種開關、測試例。 |
| `kana_to_poj_standard_v4.json` | 日文：假名→IPA、ん／っ／長音、音高重音→聲調、測試例。 |
| `poj_translit.py` | 轉換程式。規則都從上面三個 JSON 讀，改 JSON 就會改變行為。 |
| `verify.py`、`對照資料/` | 和教育部表、專案外來語詞典的逐條對照。 |
| `工具/` | 產生 JSON 和測試例的程式。**不要重跑 `build_json.py`**，會把後來的修改蓋掉。 |

```
python3 poj_translit.py en acid "Lewis' acid"   ← 英文（需要 pip install cmudict）
python3 poj_translit.py en --ipa "/ˈæs.ɪd/"     ← 辭典查不到的詞，直接給 IPA
python3 poj_translit.py ja カメラ "す'し"        ← 日文；' 標在重音假名後
python3 poj_translit.py ja --ipa "kaꜜmeɾa"      ← 直接給日語 IPA
```

每行輸出：原詞、IPA、POJ、Rime 碼（格式和 taigi_poj 字典相同，o͘→oo、ⁿ→nn、數字是聲調）。

---

## 一、子音

**送氣看實際發音。** 送氣的 [pʰ tʰ kʰ] 寫 ph th kh；不送氣或清化的 [p t k b̥ d̥ ɡ̊] 寫 p t k；真正的濁音 [b ɡ] 寫 b g；台語沒有 [d]，寫 l。

- 英文的 b/d/g 其實是清化的，所以寫 p/t/k；日文的 ば／が 是真濁音，所以寫 b/g。
- 英文：[p t k tʃ] 只在詞首或重讀音節開頭送氣（party → phá-tì）。不重讀音節裡只有 t、ch 不送氣，p、k 照樣送氣（cookie → khú-khì）。要一律送氣：`options.aspiration` 改成 `always`。
- 日文：詞首的清音送氣（カメラ → khá-mē-là），詞中不送氣。開關：`options.aspirate_initial`。

**緊連子音。** kl、phl、thl、tl、pl，以及 fl/fr → fl、θr → thl、ʃr／sl → sl，照原文緊連寫（through → thlú、flow → fló͘、free → flí、protein → phló͘-thin）。這些不是傳統 POJ 聲母，但比補母音更接近原音。要拆成合法 POJ：`options.cluster_mode` 改成 `epenthesis`。

**去鼻化。** m/n/ng 開頭、又以鼻音收尾的音節，聲母改成 b/l/g。台語本來就沒有 mian，只有 bian，寫 mian 容易唸錯。例：man → bén、dementia → tī-bén-sià、ビタミン → bī-tá-bèng。開關：核心 `denasalize_on`。

**f、v 當聲母（2026-12-09 起）。** 現代台灣人大多會發 f、v，所以照寫：physics → fí-jek-s、virus → vái-lì-s、vaccine → vak-sín、coffee → khá-fì。z 不加，因為 POJ 的 j 本來就唸 [dz～z]，多一個 z 只會讓同一個音有兩種寫法。設定：`options.modern_onsets`（清單裡有 f、v 才會用；清空回到 f→h、v→b）。

**θ（英文 th）：一個寫法只有一種唸法。** POJ 的 th 只代表送氣的 t，所以：
- 詞頭和詞中，θ 近似成送氣 t，寫 th：think → théng、therapy → thé-lī-phì、method → mé-thek。
- 詞尾（和音節尾）寫成純子音 s：month → bán-s、health → hé-ò-s、path → phé-s、Bluetooth → plú-thu-s、athlete → é-s-li-t。ð 也一樣：with → úi-s。

## 二、母音（英文）

| IPA | 例 | POJ |
|---|---|---|
| æ | acid、gas | e（只有接 k/ng 時退回 a，因為 ek/eng 會讀成 [ɪk ɪŋ]：bank → páng、black → pla̍k；其他照寫 e：man → bén、happy → hep-phì） |
| ɪ（短） | sick、ship | 收尾時用 ek／eng（POJ 這兩個韻本來就唸 [ɪk ɪŋ]）：sick → se̍k |
| i（長） | seek | i（接塞音見第四節：sī-k） |
| ʊ（短 u） | book | u，接受 uk：book → pu̍k |
| ɑ ʌ ə | politics、public、about | a（照美式發音） |
| ɚ ɝ（r 色母音） | doctor、nurse | o͘：tak-tó͘、nō͘-s、misinformation → mi-s-ēng-fō͘-mé-siùⁿ |
| ɔ oʊ | law、home | o͘ |
| eɪ | late | e；接鼻音鼻化：rain → léⁿ（ran → lén） |

**弱讀。**

- 不重讀的 ə 在阻塞音前唸 [ɪ]：acid → é-sek、method → mé-thek。
- 不重讀的 ə 在 r 後面也唸 [ɪ]：polarization → pho͘-lā-lī-jé-siùⁿ。
- 在 l、m、n 前和詞尾仍然寫 a。

**詞尾不重讀的 -in／-ən 唸成成音節鼻音 ng。** 例：melatonin → me-lā-thó͘-nǹg、insulin → éng-sā-lǹg。前面直接接母音時也一樣：ruin → lú-ǹg。

**-tion、-sion 這類顎化音後面改寫 iuⁿ。** [ʃ ʒ tʃ dʒ] 是顎化音，POJ 的 si、ji、chi 本來就唸成顎化的 [ɕi]，所以要帶 i 才對；但 i 後面不能接成音節的 ng，最接近 [ən̩] 的合法寫法是鼻化的 iuⁿ。例：nation → né-siùⁿ、vision → ví-jiùⁿ、question → khóe-s-chiùⁿ、mission → mí-siùⁿ。設定：`syllabic_nasal.after_palatal`，改成 `null` 回到 sńg。

**不重讀的 i + ə 併成一個音節。** 例：dementia → tī-bén-sià、pneumonia → nū-mó͘-nià。

**母音相連時的滑音。** 英語在兩個母音之間會帶出滑音。

- w 滑音只在 u／ʊ 後面寫出來：Lewis → lú-ùi-s、situation → si-chū-óe-siùⁿ、fluid → flú-ùi-t。拿掉的話音節雖然少，但聲音不對。o͘（oʊ）和 au（aʊ）後面接母音是斷開的，不寫滑音：retroactively → le-tlō͘-ak-tī-v-lì（retro-actively）、cooperation → khō͘-a-phā-lé-siùⁿ。寫成 oak 會被讀成 POJ 的 [uak]。
- j 滑音不寫，因為和前面的 i 重複：geopolitics → chi-ō͘-phá-lā-tek-s、science → sái-àn-s。
- 設定：`hiatus_glides.written`。改成 `[]` 是都不寫，`["w","j"]` 是都寫。

**w 遇到重讀的 o͘，自己成一個 u 音節。** 例：water → ū-ó͘-tò͘、world → ū-ó͘-t。

## 三、音節切分（英文）

**子音歸哪個音節，照這個順序決定：**

1. **母音前面的子音當下一音節的聲母**，能緊連就緊連（R1，取最長的合法英語聲母）：replace → li-phlé-s、spring → s-pléng。
2. **例外：詞中不重讀音節開頭的 s + l/m/n/w 拆開**，s 歸前一個音節。英語詞中的 sl、sm、sn 幾乎都跨詞素界線（-ous-ly、-less-ly），所以 rigorously → lek-kā-lī-s-lì、carelessly → khé-lā-s-lì。s + 塞音（mistake）和重讀音節（asleep → ā-slí-p）不拆。
3. **母音後面的子音**：是 POJ 韻尾（p t k m n ng）就當韻尾；不是的話，獨立成純子音音節（第四節）。所以不會出現 phlés 這種寫法，因為 POJ 音節不能以 s 結尾。
4. **重讀短母音（ɪ ɛ æ ʌ）後面的單一塞音兼當前一音節的韻尾**，條件是母音和子音都不會因此走樣：happy → hep-phì、epigenetic → ep-phā-…、ticket → thek-khek。會走樣的就不兼：city 的 ɪ+t 會變成 ek，所以寫 sí-tì。開關：`options.ambisyllabic_stops`。

其他：
- 入聲韻尾後面接母音時，補一個同部位的聲母（R6）。
- r 後面接母音時，r 移到下一個音節開頭：corona → khā-ló͘-nà。
- **字首和字根中間斷開。** 只用在子音結尾的字首（mis、dis、un、non、over、inter、post、super），而且整個字的 CMU 發音開頭要真的是這個字首。字首的子音不往後連：misinformation → mi-s-ēng-…、unusual → ān-iú-jiu-ò͘。disaster、unanimous 這類假字首不會被拆開。字首清單在 `boundary_prefixes`。

## 四、POJ 寫不出來的韻尾：純子音音節

POJ 的韻尾只有 p t k h m n ng。如果硬寫其他韻尾，會變成不合法的 POJ；如果每個子音都補一個母音，又會變成日式唸法（gasu）。

**規則：多出來的子音用連字號獨立出來，不加母音、不標調**，表示這是很輕的氣音或附著音，不是完整的音節。

| 情況 | 例 |
|---|---|
| s、ch、h 等擦音韻尾 | gas → ké-s、bus → pá-s、match → mé-ch、nurse → nó͘-s |
| 一串韻尾子音（最多留兩個） | texts → the̍k-s、glimpsed → kléng-st、strengths → s-tléng-s |
| 字頭的 s 子音群 | spring → s-pléng、smartphone → s-mat-fon |
| **長母音接塞音**（i、eɪ、oʊ、u） | sheep → sí-p、seek → sí-k、late → lé-t、code → khó͘-t、cute → khiú-t |
| 雙母音接塞音 | like → lái-k、about → ā-páu-t |
| 暗 l 後面接不上的子音 | world → ū-ó͘-t、bold → pó͘-t |

- 長母音那一節維持第 7 調的長音，尾音也保留。短母音照樣是入聲：sick → se̍k、let → le̍t、book → pu̍k。
- 字尾的 z、ʒ 照英語的實際發音清化成 s：cookies → khú-khì-s。
- 純子音音節是單純標音，所以 f、v 保留原字母：love → lá-v、laugh → lé-f（當聲母也寫 f、v，見第一節）。對照表在核心 `epenthesis.bare_letters`。
- 韻尾後面只剩不除阻的塞音時就省略：bank → páng、act → a̍k。
- Rime 碼裡純子音音節不帶數字：gas → `ke2 s`。
- 開關：`options.bare_consonants` 改成 `false`，會回到補母音的寫法（kē-su、sih）。

## 五、暗 l（音節尾的 l）

音節尾的 l 是 [ɫ]，音色接近 o，所以當成母音處理：

- 在後母音或 r 色母音後面，併進 o͘：Google → kú-kò͘、world → ū-ó͘-t。
- 在前母音後面，自己成一個音節。後面的子音能接上就寫 o（film → fí-òm、help → hé-op、milk → mí-ok），接不上或單獨出現就寫 o͘（health → hé-ò-s、selfie → sé-ō͘-fi）。

對照表在核心 `coda_vocalize`。

## 六、韻母：可唸原則

**唸得出來就照寫。** 字母一律照 POJ 原本的音值：e 是 [e～ɛ]，o 在韻尾前是 [ɔ]。所以傳統 POJ 沒有的韻，只要照字母唸就對，就直接用：

| 韻 | 例 | 以前的改寫 |
|---|---|---|
| en、et、em、ep | pen → phén、let → le̍t、them → lém、step → s-te̍p | phián、lia̍t、liám、s-tia̍p |
| on、ot | own → ón、thought → tho̍t | óng、tho̍k |
| ain、aim、aun | find → fáin、time → tháim、down → táun | 鼻化 háiⁿ、tháiⁿ、táuⁿ |
| um、uin、oen、ie… | room → lúm、win → úin、when → oén、yet → ie̍t | lún、úiⁿ、oán、ia̍t |
| 日文 en | センター → sén-tà、テント → thén-tò͘ | sián-tà |

**還是要改寫的情況：**
- 會被讀錯的：ɛ + k/ng 不能寫 ek/eng，因為 POJ 的 ek、eng 唸 [ɪk ɪŋ]。o͘ 接韻尾寫成 o（op、ok、ong、on、ot），因為兩者同音。
- 長母音、雙母音接塞音，照第四節寫成長音加純子音：right → lái-t、seek → sí-k。
- o͘ + m 拆成 o͘ 加一個輕聲 m：home → hó͘--m̄、genome → chí-no͘--m̄。這條只用在英文；日文 コン 照實寫 kom。
- m/n/ng 開頭、鼻音收尾的音節仍然去鼻化（第一節）：man → bén。

設定：核心 `rime_policy.mode`。改成 `legal_poj` 會回到只用傳統 POJ 韻、照 `rime_repair` 改寫的方式。新增的韻列在 `rime_policy.extra_finals`。

修法表在核心 `rime_repair`，合法韻母清單在 `legal_finals`。

## 七、聲調

**預設是變調逆推（`sandhi`，2026-12-09 採用）**，見下方說明。原本的 sebastian 方案（`options.tone_scheme` 改成 `sebastian`）：

| 音節 | 聲調 |
|---|---|
| 重讀 | 7 |
| 不重讀 | 2 |
| 重讀入聲 | 4 |
| 不重讀入聲 | 8 |
| 母音相連補出的 u／o 音節 | 1 |
| 純子音音節 | 不標調 |

- 字尾不加 -h，因為不重讀的第 2 聲本身就短促。
- 舊的 v3 方案（主重音 2、次重音 7、不重讀 3）還保留，`tone_scheme` 改成 `v3` 就能用。

**變調逆推方案（`sandhi`，預設）。** 台語多音節詞除了最後一個音節都會變調，所以「寫的調」和「唸出來的音高」不同。這個方案照**變調後**的音高選寫法，讓照字面唸的人，音高剛好落在英語的重音上：

| 音節 | 非詞尾（會變調） | 詞尾（不變調） |
|---|---|---|
| 主重音 | 2（變調後高平 44） | 2（高降） |
| 次重音 | 1（變調後中平 33） | 1 |
| 不重讀 | 7（變調後低降 21） | 3（低） |
| 入聲重讀 | 4（變調後高促） | 8 |
| 入聲不重讀 | 8（變調後低促） | 4 |

例：acid → é-sek、banana → pā-né-nà、melatonin → me-lā-thó͘-nǹg。日文也預設用 `sandhi`（`kana` 的 `options.tone_scheme`；改成 `citation` 回到下面的原始音高對應）。

**日文**來自東京話的音高重音：

| 音節 | 聲調 |
|---|---|
| 重音所在的音節 | 2 |
| 其他高音節 | 1 |
| 低音節 | 3 |
| 第一音節「低→高」的長音節 | 9 |
| 入聲（高） | 8 |
| 入聲（低） | 4 |

- 片假名詞沒有標重音時，用外來語的通則，也就是重音在倒數第 3 拍；平假名和漢字詞預設平板。要準確就標 ' 或直接給 IPA。

## 八、日文

假名轉 IPA 照 Wikipedia Help:IPA/Japanese：し ɕi、ち tɕi、つ tsɯ、ふ ɸɯ、ひ çi、に ɲi、ら行 ɾ。

- **ん** 照實際讀法：p/b/m 前讀 [m] → m；t/d/n/r 前讀 [n] → n；k/g 前、詞尾、母音和擦音前 → ng。
- **っ** 是真的疊子音：k 前 → -k、p 前 → -p、t/ts/ch/s 前 → -t；只有在母音前或詞尾才寫 -h。
- **えい、おう** 照東京話讀成長音 [eː] [oː]：せい → se，不會出現 POJ 沒有的 ei。
- 例：ワクチン → ōa-kú-chèng、ドーパミン → lo͘-pá-bèng、バッテリー → bat-té-lì、コンピューター → khom-piú-tà。

## 九、查不到的詞

- CMU 辭典沒有的英文字，會先試「已知字＋字尾」（influencer = influence + -er），再試「字首＋已知字」，最後試拆成兩個已知字（cryptocurrency = crypto + currency）。
- 完全新造的字（emoji、Ozempic）要用 `--ipa` 給音標。
- 全大寫的縮寫（2～6 個字母）唸字母名，重音在最後一個字母：MCP → em-si-phí、DNA → ti-en-é。開關：`options.spell_acronyms`。
- 漢字要先換成假名。裝了 `pykakasi` 會自動換，但讀音可能錯。

---

## 使用原則（不是程式規則）

- 這是建議標準，不強制。既有的台語外來語照舊用，最後哪個寫法留下來，交給使用來決定。
- 一個詞一種標準寫法；有人用別的寫法時，可以註明它和 IPA 基準差在哪裡。
- **雙軌**：專有名詞、化學／藥名、單位、新科技名稱走音譯；抽象概念和很長的複合詞（音譯超過 6 個音節）建議用台語造詞，或用縮寫的字母名。

## 檢查結果

- **可唸性**：CMU 全辭典 117,493 個英文詞全部轉過。除了 8 個沒有母音的感嘆詞（hmm、shh…），每個帶母音的音節不是傳統 POJ 韻，就是第六節列出的可唸新韻。另外刻意保留的有：緊連子音（含 fl）、f/v 聲母、uk，以及第四節的純子音音節。
- **撞碼**：常用 2 萬詞裡仍有同碼。大多是 POJ 本身分不出來的（l/r、f/h、英文幾個 a 類母音），而且集中在短的基礎單字。基礎單字本來就有台語說法，不需要音譯。
- **和教育部外來語表對照**（169 條，只當參考）：不計聲調完全相同 27.8%。差異幾乎都是刻意的：教育部照台語習慣在詞尾加 -h、詞中寫送氣，這些在日語 IPA 裡沒有根據；聲調也是台語化的，不是日語音高。逐條結果在 `對照資料/`（○ 完全相同、△ 只差聲調、× 拼音不同）。

## 和使用者 v3 的差別

| 位置 | v3 | v4 |
|---|---|---|
| 日文 つ | chhu（把臺羅 tsu 當成送氣） | chu（詞首 chhu） |
| 日文 せい、ろん | sei、lon（不合法） | se、long |
| 日文 っ | 一律 -h | 照下一個子音寫 -k/-p/-t |
| 英文 of | àb（POJ 沒有 -b 韻尾） | ā-v（純子音音節） |
| 英文 ER | al（POJ 沒有 -l 韻尾） | o͘ |
| 英文 R2 | thíà（一個音節兩個調號） | 分成兩個音節 |
| ARPAbet 表和 IPA 表 | 兩份互相不一致 | 合併到共用核心，只有一份 |
