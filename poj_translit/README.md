# 外來語轉白話字（POJ）：規則、決定脈絡與待釐清問題

English version: [README.en.md](README.en.md)（**尚為 v4 內容、未同步，以本中文版為準**）

## 先唸唸看（不想看原理的人，從這裡開始）

不用先學規則。下面是近五年的新詞和各專業的詞，用這套規則轉成白話字，**先照字面唸唸看**。唸得出來、聽起來像原文，就是這套系統要的效果；之後遇到類似的詞，你自己也能推得出來。想知道為什麼這樣寫，再往下看。

| 領域 | 範例（英文 → POJ） |
|---|---|
| AI | chatbot **chhet-pat**；deepfake **tí-p-fe-k**；hallucination **hā-lu-sā-né-siùⁿ**；prompt **phlám**；transformer **thlēn-s-fó͘-mò͘** |
| 醫療 | omicron **ó͘-mā-khlan**；paxlovid **pha̍k-sló͘-vit**；semaglutide **sí-mā-klat-thai-t**；monkeypox **báng-khī-pha̍k-s**；telehealth **thé-lī-he-ò-s** |
| 加密／科技 | blockchain **plak-chhéⁿ**；stablecoin **s-té-pō͘-kho͘-ìn**；metaverse **mí-tā-vo͘-s** |
| 社群 | doomscrolling **túm-s-klo͘-lèng**；deplatform **ti-phlet-fo͘--m̄**；influencer **ín-flū-oān-sò͘**；livestream **lái-v-s-tlim**；unfollow **an-fá-lò͘** |
| 氣候 | greenwashing **klín-oa-sèng**；decarbonization **tī-khā-pā-nāi-jé-siùⁿ**；microplastics **mái-khlo͘-phle-s-tek-s**；rewilding **li-oái-ō͘-tèng**；hydrogen **hái-tlī-chiùⁿ**；biochar **pai-ó͘-chha** |
| 生物 | mitochondria **mai-tā-khán-tlià**；chromosome **khló͘-mā-so͘--m̄**；photosynthesis **fo͘-tō͘-sín-thā-sì-s**；epigenetic **ep-phā-chā-net-tek**；biodiversity **pai-ō͘-tāi-vó͘-sā-tì** |
| 醫學 | hypertension **hai-phō͘-thén-siùⁿ**；chemotherapy **khi-mō͘-thé-lī-phì**；antibiotic **en-tī-pāi-á-tek**；immunology **i-miū-ná-lā-chì**；neurotransmitter **nú-lo͘-tlēn-s-mit-tò͘** |
| 化學 | polyethylene **pha-li-é-thā-lin**；hydrochloric **hái-tlo͘-khlo͘-lek**；formaldehyde **fō͘-mé-ō͘-tā-hai-t**；carbohydrate **kha-pō͘-hái-tle-t**；oxidation **ak-sā-té-siùⁿ** |
| 物理 | semiconductor **se-mī-khān-tak-tò͘**；superconductor **sú-phō͘-khān-tak-tò͘**；electromagnetic **i-lek-tlō͘-ma̍k-net-tek**；thermodynamics **tho͘-mō͘-tai-né-mek-s**；neutrino **nū-thlí-nò͘** |

> 連字號隔開的單獨子音（如 tests → thé-s-t-s）是只念子音、不加母音；要不要合併連字號由使用者自己決定。

本文件記錄英文、日文新詞與專業詞如何轉成 POJ，**重點放在每一個決定是怎麼來的**：台語沒有的發音怎麼處理、不同的音寫成同一個字怎麼辨別、同一個 IPA 為什麼有時寫法不同。目前版本是 **v6**（2026-12-17）。規則是一版一版疊加上來的，**只保留 v6**；v4 到 v6 的演進過程寫在下面「版本演進」，更早的版本請看 git 歷史。

規則全部在 JSON 裡，由 `poj_translit.py` 執行，同一個詞不論誰來轉結果都一樣：

| 檔案 | 內容 |
|---|---|
| `ipa_to_poj_core_v6.json` | 英日共用：IPA → POJ 字母、韻母、修補表、純子音音節 |
| `eng_to_poj_deterministic_v6.json` | 英文：ARPAbet→IPA、送氣、弱讀、音節切分、重音→聲調 |
| `kana_to_poj_standard_v6.json` | 日文：假名→IPA、音高重音→聲調（v6 沒有改動） |
| `poj_translit.py` | 執行程式 |

```
python3 poj_translit.py en acid           ← 英文（需 pip install cmudict）
python3 poj_translit.py en --ipa "/ˈæs.ɪd/"   ← 直接給 IPA
python3 poj_translit.py ja カメラ          ← 日文
```

---

## 一、出發點

### 目標
1. 讓台灣人用 POJ 唸出來，外國人聽得懂。
2. 新詞、專業詞一出現就有寫法。基礎單字已有台語說法，不是重點。
3. 避免日式唸法：不讓英語重音消失，也不在每個子音後面補母音。

### 一開始就定下的原則
- **不模仿既有外來語寫法**。台語既有的外來語橫跨不同時代，不是單一系統；教育部外來語表只拿來對照。每一條規則都從 IPA 推出來，英文用 CMU 發音辭典，日文用 Wikipedia Help:IPA/Japanese。
- **在合法的情況下盡量符合原文發音**，依重音和詞頭、詞中、詞尾的位置變化，不是字母對字母。
- **唸得出來就照寫**（2026-12-09 改的宗旨）：傳統 POJ 沒有、但照 POJ 字母唸就對的韻（en、et、ep、on、ain…）直接用。
- **一個寫法只有一種唸法**：例如 th 只代表送氣的 t，不再同時代表 θ。
- **不要為了多 1% 準確度塞很多額外規則**（2026-12-09）。寧可保守，也不要自創。
- **非強制，由時間驗證**：每個規則都有開關。

### 評比過的外部規範
2026-12-09 與另一份語言專業者的 POJ 國際音譯規範（poj-international-transliteration-engine）對抗評比，並對照韓國外來語表記法、日本外來語の表記。細節見 [外部系統對照_20261209.md](外部系統對照_20261209.md)。
- **採用**：變調逆推（寫本調、讀變調）、縮寫唸字母名、雙軌造詞（音譯太長改用台語造詞）。
- **不採用**：直接刪 l（placebo → phá-sí-phò͘）、詞尾補 -suh／-kuh、不去鼻化。刪音傷辨識度；補母音就是要避免的日式寫法。

---

## 版本演進（v4 → v5 → v6）

| 版本 | 日期 | 改了什麼 | 為什麼 |
|---|---|---|---|
| **v4** | 2026-12-04～12-16 | 以 IPA 為中介的整套規則：英日共用核心表、英文走 CMU、日文走假名表；變調逆推、純子音音節、可唸原則、f／v、去鼻化、w 滑音、字首詞素界線、CMU 缺字的維基詞典與 espeak 備援 | 使用者 v3 的 JSON 精進版；規則從 IPA 推，不模仿既有外來語寫法 |
| **v5** | 2026-12-17 | ① ə 只有在 CMU 另一讀音於同音節位置標 IH0 才寫 i、標 UW0／UH0 才寫 u，其餘維持 a ② ə 在 p、b 前不弱化成 ɪ ③ ɪ + p 寫 ip。與 v4 差 772 字 | 說明 acid／acidic 的 é／ā 是重音位置不同；update 的 p 被吃掉是把 POJ 韻規則套到英語字首；使用者要求依 CMU 證據、不要因拼寫強制改 |
| **v6** | 2026-12-17 | ① ɪ 用合法韻保住部位：ip／it／im／in，ek／eng 留給 k／ŋ（acid → é-sit）② 只有 ng + k 補一個裸子音 k（think → théng-k），其他不補 t ③ 取消成音節 n，照 CMU 寫母音＋n（button → pat-tàn）④（合法性檢視後加）-ed 結尾的詞，過去式 t／d 不讀進來、詞幹照原形（received → lī-sí-v、asked → é-sk）。與 v5 差 4,031 字，④ 另影響 983 字；⑤ 裸子音每個子音單獨一個位置（不再限兩個），另影響 1,435 字 | ɪt 寫 ek 把 t 換成 k、bit 與 bet 收尾不一致；補 -t、-ngk、-kst 被否決（沒人唸、POJ 讀不出來、不要多子音裸子音）；ng 與舌尖鼻音 [n̩] 部位不同、-nn／-ln 太怪 |

另外同一天討論過、**沒有採用**的做法：依拼寫把 i／y 的 ə 一律寫 i（B 案，會讓 council 多一個音節）、ɛ／æ + k／ng 寫成 e 加裸子音（ng 會丟）、補過去式的 t。

---

## 二、台語沒有的發音是怎麼處理的

做法分四種：**近似成最接近的 POJ 音**、**照寫並新增字母**、**獨立成純子音音節**、**不寫**。每項都記錄「曾經怎麼做、為什麼改」。

### 1. θ ð（英文 th）
- **問題**：POJ 的 th 是送氣的 t，不是 θ。如果同時代表兩種音，讀者無從分辨。
- **決定**：θ 在詞頭、詞中近似成送氣 t，寫 th（think → théng-k、method → mé-thek）；**詞尾寫純子音 s**（month → bán-s、health → hé-ò-s）。ð 詞首、詞中寫 l，詞尾也是 s（with → úi-s）。
- **曾經**：詞尾 th 寫成 h（month → bānh）。2026-12-09 使用者要求「不要一個寫法兩個唸法」，改成 s。
- **外部依據**：泰文把英文 th 寫成送氣 t；韓日寫 s。我們詞頭用前者、詞尾用後者。

### 2. ʃ ʒ tʃ dʒ（sh、zh、ch、j）
- **決定**：POJ 的 si、chi 本來就唸成顎化的 [ɕi]、[tɕi]，所以直接寫 s + i、ch + i（sheep → sí-p；dementia → tī-bén-sià）。詞尾的顎化音寫成純子音（match → mé-ch）。
- **注意**：這代表英文不顎化的 /si/（seek）也會被讀成顎化，目前接受（見待釐清）。

### 3. z、f、v
- **z**：POJ 的 j 本來唸 [dz～z]，所以 z 寫 j，不新增字母（避免同一個音兩種寫法）。
- **f、v**：現代台灣人大多會發，**新增 f、v 聲母**（coffee → khá-fì；love → lá-v）。2026-12-09 採用。

### 4. r、ɚ ɝ（捲舌）
- **決定**：r 開頭寫 l（POJ 沒有 r）；**詞尾 r 不寫**（car → khá）；r 色彩的母音 ɚ ɝ 寫 **o͘**（mother → má-lò͘）。
- **曾經**：ɚ 寫 a。2026-12-04 第六輪，使用者覺得很多寫 a 的地方聽起來像 o／ou，改成 o͘。
- **為什麼**：POJ 沒有捲舌韻母，也沒有尾音 r。r 的捲舌色彩兩邊都不寫，只保留母音品質。

### 5. b d g（英文的濁塞音）
- **決定**：英文 /b d ɡ/ 實際是清化的，一律寫 **p t k**（bed → pe̍t、good → ku̍t）。日文的濁音是真的濁音，所以日文保留 b、g，而 [d] 台語沒有，寫 l（ドーパミン → lo͘-pá-bèng）。
- **依據**：使用者 v3 的公理，之後沒有改過。這和 CMU／IPA 標的「濁音」不一致，列入待釐清。

### 6. 暗 l（音節尾的 [ɫ]）
- **決定**：音色接近 o。在後母音後面併進 o͘（Google → kú-kò͘、world → ū-ó͘-t）；在前母音後面自成一個音節，接得上子音就寫 o（film → fí-òm、help → hé-op），否則 o͘（health → hé-ò-s）。
- **依據**：使用者自己寫的 world u-ó͘-tò、film hi-om。IPA 的 ɫ 是邊音，這是有意識的取捨，列入待釐清。

### 7. 韻尾不能是 p t k m n ng 以外的子音
- **問題**：gas、texts、spring。補母音（gasu）就是日式唸法。
- **決定（2026-12-05）：純子音音節**。多出來的子音用連字號獨立出來，**不加母音、不標調**（gas → ké-s；spring → s-pléng；sheep → sí-p）。
- **v6 的寫法（2026-12-17，使用者定案）：每個裸子音單獨一個位置，用連字號隔開，不限制個數，也不把子音擠在一起**（just → chá-s-t、tests → thé-s-t-s、thanks → tháng-k-s、asks → é-s-k-s）。理由：POJ 讀不出 -ngk、-kst 這種組合，一個位置寫一個子音最清楚；詞根本來有的子音也不會被擠掉。**連字號要不要合併（s-t 寫成 st）由使用者自己決定**，我們追求的是發音與系統上的可行性，不規定書寫的合併方式。
  - **為什麼不補母音（i、o、uh）**（使用者 2026-12-17 補充）：台灣現行的外來語寫法常見 tests → thé-suh-thò-suh 或 thé-sih-thò-suh、thanks → tháng-khu-suh、loves → lá-buh-suh。但要補 i、o 還是 uh，**沒有任何發音上的理由**，只是各人習慣；實務上這些補的母音也常被唸成中央母音（ə），並不是真的唸 i 或 o。補母音還會多出音節、改變英語重音與節奏，所以我們不補，只留下原音有的子音（這也是「不採韓日式補母音」的依據）。
  - 曾經的版本把裸子音限制在兩個子音以內，結果複數與第三人稱詞根的子音被擠掉（tests → thé-s、loves → lá-s，而 test 是 thé-st、love 是 lá-v），v6.3 取消這個限制。
- **-ed 的 t、d 不寫，詞幹照原形（2026-12-17 合法性檢視後）**：檢視發現舊的兩個以上子音裸子音還有 1,719 個字，其中一批是過去式或定語的 -ed（received → lī-sí-vt、changed → chhéⁿ-cht、asked → é-kt）。使用者決定：**-ed 結尾的詞，詞尾的過去式 t／d 不讀進來，詞幹照原形處理**（received → lī-sí-v、changed → chhéⁿ-ch；asked → é-sk，和 ask 一致）。**原形本來就有的子音不能當成連續尾部子音擠掉**（asked 的 s 是 ask 的 s）。-ed 前面是母音的（visited、need）d 是音節的一部分，不動。可能是轉成形容詞的定語也一併處理。**其他保留**：詞根的 -st（just → chá-s-t）、複數與第三人稱的 -s（states → s-té-t-s）、x 的 -ks（不能刪）、-ps、-sk、-sp，詞根本來有的子音都保留。
- **相關**：非鼻音韻尾後只剩的塞音不寫（act → a̍k、signed → sáin、band → pén）。曾經試過補 t（signed → sáin-t、act → a̍k-t），**否決**，因為沒有人在過去式刻意唸 -t。唯一例外：**ng + k 補一個 k**（think → théng-k、bank → páng-k），因為 k 是 [ŋ] 的環境，不寫會變 thíng。
- **韓國怎麼做**：短母音後詞尾 p／t／k 當收尾，其他多出的子音補 으 單獨成音節（act 액트、button 버튼）。本質上和日文一樣是「每個子音都有母音」，我們不採用，只當參考。

### 8. 子音群
- **緊連**：kl、phl、thl、tl、fl 等當成一個聲母（protein → phló͘-thin、free → flí），比補母音更接近原音。這是使用者 v3 的設計，非合法 POJ，可用 `cluster_mode` 切換。
- 字頭的 s 子音群，s 獨立（spring → s-pléng）。

### 9. 成音節鼻音（button、melatonin 的詞尾）
- **這個決定改過三次**：
  1. v4：-ən／-ɪn → **成音節 ng**（melatonin → me-lā-thó͘-nǹg），來自使用者自己寫的 mē-lá-thō͘-nńg。
  2. 2026-12-17 發現問題：IPA 是舌尖鼻音 [n̩]，ng 是舌根 [ŋ]，部位不同。想過改成上標 ⁿ，但 **POJ 的上標 ⁿ 是母音鼻化（aⁿ），不是舌尖鼻音**。再想過寫裸子音 n，結果 melatonin → -nn、billion → -ln，使用者不接受。
  3. **v6：取消成音節 n 這條規則，照 CMU 的標音寫「母音＋n」**（button → pat-tàn、season → sí-jàn；melatonin → me-lā-thó͘-lìn，n 因去鼻化變 l）。沒有新規則，韻母 an、in 都是合法 POJ。
- **例外**：-tion、-sion 後面寫 **iuⁿ**（nation → né-siùⁿ），因為 POJ 的 si 本來唸 [ɕi]，i 後面不能再接成音節 ng。

### 10. 母音
| IPA | POJ | 說明 |
|---|---|---|
| æ | e | 韓國寫 ㅐ [ɛ]。但接 k／ng 時退回 a（back → pa̍k、bank → páng），因為 POJ 的 ek／eng 唸 [ɪk ɪŋ] |
| ɛ | e | **和 æ 合併**，pen／pan 同寫 phén。POJ 本來沒有 [ɛ]／[æ] 的區別 |
| ɑ ʌ ə | a | 照美式發音；韓國寫 어、日本寫ア |
| ɪ | i（或 ek／eng） | 見第三節 |
| ʊ | u | book → pu̍k |
| ɔ oʊ ɝ ɚ | o͘ | oʊ 的雙母音性被丟掉 |
| eɪ | e（接鼻音鼻化 eⁿ） | rain → léⁿ |

### 11. 去鼻化
m／n／ng 開頭、又以鼻音收尾的音節，聲母改 b／l／g（man → bén）。理由：台語沒有 mian，只有 bian，寫 mian 容易唸錯。這是 POJ 系統內部的規則，英日共用。

### 12. 滑音
- u／ʊ 後面接母音，寫出 **w**（Lewis → lú-ùi-s、situation → si-chū-óe-siùⁿ）。使用者 2026-12-05：拿掉 w 雖然音節短，但聲音不對。
- **j 不寫**（geopolitics → chi-ō͘-…），因為和前面的 i 重複。
- **oʊ／aʊ 後面不插 w**（retro-actively 不能變 oa／oe，POJ 會讀成 [ua]）。2026-12-09 使用者指出。

---

## 三、不同的音寫成同一個字，怎麼辨別

POJ 的音位比英文少，必然有合併。處理原則：**能用合法或可唸的寫法分開就分開；分不開的，明講是 POJ 的限制，不硬分**。

### 已分開的
- **長母音／短母音**：sheep → sí-p（母音＋純子音 p）、ship → si̍p（短母音是入聲）；like → lái-k、lick → li̍k。
- **一個字母兩個唸法**：th 只代表送氣 t。θ 在詞尾改寫 s，避開衝突。
- **f、v 與 h、b**：新增 f、v 聲母，f 不再和 h 同寫、v 不再和 b 同寫（傳統 POJ 把 f 寫成 h、v 寫成 b）。
- **去鼻化與否**：man → bén，不寫 mén，避免台語母語者唸錯。
- **ɪ 家族**（v6）：bit → pi̍t、bet → pe̍t，不再同尾（原本 bit → pe̍k，t 被換成 k）。
- **重音與聲調**：變調逆推讓重音落在高調。acid → é-sit（高－低）。

### POJ 本身分不開的（只能在說明裡寫清楚）
- **æ／ɛ 合併**：bad、bed 同寫 pe̍t。
- **ʌ／ɑ／ə 合併**：都是 a。
- **l／r 合併**：late／rate。
- **英文清濁塞音合併**：b d g → p t k，所以 bit／bid、feet／feed 同形。
- **美式 t 閃音**：writing／riding／lighting 同形。
- **ɚ／ɝ／ɔ 合併**：都是 o͘。

### 全字典的撞碼統計（v6，29,993 字）
- 轉出 25,391 個不同寫法，**2,572 組有兩個以上的字同寫**，共 7,174 字。
- 一部分是**英語本來就同音**（to／two／too、he／here／hear、feet／feat），不是問題。
- 一部分是**我們的合併造成的**：bad／bed／bet／bat、late／rate、bit／bid／beard、band／ban／bend／bent（鼻音後塞音不寫）。
- v5 → v6 組數幾乎沒變（2,558 → 2,572）；v6 解決了 bit／bet 同尾的問題，但整體撞碼沒有明顯減少。
- 原則：撞碼多半集中在短的基礎單字，基礎單字本來就有台語說法，不需要音譯。

---

## 四、同一個 IPA，為什麼有時寫法不同

### 1. 重音移位：acid ／ acidic
acid 是 AE1（重讀 æ）→ é-sit；acidic 是 AH0 開頭（弱化 ə）→ ā-sí-tek。同詞根不同寫法，是因為重音位置不同，母音本來就不是同一個音。**這是規則照音走的結果，不是不一致**。類似：analyst／analysis、atom／atomic。

### 2. 弱化 ə：什麼時候寫 a、i、u
- ə 是中央元音，介於 POJ 的 a 和 i 之間，**拼寫不能可靠地決定**（e 3,073、a 2,979、i 1,661、o 1,463、u 825）。
- **v4**：ə 一律 a，但在阻塞音前和 r 後唸成 [ɪ]（acid → é-sek、polarization → …lī-jé-…）。
- **曾想過**：依拼寫，i／y 一律寫 i、u 在阻塞音前寫 a。**不採用**。使用者的原則：不要因拼寫強制改，要有 CMU 的證據。
- **v5（採用）**：**只有 CMU 辭典自己的另一讀音，在同一個音節位置標 IH0，才寫 i；標 UW0／UH0，才寫 u**。其他維持 a。結果：medical → met-tī-khò͘、education → e-chū-khé-siùⁿ；family、possible 維持 fé-mā-lì、phá-sā-pò͘。
- **B 案（i／y 拼寫一律寫 i）未採用**：會讓 -il 結尾詞多一個音節（council → kháun-sī-ò͘）。可用 `SCHWA_MODE=B` 切換，供研究用。
- **p、b 前不弱化**：舊規則把 ə 在阻塞音前變 ɪ，再把 ɪp 寫成 ek，結果 update → e̍k-té-t，**p 不見了**。原因是把 POJ 韻母規則套到英語字首上。v5 改為 ə 在 p、b 前不弱化（update → a̍p-té-t、upset → a̍p-se̍t）。

### 3. ɪ 的收尾（v6）
- **問題**：v4 把 ɪ 接塞音一律寫 ek、接鼻音一律寫 eng，結果 t 變 k、m／n 變 ng，部位被換掉；而 ɛ 的 et 又保留 t，**bit 和 bet 的收尾不一致**。
- **決定**：ɪp／ɪt／ɪm／ɪn → ip／it／im／in；ɪk／ɪŋ → ek／eng（POJ 的 ek／eng 本來就唸 [ɪk ɪŋ]，是合法寫法）。bit → pi̍t、him → hím、begin → pī-kín。
- **代價**：使用者自己的基準 acid → é-sek 變成 **é-sit**，使用者同意。
- **ɛ 的 et／en 沒有改**：合法 POJ 只有 iat／ian，會多一個 i 滑音，唸成 [iɛt]。保留可唸寫法。

### 4. 同一個詞，CMU 有兩種讀音
- 約 3,500 個字有兩個以上讀音。**採用規則**：原形取 CMU 排第一的讀音；若原形剛好兩個讀音，而變化形（-s、-es、-ed、-ing）只近似其中一個，原形選那一個（mascot 與 mascots 同為 mé-s-ka̍t）。
- 使用者否決過：**改寫變化形的詞幹**（associated、lived 這類動詞→定語會被改錯），所以變化形一律照各自的 IPA，不自作聰明。
- 清單：`taigi_eng_cmu` 的「同拼寫多讀音清單」與「兩讀音對齊變化形清單」。使用者尚未對整個標準明確定案。

### 5. 同樣是 ɚ／r：car 與 mother
- car → khá（尾 r 不寫），mother → má-lò͘（ɚ 寫 o͘）。**不是不一致**：POJ 沒有尾音 r，也沒有捲舌韻母，r 色彩兩邊都不寫，ɚ 只保留母音品質。

---

## 五、決定過程中出過的問題（時間序）

| 日期 | 問題 | 原因 | 怎麼改 |
|---|---|---|---|
| 12-04 | 照既有外來語寫法？ | 英日轉台語沒有共識 | 一律從 IPA 推，教育部表只對照 |
| 12-04 | 全辭典稽核 | 長母音＋塞音撞碼（seek／sick） | 先寫成母音＋h；12-05 改成母音＋純子音 |
| 12-05 | 日式補母音（gasu） | 不想增加音節 | 純子音音節 |
| 12-09 | 外部規範評比 | 範例常違反自己規則 | 採變調逆推；不採刪 l、-suh |
| 12-09 | 傳統 POJ 沒有的韻不能寫？ | 宗旨改為「唸得出來就照寫」 | rime_policy=pronounceable |
| 12-09 | oak 讀成 [uak] | oʊ 後插了 w | w 滑音只在 u／ʊ 後 |
| 12-10 | semaglutide 拆成 glut → klat | 拆字猜測 | 先查維基詞典 IPA，再 espeak-ng |
| 12-16 | 變化形詞幹被改寫（associated 錯） | 為了和原形一致 | 禁止改寫變化形，只選原形的讀音 |
| 12-17 | acid／acidic 開頭不同 | 重音位置不同，非 ə 問題 | 說明；ə 依 CMU 另讀音決定 |
| 12-17 | up- 全寫成 e̍k | 把 POJ 韻規則套到英語字首，p 被吃掉 | ə 在 p、b 前不弱化；ɪ 用合法韻 |
| 12-17 | 補 -t／-ngk／-kst | 想補回被併掉的音 | 否決：沒人唸；POJ 讀不出來；不寫多子音 |
| 12-17 | 成音節 n 寫 ng／裸子音 n | 部位不同；-nn／-ln 太怪 | 取消，照 CMU 母音＋n |

---

## 六、目前的規則一覽（v6）

- **聲調**：變調逆推（重讀非詞尾 2，次重音 1，不重讀 7；詞尾不變調：重讀 2、次重音 1、不重讀 3；入聲對應 4／8；純子音音節不標調）。日文依東京音高重音。
- **送氣**：英文 p／k 在 s 後以外都送氣；t、ch 只在詞首和重讀音節送氣。日文只在詞首送氣。
- **縮寫**：全大寫 2～6 個字母唸字母名，重音在最後（MCP → em-si-phí）。
- **日文**：假名依 IPA；ん 依後面的音寫 m／n／ng；っ 疊音；長音不標。v6 沒有動日文規則。

### 範例（v6 實際輸出，聲調為變調逆推）
| 原詞 | POJ | 說明 |
|---|---|---|
| acid | é-sit | AE1＋弱化 ɪ＋d；ɪ 用 it |
| acidic | ā-sit-tek | AH0 開頭；重讀 ɪ 兩個子音雙寫 |
| update | a̍p-té-t | ʌp 不被吃掉；長母音＋t 寫 -t |
| think | théng-k | ng + k 補 k |
| band | pén | 鼻音後的 d 不寫 |
| button | pat-tàn | 取消成音節 n |
| melatonin | me-lā-thó͘-lìn | 去鼻化 n→l |
| nation | né-siùⁿ | -tion 寫 iuⁿ |
| medical | met-tī-khò͘ | CMU 另一讀音標 IH0 |
| family | fé-mā-lì | 沒有另一讀音，維持 a |
| world | ū-ó͘-t | 暗 l 併進 o͘ |
| カメラ | khá-mē-là | 日文 |

---

## 七、待釐清的問題

**A. 還沒決定、使用者說要另外做**
1. **ɛ／æ + k／ng 的寫法**。現在 æ+k → ak（back → pa̍k），ɛ+k → ek（check → chhe̍k）；而 POJ 的 ek 唸 [ɪk]，所以 **check 其實會被唸成 chhik**。試過：全寫 a（check → chha̍k）；e ＋裸子音（back → pé-k），後者因 bank、thank 的 ng 會丟、ɛ 與 æ 變成單獨的 e 而否決。尚無定案。

**B. 與 IPA 有衝突、使用者尚未逐條決定**
2. **p、k 在不重讀音節也送氣**（cookie → khú-khì、napkin → nep-khǹg）。IPA 上英語 /p k/ 只在重讀音節詞首送氣；目前只有 t、ch 有弱化規則。
3. **b d g 一律清音化**（bed → pe̍t）。CMU 與 IPA 標的是濁音；目前是使用者 v3 的公理。
4. **θ 詞頭、詞中寫 th（送氣 t）**。IPA 是擦音，韓日寫 s，泰文寫送氣 t。
5. **ɚ ɝ 寫 o͘、r 不寫**：捲舌色彩完全丟掉。
6. **暗 l 寫成母音 o**（film → fí-òm 變成兩個音節）：IPA 的 ɫ 是邊音，CMU 也標 l。
7. **重讀鬆元音後的單一塞音雙寫**（happy → hep-phì、acidic → ā-sit-tek）：IPA 只有一個 p／t。
8. **顎化**：英文不顎化的 /si/（seek）會被 POJ 讀成顎化的 [ɕi]。
9. **ɪ 的新寫法與舊基準**：acid → é-sit 取代使用者原先寫的 é-sek，仍要實際試打後再看。

**C. 資料與標準**
10. **ə 在 e、a、o 拼寫上沒有線索**，目前全寫 a。使用者認為「應該有特殊規則，但我們沒有總覽十幾萬字」，所以選擇保守。要不要再做一次全辭典總覽，看有沒有可抽出的特殊規則？
11. **同拼寫多讀音的標準**（取 CMU 第一個＋對齊變化形）尚未明確定案；使用者提到「不要直接改其他讀音的 POJ，要重新辯證」，個別詞（into、conduct、peanut、tomorrow 等）還沒逐一討論。
12. **合法性稽核（2026-12-17 已重跑）**：CMU 126,052 詞、317,776 個有母音的音節，韻母沒有不在合法表或可唸新韻裡的（0 個）。其中非傳統 POJ、靠「可唸原則」才合法的韻用得最多：en 6,967、et 4,539、ot 3,061、ep 1,823、em 1,701、on 1,740、ain 925。若要全部傳統合法，只能改用 `rime_policy.mode = legal_poj` 另產。尚未檢查「聲母＋韻」的搭配限制。
12a. **連續裸子音的長度**：現在最長 3 個（173 字，如 tests thé-s-t-s、texts the̍k-s-t-s），兩個 1,289 字。每個子音獨立一個位置，不規定要不要合併連字號，使用者自行決定；輸入法端的碼怎麼處理，要試打後再決定。
13. **日文部分沒有重新審視**：本次討論全部是英文，日文規則維持 v4，也沒有重新比對 IPA 衝突。

**D. 使用面**
14. **變調逆推的實證**：不同年齡層、腔調的人看到陌生的外來語 POJ，會不會真的照連讀變調唸？重音前不重讀音節要 7（低）還是 1（中，粵語作法）？
15. **音節上限**：超過 6～7 個音節時口語會吃力，全音譯與台語造詞的切換點怎麼定？
16. **純子音音節在輸入法的碼**：目前 Rime 碼不帶聲調數字（`ke7 s` 這類），實際打字時是否順手，要試打後再決定。
