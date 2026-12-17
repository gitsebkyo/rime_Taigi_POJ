#!/usr/bin/env python3
"""ipa-dict 日文 → POJ 反查外掛詞典（Rime import_tables 用）
用法：python3 -I build_ja.py <ja.txt> <輸出資料夾> [zipf門檻=2.0]
需要 pip install wordfreq；poj_translit v4 在 ../../poj_translit_v4。
"""
import sys, os, re, math, unicodedata as ud, collections, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.join(HERE, '..', '..', 'poj_translit_v4')
sys.path.insert(0, V4)
import wordfreq
# v4 的 Kana.word 對 ipa_in 一律平板；這裡改成純片假名用預設重音（本資料無音高）。不改動原檔。
_src = open(os.path.join(V4, 'poj_translit.py'), encoding='utf8').read()
_old = 'self.default_accent(S, katakana) if ipa_in is None else 0'
assert _old in _src
_src = _src.replace(_old, 'self.default_accent(S, katakana)')
P = importlib.util.module_from_spec(importlib.util.spec_from_loader('poj_translit_ja', loader=None))
P.__file__ = os.path.join(V4, 'poj_translit.py')
exec(compile(_src, P.__file__, 'exec'), P.__dict__)

# 詞性過濾：ipa-dict 沒有詞性，用 SudachiPy（sudachidict_core）切詞，看整條詞「最後一個詞」的詞性。
# 動詞、形容詞（い形）、助動詞、助詞結尾的不收（日語會活用，實際打字不會打辭書形）；名詞、形狀詞（な形語幹）、副詞、感動詞等照收。
from sudachipy import dictionary, tokenizer
_TOK = dictionary.Dictionary().create()
DROP_POS = {'動詞', '形容詞', '助動詞', '助詞'}   # 且只在最後一詞是辭書形時剔除
def pos_class(w):
    ms = _TOK.tokenize(w, tokenizer.Tokenizer.SplitMode.C)
    if not ms: return '未知'
    pos = ms[-1].part_of_speech()
    if pos[0] == '接尾辞' and pos[1] in ('動詞的', '形容詞的'): return '動詞' if pos[1] == '動詞的' else '形容詞'
    if pos[0] == '名詞' and len(ms) > 1 and pos[1] == '助動詞語幹': return '助動詞'
    if pos[0] in ('動詞', '形容詞') and ms[-1].surface() != ms[-1].dictionary_form():
        return '名詞化'        # 連用形轉成名詞（お決まり、揚げ）等，非辭書形，照收
    return pos[0] if pos[0] in DROP_POS else ('名詞-' + pos[1] if pos[0] == '名詞' else pos[0])

SRC, OUT = sys.argv[1], sys.argv[2]
ZMIN = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
K = P.Kana()
K.opt = dict(K.opt)
LV = K.R['long_vowel_spellings']
AL = K.R['moraic_nasal_allophones']
VOW = 'aiɯeo'

def normalize(ipa):
    """ipa-dict 的寫法 → v4 假名轉換器內部使用的寫法（長音、促音、ん的同化）"""
    s = ud.normalize('NFC', ipa).replace('ɰᵝ', 'w').replace('ɰ', 'w').replace('ᵝ', '')
    s = re.sub(r'(.)ː', lambda m: m.group(1) * 2 if m.group(1) not in VOW else m.group(0), s)  # tː → tt
    s = s.replace('g', 'ɡ')
    for k, v in LV.items():             # oɯ → oː, ei → eː
        if len(k) == 2 and k[0] in VOW and k[1] in VOW:
            s = s.replace(k, v)
    out = []
    for i, ch in enumerate(s):
        if ch == 'ɴ':
            rest = s[i + 1:]
            if not rest:
                out.append('ɴ'); continue
            f = next((m for m in ('tɕ', 'dʑ', 'ts', 'dz') if rest.startswith(m)), rest[0])
            if f[0] in VOW + 'jwʔ':
                out.append('ɰ̃')
            else:
                out.append(next((a for a, l in AL['before'].items() if f in l), AL['elsewhere']))
        else:
            out.append(ch)
    s = ''.join(out)
    aff = K.R['affricate_after_nasal_or_geminate']      # 撥音、促音後的塞擦音
    s = re.sub(r'([mnɲŋɴ]|̃)(ʑ|z)', lambda m: m.group(1) + aff[m.group(2)], s)
    return s

# 無音高資料：純片假名外來語用 v4 的預設重音（倒數第三拍），其餘平板
def kata_only(w): return bool(re.fullmatch(r'[ァ-ヺー・]+', w))

ROM = {'tɕ':'ch','dʑ':'j','ts':'ts','dz':'z','ɕ':'sh','ʑ':'j','ɸ':'f','ç':'h','ɡ':'g','ɾ':'r','ɯ':'u','ɴ':'n','ɲ':'n','ŋ':'n',
       'j':'y','w':'w','ʔ':'','ː':None}
def romaji(ipa):
    """Hepburn 風羅馬字當索引：長母音省略、促音重複子音（同 taigi_goalaigi_eng）"""
    s = ud.normalize('NFC', ipa).replace('ɰᵝ', 'w').replace('ᵝ', '').replace('ɰ̃', 'ɴ').replace('ɰ', 'w').replace('g', 'ɡ')
    out, i = [], 0
    while i < len(s):
        for t in ('tɕ', 'dʑ', 'ts', 'dz'):
            if s.startswith(t, i): tok = t; break
        else:
            tok = s[i]
        i += len(tok)
        if tok == 'ː':
            if out and out[-1][-1:] not in 'aiueo' and out[-1]:
                out.append(out[-1][0] if out[-1] not in ('ch',) else 't')
            continue
        out.append(ROM.get(tok, tok))
    r = ''.join(out)
    r = re.sub(r'[^a-z]', '', r)
    r = r.replace('ou', 'o').replace('uu', 'u').replace('ei', 'ei')
    r = re.sub(r'(?<=[aiueo])n(?=[aiueo])', 'n', r)
    return r

if __name__ == '__main__':
    zd = wordfreq.get_frequency_dict('ja', 'large')
    # monkeypatch：ipa_in 也套用預設重音
    rows, bad, cnt, dropped = [], collections.Counter(), collections.Counter(), []
    seen = set()
    for line in open(SRC, encoding='utf8'):
        w, rd = line.rstrip('\n').split('\t')
        f = zd.get(w)
        if not f: continue
        z = math.log10(f * 1e9)
        if z < ZMIN: continue
        pc = pos_class(w)
        cnt[pc.split('-')[0]] += 1
        if pc in DROP_POS:
            dropped.append((w, rd, pc)); continue
        if pc.startswith('名詞-'): cnt[pc] += 1
        if re.fullmatch(r'[ぁ-ゖァ-ヺー]+', w):
            # 純假名：ipa-dict 的 IPA 本來就是從假名轉的，且把 ティ ウェ ファ 簡化掉了；直接走 v4 假名路徑較準
            try:
                kt = K.to_katakana(w)
                poj = K.convert(w)[1]
                rm = romaji(K.to_ipa(kt))
            except Exception as e:
                bad[str(e)[:30]] += 1; continue
            if rm and poj: rows.append((w, '(kana)', rm, poj, round(z * 10)))
            continue
        for r in [x.strip('/ ') for x in rd.split(',')]:
            try:
                n = normalize(r)
                poj, _ = K.word(None, kata_only(w), ipa_in=n)[0:1] + (None,)
                poj = K.C.render([poj])[0]
            except Exception as e:
                bad[str(e)[:30]] += 1; continue
            rm = romaji(r)
            if not rm or not poj: continue
            rows.append((w, r, rm, poj, round(z * 10)))
    print('詞性統計（過濾前，常用度篩過）', dict(cnt)); print('剔除', len(dropped), collections.Counter(d[2] for d in dropped))
    open(os.path.join(OUT, 'dropped.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(d) + '\n' for d in dropped))
    print(len(rows), 'rows;', sum(bad.values()), 'failed', bad.most_common(5))
    import json
    json.dump(rows, open(os.path.join(OUT, 'rows.json'), 'w'), ensure_ascii=False)
    globals()['rows'] = rows

def write_dict(rows, path):
    best = {}
    for w, r, rm, poj, wt in rows:
        k = (poj, rm); best[k] = max(best.get(k, 0), wt)
        k2 = (w, rm); best[k2] = max(best.get(k2, 0), wt - 1)
    with open(path, 'w', encoding='utf8') as f:
        f.write('# Rime dictionary\n# encoding: utf-8\n'
                '# 日文→POJ 反查（打 ` 再打日文羅馬字，例：` kisha）。資料：open-dict-data/ipa-dict 日文（CC BY-SA，僅自用）。\n'
                '# 索引是 Hepburn 風羅馬字（長音省略、促音重複子音）；候選是 POJ（poj_translit v4 規則）和日文原文。\n'
                '# 權重＝wordfreq 日文 Zipf 常用度×10。無音高資料：純片假名外來語用預設重音，其餘平板，聲調僅供參考。\n'
                '# 由 taigi_goalaigi_eng.dict.yaml 的 import_tables 掛進來。\n\n'
                '---\nname: taigi_ja_ipadict\nversion: "1.0"\nsort: by_weight\nuse_preset_vocabulary: false\n...\n\n')
        for (t, c), wt in sorted(best.items(), key=lambda x: (x[0][1], -x[1])):
            f.write(f'{t}\t{c}\t{wt}\n')
    return len(best)

if __name__ == '__main__':
    n = write_dict(rows, os.path.join(OUT, 'taigi_ja_ipadict.dict.yaml'))
    print('dict lines', n)
