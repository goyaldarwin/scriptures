"""Our English of the Mahābhārata (meanings/en/scriptures.json), written from the Sanskrit in batches of whole adhyāyas.

    python3 tools/works/mahabharata/source/english.py split [N]        source/english/batches.json: about N verses a batch (once)
    python3 tools/works/mahabharata/source/english.py work NNN OUT     batch NNN to read: each verse's Sanskrit, and Gita Press's Hindi where it stands
    python3 tools/works/mahabharata/source/english.py check NNN        the form of source/english/NNN.tsv
    python3 tools/works/mahabharata/source/english.py side NNN OUT     the batch with its English beside it, for the checker
    python3 tools/works/mahabharata/source/english.py add NNN ...      checked batches into meanings/en/scriptures.json; their tsv goes
    python3 tools/works/mahabharata/source/english.py status | names

NNN.tsv: one verse a line, "id<TAB>English"; "@1.2<TAB>a plain English title" for each adhyāya (kept in source/titles_en.tsv);
"checked" alone on the last line once the second reader is done. The closing words (iti) and the Bhagavad Gītā's verses (6.25–6.42, our
own meanings of that work) are not written by hand: `add` makes them.
"""
import collections, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(os.path.dirname(W)))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
E = os.path.join(HERE, 'english'); OUT = os.path.join(W, 'meanings', 'en', 'scriptures.json')
SAID = re.compile(r'(उवाच|वाच|ऊचुः|ूचुः|ऊचतुः|ूचतुः)$')
ABOUT = ("English meaning written for this library (en-scriptures): from each verse of the Gita Press text, with Gita Press's Hindi as the guide to the traditional "
         "sense and Monier-Williams and Apte for the words, then read against the verse by a second reader (source/english.py); the Bhagavad Gītā's verses have this "
         "library's meanings of that work; the closing words are made in one pattern.")
PARVA = ('Ādi Sabhā Vana Virāṭa Udyoga Bhīṣma Droṇa Karṇa Śalya Sauptika Strī Śānti Anuśāsana Āśvamedhika Āśramavāsika Mausala Mahāprasthānika Svargārohaṇa').split()

def text():
    """[(id, type, section, [lines])] in order, and {section: Hindi title}."""
    out, titles, sec, top = [], {}, None, None
    for l in open(os.path.join(W, 'text.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('@section'): sec = l.split()[1]; continue
        if l.startswith('@topic'): titles.setdefault(sec, l[7:]); continue
        if not l or l[0] in '#@': continue
        m = re.match(r'\[(\S+) (\S+)(?: .*)?\]$', l)
        if m: out.append((m[1], m[2], sec, [])); continue
        out[-1][3].append(l)
    return out, titles
def hindi(): return json.load(open(os.path.join(W, 'meanings', 'hi', 'gitapress.json'), encoding='utf-8'))['m']
def batches(): return json.load(open(os.path.join(E, 'batches.json'), encoding='utf-8'))
def gita(sec): p, _, a = sec.partition('.'); return p == '6' and a.isdigit() and 25 <= int(a) <= 42
def byhand(x): return x[1] != 'iti' and not gita(x[2])
def tsv(n): return os.path.join(E, f'{int(n):03d}.tsv')

def split(size=600):
    T, _ = text(); secs = collections.OrderedDict()
    for x in T:
        if byhand(x): secs.setdefault(x[2], 0); secs[x[2]] += 1
    out, cur, n = [], [], 0
    for s, k in secs.items():
        if cur and (n + k / 2 > size or s.split('.')[0] != cur[-1].split('.')[0] and n > size / 3): out.append(cur); cur, n = [], 0
        cur.append(s); n += k
    out.append(cur); os.makedirs(E, exist_ok=True)
    json.dump({f'{i + 1:03d}': b for i, b in enumerate(out)}, open(os.path.join(E, 'batches.json'), 'w'), indent=0); print(len(out), 'batches')

def of(n):
    T, titles = text(); S = set(batches()[f'{int(n):03d}']); return [x for x in T if x[2] in S and byhand(x)], titles, T
def read(n):
    d, t, ck = {}, {}, False
    for l in open(tsv(n), encoding='utf-8'):
        l = l.rstrip('\n')
        if l == 'checked': ck = True; continue
        if not l.strip(): continue
        k, _, v = l.partition('\t')
        if k in d or k in t: raise SystemExit(f'{k} twice')
        (t if k.startswith('@') else d)[k.lstrip('@')] = v.strip()
    return d, t, ck

def work(n, out, side=False):
    X, titles, T = of(n); H = hindi(); d = read(n)[0] if side else {}; s, sec = [], None
    ids = [x[0] for x in T]; i = ids.index(X[0][0]); before = [x for x in T[max(0, i - 4):i] if x[1] != 'iti']
    if before and not side: s += ['(just before this batch)'] + [f'{x[0]} ' + ' / '.join(x[3]) + (f'\n   हि {H[x[0]]}' if x[0] in H else '') for x in before] + ['']
    for x in X:
        if x[2] != sec: sec = x[2]; s += ['', f'=== {sec} {titles.get(sec, "").split(" | ")[0]}']
        s.append(f'{x[0]} ' + ' / '.join(x[3]))
        if side: s.append(f'   EN {d.get(x[0], "MISSING")}')
        if x[0] in H: s.append(f'   हि {H[x[0]]}')
    open(out, 'w', encoding='utf-8').write('\n'.join(s) + '\n'); print(len(X), 'verses')

def check(n, quiet=False):
    X, _, _ = of(n); d, t, ck = read(n); bad, look = [], []
    ids = [x[0] for x in X]; bad += [f'{k}: missing' for k in ids if not d.get(k)] + [f'{k}: not in this batch' for k in d if k not in set(ids)]
    bad += [f'@{s}: no title' for s in batches()[f'{int(n):03d}'] if not t.get(s)]
    for x in X:
        v = d.get(x[0], '')
        if not v: continue
        if re.search('[\u0900-\u097f]', v): bad.append(f'{x[0]}: Devanagari')
        if unicodedata.normalize('NFC', v) != v or 'ṁ' in v or 'r̥' in v: bad.append(f'{x[0]}: NFC, ṃ and ṛ')
        if re.search(r'["“”]', v): bad.append(f'{x[0]}: quotation marks')
        if re.search(r'\(\d|॥|\d\)', v): bad.append(f'{x[0]}: a verse number')
        sp = [i for i, l in enumerate(x[3]) if SAID.search(l.strip(' ।()')) and len(l.split()) <= 3]
        if sp and not re.search(r' (said|asked|replied|spoke)( to [^:]{2,40})?:', v): bad.append(f'{x[0]}: has a speaker\'s line, no "said:"')
        w, sw = len(v.split()), len(' '.join(x[3]).split())
        if w < sw * 0.75 or w > sw * 5 + 12: look.append(f'{x[0]}: {w} words for {sw}')
    if not quiet:
        for b in bad[:40]: print('FAIL', b)
        for b in look[:25]: print('look', b)
        print(f'{int(n):03d}: {len(d)} of {len(ids)} verses, {len(bad)} failures{", checked" if ck else ""}')
    return not bad and ck if quiet else not bad

def ordinal(n):
    n = int(n); return f'{n}{"th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")}'
def add(ns):
    T, _ = text(); D = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {'m': {}}; m = D['m']; p = os.path.join(HERE, 'titles_en.tsv')
    tt = dict(l.rstrip('\n').split('\t', 1) for l in open(p, encoding='utf-8')) if os.path.exists(p) else {}
    for n in ns:
        assert check(n, quiet=True), f'{n} does not pass, or is not checked'
        d, t, _ = read(n); m.update(d); tt.update(t)
    have = {x[2] for x in T if x[0] in m}
    G = {l: json.load(open(os.path.join(REPO, 'tools', 'works', 'bhagavad-gita', 'meanings', 'en', 'scriptures.json'), encoding='utf-8')) for l in ['en']}['en']['m']
    for k, ty, s, ls in T:
        if ty == 'iti' and (s in have or gita(s) and '6.24' in have):
            a = s.split('.'); m[k] = f'Thus ends the {ordinal(a[1])} adhyāya of the {PARVA[int(a[0]) - 1]}-parva in the revered Mahābhārata.' if a[1].isdigit() else 'Thus it ends.'
        elif gita(s) and '6.24' in have:
            g = re.match(r'6\.(\d+)\.(\d+)$', k); v = G.get(f'{int(g[1]) - 24}.{int(g[2]) + (g[1] == "37")}') if g else None   # our Gītā's thirteenth chapter opens with Arjuna's question, which this book does not number
            if v: m[k] = v if isinstance(v, str) else ' '.join(y for y in v if y)
    for k, v in {'6.34.40d1': '6.34.41', '6.39.2d1': '6.39.1'}.items():   # the book prints the verse a second time, in its notes
        if v in m: m[k] = m[v]
    order = [x[0] for x in T]; miss = [k for k in order if k not in m]
    D = {'about': ABOUT, 'order': 2, 'numbers': 'verse', **({'partial': True} if miss else {}), 'm': {k: m[k] for k in order if k in m}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True); jsonio.dump_meanings(OUT, D)
    secs = list(dict.fromkeys(x[2] for x in T)); open(p, 'w', encoding='utf-8').write(''.join(f'{s}\t{tt[s]}\n' for s in secs if s in tt))
    for n in ns: os.remove(tsv(n))
    print(f'{len(D["m"])} of {len(order)} verses have our English')

def status():
    m = json.load(open(OUT, encoding='utf-8'))['m'] if os.path.exists(OUT) else {}; T, _ = text(); first = {}
    for x in T:
        if byhand(x): first.setdefault(x[2], x[0])
    r = collections.OrderedDict()
    for n, s in batches().items():
        k = 'in the library' if first[s[0]] in m else 'to do' if not os.path.exists(tsv(n)) else 'checked' if read(n)[2] else 'written'
        r.setdefault(k, []).append(n)
    for k, v in r.items(): print(k, len(v), ' '.join(v))

def names():
    """Each speaker's line, with the names our English gives it (one name, one spelling)."""
    m = dict(json.load(open(OUT, encoding='utf-8'))['m']) if os.path.exists(OUT) else {}; T, _ = text(); c = collections.defaultdict(collections.Counter)
    for n in batches():
        if os.path.exists(tsv(n)): m.update(read(n)[0])
    for x in T:
        if x[0] in m and x[1] != 'iti' and SAID.search(x[3][0].strip(' ।()')) and len(x[3][0].split()) <= 3: c[x[3][0].strip(' ।()')][re.split(r' (?:said|asked|replied|spoke)\b', m[x[0]])[0][:40]] += 1
    for k, v in c.items():
        if len(v) > 1: print(k, dict(v))

if __name__ == '__main__':
    a = sys.argv[1:]; c = a[0] if a else ''
    if c == 'split': split(*map(int, a[1:2]))
    elif c == 'work': work(a[1], a[2])
    elif c == 'side': work(a[1], a[2], True)
    elif c == 'check': sys.exit(0 if check(a[1]) else 1)
    elif c == 'add': add(a[1:])
    elif c == 'status': status()
    elif c == 'names': names()
    else: print(__doc__)
