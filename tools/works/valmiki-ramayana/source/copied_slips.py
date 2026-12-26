"""Mend the misprints of the two copied translations (Gita Press's Hindi and English) and of the sarga
titles.

    python3 tools/works/valmiki-ramayana/source/copied_slips.py

The last step for meanings/hi/gitapress.json, meanings/en/gitapress.json and source/topics_hi.json (after it,
make_text.py, which mends the English titles by the same words). It mends letters, never wording:
  1. review/copied_slips.json: each misprinted word and each place read by hand;
  2. two rules for the Hindi: a colon standing for the visarga (दु:ख → दुःख), and a half-verse mark run into its
     number (॥ २०१/२ ॥ → ॥ २० १/२ ॥).
Running it again changes nothing. It stops where a place no longer has the words it names.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(WORK, '..', '..')); import jsonio
LETTER = 'A-Za-zÀ-ɏḀ-ỿ\u0300-\u036f\u0900-\u0963\u0970-\u097f'
NOT_VISARGA = 'करेंगे'          # aranya.11.42: a true colon

def whole(w):
    return re.compile((f'(?<![{LETTER}])' if re.match(f'[{LETTER}]', w) else '') + re.escape(w)
                      + (f'(?![{LETTER}])' if re.search(f'[{LETTER}]$', w) else ''))

def rules_hi(t):
    t = re.sub(r'([\u0900-\u0963\u0970-\u097f]+):', lambda m: m[0] if m[1] == NOT_VISARGA else m[1] + 'ः', t)
    return re.sub(r'(?<=[०-९])१/२', ' १/२', t)

def mend(lang, m, notes, slips):
    for r in slips['places']:
        fn = r['id'].startswith('fn '); vid = r['id'][3:] if fn else r['id']
        text = '\n'.join(notes[vid]) if fn else m[vid]
        if text.count(r['printed']) == 1: text = text.replace(r['printed'], r['text'])
        elif rules_hi(r['text']) not in rules_hi(text): raise SystemExit(f"{r['id']}: {r['printed']!r} is not there")
        if fn: notes[vid] = text.split('\n')
        else: m[vid] = text
    words = {r['printed']: r['text'] for r in slips['words']}
    # the longest first, so that a word inside a longer entry is not mended before it
    pats = [(w, whole(w), words[w]) for w in sorted(words, key=len, reverse=True)]
    def one(t):
        for w, p, new in pats:
            if w in t: t = p.sub(lambda _: new, t)
        return rules_hi(t) if lang == 'hi' else t
    return {k: one(v) for k, v in m.items()}, {k: [one(x) for x in v] for k, v in notes.items()}

if __name__ == '__main__':
    S = json.load(open(os.path.join(HERE, 'review', 'copied_slips.json'), encoding='utf-8'))
    for lang in ('hi', 'en'):
        p = os.path.join(WORK, 'meanings', lang, 'gitapress.json'); d = json.load(open(p, encoding='utf-8'))
        m, n = mend(lang, dict(d['m']), dict(d['footnotes']), S[lang])
        print(lang, sum(m[k] != d['m'][k] for k in m), 'meanings and', sum(n[k] != d['footnotes'][k] for k in n), 'notes mended')
        jsonio.dump_meanings(p, dict(d, m=m, footnotes=n))
    p = os.path.join(HERE, 'topics_hi.json'); s = open(p, encoding='utf-8').read(); t = json.loads(s)
    new, _ = mend('hi', t, {}, dict(S['hi'], places=[]))
    for k in t:
        s = s.replace(f'"{k}": ' + json.dumps(t[k], ensure_ascii=False), f'"{k}": ' + json.dumps(new[k], ensure_ascii=False))
    assert json.loads(s) == new; open(p, 'w', encoding='utf-8').write(s)
    print(sum(new[k] != t[k] for k in t), 'titles mended')
