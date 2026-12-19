"""The second look at our meanings of Sri Guru Granth Sahib (docs/MEANINGS.md; docs/HOW-TO.md, "Second look at our meanings"):
every shabad read again for hard words, lines whose link is not plain and images not seen; only the weak ones rewritten; each
shabad's summary written. The batches live in a folder outside the repository (the published translations in them are copyright).

  prepare DIR FIRST LAST --db DATABASE [--lines 400] [--from NN] [--done FILE …]   batches NN… of the verses FIRST..LAST: batch-NN.ids, batch-NN.md (each
                        verse with our present meaning, line by line, its footnotes, and where the same shabad stands again), and
                        refs.json (the published translations by verse)
  refs DIR ID           the published translations of a verse, line by line: to check a reading, never to copy
  check DIR NN          the writer's batch-NN.changes.json and batch-NN.summary.json: form, hard words left, runs shared with a translation
  fill DIR              writes batch-NN.pa.json / .en.json for apply_batches.py: the changed verses new, the others as they are
  twins                 a shabad that stands twice takes, at its later places, the lines and the summary of its first (titles their own)

Each but twins takes --work japji-sahib or --work sukhmani-sahib for a bani that the Granth takes whole, with its meaning, from its own work.
"""
import argparse, glob, json, os, re, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'meanings')]
import jsonio, overlap
W = os.path.join(REPO, 'tools', 'works', 'guru-granth-sahib')
LG = ('pa', 'en')
SRC = {'sahib-singh': ('pa', 'Darpan'), 'faridkot': ('pa', 'Faridkot'), 'manmohan-singh': ('pa', 'Manmohan Singh'), 'sant-singh-khalsa': ('en', 'Sant Singh Khalsa')}
# words of the commentaries that a Punjabi speaker does not use at home (tools/meanings/style.md §13): looked at again wherever one is left
HARD = 'ਸ਼ੂਮ ਇਸਤਰੀ ਮਨੋਰਥ ਅਡੰਬਰ ਵਿਅਰਥ ਕਸ਼ਟ ਕਲੇਸ਼ ਪ੍ਰਾਣੀ ਵਰਖਾ ਉਪਰੰਤ ਸੁਗੰਧ ਉਪਜ ਸਮੂਹ ਬਿਰਤੀ ਵਗਾਰ ਨਾਸ਼ਵੰਤ ਅਪਹੁੰਚ ਸਦਾ-ਥਿਰ ਨਿਰਲੇਪ ਸੱਖਣਾ ਗ੍ਰਸ ਖੁਆਰ ਆਤਮਕ ਵਿਆਪਕ ਦ੍ਰਿੜ੍ਹ ਉੱਦਮ ਪ੍ਰਵਿਰਤ ਸੰਤਾਪ ਬਿਧੀ ਜੁਗਤੀ ਅਨੁਸਾਰੀ'.split()

def load(p): return json.load(open(p, encoding='utf-8'))
def use(work): global W; W = os.path.join(REPO, 'tools', 'works', work)
def items(): return load(os.path.join(REPO, 'library', load(os.path.join(W, 'work.json'))['path'], 'work.json'))['items']
def ours(): return {lg: load(os.path.join(W, 'meanings', lg, 'scriptures.json')) for lg in LG}
def pieces(t): return t if isinstance(t, list) else [t]
def key(l):   # a verse line without its vowel signs, numbers and Rahao: spellings differ from one place of the Granth to another
    l = re.sub(r'ਰਹਾਉ( ਦੂਜਾ)?|[॥।੦-੯0-9]', ' ', l); return re.sub(r'[\u0A01-\u0A03\u0A3C-\u0A4D\u0A51\u0A70\u0A71\u0A75\s]+', '', l)
def keys(x):   # {line number: key} of the lines that are the shabad's own (titles left out)
    tl = set(x.get('tl') or []); return {k: key(l) for k, l in enumerate(x['v']) if k not in tl and 'ਸਤਿਗੁਰ ਪ੍ਰਸਾਦਿ' not in l and 'ਮਹਲਾ' not in l and len(key(l)) > 5}
def twins():
    """[[verse at its first place, the same verse at a later one, [(line there, line here)…]]…]: nine lines in ten the same."""
    IT = items(); K = {x['id']: keys(x) for x in IT}; at = {}; out = []
    for x in IT:
        mine = K[x['id']]; hits = {}
        for l in mine.values():
            for i in at.get(l, ()): hits[i] = hits.get(i, 0) + 1
        best = max(hits, key=hits.get, default=None)
        if best and len(mine) > 1 and hits[best] >= .85 * max(len(mine), len(K[best])):
            rev = {l: k for k, l in reversed(K[best].items())}; out.append([best, x['id'], [(rev[l], k) for k, l in mine.items() if l in rev]])
        else:
            for l in set(mine.values()): at.setdefault(l, []).append(x['id'])
    return out

def bani_refs(db):
    """{verse: {source: [its translations]}} for a bani of its own work: its lines are found in the Granth's by their letters, in order."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'works', 'guru-granth-sahib', 'source')); import shabados, gurbani_prepare as G
    rows = [l for l in (r.rstrip('\n').split('\t') for r in open(shabados.EXTRACT, encoding='utf-8') if not r.startswith('#'))]
    L = [(r[3], key(shabados.line(r[7]))) for r in rows if len(r) > 7 and r[3] and r[7]]; text = ''.join(k for _, k in L); at = {}; n = 0
    for i, k in L:
        for c in range(n, n + len(k)): at[c] = i
        n += len(k)
    TR = {f: shabados.translations(db, s) for s, (f, _) in G.SOURCES.items()}; out = {}; pos = 0; lost = []
    for x in items():
        k = ''.join(key(l) for l in x['v']); s = text.find(k, pos)
        if s < 0 or not k: lost.append(x['id']); continue
        pos = s + len(k); ids = list(dict.fromkeys(at[c] for c in range(s, pos)))
        out[x['id']] = {f[3:] + '.' + f[:2]: [(T.get(i) or ('', ''))[0] or '' for i in ids] for f, T in TR.items()}
    if lost: print('no translations found for', lost)
    return out

def prepare(a):
    import sqlite3
    if a.work == 'guru-granth-sahib':
        sys.argv = ['gurbani_prepare.py', a.dir + '/.raw', a.first, a.last, '--db', a.db, '--lines', '100000']
        import gurbani_prepare; gurbani_prepare.main()
    refs = {} if a.work == 'guru-granth-sahib' else bani_refs(a.db)
    for f in glob.glob(a.dir + '/.raw/copied-*.json'):
        m = re.match(r'copied-(pa|en)-(.+)\.json', os.path.basename(f))
        for k, t in load(f)['m'].items(): refs.setdefault(k, {})[f'{m[2]}.{m[1]}'] = t
    rp = a.dir + '/refs.json'; old = load(rp) if os.path.exists(rp) else {}; old.update(refs); json.dump(old, open(rp, 'w'), ensure_ascii=False)
    done = {k for f in a.done or [] for k in load(f)}
    O = ours(); IT = [x for x in items()]; ids = [x['id'] for x in IT]; later = {b: a1 for a1, b, _ in twins()} if a.work == 'guru-granth-sahib' else {}; tw = {}
    for b, a1 in later.items(): tw.setdefault(a1, []).append(b)
    take = [x for x in IT[ids.index(a.first):ids.index(a.last) + 1] if x['id'] in O['pa']['m'] and x['id'] not in later and x['id'] not in done]   # a shabad that stood before takes its lines from there (twins)
    total = sum(len(x['v']) for x in take); n = max(1, round(total / a.lines)); size = total / n; cur, acc, out = [], 0, []
    for x in take:
        cur.append(x); acc += len(x['v'])
        if acc >= size * (len(out) + 1) - 2: out.append(cur); cur = []
    if cur: out.append(cur)
    for k, b in enumerate(out):
        nn = f'{a.start + k:02d}'; open(f'{a.dir}/batch-{nn}.ids', 'w').write('\n'.join(x['id'] for x in b) + '\n'); h = ''
        for x in b:
            i = x['id']; h += f"\n## {i}" + (f"   (the same shabad at {', '.join(tw[i])})" if i in tw else '') + '\n'
            for j, l in enumerate(x['v']): h += f"{j} {l}\n  pa {pieces(O['pa']['m'][i])[j]}\n  en {pieces(O['en']['m'][i])[j]}\n"
            for t in O['en'].get('footnotes', {}).get(i, []): h += f'  footnote: {t}\n'
        open(f'{a.dir}/batch-{nn}.md', 'w').write(h); print(nn, b[0]['id'], '…', b[-1]['id'], len(b), 'verses', sum(len(x['v']) for x in b), 'lines', len(h), 'characters')

def refs(a):
    r = load(a.dir + '/refs.json').get(a.id, {})
    for k, t in r.items(): print(f'[{k}]', ' / '.join(x for x in pieces(t) if x))

def check(a):
    p = f'{a.dir}/batch-{a.nn}'; C = load(p + '.changes.json'); S = load(p + '.summary.json'); I = {x['id']: x for x in items()}; O = ours(); ids = open(p + '.ids').read().split(); bad = []; look = []
    R = load(a.dir + '/refs.json')
    for i, c in C.items():
        if i not in ids: bad.append(f'{i}: not in this batch'); continue
        for lg in LG:
            t = c.get(lg); now = pieces(O[lg]['m'][i])
            if not isinstance(t, list) or len(t) != len(I[i]['v']): bad.append(f'{i} {lg}: {len(t or [])} pieces for {len(I[i]["v"])} lines'); continue
            for j, (n, o) in enumerate(zip(t, now)):
                if bool(n.strip()) != bool(o.strip()): bad.append(f'{i} {lg} line {j}: empty where the present meaning is not, or the other way')
                if re.search('[॥\u0900-\u0963]|[\\[\\]]', n): bad.append(f'{i} {lg} line {j}: a verse number, Devanagari or a square bracket')
                if lg == 'pa' and re.search('[‘’“”"]', n): bad.append(f'{i} pa line {j}: a quotation mark')
        for k, t in R.get(i, {}).items():   # (title lines, ours and settled, are not counted)
            lg = k.split('.')[-1]; now = pieces(O[lg]['m'][i]); a1, b1 = ' '.join(x for x, y in zip(c.get(lg) or [], now) if x != y), ' '.join(pieces(t))
            n = overlap_run(a1, b1)
            if n >= 10: bad.append(f'{i} {lg}: {n} words in a row shared with {k}')
            elif n >= 8: look.append(f'{i} {lg}: {n} words in a row shared with {k}')
            elif overlap_run(' '.join(c.get(lg) or []), b1) >= 10: look.append(f'{i} {lg}: 10 words in a row shared with {k} where the kept lines are counted too (the export stops on it when the library carries {k})')
    for i, s in S.items():
        if i not in ids: bad.append(f'summary {i}: not in this batch')
        elif not (s.get('pa', '').strip() and s.get('en', '').strip()): bad.append(f'summary {i}: both languages, or none')
        elif len(re.findall('[।.?!]', s['en'])) > 4: look.append(f'summary {i}: more than three sentences?')
    for i in ids:
        t = ' '.join((C.get(i) or {}).get('pa') or pieces(O['pa']['m'][i])); w = [x for x in HARD if re.search('(?<![\u0A00-\u0A7F])' + x, t)]
        if w: look.append(f"{i}{'' if i in C else ' (kept)'}: {' '.join(w)}")
    print(f'{len(C)} of {len(ids)} verses rewritten, {len(S)} summaries'); print('\n'.join('FAIL ' + x for x in bad)); print('\n'.join('look ' + x for x in look)); print(f'{len(bad)} failures'); return not bad

def overlap_run(x, y):
    f = lambda s: re.findall('[\u0A00-\u0A7F]+|[a-z]+', s.lower()); x, y = f(x), f(y); best = 0; prev = {}
    at = {}
    for j, w in enumerate(y): at.setdefault(w, []).append(j)
    for w in x:
        cur = {j: prev.get(j - 1, 0) + 1 for j in at.get(w, [])}; prev = cur
        if cur: best = max(best, max(cur.values()))
    return best

def fill(a):
    O = ours()
    for f in sorted(glob.glob(a.dir + '/batch-*.ids')):
        p = f[:-4]; C = load(p + '.changes.json')
        for lg in LG: json.dump({i: C[i][lg] if i in C else O[lg]['m'][i] for i in open(f).read().split()}, open(f'{p}.{lg}.json', 'w'), ensure_ascii=False, indent=1)
    print('filled')

def same(a):
    O = ours(); sp = lambda lg: os.path.join(W, 'summary', lg, 'scriptures.json'); S = {lg: load(sp(lg)) for lg in LG}; n = 0; missed = []
    for A, B, pairs in twins():
        if B not in O['pa']['m']: continue
        if A not in O['pa']['m'] or any(len(O[lg]['m'][A]) <= x for lg in LG for x, _ in pairs): missed.append((A, B)); continue
        for lg in LG:
            s, t = O[lg]['m'][A], list(O[lg]['m'][B])
            for x, y in pairs:
                if s[x].strip() and t[y].strip(): t[y] = s[x]
            if t != O[lg]['m'][B]: O[lg]['m'][B] = t; n += 1
            if A in S[lg]['m']: S[lg]['m'][B] = S[lg]['m'][A]
    if missed: print('their first place has no meaning of the Granth (see to these by hand):', missed)
    order = [x['id'] for x in items()]
    for lg in LG:
        S[lg]['m'] = {i: S[lg]['m'][i] for i in order if i in S[lg]['m']}; jsonio.dump_meanings(os.path.join(W, 'meanings', lg, 'scriptures.json'), O[lg]); jsonio.dump_meanings(sp(lg), S[lg])
    print(n, 'meanings taken from the first place')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sub = ap.add_subparsers(dest='do', required=True)
    p = sub.add_parser('prepare'); p.add_argument('dir'); p.add_argument('first'); p.add_argument('last'); p.add_argument('--db', required=True); p.add_argument('--lines', type=int, default=400); p.add_argument('--from', dest='start', type=int, default=1); p.add_argument('--done', nargs='*', help='changes.json files of batches already done: their verses are left out')
    p = sub.add_parser('refs'); p.add_argument('dir'); p.add_argument('id')
    p = sub.add_parser('check'); p.add_argument('dir'); p.add_argument('nn')
    p = sub.add_parser('fill'); p.add_argument('dir'); sub.add_parser('twins')
    for p in sub.choices.values(): p.add_argument('--work', default='guru-granth-sahib')
    a = ap.parse_args(); use(a.work if a.do != 'twins' else 'guru-granth-sahib')
    if a.do == 'check': sys.exit(0 if check(a) else 1)
    {'prepare': prepare, 'refs': refs, 'fill': fill, 'twins': same}[a.do](a)
