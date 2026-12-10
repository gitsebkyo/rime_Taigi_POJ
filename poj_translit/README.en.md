# Writing English and Japanese Words in POJ — Standard v4

A rule set for spelling new English and Japanese words, especially technical terms, in Pe̍h-ōe-jī (POJ), the romanization of Taiwanese.

- **Pronunciation** comes from IPA.
- **Success** means a native speaker of the source language understands the result.
- **Spelling** is POJ.

The rules live in three JSON files and are applied by `poj_translit.py`. The same word always gives the same spelling.

中文版：[README.md](README.md)

---

## 1. Goals

### 1.1 Skip the detour through Mandarin
Taiwanese currently borrows new words the long way round: the foreign word translated to Mandarin first, then make the Chinese characters read in Taiwanese. The sound gets lost, and so does the link to the original. 

This standard goes straight from the source pronunciation, so that:

- Taiwanese speakers can say the word in POJ and be understood by foreigners.
- A new or technical term has a spelling the moment it appears.

Chinese characters hide tone and syllable boundaries, everyone says a word the same way is purely an assumption.
POJ shows both, and every spelling is checked against IPA, so pronunciation doesn't drift.

### 1.2 Don't copy existing spellings
Taiwanese loanwords come from different eras and follow no single system, and there is no agreed way to write English or Japanese words. So this standard **does not copy existing spellings**. The Ministry of Education loanword list is a point of comparison, not an answer key. Every rule comes from IPA.

### 1.3 Stay as close to the source as Taiwanese allows
- **Sound, not letters.** A letter's sound depends on stress and on where it sits in the word.
- **No Japanese-style adaptation.** Keep the English stress. Don't add a vowel after every consonant.
- **If it reads right, write it.** Rimes that traditional POJ lacks but that read correctly with POJ letters (ep, en, ot, ain…) are allowed.
- **One spelling, one sound.** POJ "th" is always an aspirated t. It never stands for English θ.

### 1.4 Two tracks
- **Transliterate** proper nouns, chemical and drug names, units and new technology.
- **Coin a Taiwanese word** for abstract ideas and long compounds (over about 6 syllables), or spell out an acronym (MCP → em-si-phí).

### 1.5 A recommendation, not a rule
Nothing here is mandatory. Existing loanwords stay as they are, and anyone can adapt the spellings. Every rule has a switch: if you disagree with one point, change that setting and leave the rest. Usage will decide which spellings last.

---

## 2. How it works

```text
[ English word ]──CMU → Wiktionary → espeak──┐   [ Kana ]──Wikipedia Japanese IPA key──┐
                                              ▼                                          ▼
                   1. IPA: sounds, plus stress (English) or pitch accent (Japanese)
                                              │
                                              ▼
                   2. Phonetic detail: aspiration, voicing, reduced vowels, glides, syllables
                                              │
                                              ▼
                   3. POJ: rimes, bare consonants, tones
                                              │
                                              ▼
                   [ POJ spelling + Rime input code ]
```

| File | What it holds |
|---|---|
| `ipa_to_poj_core_v4.json` | Shared by both languages: IPA → POJ letters, rimes, repairs, bare consonants. |
| `eng_to_poj_deterministic_v4.json` | English: ARPAbet → IPA, aspiration, syllables, stress → tone, settings, test cases. |
| `kana_to_poj_standard_v4.json` | Japanese: kana → IPA, ん, っ, long vowels, pitch accent → tone, test cases. |
| `poj_translit.py` | The converter. All rules are read from the JSON files. |

```
python3 poj_translit.py en acid "Lewis' acid"   ← English (needs: pip install cmudict)
python3 poj_translit.py en --ipa "/ˈæs.ɪd/"     ← supply your own IPA
python3 poj_translit.py ja カメラ "す'し"        ← Japanese; put ' after the accented kana
```

Each line of output gives the word, its IPA, the POJ, and the Rime code (o͘ → oo, ⁿ → nn, the digit is the tone; bare consonants have no digit).

**Words not in the CMU dictionary** are handled in this order:
1. Split into whole dictionary words: a word plus a suffix (influence + r) or two words (deep + fake).
2. Otherwise, look up the IPA on Wiktionary. It is hand-edited and marks stress; the US form is preferred. Results are cached in `wiktionary_cache.json`.
3. Otherwise, use espeak-ng (`apt install espeak-ng`).

Example: semaglutide → se-mā-klú-tài-t (Wiktionary /ˌsɛməˈɡlutaɪd/). The old method of guessing word pieces is used only if neither source is available.

---

## 3. Rules

### 3.1 Consonants

**Aspiration and voicing follow the real sound.**

| Source sound | POJ | Example |
|---|---|---|
| Aspirated [pʰ tʰ kʰ] | ph th kh chh | party → phá-tì, cookie → khú-khì, カメラ → khá-mē-là |
| Unaspirated or devoiced [p t k b̥ d̥ ɡ̊ d̥ʒ̊] | p t k ch | book → pu̍k, genomics → chi-nó͘-mek-s |
| Fully voiced [b ɡ] (Japanese) | b g | バッテリー → bat-té-lì |
| [d] (Taiwanese has none) | l | ドーパミン → lo͘-pá-bèng |

- **When English stops are aspirated:**
  - p and k: always, except after s.
  - t and ch: only at the start of a word or in a stressed syllable. Elsewhere they are unaspirated, as in American flapping (party → phá-tì).
  - Setting: `options.aspiration` (`always` aspirates every p, t and k).
- **English b, d, g and j** are really devoiced, so they are written p, t, k and ch.
- **Japanese** stops are aspirated only at the start of a word.
- **f and v are kept**, since most Taiwanese speakers can say them today: physics → fí-jek-s, coffee → khá-fì.
  - There is no z: POJ j already covers [dz~z], and a z would give one sound two spellings.
  - Setting: `options.modern_onsets`.
- **θ (English th):**
  - At the start or in the middle of a word, θ sounds closest to aspirated t, so it is written th: think → théng, method → mé-thek.
  - At the end of a word it is a bare s: month → bán-s, health → hé-ò-s. Final ð works the same way: with → úi-s.
- **Clusters** such as kl, phl, thl, tl, pl, fl and sl stay together, which is closer to the source than adding a vowel: protein → phló͘-thin, free → flí. Setting: `options.cluster_mode`.
- **Denasalization:** if a syllable starts with m, n or ng and ends in a nasal, the first consonant becomes b, l or g. Taiwanese has *bian* but no *mian*, and readers would stumble over *mian*. Examples: man → bén, dementia → tī-bén-sià. Setting: `denasalize_on` in the core file.

### 3.2 English vowels

| IPA | POJ | Example |
|---|---|---|
| æ | e (a before k or ng) | acid → é-sek, happy → hep-phì, bank → páng |
| ɪ (short) | ek / eng in a closed syllable (POJ already reads these as [ɪk ɪŋ]) | sick → se̍k |
| i (long) | i | sheep → sí-p |
| ʊ | u (uk is allowed) | book → pu̍k |
| ɑ ʌ ə | a (American) | politics, public, about |
| ɚ ɝ | o͘ | doctor → tak-tò͘, misinformation → mi-s-ēng-fō͘-mé-siùⁿ |
| ɔ oʊ | o͘ | home → hó͘--m̄ |
| eɪ | e; eⁿ before a nasal | rain → léⁿ |

**Reduced vowels and syllabic nasals**
- Unstressed ə sounds like [ɪ] before an obstruent and after r: acid → é-sek, polarization → pho͘-lā-lī-jé-siùⁿ.
- Unstressed i + ə merge into one syllable: dementia → tī-bén-sià.
- Unstressed -ən or -ɪn at the end of a word becomes syllabic ng: melatonin → me-lā-thó͘-nǹg, ruin → lú-ǹg.
- After a palatal (-tion, -sion) the ending is iuⁿ: nation → né-siùⁿ, vision → ví-jiùⁿ. POJ si is already [ɕi], and i can't be followed by syllabic ng, so nasal iuⁿ is the closest fit.

**Glides**
- A w glide after u or ʊ is written: Lewis → lú-ùi-s, situation → si-chū-óe-siùⁿ.
- After o͘ or au, a following vowel starts a new syllable with no glide: retroactively → le-tlō͘-ak-tī-v-lì (retro-actively).
- A j glide is not written, because it only echoes the i before it: geopolitics → chi-ō͘-phá-lā-tek-s.
- w before a stressed o͘ becomes a syllable of its own: world → ū-ó͘-t.

### 3.3 Rimes: if it reads right, write it

Letters keep their POJ values: e is [e~ɛ], and o before a final consonant is [ɔ]. Any rime that reads correctly is allowed:

| Rime | Example |
|---|---|
| en, et, em, ep | pen → phén, let → le̍t, step → s-te̍p |
| on, ot | own → ón, thought → tho̍t |
| ain, aim, aun | find → fáin, time → tháim, down → táun |
| um, uin, oen, ie… | room → lúm, win → úin, when → oén |
| Japanese en | センター → sén-tà |

Only two cases are respelled:
1. **It would be misread.** ɛ or æ before k or ng can't be written ek or eng, because POJ reads those as [ɪk ɪŋ]: bank → páng.
2. **POJ convention.** o͘ before a final consonant is written o, since they sound the same. o͘ + m becomes o͘ plus a light syllabic m: home → hó͘--m̄ (English only).

Setting: `rime_policy.mode` in the core file. `legal_poj` allows only traditional POJ rimes.

### 3.4 Bare consonants

A POJ syllable can only end in p, t, k, h, m, n or ng. Any other final consonant would make an invalid spelling, and adding a vowel sounds Japanese (gasu). So **extra consonants go after a hyphen, with no vowel and no tone**. They mark a light sound attached to the syllable before.

| Case | Example |
|---|---|
| Final fricatives | gas → ké-s, match → mé-ch, love → lá-v |
| Final clusters (two consonants at most) | texts → the̍k-s, glimpsed → kléng-st |
| s at the start of a cluster | spring → s-pléng, smartphone → s-mat-fon |
| Long vowel or diphthong + stop | sheep → sí-p, like → lái-k, code → khó͘-t |
| A consonant that can't follow a dark l | world → ū-ó͘-t |

- Short vowels + stop stay ordinary checked syllables: sick → se̍k, let → le̍t.
- Final z is devoiced to s: cookies → khú-khì-s.
- A stop left unreleased after another final consonant is dropped: bank → páng.
- Setting: `options.bare_consonants`.

**Dark l** (the [ɫ] at the end of a syllable) sounds like o.
- After a back vowel it merges into o͘: Google → kú-kò͘.
- After a front vowel it forms its own syllable. That syllable is o if the next consonant can close it (film → fí-òm, help → hé-op), and o͘ otherwise (health → hé-ò-s).

### 3.5 Syllables and hyphens

- Syllables in a word are joined with `-`. Words are separated by spaces.
- **Where a consonant goes:**
  1. Before a vowel, it starts the next syllable, forming a cluster where it can: replace → li-phlé-s.
  2. After a vowel, it ends the syllable if POJ allows it there. If not, it becomes a bare consonant.
  3. Inside a word, s + l, m or n at the start of an unstressed syllable is split, since it usually crosses a morpheme boundary: rigorously → lek-kā-lī-s-lì.
  4. After a stressed short vowel, a single stop also closes that syllable, as long as neither sound changes: happy → hep-phì. In city it would change the sound (ɪt would become ek), so city stays sí-tì.
- **Prefixes** ending in a consonant (mis-, dis-, un-) keep that consonant: misinformation → mi-s-ēng-…
- **Acronyms** in capitals (2 to 6 letters) are read as letter names, stressed on the last one: MCP → em-si-phí, DNA → ti-en-é.

### 3.6 Tones: write for the sandhi

In a Taiwanese word, every syllable except the last changes tone (tone sandhi). So each tone is chosen by how it sounds **after** sandhi. Read as written, the high pitch then falls on the stressed syllable of the source word.

| English syllable | Not final (changes tone) | Final (keeps its tone) |
|---|---|---|
| Primary stress | 2 (sounds high, 44) | 2 (high falling) |
| Secondary stress | 1 (sounds mid, 33) | 1 |
| Unstressed | 7 (sounds low, 21) | 3 (low) |
| Checked, stressed | 4 (sounds high and short) | 8 |
| Checked, unstressed | 8 (sounds low and short) | 4 |
| Bare consonant | none | none |

| Japanese syllable (Tokyo pitch accent) | Not final | Final |
|---|---|---|
| Accented or high | 2 | accented 2, high 1 |
| Low | 7 | 3 |
| Long first syllable rising from low | 1 | 2 |
| Checked, high / low | 4 / 8 | 8 / 4 |

- Examples: acid → é-sek (stress first: high, then low), banana → pā-né-nà.
- If no accent is marked, katakana words are accented on the third mora from the end, and hiragana and kanji words are flat (heiban). Mark the accent with ' or give IPA to be exact.
- Settings: English `options.tone_scheme` (`sandhi`, `sebastian` or `v3`); Japanese `options.tone_scheme` (`sandhi` or `citation`).

### 3.7 Japanese

Kana are converted with Wikipedia's Help:IPA/Japanese: し ɕi, ち tɕi, つ tsɯ, ふ ɸɯ, ひ çi, に ɲi, ら-row ɾ.

- **ん** follows its real sound: m before p, b, m; n before t, d, n, r, and before じ/ず (which become [dʑ dz] after ん: オレンジ → ō͘-lén-jì); ng everywhere else.
- **っ** doubles the next consonant, so it is written -k, -p or -t to match. It is -h only before a vowel or at the end of a word.
- **えい and おう** are long vowels, as in Tokyo speech: せい → se.

---

## 4. Examples

Every example is real converter output, with sandhi-based tones.

### A. Japanese

| Word | IPA | POJ | Notes |
|---|---|---|---|
| カメラ | kʰaꜜ.me.ɾa | khá-mē-là | Initial k is aspirated; the accent on the first mora gives 2, then low |
| アニメ | aꜜ.ɲi.me | á-nī-mè | No glottal stop in Japanese, so no final -h |
| ワクチン | wa.kɯꜜ.tɕiɴ | ōa-kú-chèng | Final ん [ɴ] → ng |
| バッテリー | bat.teꜜ.ɾiː | bat-té-lì | っ doubles t → -t; ば is a voiced b |
| センター | seꜜn.taː | sén-tà | ん before t is [n], and en reads correctly |

### B. Technology and business

| Word | IPA (US) | POJ | Notes |
|---|---|---|---|
| podcast | ˈpʰɔd.ˌkʰæst | phot-khe-st | Final -st is a bare consonant, not -suh |
| blockchain | ˈblɑk.ˈtʃeɪn | plak-chhéⁿ | eɪ before a nasal → eⁿ |
| smartphone | ˈsmɑɹt.ˌfoʊn | s-mat-fon | Initial s split off; f kept |
| omnichannel | ˈɑm.ni.ˌtʃæ.nəl | ám-nī-chhe-nò͘ | Dark l merges into o͘ |
| transaction | tʰɹæn.ˈzæk.ʃən | thlēn-jak-siùⁿ | æn → en; æk → ak; -tion → siuⁿ |
| algorithm | ˈæl.ɡə.ˌɹɪ.ðəm | é-ō͘-kā-li-làm | Dark l after a front vowel is its own syllable |
| MCP | ɛm+si+ˈpʰi | em-si-phí | Letter names, stress on the last |

### C. Medicine

| Word | IPA (US) | POJ | Notes |
|---|---|---|---|
| melatonin | ˌmɛ.lə.ˈtʰoʊ.nɪn | me-lā-thó͘-nǹg | Final unstressed -ɪn → syllabic ng |
| dementia | dɪ.ˈmɛn.ʃə | tī-bén-sià | m → b (denasalization); i + ə merge |
| placebo | pʰlə.ˈsi.boʊ | phlā-sí-pò͘ | Cluster phl kept; the l is not dropped |
| semaglutide | ˌsɛ.mə.ˈɡlu.taɪd | se-mā-klú-tài-t | IPA from Wiktionary (not in CMU); diphthong + stop → bare -t |
| immunotherapy | ˌɪ.mju.noʊ.ˈθɛ.ɹɪ.pi | i-miū-nō͘-thé-lī-phì | θ inside a word → th |
| pandemic | pʰæn.ˈdɛ.mɪk | phēn-té-mek | ɪk → ek |
| genomics | ˌdʒi.ˈnoʊ.mɪks | chi-nó͘-mek-s | Final s is a bare consonant |
| microbiome | ˈmaɪ.ˌkɹoʊ.ˌbaɪ.ˌoʊm | mái-khlo͘-pai-o͘--m̄ | o͘ + m → o͘ plus a light m |

### D. Hard cases

| Case | Word | POJ | Notes |
|---|---|---|---|
| Stress shift | photograph / photography | fó͘-tā-kle-f / fā-thá-klī-fì | Related words have different stress, so each is looked up |
| Reduced ə | banana | pā-né-nà | Stressed syllable high, reduced ones low |
| Long vs short vowel | sheep / ship | sí-p / se̍k | Long: vowel + bare p. Short: checked syllable |
| Morpheme boundary | retroactively | le-tlō͘-ak-tī-v-lì | Split as retro-actively, with no w glide |
| Final θ | month / health | bán-s / hé-ò-s | th is only aspirated t, so final θ is s |

---

## 5. Test results

- **Every word is pronounceable.** All 117,493 words in the CMU dictionary were converted. Apart from 8 interjections with no vowel (hmm, shh…), every syllable uses a traditional POJ rime or one of the new rimes in section 3.3.
- **Some words share a code.** Among the 20,000 most common words, some still get the same spelling. Most of these come from sounds POJ doesn't distinguish (l and r, several a-like vowels). They are mostly short everyday words, which already have Taiwanese equivalents and don't need transliterating.
- **Ministry of Education list** (169 Japanese loanwords, for reference only): 26% match if tones are ignored. Almost every difference is deliberate. The ministry adds a final -h and aspirates consonants mid-word, neither of which Japanese IPA supports. Its tones follow Taiwanese habit rather than Japanese pitch.

## 6. Open questions

- **Do readers really apply sandhi?** We need to test whether speakers of different ages and accents use tone sandhi on unfamiliar loanwords, and tune the tones to match.
- **Palatalization:** POJ si and chi are always palatalized. For now, English /si/ (seek) is allowed to sound palatal. Should it be marked?
- **Length:** words past 6 or 7 syllables are hard to say. Where should transliteration give way to a coined word?
- **Several source languages:** if English, German and Japanese pronounce a term differently, which one wins?
- **Other languages:** because the core works on IPA, German, French, Spanish or Swedish can be entered with `--ipa`. A general IPA mode for their unaspirated p, t, k could come later.
- **Typing:** the rules already drive a Rime English → POJ reverse lookup of 30,000 common words. Type ` and an English word to see its POJ.
