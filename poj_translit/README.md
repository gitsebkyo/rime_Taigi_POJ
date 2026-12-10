# 國際詞彙白話字（POJ）轉譯規範 v4

English version: [README.en.md](README.en.md)

本規範以**國際音標（IPA）**為發音基準、**外國母語者聽得懂**為對外檢核、**白話字（POJ）**為書寫介面，讓英文、日文的新詞與專業術語可以直接、一致地寫成 POJ。規則全部寫在三個 JSON 裡，由 `poj_translit.py` 執行，同一個詞不論誰來轉，結果都一樣。

---

## 一、願景與核心目標

### 1. 繞過華語，直接從原文轉
現在台語面對新詞，常走「外語 → 華語音譯／意譯 → 漢字台語讀音」的二次轉譯，語音失真，也切斷了和原文的連結。本規範直接從源語言的發音轉寫，用途有兩個：

- 讓台灣人用 POJ 唸出來，外國人聽得懂。
- 新詞、專業詞一出現，馬上就有寫法。

漢字不標聲調、不分音節，容易讓人誤以為「大家都唸一樣」。POJ 寫得出聲調和音節，而且每次轉寫都對照標準 IPA，發音就不會隨習慣慢慢走樣。

### 2. 不模仿既有寫法，面向未來
台語既有的外來語橫跨不同時代，來源和規則都不一樣，本來就不是單一系統。英日文轉台語也還沒有共識。所以本規範**不模仿既有寫法**，教育部外來語表只拿來對照，不當成答案。每一條規則都從 IPA 推出來。

### 3. 宗旨：唸得出來，就盡量貼近原文
- **符合原文發音，不是照字母轉寫**：同一個字母會因為重音、在詞頭、詞中或詞尾而唸法不同。
- **避免日式唸法**：不讓英語重音消失，也不在每個子音後面補母音。
- **唸得出來就照寫**：傳統 POJ 沒有、但照 POJ 字母唸就對的組合（ep、en、ot、ain…）直接用，不因為台語以前沒有就禁止。
- **一個寫法只有一種唸法**：例如 th 永遠是送氣的 t，不會同時代表英文的 θ。

### 4. 雙軌造詞
- **音譯軌**：專有名詞、化學／藥名、單位、新科技名稱，用本規範音譯。
- **本土構詞軌**：抽象概念、很長的複合詞（音譯超過 6 個音節），建議用台語造詞，或用縮寫的字母名（MCP → em-si-phí）。

### 5. 非強制，由時間驗證
本規範是建議標準，不強制。既有的台語外來語照舊用，使用者也可以自己變化。每一個規則都有開關，不同意某一點的人，只要改那一點的設定就好，不用看完整個討論歷程。最後哪個寫法留下來，交給實際使用決定。

---

## 二、整體架構（IPA → 台灣口腔濾網 → POJ）

```text
[ 英文原詞 ]──CMU→維基詞典→espeak──┐  [ 假名 ]──Wikipedia 日語 IPA 表──┐
                            ▼                                         ▼
               1. 定錨 IPA：音素、重音（英）／音高重音（日）
                            │
                            ▼
               2. 語音濾網：送氣與清濁、弱讀、滑音、音節切分
                            │
                            ▼
               3. POJ 正字：韻母（可唸原則）、純子音音節、變調逆推定調
                            │
                            ▼
               [ POJ 拼寫 ＋ Rime 數字碼 ]
```

| 檔案 | 內容 |
|---|---|
| `ipa_to_poj_core_v4.json` | 英日共用：IPA → POJ 字母、韻母（傳統＋可唸新韻）、修補表、純子音音節。 |
| `eng_to_poj_deterministic_v4.json` | 英文：ARPAbet→IPA、送氣、音節切分、重音→聲調、開關、測試例。 |
| `kana_to_poj_standard_v4.json` | 日文：假名→IPA、ん／っ／長音、音高重音→聲調、測試例。 |
| `poj_translit.py` | 執行程式，規則都從三個 JSON 讀。 |

```
python3 poj_translit.py en acid "Lewis' acid"   ← 英文（需要 pip install cmudict）
python3 poj_translit.py en --ipa "/ˈæs.ɪd/"     ← 自己指定發音時，直接給 IPA
python3 poj_translit.py ja カメラ "す'し"        ← 日文；' 標在重音假名後
```

每行輸出：原詞、IPA、POJ、Rime 碼（o͘→oo、ⁿ→nn、數字是聲調；純子音音節不帶數字）。

CMU 查不到的英文字：如果是完整單字加字尾（influence+r）或兩個完整單字（deep+fake），就照拆；其他（藥名、新造字）先查維基詞典的 IPA（人工編寫、有重音，優先取美式；查過的存在 `wiktionary_cache.json`），查不到再交給標準發音工具 espeak-ng（`apt install espeak-ng`），不自己猜拆法。例：semaglutide → se-mā-klú-tài-t（維基詞典 /ˌsɛməˈɡlutaɪd/）。兩者都沒有時才退回舊的拆字猜測。

---

## 三、核心轉換標準與音韻規則

### 1. 子音

**送氣與清濁照實際發音。**

| 源語言的音 | POJ | 例 |
|---|---|---|
| 送氣 [pʰ tʰ kʰ]（英文 p、k 除了 s 後都送氣；t、ch 只在詞首和重讀音節送氣；日文只在詞首） | ph th kh chh | party → phá-tì、cookie → khú-khì、カメラ → khá-mē-là |
| 不送氣或清化 [p t k b̥ d̥ ɡ̊ d̥ʒ̊]（英文的 b d g j 其實是清化的） | p t k ch | book → pu̍k、genomics → chi-nó͘-mek-s |
| 真濁音 [b ɡ]（日文濁音） | b g | バッテリー → bat-té-lì |
| [d]（台語沒有） | l | ドーパミン → lo͘-pá-bèng |

- 英文不重讀音節裡，只有 t、ch 不送氣（美式 t 閃音化：party → phá-tì），p、k 照樣送氣（cookie → khú-khì）。設定：`options.aspiration`（`always` 回到每個 p t k 都送氣）。
- **f、v 照寫**：現代台灣人大多會發。physics → fí-jek-s、coffee → khá-fì。不加 z，因為 POJ 的 j 本來就唸 [dz～z]，多一個 z 只會讓同一個音有兩種寫法。設定：`options.modern_onsets`。
- **θ（英文 th）**：POJ 的 th 只代表送氣 t。所以 θ 在詞頭、詞中近似成送氣 t，寫 th（think → théng、method → mé-thek）；在詞尾寫成純子音 s（month → bán-s、health → hé-ò-s）。ð 在詞尾也一樣（with → úi-s）。
- **緊連子音**：kl、phl、thl、tl、pl、fl、sl 照原文緊連（protein → phló͘-thin、free → flí），比補母音更接近原音。設定：`options.cluster_mode`。
- **去鼻化**：m/n/ng 開頭、又以鼻音收尾的音節，聲母改成 b/l/g。台語沒有 mian，只有 bian，寫 mian 容易唸錯。例：man → bén、dementia → tī-bén-sià。設定：核心 `denasalize_on`。

### 2. 母音（英文）

| IPA | POJ | 例 |
|---|---|---|
| æ | e（接 k/ng 時退回 a） | acid → é-sek、happy → hep-phì、bank → páng |
| ɪ（短） | 收尾時 ek／eng（POJ 這兩個韻本來就唸 [ɪk ɪŋ]） | sick → se̍k |
| i（長） | i | sheep → sí-p |
| ʊ | u（接受 uk） | book → pu̍k |
| ɑ ʌ ə | a（照美式發音） | politics、public、about |
| ɚ ɝ（r 色母音） | o͘ | doctor → tak-tò͘、misinformation → mi-s-ēng-fō͘-mé-siùⁿ |
| ɔ oʊ | o͘ | home → hó͘--m̄ |
| eɪ | e；接鼻音時鼻化 eⁿ | rain → léⁿ |

**弱讀與成音節鼻音：**
- 不重讀的 ə 在阻塞音前和 r 後面唸 [ɪ]：acid → é-sek、polarization → pho͘-lā-lī-jé-siùⁿ。
- 不重讀的 i + ə 併成一個音節：dementia → tī-bén-sià。
- 詞尾不重讀的 -ən／-ɪn 是成音節鼻音 ng：melatonin → me-lā-thó͘-nǹg、ruin → lú-ǹg。
- **-tion、-sion** 這類顎化音後面寫 iuⁿ。POJ 的 si 本來就唸 [ɕi]，i 後面不能接成音節 ng，最接近的寫法是鼻化 iuⁿ：nation → né-siùⁿ、vision → ví-jiùⁿ。

**滑音：**
- u／ʊ 後面接母音，寫出 w 滑音：Lewis → lú-ùi-s、situation → si-chū-óe-siùⁿ。
- o͘、au 後面接母音是斷開的，不寫：retroactively → le-tlō͘-ak-tī-v-lì（retro-actively）。
- j 滑音和前面的 i 重複，所以不寫：geopolitics → chi-ō͘-phá-lā-tek-s。
- w 遇到重讀的 o͘ 時，自己成一個 u 音節：world → ū-ó͘-t。

### 3. 韻母：可唸原則

字母一律照 POJ 原本的音值：e 是 [e～ɛ]，o 在韻尾前是 [ɔ]。唸得出來就照寫：

| 韻 | 例 |
|---|---|
| en、et、em、ep | pen → phén、let → le̍t、step → s-te̍p |
| on、ot | own → ón、thought → tho̍t |
| ain、aim、aun | find → fáin、time → tháim、down → táun |
| um、uin、oen、ie… | room → lúm、win → úin、when → oén |
| 日文 en | センター → sén-tà |

只有兩種情況要改寫：
1. **會被讀錯的**：ɛ/æ 接 k、ng 不能寫成 ek/eng（bank → páng）。
2. **POJ 慣例**：o͘ 接韻尾寫成 o，因為兩者同音。o͘ + m 拆成輕聲 m（home → hó͘--m̄，只用在英文）。

設定：核心 `rime_policy.mode`。改成 `legal_poj` 就只用傳統 POJ 韻。

### 4. 音節結構：純子音音節

POJ 的韻尾只有 p t k h m n ng。其他子音如果硬塞進韻尾，就不是 POJ；如果補一個母音，又變成日式唸法（gasu）。所以**多出來的子音用連字號獨立出來，不加母音、不標調**，表示這是很輕的附著音。

| 情況 | 例 |
|---|---|
| 擦音韻尾 | gas → ké-s、match → mé-ch、love → lá-v |
| 一串韻尾子音（最多留兩個） | texts → the̍k-s、glimpsed → kléng-st |
| 字頭的 s 子音群 | spring → s-pléng、smartphone → s-mat-fon |
| 長母音、雙母音接塞音（保留長音感） | sheep → sí-p、like → lái-k、code → khó͘-t |
| 暗 l 後面接不上的子音 | world → ū-ó͘-t |

- 短母音照樣是入聲：sick → se̍k、let → le̍t。
- 字尾的 z 清化成 s：cookies → khú-khì-s。
- 韻尾後面只剩不除阻的塞音時就省略：bank → páng。
- 設定：`options.bare_consonants`。

**暗 l**（音節尾的 [ɫ]）音色接近 o：在後母音後面併進 o͘（Google → kú-kò͘）；在前母音後面自己成一個音節，接得上子音就寫 o（film → fí-òm、help → hé-op），否則寫 o͘（health → hé-ò-s）。

### 5. 音節切分與連字號

- 詞內音節用 `-` 連接，詞與詞之間用空白。
- **子音歸屬**：
  1. 母音前的子音當下一音節的聲母，能緊連就緊連：replace → li-phlé-s。
  2. 母音後的子音，是 POJ 韻尾就收進前一音節，不是就獨立成純子音音節。
  3. 詞中不重讀音節開頭的 s + l/m/n 要拆開（多半跨詞素）：rigorously → lek-kā-lī-s-lì。
  4. 重讀短母音後的單一塞音兼當前一音節的韻尾，但母音、子音都不能因此走樣：happy → hep-phì；city 會走樣，所以寫 sí-tì。
- **字首界線**：mis-、dis-、un- 等子音結尾的字首，子音不往後連：misinformation → mi-s-ēng-…。
- **縮寫**：全大寫 2～6 個字母的縮寫唸字母名，重音在最後一個：MCP → em-si-phí、DNA → ti-en-é。

### 6. 變調逆推（寫本調、讀變調）

台語多音節詞除了最後一個音節都會變調。所以照**變調後**的音高選寫法，讓照字面唸的人，音高剛好落在原文的重音上。

| 英文音節 | 非詞尾（會變調） | 詞尾（不變調） |
|---|---|---|
| 主重音 | 2（變調後高平 44） | 2（高降） |
| 次重音 | 1（變調後中平 33） | 1 |
| 不重讀 | 7（變調後低降 21） | 3（低） |
| 入聲重讀 | 4（變調後高促） | 8 |
| 入聲不重讀 | 8（變調後低促） | 4 |
| 純子音音節 | 不標調 | 不標調 |

| 日文音節（東京音高重音） | 非詞尾 | 詞尾 |
|---|---|---|
| 重音核、高 | 2 | 重音核 2、高 1 |
| 低 | 7 | 3 |
| 第一音節低升的長音節 | 1 | 2 |
| 入聲高／低 | 4／8 | 8／4 |

- 例：acid → é-sek（高－低，重音在前），banana → pā-né-nà。
- 片假名詞沒標重音時，重音放在倒數第 3 拍；平假名、漢字詞預設平板。要準確就標 ' 或給 IPA。
- 設定：英文 `options.tone_scheme`（`sandhi`／`sebastian`／`v3`），日文 `options.tone_scheme`（`sandhi`／`citation`）。

### 7. 日文

假名轉 IPA 照 Wikipedia Help:IPA/Japanese：し ɕi、ち tɕi、つ tsɯ、ふ ɸɯ、ひ çi、に ɲi、ら行 ɾ。

- **ん** 照實際讀法：p/b/m 前寫 m，t/d/n/r 和 じ・ず 前寫 n（ん 後的 じ・ず 是塞擦音 [dʑ dz]，オレンジ ō͘-lén-jì），其他寫 ng。
- **っ** 是真的疊子音：照下一個子音寫 -k/-p/-t，只有在母音前或詞尾才寫 -h。
- **えい、おう** 照東京話讀成長音：せい → se。

---

## 四、轉寫實戰範例

以下全部是程式實際輸出（聲調為變調逆推）。

### A. 日文

| 原詞 | IPA | POJ | 說明 |
|---|---|---|---|
| カメラ | kʰaꜜ.me.ɾa | khá-mē-là | 詞首 k 送氣；重音核在第一拍，寫 2，後面低 |
| アニメ | aꜜ.ɲi.me | á-nī-mè | 日語 IPA 沒有喉塞，詞尾不加 -h |
| ワクチン | wa.kɯꜜ.tɕiɴ | ōa-kú-chèng | 詞尾的 ん [ɴ] 寫 ng |
| バッテリー | bat.teꜜ.ɾiː | bat-té-lì | っ 是疊音 t，寫 -t；ば 是真濁音 b |
| センター | seꜜn.taː | sén-tà | t 前的 ん 是 [n]，照可唸原則寫 en |

### B. 科技與商業

| 原詞 | IPA（美式） | POJ | 說明 |
|---|---|---|---|
| podcast | ˈpʰɔd.ˌkʰæst | phot-khe-st | 詞尾 -st 獨立成純子音，不補 -suh |
| blockchain | ˈblɑk.ˈtʃeɪn | plak-chhéⁿ | eɪ 接鼻音鼻化 |
| smartphone | ˈsmɑɹt.ˌfoʊn | s-mat-fon | 字頭 s 獨立；f 照寫 |
| omnichannel | ˈɑm.ni.ˌtʃæ.nəl | ám-nī-chhe-nò͘ | 暗 l 併進 o͘ |
| transaction | tʰɹæn.ˈzæk.ʃən | thlēn-jak-siùⁿ | æn 照寫 en；æk 退回 ak；-tion 寫 siuⁿ |
| algorithm | ˈæl.ɡə.ˌɹɪ.ðəm | é-ō͘-kā-li-làm | 前母音後的暗 l 自成音節 |
| MCP | ɛm+si+ˈpʰi | em-si-phí | 縮寫唸字母名，重音在最後 |

### C. 醫學

| 原詞 | IPA（美式） | POJ | 說明 |
|---|---|---|---|
| melatonin | ˌmɛ.lə.ˈtʰoʊ.nɪn | me-lā-thó͘-nǹg | 詞尾不重讀 -ɪn 是成音節 ng |
| dementia | dɪ.ˈmɛn.ʃə | tī-bén-sià | 去鼻化 m→b；i+ə 併音節 |
| placebo | pʰlə.ˈsi.boʊ | phlā-sí-pò͘ | 保留緊連 phl，不刪 l |
| semaglutide | ˌsɛ.mə.ˈɡlu.taɪd | se-mā-klú-tài-t | CMU 沒收，發音取自維基詞典；雙母音接塞音：長音加純子音 -t |
| immunotherapy | ˌɪ.mju.noʊ.ˈθɛ.ɹɪ.pi | i-miū-nō͘-thé-lī-phì | θ 在詞中寫 th（送氣 t） |
| pandemic | pʰæn.ˈdɛ.mɪk | phēn-té-mek | ɪk 寫 ek |
| genomics | ˌdʒi.ˈnoʊ.mɪks | chi-nó͘-mek-s | 詞尾 s 獨立 |
| microbiome | ˈmaɪ.ˌkɹoʊ.ˌbaɪ.ˌoʊm | mái-khlo͘-pai-o͘--m̄ | o͘ + m 拆成輕聲 m |

### D. 邊界測試

| 現象 | 原詞 | POJ | 說明 |
|---|---|---|---|
| 重音位移 | photograph／photography | fó͘-tā-kle-f／fā-thá-klī-fì | 衍生詞重音不同，每次都重新查 IPA |
| 弱讀 ə | banana | pā-né-nà | 重讀音節唸高，弱讀唸低 |
| 長短母音 | sheep／ship | sí-p／se̍k | 長母音寫成母音加純子音 p，短母音是入聲 |
| 詞素界線 | retroactively | le-tlō͘-ak-tī-v-lì | retro-actively 斷開，不寫 w 滑音 |
| 詞尾 θ | month／health | bán-s／hé-ò-s | th 只代表送氣 t，詞尾 θ 寫 s |

---

## 五、檢查結果

- **可唸性**：CMU 全辭典 117,493 個英文詞全部轉過。除了 8 個沒有母音的感嘆詞（hmm、shh…），每個帶母音的音節不是傳統 POJ 韻，就是第三節列出的可唸新韻。
- **撞碼**：常用 2 萬詞裡仍有同碼，大多是 POJ 本身分不出來的（l/r、幾個 a 類母音），而且集中在短的基礎單字。基礎單字本來就有台語說法，不需要音譯。
- **和教育部外來語表對照**（日文 169 條，只當參考）：不計聲調完全相同 26%。差異幾乎都是刻意的：教育部在詞尾加 -h、詞中寫送氣，這些在日語 IPA 裡沒有根據；聲調也是台語化的，不是日語音高。

## 六、延伸討論

- **變調的實證**：不同年齡層、不同腔調的人看到陌生的外來語 POJ，會不會真的照連讀變調來唸？需要實際測試來校準變調逆推。
- **顎化**：POJ 的 si、chi 會自動顎化。英文不顎化的 /si/（seek）目前接受顎化讀法；要不要另外標示？
- **音節上限**：超過 6～7 個音節時口語會吃力。全音譯和本土構詞的切換點要怎麼定？
- **多語源**：同一個概念在英、德、日文唸法不同時，要以哪一個為準？
- **其他語言**：核心是 IPA，德、法、西班牙、瑞典語可以用 `--ipa` 輸入；之後可以再加一個「通用 IPA」模式，處理這些語言不送氣的 p/t/k。
- **輸入法**：本規範已經做成 Rime 的英文→POJ 反查（常用 3 萬字），打 ` 加英文字就會出現 POJ。
