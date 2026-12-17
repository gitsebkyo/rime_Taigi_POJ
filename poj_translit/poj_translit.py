#!/usr/bin/env python3
"""英文、日文 → IPA → 白話字（POJ）。規則全部讀自同資料夾的三個 JSON。

用法：
  python3 poj_translit.py ja カメラ "めんえき グロブリン"      假名（可加 ' 標重音：カ'メラ）
  python3 poj_translit.py ja --ipa "kaꜜmeɾa"                 直接給日語 IPA
  python3 poj_translit.py en Google eigenvalue              英文（需 pip install cmudict）
  python3 poj_translit.py en --ipa "ˈæs.ɪd"                 直接給英語 IPA
每行輸出：原詞、IPA、POJ、Rime 數字碼
"""
import json, os, re, sys, unicodedata as ud

HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    return json.load(open(os.path.join(HERE, name), encoding='utf-8'))

VOWELS = set('aɑæʌəɐɝɚɜeɛiɪoɔuʊɯ')
DIACRITIC = {'̥', '̊', 'ʰ', '̃'}

def checked(base):
    return bool(re.search(r'([ptk]|(?<![mng])h)$', base))   # nh（month bānh）不算入聲

# ================================================================ 共用核心
class Core:
    def __init__(self):
        self.R = load('ipa_to_poj_core_v6.json')
        self.legal = set(self.R['legal_finals'])
        self.legal_poj = set(self.legal)          # 傳統 POJ 的韻
        self.ov = {}
        P = self.R.get('rime_policy', {})
        if P.get('mode') == 'pronounceable':
            # 可唸原則：唸得出來、字母照 POJ 原本的音值就能寫，不因為台語以前沒有而改寫（ep、en、ot…）
            self.legal |= set(P['extra_finals'])
            self.R['rime_repair'] = dict(self.R['rime_repair'], **P.get('repair_override', {}))
            for v, cs in P.get('drop_overrides', {}).items():      # æ+p/m 不必再退回 a：map → bep（ek/eng 會讀錯，所以 k/ng 照舊）
                self.R['vowel_coda_overrides'][v] = {k: x for k, x in self.R['vowel_coda_overrides'][v].items() if k not in cs}
        self.pal = set(self.R['epenthesis']['palatals'])
        self.warn = []

    # ---------- IPA 字串 → 音段
    def tokenize(self, ipa, diphthongs=(), no_ts=False):
        s = ud.normalize('NFD', ipa).replace('g', 'ɡ').replace("'", 'ˈ').replace('ˑ', '')
        s = s.replace('͡', '').replace('͜', '')          # t͡ʃ → tʃ
        multi = set(list(self.R['onsets']) + list(self.R['codas']) + list(diphthongs) + ['tʃ', 'dʒ', 'tɕ', 'dʑ', 'ts', 'dz'])
        if no_ts:
            multi -= {'ts', 'dz', 'tsʰ'}
        multi = sorted({ud.normalize('NFD', m) for m in multi if len(ud.normalize('NFD', m)) > 1}, key=len, reverse=True)
        segs, i = [], 0
        while i < len(s):
            c = s[i]
            if c in 'ˈˌꜜ.ː/[]':
                segs.append({'mark': c}); i += 1; continue
            tok = next((m for m in multi if s.startswith(m, i)), c)
            if no_ts and tok == 't' and s.startswith('ts', i) and (i + 2 < len(s) and s[i + 2] in VOWELS or i == 0 or s[i - 1] in 'ˈˌ'):
                tok = 'ts'     # 英文只有在母音前的 ts 才是塞擦音（pizza），texts 的 ts 是兩個音
            i += len(tok)
            while i < len(s) and s[i] in DIACRITIC:
                tok += s[i]; i += 1
            base = ud.normalize('NFC', tok)
            segs.append({'p': base, 'v': base[0] in VOWELS})
        return segs

    # ---------- 分音節
    def syllabify(self, segs, legal_onset, coda_only=()):
        items, pend = [], None
        for g in segs:
            if 'mark' in g:
                m = g['mark']
                if m in 'ˈˌ':
                    pend = '1' if m == 'ˈ' else '2'; items.append({'brk': True})
                elif m == '.':
                    items.append({'brk': True})
                elif m == 'ː':
                    for x in reversed(items):
                        if x.get('v'): x['long'] = True; break
                elif m == 'ꜜ':
                    items.append({'acc': True})
                continue
            g = dict(g)
            if g['v']:
                g['stress'] = pend or '0'; pend = None
            items.append(g)
        S, cons, brk_at = [], [], None
        for x in items:
            if x.get('brk'):
                brk_at = len(cons); continue
            if x.get('acc'):
                if S: S[-1]['acc_marks'].append(len(cons))
                continue
            if x['v']:
                if not S:
                    on = cons
                else:
                    if brk_at is not None:
                        k = brk_at
                    elif len(cons) == 1 and cons[0]['p'] not in coda_only:
                        k = 0                                   # R1
                    else:
                        k = len(cons)
                        for j in range(len(cons)):
                            sub = [c['p'] for c in cons[j:]]
                            if legal_onset(sub, x['p']) and not any(c in coda_only for c in sub):
                                k = j; break
                    S[-1]['coda'] += cons[:k]; on = cons[k:]
                S.append({'on': on, 'nuc': [x], 'coda': [], 'stress': x['stress'], 'acc_marks': []})
                cons, brk_at = [], None
            else:
                cons.append(x)
        if not S:
            raise ValueError('沒有母音')
        S[-1]['coda'] += cons
        return S

    # ---------- C5 母音連續
    def merge_falling(self, S):
        out = []
        for s in S:
            if out and not s['on'] and not out[-1]['coda'] and len(out[-1]['nuc']) == 1:
                p = out[-1]
                a, b = self.vowel(p['nuc'][0]['p']), self.vowel(s['nuc'][0]['p'])
                if a and b in ('i', 'u') and not p['nuc'][0].get('long') and (a + b) in self.legal:
                    p['nuc'].append(s['nuc'][0]); p['coda'] = s['coda']
                    p['acc_marks'] += s['acc_marks']; p['merged_stress'] = s['stress']
                    continue
            out.append(s)
        return out

    def vowel(self, p):
        return self.R['vowels'].get(p)

    def onset(self, p):
        r = self.ov.get(p) or self.R['onsets'].get(p)     # ov：英文的現代擴充聲母（f/v/z）
        if r is None:
            raise ValueError('核心表沒有這個子音：' + p)
        if '·' in r:
            a, g = r.split('·'); return a, g
        return r, ''

    def epenthetic(self, p):
        on, glide = self.onset(p)
        E = self.R['epenthesis']
        return on + (E['after_palatal'] if (p in self.pal or glide == 'i') else E['vowel'])

    @staticmethod
    def add_glide(glide, v):
        if glide == 'i':
            v = v if v.startswith('i') else 'i' + v
            return v.replace('io͘', 'io')
        if glide == 'w':
            if v in ('a', 'e', 'ai'): return 'o' + v
            if v == 'i': return 'ui'
            if v.startswith(('o', 'u')): return v
            return 'o' + v
        return v

    def repair(self, rime):
        if rime in self.legal:
            return rime
        r = self.R['rime_repair'].get(rime)
        if r:
            return r
        self.warn.append(rime)
        return rime

    def bare(self, cons, pre=()):
        """純子音音節：多出來的子音不補母音，直接寫子音（gas kē-s、spring s-plēng），最多兩個子音。"""
        B = self.R['epenthesis']['bare_letters']
        out = list(pre)
        for c in cons:
            l = B.get(c)
            if l is None:
                l = self.onset(c)[0]
            if l and (not out or out[-1] != l):
                out.append(l)
        return out      # v6.3：每個裸子音單獨一個位置，用連字號隔開（-s-t-s），不再限制兩個

    def map_syllable(self, s, tight=None, geminate_next=None, bare=False, o_m=False):
        """一個 IPA 音節 → [(POJ 音節, 'main'/'ep'/'bare')]"""
        R = self.R
        out = []
        on = [c['p'] for c in s['on']]
        glide = ''
        if on and on[-1] in ('j', 'w', 'ɰ'):
            glide = 'i' if on[-1] == 'j' else 'w'; on = on[:-1]
        onset, extra = '', []
        if len(on) >= 2 and tight and ''.join(on[-2:]) in tight:
            onset = tight[''.join(on[-2:])]; extra = on[:-2]
        elif on:
            onset, g2 = self.onset(on[-1]); extra = on[:-1]
            if g2: glide = g2
        if bare and extra:
            out.extend((l, 'bare') for l in self.bare(extra))
        else:
            for c in extra:
                out.append((self.epenthetic(c), 'ep'))
        vs = [self.vowel(n['p']) for n in s['nuc']]
        if None in vs:
            raise ValueError('核心表沒有這個母音：' + s['nuc'][0]['p'])
        pieces = ''.join(vs).split('.')
        base_v, tails = pieces[0], pieces[1:]
        coda, rest, rest_o = '', [], []
        cd = [c['p'] for c in s['coda']]
        if cd:
            c0 = cd[0]
            if geminate_next and len(cd) == 1 and c0 == geminate_next and c0 in R['geminate_codas']:
                coda = R['geminate_codas'][c0]
            elif c0 in R['codas']:
                coda = R['codas'][c0]; rest = cd[1:]
            elif c0 in R['coda_drop']:
                cd = cd[1:]
                if cd and cd[0] in R['codas']:
                    coda = R['codas'][cd[0]]; cd = cd[1:]
                rest = cd
            elif c0 in R['coda_vocalize']:
                # B：暗 l 是母音性的 [ɫ]≈o。後元音後併進母音（Google kú-kò͘、world → ó͘），
                # 前元音後自成一個 o 音節，後面的子音能當 o 的韻尾就收（film hi-om、help he-op）
                m = R['coda_vocalize'][c0]
                ipav = s['nuc'][-1]['p']
                new = m.get(ipav)
                if new is not None and not tails:
                    rep = self.vowel(ipav).split('.')[-1]
                    pre = base_v[:len(base_v) - len(rep)] if base_v.endswith(rep) else ''
                    parts = (pre + new).split('.')
                    base_v, tails = parts[0], parts[1:]
                after = [c for c in cd[1:] if c not in R['coda_h']]   # l 後的 th 不發（health he-o͘）
                if after and tails:
                    c = R['codas'].get(after[0])
                    if c and (tails[-1] + c) in self.legal:
                        tails[-1] += c; after = after[1:]
                rest_o = after
                if tails and tails[-1] == 'o' and not after:
                    tails[-1] = 'o͘'       # 單獨的 l 音節寫 o͘（health he-o͘），後面有韻尾才寫 o（film hi-om）
            elif c0 in R['coda_h']:
                coda = 'h'; rest = cd[1:]          # 字尾 th → 氣音 h（month bānh）
            else:
                rest = cd
        if rest and coda in ('m', 'n', 'ng') and rest[0] in R['coda_h']:
            coda += 'h'; rest = rest[1:]
        if rest_o and all(c in R['coda_h'] for c in rest_o):
            rest_o = []                               # health → he-o͘
        # 介音：w + o͘ 時 w 自成一個 u 音節（world u-ó͘-to）
        if glide == 'w' and base_v.startswith('o͘') and not onset and s.get('stress', '0') != '0':
            out.append(('u', 'ep')); v = base_v
        else:
            v = self.add_glide(glide, base_v)
        # 母音＋韻尾的特別對應（照 IPA 母音選最接近的合法韻：ɪ+塞音 → ek…）
        had_coda = bool(coda); ocoda = coda
        pend = ''          # 長母音接塞音：塞音獨立成純子音音節（sheep sī-p）
        ov = R['vowel_coda_overrides'].get(s['nuc'][0]['p']) if len(s['nuc']) == 1 and not tails else None
        ipav0 = s['nuc'][0]['p']
        if ov and coda and coda in ov:
            tense = ipav0 in R['tense_vowels']
            if bare and tense and coda in ('p', 't', 'k') and ov[coda].endswith('h'):
                pend = coda; ov = dict(ov); ov[coda] = ov[coda][:-1]
            if glide in ('', 'i'):
                v, coda = self.add_glide(glide, ov[coda]) if glide and not ov[coda].startswith('e') else ov[coda], ''
            elif glide == 'w' and tense:
                b = ov[coda]
                v, coda = ('u' + b if b.startswith('i') else self.add_glide('w', b)), ''
        if s.get('syllabic') == 'n':
            out.append((onset + 'n', 'bare')); return out      # 成音節 n：裸子音（button pa̍t-n），不補母音、不標調
        if s.get('syllabic'):
            v, coda = s['syllabic'], ''
        if tails:
            out.append((onset + self.repair(v), 'main'))
            for t in tails[:-1]:
                out.append((self.repair(t), 'ep'))
            out.append((self.repair(tails[-1] + coda), 'ep'))
        else:
            if v.endswith('o͘') and coda == 'm' and R['o_m_split'] and o_m:   # 只用在英文（home）；日文コン是 kom
                out.append((onset + v, 'main')); out.append(('~m', 'neutral'))   # home → hó--m̄
            else:
                if bare and coda in ('p', 't', 'k') and (v + coda) not in self.legal_poj and re.search(r'[iu]$', v) and len(v) > 1:
                    pend, coda = coda, ''      # 雙母音接塞音：like lāi-k
                rime = v + coda if re.search(r'(m|n|ng)h$', coda) else self.repair(v + coda)
                if R['denasalize_on'] and onset in R['denasalize'] and re.search(r'[aeiou].*(m|n|ng)h?$', rime):
                    onset = R['denasalize'][onset]          # 台語 m/n/ng 聲母不接鼻音韻尾：month → bānh
                out.append((onset + rime, 'main'))

        if rest and had_coda and not any(c in R['epenthesis']['audible'] for c in rest):
            # 韻尾後面只剩塞音（act、band、signed）：英語不除阻，併掉。唯一例外：ng + k（think théng-k）——k 是 [ŋ] 的環境，不寫音會變 thíng
            rest = rest[-1:] if (ocoda == 'ng' and rest[-1:] == ['k']) else []
        if bare:
            fric = set(R['epenthesis']['audible'])
            if rest:
                # 從第一個擦音開始全留（lives v-s、tests s-t-s、asks s-k-s）；擦音前不除阻的塞音／鼻音不寫（friends d）。ng + k 的 k 要留（thanks k-s）
                idx = min((i for i, c in enumerate(rest) if c in fric), default=0)
                if ocoda == 'ng' and rest[:1] == ['k']:
                    idx = 0
                rest = rest[idx:]
            if any(c in R['coda_vocalize'] for c in rest):      # 少數 r+暗 l（gnarled）走舊規則
                out.append((self.extra_syllable(rest, vowel=R['epenthesis']['after_dark_l']), 'ep')); rest = []
            if pend or rest:
                out.extend((l, 'bare') for l in self.bare(rest, pre=[pend] if pend else []))
            if rest_o:
                out.extend((l, 'bare') for l in self.bare(rest_o))
            return out
        if rest:
            out.append((self.extra_syllable(rest), 'ep'))
        if rest_o:
            out.append((self.extra_syllable(rest_o, vowel=R['epenthesis']['after_dark_l']), 'ep'))
        return out

    def extra_syllable(self, cons, vowel=None):
        """A：韻尾多出來的子音最多只補一個音節。聲母取最後一個擦音/塞擦音（最聽得到），
        沒有就取第一個子音；它後面的塞音/鼻音當韻尾；母音 u（顎化音後 i），u 配不出合法韻就用 a。"""
        R = self.R; E = R['epenthesis']
        fric = set(E['audible'])
        idx = max((i for i, c in enumerate(cons) if c in fric), default=0)
        on, glide = self.onset(cons[idx]); after = cons[idx + 1:]
        if cons[idx] in self.pal: glide = 'i'
        coda = next((R['codas'][c] for c in after if c in R['codas']), '')
        vw = vowel or (E['after_palatal'] if glide == 'i' else E['vowel'])
        if coda and (vw + coda) not in self.legal:
            if vowel: coda = ''
            else: vw = E['fallback_vowel']
        return on + self.repair(vw + coda)

    def split_repair(self, b):
        m = re.match(r'(chh|ch|ph|th|kh|ng|[pbtkgmnlsjh])?(.*)$', b)
        return (m.group(1) or '') + self.repair(m.group(2))

    # ---------- 書寫
    @staticmethod
    def nucleus(t):
        m = re.search(r'o[ae]h?$', t)
        if m: return m.start()
        m = re.search(r'o[ae](?:ng|[mnptk])$', t)
        if m: return m.start() + 1            # 有韻尾時標在 a/e：oán、oét
        if 'iu' in t: return t.index('iu') + 1
        if 'ui' in t: return t.index('ui') + 1 if False else t.index('ui')
        for v in ('a', 'O', 'o', 'e', 'u', 'i'):
            if v in t: return t.index(v)
        if t.endswith('ng'): return len(t) - 2      # 成音節 ng：nńg、sńg
        if 'm' in t: return t.rindex('m')
        return 0

    def poj(self, base, tone):
        if tone is None:
            return base                 # 純子音音節不標調
        mark = self.R['tone_marks'][str(tone)]
        if not mark:
            return ud.normalize('NFC', base)
        t = base.replace('o͘', 'O')
        idx = self.nucleus(t)
        real = sum(2 if ch == 'O' else 1 for ch in t[:idx])
        return ud.normalize('NFC', base[:real + 1] + mark + base[real + 1:])

    @staticmethod
    def code(base, tone):
        return base.replace('o͘', 'oo').replace('ⁿ', 'nn') + ('' if tone is None else str(tone))

    @staticmethod
    def geminate(sylls):
        for k in range(len(sylls) - 1):
            m = re.search(r'([ptk])$', sylls[k][0])
            if m and sylls[k][1] is not None and re.match(r'[aeiou]', sylls[k + 1][0]):
                sylls[k + 1] = (m.group(1) + sylls[k + 1][0], sylls[k + 1][1])
        return sylls

    def render(self, words):
        def join(w):
            out = ''
            for i, (b, t) in enumerate(w):
                sep = '' if i == 0 else ('--' if b.startswith('~') else '-')
                out += sep + self.poj(b.lstrip('~'), t)
            return out
        poj = ' '.join(join(w) for w in words)
        code = ' '.join(self.code(b.lstrip('~'), t) for w in words for b, t in w)
        return poj, code

def C_geminate(s):
    return core().geminate(s)

_CORE = None
def core():
    global _CORE
    if _CORE is None: _CORE = Core()
    return _CORE

# ================================================================ 日文
class Kana:
    def __init__(self):
        self.R = load('kana_to_poj_standard_v6.json')
        self.C = core()
        self.table = {ud.normalize('NFC', k): v for k, v in self.R['kana_to_ipa'].items()}
        self.opt = dict(self.R['options'])

    @staticmethod
    def to_katakana(s):
        return ''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in s)

    @staticmethod
    def kanji_to_kana(s):
        if not re.search(r'[一-鿿㐀-䶿々]', s):
            return s
        try:
            import pykakasi
        except ImportError:
            raise ValueError('含漢字：請改用假名，或先 pip install pykakasi')
        return ''.join(x['kana'] for x in pykakasi.kakasi().convert(s))

    def to_ipa(self, word):
        R = self.R
        items, i = [], 0
        while i < len(word):
            c = word[i]
            if c in "'ꜜ":
                items.append('ꜜ'); i += 1; continue
            for L in (2, 1):
                if word[i:i + L] in self.table:
                    items.append(self.table[word[i:i + L]]); i += L; break
            else:
                raise ValueError('不認得的字：' + c)
        aff = R.get('affricate_after_nasal_or_geminate', {})
        for k in range(1, len(items)):
            if items[k - 1] in ('N', 'Q') and items[k][:1] in aff:
                items[k] = aff[items[k][0]] + items[k][1:]
        if self.opt['long_vowel_spellings']:
            lv = R['long_vowel_spellings']
            for k in range(1, len(items)):
                a, b = items[k - 1], items[k]
                if b in ('a', 'i', 'ɯ', 'e', 'o') and a and a[-1] in 'aiɯeo' and (a[-1] + b) in lv:
                    items[k] = 'ː'
        al = R['moraic_nasal_allophones']
        def first_phone(k):
            for x in items[k:]:
                if x == 'ꜜ': continue
                if x in ('N', 'Q', 'ː'): return x
                for m in ('tɕ', 'dʑ', 'ts', 'dz'):
                    if x.startswith(m): return m
                return x[0]
            return None
        out = []
        for k, x in enumerate(items):
            if x == 'N':
                f = first_phone(k + 1)
                x = al['word_final'] if f is None else next((a for a, lst in al['before'].items() if f in lst), al['elsewhere'])
            elif x == 'Q':
                f = first_phone(k + 1)
                if f is None or f[0] in VOWELS or f in ('N', 'Q', 'ː', 'j', 'w'):
                    x = 'ʔ'
                elif f in ('tɕ', 'ts'):
                    x = 't'
                elif f in ('dʑ', 'dz'):
                    x = 'd'
                else:
                    x = f
            out.append(x)
        return ''.join(out)

    def default_accent(self, S, katakana):
        mode = self.opt['default_accent']['katakana' if katakana else 'other']
        if mode == 'heiban':
            return 0
        n = sum(s['moras'] for s in S)
        if n <= 2:
            return 1
        target, pos = n - 2, 0
        for s in S:
            if pos + s['moras'] >= target:
                return pos + 1
            pos += s['moras']
        return 1

    @staticmethod
    def pitch_cats(S, accent):
        n = sum(s['moras'] for s in S)
        pitch = []
        for m in range(1, n + 1):
            if accent == 1: pitch.append('H' if m == 1 else 'L')
            elif accent == 0: pitch.append('L' if m == 1 else 'H')
            else: pitch.append('L' if m == 1 or m > accent else 'H')
        cats, pos = [], 0
        for s in S:
            ps = pitch[pos:pos + s['moras']]
            if accent and pos < accent <= pos + s['moras']: c = 'accent'
            elif all(p == 'H' for p in ps): c = 'high'
            elif ps[0] == 'L' and 'H' in ps: c = 'rise'
            else: c = 'low'
            cats.append(c); pos += s['moras']
        return cats

    def word(self, w, katakana, ipa_in=None):
        C = self.C
        C.ov = {}
        ipa = ipa_in if ipa_in is not None else self.to_ipa(w)
        segs = C.tokenize(ipa)
        legal = lambda on, v=None: len(on) == 1 or (len(on) == 2 and on[1] in ('j', 'w'))
        S = C.merge_falling(C.syllabify(segs, legal, coda_only={'ɴ', 'ɰ̃', 'ʔ'}))
        accent, pos = None, 0
        for s in S:
            vm = len(s['nuc']) + sum(1 for x in s['nuc'] if x.get('long'))
            s['moras'] = vm + len(s['coda'])
            if s['acc_marks']:
                accent = pos + (vm if s['acc_marks'][-1] == 0 else s['moras'])
            pos += s['moras']
        if accent is None:
            accent = self.default_accent(S, katakana) if ipa_in is None else 0
        cats = self.pitch_cats(S, accent)
        A = self.R['aspirated']
        if self.opt['aspirate_initial'] and S[0]['on'] and S[0]['on'][0]['p'] in A:
            S[0]['on'][0] = dict(S[0]['on'][0], p=A[S[0]['on'][0]['p']])
        P = self.R['pitch_to_tone']
        sch = self.opt.get('tone_scheme', 'citation')
        P0 = self.R['pitch_tone_schemes'][sch] if sch != 'citation' else P
        res = []
        for k, (s, cat) in enumerate(zip(S, cats)):
            nxt = S[k + 1]['on'][0]['p'] if k + 1 < len(S) and S[k + 1]['on'] else None
            for b, role in C.map_syllable(s, geminate_next=nxt):
                if role == 'neutral':
                    res.append((b, 7)); continue
                if 'final' in P0:
                    P = P0['final' if k == len(S) - 1 else 'nonfinal']
                if checked(b):
                    t = P['checked_low'] if cat == 'low' else P['checked_accent'] if cat == 'accent' else P['checked_high']
                else:
                    t = P[cat]
                res.append((b, t))
        return C.geminate(res), self.show(ipa, accent, S)

    @staticmethod
    def show(ipa, accent, S):
        """顯示用 IPA：音節用 . 隔開，重音拍後加 ꜜ"""
        out, pos = [], 0
        for s in S:
            t = ''.join(c['p'] for c in s['on'])
            for x in s['nuc']:
                t += x['p']; pos += 1
                if accent == pos: t += 'ꜜ'
                if x.get('long'):
                    t += 'ː'; pos += 1
                    if accent == pos: t = t[:-1] + 'ːꜜ' if not t.endswith('ꜜ') else t
            for c in s['coda']:
                t += c['p']; pos += 1
                if accent == pos: t += 'ꜜ'
            out.append(t)
        r = '.'.join(out)
        return r if accent else r + '（平板）'

    def convert(self, text, ipa=False):
        if ipa:
            words = [self.word(None, False, ipa_in=w) for w in re.split(r'\s+', text.strip('/[] ')) if w]
        else:
            t = ud.normalize('NFKC', text).replace('ｰ', 'ー')
            words = []
            for p in [p for p in re.split(r'[\s・=＝]+', t.strip()) if p]:
                kata = bool(re.search(r'[ァ-ヺ]', p)) and not re.search(r'[ぁ-ゖ一-鿿]', p)
                words.append(self.word(self.to_katakana(self.kanji_to_kana(p)), kata))
        poj, code = self.C.render([w for w, _ in words])
        return ' '.join(i for _, i in words), poj, code

# ================================================================ 英文
class English:
    def __init__(self):
        self.R = load('eng_to_poj_deterministic_v6.json')
        self.C = core()
        self._cmu = None
        self.legal_on = {tuple(x.split()) for x in self.R['legal_onsets']}

    def cmu(self):
        if self._cmu is None:
            try:
                import cmudict
            except ImportError:
                raise ValueError('需要 CMU 發音辭典：pip install cmudict（或用 --ipa 直接給音標）')
            self._cmu = cmudict.dict()
        return self._cmu

    def boundary(self, w):
        """字首和字根之間是詞素界線，子音不往後連（misinformation = mis + information → mī-su-eng-…）。
        只用子音結尾的字首（母音結尾的字首本來就沒有子音可連）；字根要是 CMU 裡的字，
        而且整個字的 CMU 發音開頭真的是這個字首的音（排除 disaster、unanimous 這類假字首）。"""
        d = self.cmu()
        strip = lambda ph: [re.sub(r'\d', '', x) for x in ph]
        for pre, ph in self.R['boundary_prefixes'].items():
            rest = w[len(pre):]
            if not (w.startswith(pre) and len(rest) >= 5 and rest[0] in 'aeiou' and rest in d):
                continue
            pp = ph.split()
            if w in d:
                full = d[w][0]
                if strip(full[:len(pp)]) != strip(pp):
                    continue
                return [full[:len(pp)], full[len(pp):]]
            return [pp, d[rest][0]]
        return None

    def wiktionary(self, w):
        """CMU 沒有的字先查維基詞典的 IPA（人工編寫、有重音）；查過的存在 wiktionary_cache.json。"""
        import os, time, urllib.request, urllib.parse
        cfg = self.R.get('wiktionary_fallback')
        if not cfg:
            return None
        cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiktionary_cache.json')
        cache = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}
        if w not in cache:
            ipa = None
            for title in (w, w.capitalize()):
                q = urllib.parse.urlencode({'action': 'parse', 'page': title, 'prop': 'wikitext',
                                            'format': 'json', 'formatversion': 2})
                t = None
                for wait in (0, 2, 5):               # 偶爾會被限流，重試兩次
                    time.sleep(wait)
                    try:
                        req = urllib.request.Request(cfg['api'] + '?' + q, headers={'User-Agent': 'poj-translit/0.1'})
                        t = json.load(urllib.request.urlopen(req, timeout=10)).get('parse', {}).get('wikitext', '')
                        break
                    except Exception:
                        pass
                if t is None:
                    return None                      # 沒網路：不記快取，交給 espeak-ng
                m = re.search(r'==English==(.*?)(\n==[^=]|\Z)', t, re.S)
                tpls = re.findall(r'\{\{IPA\|en\|([^}]*)\}\}', m.group(1)) if m else []
                pick = [x for x in tpls if any(f'a={a}' in x or f'|{a}' in x for a in cfg['prefer_accents'])] \
                    or [x for x in tpls if 'a=' not in x] or tpls
                for x in pick:
                    mm = re.search(r'/([^/|]+)/', x)
                    if mm:
                        ipa = mm.group(1); break
                if ipa:
                    break
            cache[w] = ipa
            json.dump(cache, open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        ipa = cache[w]
        if not ipa:
            return None
        for a, b in cfg['normalize']:
            ipa = ipa.replace(a, b)
        return ipa

    def espeak(self, w):
        """CMU 沒有、又不是完整單字組成的字（藥名、新造字）：交給 espeak-ng 讀，不自己猜拆法。"""
        import shutil, subprocess
        cfg = self.R.get('espeak_fallback')
        if not cfg or not shutil.which('espeak-ng'):
            return None
        s = subprocess.run(['espeak-ng', '-q', '-v', cfg['voice'], '--ipa=3', w],
                           capture_output=True, text=True).stdout.strip()
        for a, b in cfg['normalize']:
            s = s.replace(a, b)
        return s or None

    def lookup(self, w, depth=0, whole=False):
        """查 CMU；查不到就試著拆成兩個已知字（cryptocurrency = crypto + currency），
        或已知字 + 常見字尾（influencer = influence + -er）。新詞多半是這樣組成的。"""
        d = self.cmu()
        if w in d:
            return d[w][0]
        if depth > 1 or (whole and depth > 0):     # whole：拆出來的部分必須本身就是 CMU 字
            return None
        for suf, ph in self.R['suffixes'].items():
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                base = w[:-len(suf)]
                for b in (base, base + 'e', base[:-1] if len(base) > 3 and base[-1] == base[-2] else None):
                    if b and b in d:
                        return d[b][0] + ph.split()
        for pre, ph in self.R['prefixes'].items():
            if w.startswith(pre) and len(w) - len(pre) >= 4:
                rest = self.lookup(w[len(pre):], depth + 1, whole)
                if rest:
                    return ph.split() + rest
        best = None
        for k in range(len(w) - 3, 2, -1):
            a, b = w[:k], w[k:]
            if a in d or len(a) >= 3:
                pa = d[a][0] if a in d else None
                if whole and (len(a) < 4 or len(b) < 4):
                    continue
                pb = self.lookup(b, depth + 1, whole) if len(b) >= 3 else None
                if pa and pb:
                    # 後半的主重音降成次重音（複合字只有一個主重音）
                    pb = [x[:-1] + '2' if x.endswith('1') else x for x in pb]
                    best = pa + pb; break
        return best


    # v5（2026-12-17）：弱化 ə 的拼寫／CMU 另讀音規則（人定，寫在 README）
    #   A：CMU 另有讀音在同一音節位置標 IH0 → ɪ（寫 i）；標 UW0/UH0 → u。其餘維持 ə（寫 a）。
    #   B：A 之外，拼寫為 i / y 的 ə 一律 ɪ（寫 i）。
    _MODE = os.environ.get('SCHWA_MODE', 'A')
    def spell_split_schwa(self, ph):
        if 'AH0' not in ph:
            return ph
        w = getattr(self, '_spell', '')
        vidx = [k for k, p in enumerate(ph) if p[-1:].isdigit()]
        nv = len(vidx)
        alts = [r for r in getattr(self, '_alts', []) if sum(1 for p in r if p[-1:].isdigit()) == nv and r != ph]
        groups = None
        if self._MODE == 'B' and w:
            for c in [w] + ([w[:-1]] if w.endswith('e') else []) + ([w[:-2], w[:-1]] if re.search(r'(ed|es)$', w) else []):
                g = re.findall(r'[aeiouy]+', c)
                if len(g) == nv: groups = g; break
        out = list(ph)
        for n, k in enumerate(vidx):
            if ph[k] != 'AH0':
                continue
            alt = {[p for p in r if p[-1:].isdigit()][n] for r in alts}
            if 'IH0' in alt:
                out[k] = 'IH0'
            elif alt & {'UW0', 'UH0'}:
                out[k] = 'UH0'
            elif groups and groups[n] in ('i', 'y'):
                out[k] = 'IH0'
        return out

    def arpa_to_ipa(self, phones):
        """ARPAbet → 不含音節點的 IPA；重音記號放在母音前（由分音節規則決定界線）"""
        A = self.R['arpabet_to_ipa']; out = []
        # ER 後面接母音：r 其實是下一音節的聲母（corona [kə.ˈɹoʊ.nə]）
        ph = []
        for k, p in enumerate(phones):
            nxt = phones[k + 1] if k + 1 < len(phones) else ''
            if p[:2] == 'ER' and nxt[-1:].isdigit():
                ph += ['AH' + p[2:], 'R']
            else:
                ph.append(p)
        ph = self.spell_split_schwa(ph)
        for p in ph:
            m = re.fullmatch(r'([A-Z]+)([012])?', p)
            b, st = m.group(1), m.group(2)
            if st is None:
                out.append(A[b]); continue
            sym = A.get(b + '0', A[b]) if st == '0' else A[b]
            out.append({'1': 'ˈ', '2': 'ˌ', '0': ''}[st] + sym)
        return ''.join(out)

    def legal(self, on, v=None):
        on = tuple(on)
        if len(on) <= 1 or on in self.legal_on:
            return True
        # English /Cj/ onsets only before /u ʊ/ (cute, value); elsewhere j starts the syllable alone
        return len(on) == 2 and on[1] == 'j' and v in self.R['cj_before']

    def word_ipa(self, ipa_str, auto, final=True):
        C = self.C
        ipa_str = ipa_str.replace('r', 'ɹ').replace('ɝɹ', 'ɝ')   # 英語 IPA 的 r 就是 [ɹ]
        segs = C.tokenize(ipa_str, diphthongs=self.R['english_diphthongs'], no_ts=True)
        # 重音記號只表示重音；音節界線一律由 R1 決定（字典的 . 不用）
        fixed, pend = [], None
        for g in segs:
            if g.get('mark') in ('ˈ', 'ˌ'):
                pend = g['mark']; continue
            if g.get('mark') == '.':
                continue
            if g.get('v'):
                g = dict(g, pre=pend); pend = None
            fixed.append(g)
        S = C.syllabify(fixed, self.legal)
        for s in S:
            s['stress'] = {'ˈ': '1', 'ˌ': '2'}.get(s['nuc'][0].get('pre'), '0')
        O = self.R['options']
        # 位置與重音：不重讀的 ə 在以阻塞音收尾的音節裡唸成 [ɪ]（acid [ˈæsɪd]、basket [ˈbæskɪt]）
        RV = self.R['reduced_vowel']
        for s in S:
            n = s['nuc'][0]
            if s['stress'] == '0' and len(s['nuc']) == 1 and n['p'] in RV['vowels'] and s['coda'] and s['coda'][0]['p'] in RV['before']:
                s['nuc'][0] = dict(n, p=RV['becomes'])
        # 母音相連時英語本身會插入滑音：Lewis [ˈlu.wɪs]、theory [ˈθi.jə.ɹi]
        G = self.R['hiatus_glides']
        for a, b in zip(S, S[1:]):
            if not a['coda'] and not b['on']:
                last = a['nuc'][-1]['p']
                g = 'w' if last in G['w'] else 'j' if last in G['j'] else None
                if g:
                    b['on'] = [{'p': g, 'v': False, 'ins': True}]
        # 不重讀的 i + ə 合成一個音節：dementia [-ʃi.jə] → sia
        k = 0
        while k < len(S) - 1:
            a, b = S[k], S[k + 1]
            if (a['stress'] == '0' and b['stress'] == '0' and not a['coda'] and len(a['nuc']) == 1
                    and a['nuc'][0]['p'] in ('i', 'ɪ') and [c['p'] for c in b['on']] == ['j'] and b['nuc'][0]['p'] == 'ə'):
                b['on'] = a['on'] + b['on']; del S[k]; continue
            k += 1
        # 插入的滑音只寫出 hiatus_glides.written 裡的（預設只寫 w：Lewis lū-úi-su；j 不寫：geopolitics chī-ó͘，使用者 2026-12-05）
        written = self.R['hiatus_glides'].get('written', ['w'])
        for x in S:
            if len(x['on']) == 1 and x['on'][0].get('ins') and x['on'][0]['p'] not in written:
                x['on'] = []
        # r 後面不重讀的 ə 唸成 [ɪ]（authoritarian [əˌθɔɹɪˈtɛɹiən]、polarization）
        for x in S:
            if x['stress'] == '0' and x['on'] and x['on'][-1]['p'] == 'ɹ' and len(x['nuc']) == 1 and x['nuc'][0]['p'] == 'ə':
                x['nuc'][0] = dict(x['nuc'][0], p='ɪ')
        # 詞尾不重讀的 ən/ɪn 是成音節鼻音 [n̩] → POJ 的 ng 音節（melatonin → nńg）
        last = S[-1]
        if (len(S) > 1 and last['stress'] == '0' and len(last['nuc']) == 1 and last['nuc'][0]['p'] in self.R['syllabic_nasal']['vowels']
                and [c['p'] for c in last['coda']] == ['n'] and (last['on'] or not S[-2]['coda'])):   # ruin lū-ńg
            last['syllabic'] = 'n'
            if not (last['on'] and last['on'][-1]['p'] in self.R['syllabic_nasal']['palatals']):
                del last['syllabic']       # v6：不是 -tion 就不用成音節 n，照 CMU 的母音＋n 寫（button pa̍t-tan）
            pal = self.R['syllabic_nasal'].get('after_palatal')
            if pal and last['on'] and last['on'][-1]['p'] in self.R['syllabic_nasal']['palatals']:
                last['syllabic'] = pal      # 顎化音後：-tion [ʃən] → siúⁿ（POJ 的 si 本來就唸 [ɕi]）
        # 詞中、不重讀音節開頭的 s + 響音（l m n w）不算緊連：s 歸前一音節（rigorously -rous-ly → lī-s-lì）。
        # 英語詞中的 sl、sm、sn 幾乎都跨詞素界線；s + 塞音（mistake）照樣當聲母。
        for a, b in zip(S, S[1:]):
            if (b['stress'] == '0' and len(b['on']) >= 2 and b['on'][0]['p'] == 's'
                    and b['on'][1]['p'] in ('l', 'm', 'n', 'w') and not a['coda']):
                a['coda'] = [b['on'][0]]; b['on'] = b['on'][1:]
        if O['ambisyllabic_stops']:
            lax = set(self.R['lax_vowels'])
            CO = self.C.R
            def keeps_vowel(v, c):
                # 兼當韻尾時母音和子音都不能因此走樣：ɛ+p 只能修成 iap（差太多），就不兼（epigenetic e-phā-…）
                pc = CO['codas'].get(c, c)
                ov = CO['vowel_coda_overrides'].get(v, {})
                if pc in ov: return ov[pc].endswith(pc)      # 韻尾子音也不能變（city 的 t 不能變 ek）
                return (self.C.vowel(v) or '') + pc in self.C.legal
            for a, b in zip(S, S[1:]):
                if (a['stress'] != '0' and not a['coda'] and len(a['nuc']) == 1 and a['nuc'][0]['p'] in lax
                        and len(b['on']) >= 1 and b['on'][0]['p'] in ('p', 't', 'k', 'b', 'd', 'ɡ')
                        and (len(b['on']) == 1 or b['on'][1]['p'] == 'j')
                        and keeps_vowel(a['nuc'][0]['p'], {'b': 'p', 'd': 't', 'ɡ': 'k'}.get(b['on'][0]['p'], b['on'][0]['p']))):
                    a['coda'] = [dict(b['on'][0], ambi=True)]
        asp, dev = self.R['aspirate'], self.R['devoice']
        for k, s in enumerate(S):
            on = s['on']
            for j, c in enumerate(on):
                p = c['p']
                strong = O['aspiration'] == 'always' or k == 0 or s['stress'] != '0' or p not in self.R['weak_unaspirated']
                if p in asp and strong and not (j > 0 and on[j - 1]['p'] == 's'):
                    on[j] = dict(c, p=asp[p])
                elif p in dev:
                    on[j] = dict(c, p=dev[p])
            for j, c in enumerate(s['coda']):
                p = c['p']
                if p in dev: s['coda'][j] = dict(c, p=dev[p])
                if p == 'l': s['coda'][j] = dict(c, p='ɫ')
        tight = self.R['tight_clusters'] if self.R['options']['cluster_mode'] == 'tight' else None
        M = self.R['modern_onsets']
        C.ov = {k: v for k, v in M['letters'].items() if k in O.get('modern_onsets', [])}
        if tight and C.ov:
            tight = dict(tight, **{k: v for k, v in M['tight'].items() if k[0] in O.get('modern_onsets', [])})
        T = self.R['tone_schemes'][O['tone_scheme']]
        rank = {'1': 2, '2': 1, '0': 0}
        items = []
        for s in S:
            stv = max(s['stress'], s.get('merged_stress', '0'), key=rank.get)
            for b, role in C.map_syllable(s, tight=tight, bare=O.get('bare_consonants', True), o_m=True):
                items.append((b, role, stv if role == 'main' else 'ep'))
        # 變調逆推（sandhi）方案分詞尾／非詞尾：最後一個帶母音的音節是詞尾（不變調），其餘照變調後的音高定
        last = max((k for k, x in enumerate(items) if x[1] in ('main', 'ep')), default=-1) if final else -1
        res = []
        for k, (b, role, st) in enumerate(items):
            if role == 'bare':
                res.append((b, None)); continue
            if role == 'neutral':
                res.append((b, T['neutral'])); continue
            t = T['final' if k == last else 'nonfinal'] if 'final' in T else T
            res.append((b, t['checked'][st] if checked(b) else t['open'][st]))
        self.last_ipa = '.'.join(('ˈ' if s['stress'] == '1' else 'ˌ' if s['stress'] == '2' else '') +
                                 ''.join(c['p'] for c in s['on']) + ''.join(n['p'] for n in s['nuc']) +
                                 ''.join(c['p'] for c in s['coda']) for s in S)
        return C.geminate(res)

    def ization(self, w):
        """後綴 -ization／-isation（2026-12-17，使用者同意）：查 stem+ize 的 CMU 讀音，
        把尾端 AY? Z 換成 AY0 Z EY1 SH AH0 N（與 decarbonization 同型）。"""
        m = re.fullmatch(r'(.{3,})(?:ization|isation)', w)
        if not m: return None
        for suf in ('ize', 'ise'):
            q = self.lookup(m.group(1) + suf)
            if q:
                if len(q) >= 3 and q[-1] == 'Z' and q[-2][:2] == 'AY':
                    return q[:-2] + ['AY0', 'Z', 'EY1', 'SH', 'AH0', 'N']
        return None

    @staticmethod
    def strip_ed(w, ph):
        """v6.1（2026-12-17，使用者）：-ed 結尾的詞，詞尾的過去式／定語 t、d 不讀進來，詞幹照原形處理
        （asked → ask 的 é-sk 去掉 t，不是把 ask+t 的子音群擠掉 s）。-ed 前面是母音（visited、need）時 d 是音節的一部分，不動。"""
        if len(w) > 3 and w.endswith('ed') and len(ph) > 2 and ph[-1] in ('T', 'D') and not ph[-2][-1:].isdigit():
            return ph[:-1]
        return ph

    def convert(self, text, ipa=False):
        words, ipas = [], []
        if ipa:
            for w in re.split(r'\s+', text.strip('/[] ')):
                if w:
                    words.append(self.word_ipa(w, auto=False)); ipas.append(self.last_ipa)
        else:
            for w in re.findall(r"[A-Za-z']+", text):
                if self.R['options'].get('spell_acronyms', True) and re.fullmatch(r'[A-Z]{2,6}', w):
                    # 全大寫縮寫唸字母名：MCP → em-si-pi；重音在最後一個字母
                    sy, ip, d = [], [], self.cmu()
                    for n, ch in enumerate(w.lower()):
                        pr = next((q for q in d[ch] if any(x.endswith('1') for x in q)), d[ch][0])   # a 取 EY1 不取冠詞 AH0
                        ph = [re.sub(r'1', '2', x) if n < len(w) - 1 else x for x in pr]
                        sy += self.word_ipa(self.arpa_to_ipa(ph), auto=True, final=n == len(w) - 1); ip.append(self.last_ipa)
                    words.append(sy); ipas.append('+'.join(ip)); continue
                split = self.boundary(w.lower())
                if split:
                    sy, ip = [], []
                    for n, part in enumerate(split):
                        sy += self.word_ipa(self.arpa_to_ipa(self.strip_ed(w.lower(), part) if n == len(split) - 1 else part), auto=True, final=n == len(split) - 1); ip.append(self.last_ipa)
                    words.append(C_geminate(sy)); ipas.append('+'.join(ip)); continue
                p = self.lookup(w.lower(), whole=True)
                if not p:
                    e = self.wiktionary(w.lower()) or self.espeak(w.lower())
                    if e:
                        words.append(self.word_ipa(e, auto=False)); ipas.append(self.last_ipa); continue
                    p = self.lookup(w.lower())
                if not p:
                    p = self.ization(w.lower())
                if not p:
                    raise ValueError('CMU 辭典查不到，也拆不成已知的字：' + w + '（請用 --ipa 給音標）')
                self._spell = w.lower(); self._alts = self.cmu().get(w.lower(), []); i = self.arpa_to_ipa(self.strip_ed(w.lower(), p)); self._spell = ''; self._alts = []; words.append(self.word_ipa(i, auto=True)); ipas.append(self.last_ipa)
        poj, code = self.C.render(words)
        return ' '.join(ipas), poj, code


def main(argv):
    if len(argv) < 3 or argv[1] not in ('ja', 'en'):
        print(__doc__); return
    conv = Kana() if argv[1] == 'ja' else English()
    ipa = argv[2] == '--ipa'
    for w in argv[3 if ipa else 2:]:
        try:
            i, p, c = conv.convert(w, ipa=ipa)
            print(f'{w}\t{i}\t{p}\t{c}')
        except ValueError as e:
            print(f'{w}\t（無法轉換：{e}）')
    if core().warn:
        print('※ 不合 POJ 的韻（未修補）：', sorted(set(core().warn)))

if __name__ == '__main__':
    main(sys.argv)
