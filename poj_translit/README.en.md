# International Vocabulary to Pe̍h-ōe-jī (POJ): Transliteration Standard v4

This standard writes new English and Japanese words and technical terms in POJ (Taiwanese Romanization) in a direct and consistent way. Three things anchor it:

- **IPA** is the reference for pronunciation.
- **Intelligibility to native speakers** of the source language is the outside check.
- **POJ** is the writing system.

All rules live in three JSON files and are executed by `poj_translit.py`, so the same word always gives the same result, whoever converts it.

Chinese version: [README.md](README.md)

---

## 1. Vision and goals

### 1.1 Bypass Mandarin and go straight from the source
Today Taiwanese usually takes in new words through a second translation: foreign word → Mandarin transliteration or translation → Taiwanese reading of the Chinese characters. This distorts the sound and cuts the link to the original word. This standard writes words straight from their source pronunciation, so that:

- Taiwanese speakers can say them in POJ and be understood by foreigners.
- New and technical terms get a spelling as soon as they appear.

Chinese characters show neither tone nor syllable boundaries, so it is easy to assume "everyone says it the same way." POJ shows both. Every conversion is also checked against standard IPA, so the pronunciation does not drift with habit.

### 1.2 Do not imitate existing spellings
Existing Taiwanese loanwords come from different eras and follow different rules. There is no consensus yet on how English or Japanese words should be written in Taiwanese. This standard therefore **does not copy existing spellings**. The Ministry of Education loanword list is used only for comparison, not as the answer. Every rule is derived from IPA.

### 1.3 Principle: if it can be pronounced, stay as close to the original as possible
- **Follow the sound, not the letters.** The same letter can sound different depending on stress and on whether it is at the start, middle or end of a word.
- **Avoid Japanese-style rendering.** English stress should not disappear, and no vowel is added after every consonant.
- **Write it if it can be pronounced.** Combinations that traditional POJ lacks but that read correctly with POJ letter values (ep, en, ot, ain…) are used as they are.
- **One spelling, one sound.** For example, th always means the aspirated t, never also English θ.

### 1.4 Two tracks
- **Transliteration track:** proper nouns, chemical and drug names, units, and new technology names are transliterated with this standard.
- **Native coinage track:** abstract concepts and long compounds (more than about 6 syllables when transliterated) are better coined in Taiwanese, or written as letter names (MCP → em-si-phí).

### 1.5 Not mandatory; time decides
This is a recommended standard, not a mandatory one. Existing Taiwanese loanwords can stay as they are, and users can make their own variations. Every rule has a switch, so anyone who disagrees with one point can change that setting alone without reading the whole history. Which spellings survive is left to actual use.

---

## 2. Architecture (IPA → Taiwanese filter → POJ)

```text
[ English word ]──CMU → Wiktionary → espeak──┐   [ Kana ]──Wikipedia Japanese IPA key──┐
                                              ▼                                          ▼
                   1. Anchor IPA: phonemes, stress (English) / pitch accent (Japanese)
                                              │
                                              ▼
                   2. Phonetic filter: aspiration and voicing, reduction, glides, syllables
                                              │
                                              ▼
                   3. POJ spelling: finals (pronounceable rule), bare consonants, sandhi-reversed tones
                                              │
                                              ▼
                   [ POJ spelling + Rime numeric code ]
```

| File | Contents |
|---|---|
| `ipa_to_poj_core_v4.json` | Shared by English and Japanese: IPA → POJ letters, finals (traditional plus new pronounceable ones), repair table, bare-consonant syllables. |
| `eng_to_poj_deterministic_v4.json` | English: ARPAbet → IPA, aspiration, syllabification, stress → tone, switches, test cases. |
| `kana_to_poj_standard_v4.json` | Japanese: kana → IPA, ん / っ / long vowels, pitch accent → tone, test cases. |
| `poj_translit.py` | The converter. It reads every rule from the three JSON files. |

```
python3 poj_translit.py en acid "Lewis' acid"   ← English (needs pip install cmudict)
python3 poj_translit.py en --ipa "/ˈæs.ɪd/"     ← give IPA directly to set the pronunciation yourself
python3 poj_translit.py ja カメラ "す'し"        ← Japanese; ' after the accented kana marks the accent
```

Each output line shows the word, IPA, POJ and the Rime code (o͘→oo, ⁿ→nn, digit = tone; bare-consonant syllables have no digit).

English words not in CMU: a whole word plus a suffix (influence+r) or two whole words (deep+fake) are split; anything else (drug names, coinages) is looked up on Wiktionary first (hand-edited IPA with stress, US preferred, cached in `wiktionary_cache.json`), then on the standard pronunciation tool espeak-ng (`apt install espeak-ng`), instead of guessing pieces. Example: semaglutide → se-mā-klú-tài-t (Wiktionary /ˌsɛməˈɡlutaɪd/). Only when neither is available is the old piece-guessing used.

---

## 3. Core conversion rules

### 3.1 Consonants

**Aspiration and voicing follow the actual sound.**

| Source sound | POJ | Example |
|---|---|---|
| Aspirated [pʰ tʰ kʰ] (English p, k everywhere except after s; t, ch only word-initially or in a stressed syllable; Japanese only word-initially) | ph th kh chh | party → phá-tì, cookie → khú-khì, カメラ → khá-mē-là |
| Unaspirated or devoiced [p t k b̥ d̥ ɡ̊ d̥ʒ̊] (English b d g j are actually devoiced) | p t k ch | book → pu̍k, genomics → chi-nó͘-mek-s |
| Truly voiced [b ɡ] (Japanese voiced consonants) | b g | バッテリー → bat-té-lì |
| [d] (not in Taiwanese) | l | ドーパミン → lo͘-pá-bèng |

- **Unaspirated t and ch:** in unstressed English syllables only t and ch are unaspirated (American t-flapping: party → phá-tì); p and k stay aspirated (cookie → khú-khì). Setting: `options.aspiration` (`always` aspirates every p t k).
- **f and v are written as is**, since most Taiwanese speakers today can say them: physics → fí-jek-s, coffee → khá-fì.
  - z is not added, because POJ j is already pronounced [dz~z]; a separate z would give one sound two spellings.
  - Setting: `options.modern_onsets`.
- **θ (English th):** POJ th means only the aspirated t.
  - At the start or in the middle of a word, θ is approximated as aspirated t and written th (think → théng, method → mé-thek).
  - At the end of a word it is written as a bare s (month → bán-s, health → hé-ò-s). Word-final ð is treated the same way (with → úi-s).
- **Tight clusters:** kl, phl, thl, tl, pl, fl and sl are kept together as in the original (protein → phló͘-thin, free → flí). This is closer to the source than inserting a vowel. Setting: `options.cluster_mode`.
- **Denasalization:** a syllable that starts with m/n/ng and ends in a nasal gets b/l/g instead. Taiwanese has bian but no mian, and mian is easily misread. Examples: man → bén, dementia → tī-bén-sià. Setting: `denasalize_on` in the core file.

### 3.2 Vowels (English)

| IPA | POJ | Example |
|---|---|---|
| æ | e (a before k/ng) | acid → é-sek, happy → hep-phì, bank → páng |
| ɪ (short) | ek / eng when closed (POJ ek/eng are already [ɪk ɪŋ]) | sick → se̍k |
| i (long) | i | sheep → sí-p |
| ʊ | u (uk allowed) | book → pu̍k |
| ɑ ʌ ə | a (American pronunciation) | politics, public, about |
| ɚ ɝ (r-colored) | o͘ | doctor → tak-tò͘, misinformation → mi-s-ēng-fō͘-mé-siùⁿ |
| ɔ oʊ | o͘ | home → hó͘--m̄ |
| eɪ | e; nasalized eⁿ before a nasal | rain → léⁿ |

**Reduction and syllabic nasals:**
- **Reduced ə as [ɪ]:** unstressed ə before an obstruent or after r is read [ɪ]: acid → é-sek, polarization → pho͘-lā-lī-jé-siùⁿ.
- **i + ə merge:** unstressed i + ə forms one syllable: dementia → tī-bén-sià.
- **Syllabic ng:** word-final unstressed -ən / -ɪn becomes a syllabic ng: melatonin → me-lā-thó͘-nǹg, ruin → lú-ǹg.
- **-tion, -sion:** after a palatal the ending is iuⁿ.
  - POJ si is already [ɕi], and i cannot be followed by a syllabic ng, so nasal iuⁿ is the closest spelling.
  - Examples: nation → né-siùⁿ, vision → ví-jiùⁿ.

**Glides:**
- **w after u/ʊ is written:** after u or ʊ before another vowel the w glide is written: Lewis → lú-ùi-s, situation → si-chū-óe-siùⁿ.
- **Break after o͘ and au:** a vowel after o͘ or au starts a new syllable with no glide: retroactively → le-tlō͘-ak-tī-v-lì (retro-actively).
- **j is not written:** the j glide repeats the preceding i, so it is left out: geopolitics → chi-ō͘-phá-lā-tek-s.
- **Separate u before stressed o͘:** w before a stressed o͘ becomes its own u syllable: world → ū-ó͘-t.

### 3.3 Finals: the pronounceable rule

Letters always keep their POJ values: e is [e~ɛ], and o before a final consonant is [ɔ]. If a combination reads correctly, it is written as is:

| Final | Example |
|---|---|
| en, et, em, ep | pen → phén, let → le̍t, step → s-te̍p |
| on, ot | own → ón, thought → tho̍t |
| ain, aim, aun | find → fáin, time → tháim, down → táun |
| um, uin, oen, ie… | room → lúm, win → úin, when → oén |
| Japanese en | センター → sén-tà |

Rewriting happens in only two cases:
1. **It would be misread.** ɛ/æ before k or ng cannot be written ek/eng (bank → páng).
2. **POJ convention.**
   - o͘ before a final consonant is written o, because the two sound the same.
   - o͘ + m is split into o͘ plus a light syllabic m (home → hó͘--m̄, English only).

Setting: `rime_policy.mode` in the core file. `legal_poj` restricts output to traditional POJ finals.

### 3.4 Syllable structure: bare-consonant syllables

POJ finals are only p t k h m n ng. Forcing other consonants into the final gives a spelling that is not POJ, and adding a vowel produces Japanese-style speech (gasu). So **extra consonants are split off with a hyphen and written with no vowel and no tone**, marking a light, attached sound.

| Case | Example |
|---|---|
| Fricative endings | gas → ké-s, match → mé-ch, love → lá-v |
| Final consonant clusters (at most two kept) | texts → the̍k-s, glimpsed → kléng-st |
| Word-initial s clusters | spring → s-pléng, smartphone → s-mat-fon |
| Long vowel or diphthong + stop (keeps the long vowel) | sheep → sí-p, like → lái-k, code → khó͘-t |
| Consonant after a dark l that cannot attach | world → ū-ó͘-t |

- **Short vowels stay checked:** sick → se̍k, let → le̍t.
- **Final z is devoiced to s:** cookies → khú-khì-s.
- **Unreleased stops are dropped:** a stop left after a final consonant is not written: bank → páng.
- Setting: `options.bare_consonants`.

**Dark l** (syllable-final [ɫ]) sounds close to o.
- After a back vowel it merges into o͘ (Google → kú-kò͘).
- After a front vowel it forms its own syllable, written o if a following consonant can attach (film → fí-òm, help → hé-op), otherwise o͘ (health → hé-ò-s).

### 3.5 Syllabification and hyphens

- **Hyphens and spaces:** syllables within a word are joined with `-`; words are separated by spaces.
- **Which syllable a consonant belongs to:**
  1. A consonant before a vowel starts the next syllable, joined into a cluster where possible: replace → li-phlé-s.
  2. A consonant after a vowel closes the syllable if it is a POJ final; otherwise it becomes a bare-consonant syllable.
  3. Word-internal s + l/m/n at the start of an unstressed syllable is split, since it usually spans a morpheme boundary: rigorously → lek-kā-lī-s-lì.
  4. A single stop after a stressed short vowel also closes the previous syllable, but only if neither the vowel nor the consonant changes: happy → hep-phì. City would change (ɪ+t → ek), so it stays sí-tì.
- **Prefix boundaries:** after consonant-final prefixes such as mis-, dis- and un-, the consonant does not move to the next syllable: misinformation → mi-s-ēng-….
- **Acronyms:** all-caps words of 2 to 6 letters are read as letter names with stress on the last letter: MCP → em-si-phí, DNA → ti-en-é.

### 3.6 Sandhi-reversed tones (write the citation tone, read the sandhi tone)

In Taiwanese, every syllable of a multi-syllable word except the last changes tone. The written tone is therefore chosen by the pitch it has **after** sandhi, so that a reader who simply reads the spelling lands the high pitch on the source word's stressed syllable.

| English syllable | Non-final (undergoes sandhi) | Final (no sandhi) |
|---|---|---|
| Primary stress | 2 (high level 44 after sandhi) | 2 (high falling) |
| Secondary stress | 1 (mid level 33 after sandhi) | 1 |
| Unstressed | 7 (low falling 21 after sandhi) | 3 (low) |
| Checked, stressed | 4 (high short after sandhi) | 8 |
| Checked, unstressed | 8 (low short after sandhi) | 4 |
| Bare consonant | no tone | no tone |

| Japanese syllable (Tokyo pitch accent) | Non-final | Final |
|---|---|---|
| Accent nucleus, high | 2 | nucleus 2, high 1 |
| Low | 7 | 3 |
| First-syllable low-rising long syllable | 1 | 2 |
| Checked high / low | 4 / 8 | 8 / 4 |

- **Examples:** acid → é-sek (high-low, stress first), banana → pā-né-nà.
- **Default Japanese accent:** katakana words without a marked accent take it on the third mora from the end; hiragana and kanji words default to flat (heiban). Mark the accent with ' or give IPA for accuracy.
- **Settings:** English `options.tone_scheme` (`sandhi` / `sebastian` / `v3`); Japanese `options.tone_scheme` (`sandhi` / `citation`).

### 3.7 Japanese

Kana → IPA follows Wikipedia's Help:IPA/Japanese: し ɕi, ち tɕi, つ tsɯ, ふ ɸɯ, ひ çi, に ɲi, the ら row ɾ.

- **ん** follows its actual sound: m before p/b/m, n before t/d/n/r and before じ/ず (after ん these are the affricates [dʑ dz]: オレンジ ō͘-lén-jì), ng elsewhere.
- **っ** is a real geminate: written -k/-p/-t according to the next consonant, and -h only before a vowel or at the end of a word.
- **えい, おう** are long vowels as in Tokyo speech: せい → se.

---

## 4. Worked examples

All outputs below come from the converter (sandhi-reversed tones).

### A. Japanese

| Word | IPA | POJ | Notes |
|---|---|---|---|
| カメラ | kʰaꜜ.me.ɾa | khá-mē-là | Initial k aspirated; accent on the first mora → 2, then low |
| アニメ | aꜜ.ɲi.me | á-nī-mè | Japanese IPA has no glottal stop, so no final -h |
| ワクチン | wa.kɯꜜ.tɕiɴ | ōa-kú-chèng | Final ん [ɴ] → ng |
| バッテリー | bat.teꜜ.ɾiː | bat-té-lì | っ is a geminate t → -t; ば is voiced b |
| センター | seꜜn.taː | sén-tà | ん before t is [n]; en per the pronounceable rule |

### B. Technology and business

| Word | IPA (American) | POJ | Notes |
|---|---|---|---|
| podcast | ˈpʰɔd.ˌkʰæst | phot-khe-st | Final -st as a bare consonant, not -suh |
| blockchain | ˈblɑk.ˈtʃeɪn | plak-chhéⁿ | eɪ before a nasal is nasalized |
| smartphone | ˈsmɑɹt.ˌfoʊn | s-mat-fon | Initial s split off; f written as is |
| omnichannel | ˈɑm.ni.ˌtʃæ.nəl | ám-nī-chhe-nò͘ | Dark l merges into o͘ |
| transaction | tʰɹæn.ˈzæk.ʃən | thlēn-jak-siùⁿ | æn → en; æk → ak; -tion → siuⁿ |
| algorithm | ˈæl.ɡə.ˌɹɪ.ðəm | é-ō͘-kā-li-làm | Dark l after a front vowel forms its own syllable |
| MCP | ɛm+si+ˈpʰi | em-si-phí | Acronym read as letter names, stress on the last |

### C. Medicine

| Word | IPA (American) | POJ | Notes |
|---|---|---|---|
| melatonin | ˌmɛ.lə.ˈtʰoʊ.nɪn | me-lā-thó͘-nǹg | Final unstressed -ɪn → syllabic ng |
| dementia | dɪ.ˈmɛn.ʃə | tī-bén-sià | Denasalization m→b; i+ə merge |
| placebo | pʰlə.ˈsi.boʊ | phlā-sí-pò͘ | Cluster phl kept; l not dropped |
| semaglutide | ˌsɛ.mə.ˈɡlu.taɪd | se-mā-klú-tài-t | Not in CMU, pronunciation from Wiktionary; diphthong + stop: long vowel plus bare -t |
| immunotherapy | ˌɪ.mju.noʊ.ˈθɛ.ɹɪ.pi | i-miū-nō͘-thé-lī-phì | θ inside the word → th (aspirated t) |
| pandemic | pʰæn.ˈdɛ.mɪk | phēn-té-mek | ɪk → ek |
| genomics | ˌdʒi.ˈnoʊ.mɪks | chi-nó͘-mek-s | Final s split off |
| microbiome | ˈmaɪ.ˌkɹoʊ.ˌbaɪ.ˌoʊm | mái-khlo͘-pai-o͘--m̄ | o͘ + m split into a light m |

### D. Edge cases

| Phenomenon | Word | POJ | Notes |
|---|---|---|---|
| Stress shift | photograph / photography | fó͘-tā-kle-f / fā-thá-klī-fì | Derived words shift stress; look up IPA each time |
| Reduced ə | banana | pā-né-nà | Stressed syllable high, reduced syllables low |
| Long vs short vowel | sheep / ship | sí-p / se̍k | Long vowel is written vowel + bare p; short vowel is a checked syllable |
| Morpheme boundary | retroactively | le-tlō͘-ak-tī-v-lì | retro-actively split; no w glide |
| Final θ | month / health | bán-s / hé-ò-s | th means only aspirated t, so final θ is written s |

---

## 5. Checks

- **Pronounceability:** all 117,493 words of the CMU dictionary were converted. Apart from 8 interjections without vowels (hmm, shh…), every syllable with a vowel uses either a traditional POJ final or one of the new pronounceable finals listed in section 3.3.
- **Collisions:** some codes are still shared among the 20,000 most common words. Most come from distinctions POJ cannot make (l/r, several a-type vowels) and cluster in short basic words, which already have Taiwanese equivalents and need no transliteration.
- **Comparison with the Ministry of Education loanword list** (169 Japanese entries, reference only): 26% identical ignoring tone. Nearly all differences are deliberate. The ministry adds a final -h and writes medial aspiration, which have no basis in Japanese IPA, and its tones follow Taiwanese habits, not Japanese pitch.

## 6. Open questions

- **Testing sandhi in practice:** when speakers of different ages and accents read an unfamiliar POJ loanword, do they actually apply tone sandhi? Real tests are needed to calibrate the sandhi-reversed tones.
- **Palatalization:** POJ si and chi palatalize automatically. English non-palatal /si/ (seek) currently accepts the palatal reading; should it be marked?
- **Syllable limit:** speech gets hard beyond 6–7 syllables. Where should the switch from full transliteration to native coinage be?
- **Multiple source languages:** when English, German and Japanese pronounce a concept differently, which one should be the reference?
- **Other languages:** the core is IPA, so German, French, Spanish and Swedish can be entered with `--ipa`. A "general IPA" mode for their unaspirated p/t/k could be added later.
- **Input method:** the standard already powers a Rime English → POJ reverse lookup (30,000 common words): type ` plus an English word to see its POJ.
