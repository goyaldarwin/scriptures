"""The footnotes of Sri Guru Granth Sahib, with the facts each one states and where each fact comes from.

tools/works/guru-granth-sahib/footnotes/ is where the footnotes are written and corrected; the footnotes in
meanings/{pa,en}/scriptures.json are made from it:
    batches.json   the batches: each one's verse ids, in order
    shared.json    a person, story, custom or belief that comes up in many shabads, written once: {key: {pa, en, facts}}
    NN.json        one batch: {"notes": {id: [{"key": ..} | {"pa", "en", "facts"}]}, "dropped", "meaning_fixes", "checked"}
To correct a footnote, change it there (a shared one once, for every shabad) and run `apply`.

    python3 tools/meanings/footnotes.py split [WORDS]     make batches.json (once; about WORDS English words each)
    python3 tools/meanings/footnotes.py work NN OUT       write batch NN's verses, meanings and present footnotes to OUT
    python3 tools/meanings/footnotes.py show ID ...       a verse: Gurmukhi, both meanings, present footnotes
    python3 tools/meanings/footnotes.py check NN [--final]   a batch's form; --final: every fact checked too
    python3 tools/meanings/footnotes.py apply NN ... | all   write the batches' footnotes (and settled meaning fixes) to the meanings
    python3 tools/meanings/footnotes.py same              the meanings' footnotes equal what the applied batches make
    python3 tools/meanings/footnotes.py status            which batches are to do, written, checked, applied
    python3 tools/meanings/footnotes.py find WORD         every footnote and fact with a word, and where it is written
"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
W = os.path.join(REPO, 'tools', 'works', 'guru-granth-sahib'); F = os.path.join(W, 'footnotes')
TYPES = ('scripture', 'commentary', 'history', 'tradition', 'language')
# bookish Punjabi the owner found hard, with the everyday word
HARD = {'ਅਪਵਿੱਤਰਤਾ': 'ਅਸ਼ੁੱਧ', 'ਸਾਮੀ ਮਤ': 'ਯਹੂਦੀ, ਈਸਾਈ ਅਤੇ ਮੁਸਲਮਾਨ', 'ਧਰਮ-ਪੁਸਤਕ': 'ਧਾਰਮਿਕ ਕਿਤਾਬ', 'ਮਨੌਤ': 'ਮੰਨਿਆ ਜਾਂਦਾ ਹੈ', 'ਮੋਏ': 'ਮਰੇ ਹੋਏ',
        'ਪ੍ਰਾਣੀ': 'ਬੰਦਾ', 'ਨਿਆਂਕਾਰ': 'ਜੱਜ', 'ਵਰਖਾ': 'ਮੀਂਹ', 'ਬਿਸਾਤ': 'ਬੋਰਡ', 'ਉਪਰੰਤ': 'ਤੋਂ ਬਾਅਦ', 'ਨਮਿਤ': 'ਦੇ ਨਾਂ ਤੇ', 'ਪਰਥਾਇ': 'ਬਾਰੇ',
        'ਦ੍ਰਿਸ਼ਟਾਂਤ': 'ਮਿਸਾਲ', 'ਪ੍ਰਤੀਕ': 'ਨਿਸ਼ਾਨੀ', 'ਲਿਖਾਰੀ': 'ਮੁਨਸ਼ੀ / ਲਿਖਣ ਵਾਲਾ', 'ਜਲ ': 'ਪਾਣੀ', 'ਇਸਤਰੀ': 'ਔਰਤ', 'ਸੰਗਿਆ': 'ਨਾਂ', 'ਚਾਵਲ': 'ਚੌਲ', 'ਪਿੰਨ': 'ਪਿੰਡ'}

def load(p): return json.load(open(p, encoding='utf-8'))
def save(p, d): open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
def mpath(l): return os.path.join(W, 'meanings', l, 'scriptures.json')
def bpath(n): return os.path.join(F, f'{int(n):02d}.json')
def batches(): return load(os.path.join(F, 'batches.json'))
def shared(): return load(os.path.join(F, 'shared.json'))
def words(v): return len(' '.join(x or '' for x in v).split())

def split(size=12000):
    m = load(mpath('en'))['m']; out, cur, n = [], [], 0
    for k in m:
        if cur and n + words(m[k]) > size: out.append(cur); cur, n = [], 0
        cur.append(k); n += words(m[k])
    out.append(cur); save(os.path.join(F, 'batches.json'), {f'{i + 1:02d}': b for i, b in enumerate(out)}); print(len(out), 'batches')

def verse(k, E, P, gur=None):
    s = [f'## {k}']
    if gur is not None: s += gur
    s += [f'{i}. {x}' for i, x in enumerate(E['m'][k]) if x]
    if gur is not None: s += [f'{i}. {x}' for i, x in enumerate(P['m'][k]) if x]
    for i, (a, b) in enumerate(zip(E['footnotes'].get(k, []), P['footnotes'].get(k, []))): s += [f'  NOTE {i} en: {a}', f'  NOTE {i} pa: {b}']
    return '\n'.join(s)

def gurmukhi(ids):
    out, cur = {}, None
    for l in open(os.path.join(W, 'text.txt'), encoding='utf-8'):
        l = l.rstrip('\n'); h = re.match(r'\[(\S+) ?.*\]$', l)
        if h: cur = h[1]; continue
        if l.startswith('@'): cur = None
        if cur in ids and l: out.setdefault(cur, []).append(l)
    return out

def expand(note, sh):
    return {**sh[note['key']], 'key': note['key']} if 'key' in note else note

def check(n, final=False, quiet=False):
    """The form of a batch: every verse's notes whole in both languages, each fact with its source, no note lost."""
    d, sh, E, P = load(bpath(n)), shared(), load(mpath('en')), load(mpath('pa')); ids = set(batches()[f'{int(n):02d}']); bad, warn = [], []
    applied = d.get('applied')
    for k, notes in d['notes'].items():
        if k not in ids: bad.append(f'{k}: not in this batch')
        seen = set()
        for i, x in enumerate(notes):
            at = f'{k}[{i}]'
            if 'key' in x:
                if x['key'] not in sh: bad.append(f'{at}: no shared note {x["key"]}')
                if x['key'] in seen: bad.append(f'{at}: {x["key"]} twice')
                seen.add(x['key']); continue
            for l in ('pa', 'en'):
                t = x.get(l, '')
                if not t.strip(): bad.append(f'{at}: no {l}')
                if unicodedata.normalize('NFC', t) != t: bad.append(f'{at}: {l} not NFC')
                if re.search('[\u0900-\u0963\u0966-\u097f]', t): bad.append(f'{at}: Devanagari in {l}')
                if len(t.split()) > 75: warn.append(f'{at}: {l} is {len(t.split())} words')
            if x.get('pa') and x['pa'][-1] not in '।)': bad.append(f'{at}: pa does not end with ।')
            warn += [f'{at}: {h} → {e}' for h, e in HARD.items() if h in x.get('pa', '')]
            if not x.get('facts'): bad.append(f'{at}: no facts')
            for f in x.get('facts', []):
                if f.get('type') not in TYPES: bad.append(f'{at}: fact type {f.get("type")}')
                if not f.get('fact') or not f.get('source'): bad.append(f'{at}: a fact without its source')
                if final and f.get('check') not in ('confirmed', 'corrected'): bad.append(f'{at}: fact not checked: {f.get("fact", "")[:60]}')
    if not applied:   # every footnote there before is kept (from) or dropped with a reason
        for k in ids:
            old = len(E['footnotes'].get(k, [])); got = {j for x in d['notes'].get(k, []) for j in x.get('from', [])} | {x['from'] for x in d.get('dropped', {}).get(k, [])}
            if set(range(old)) - got: bad.append(f'{k}: present footnote(s) {sorted(set(range(old)) - got)} neither kept nor dropped')
        for x in d.get('meaning_fixes', []):
            m = {'en': E, 'pa': P}.get(x.get('lang'), E)['m'].get(x.get('id'))
            if not m or not 0 <= x['line'] < len(m) or m[x['line']] != x['now']: bad.append(f'meaning fix {x.get("id")} line {x.get("line")}: "now" is not the line there')
    if final and not d.get('checked'): bad.append('not marked checked')
    if not quiet:
        for b in bad[:60]: print('FAIL', b)
        for b in warn[:60]: print('look', b)
        print(f'batch {int(n):02d}: {len(d["notes"])} verses with footnotes, {sum(map(len, d["notes"].values()))} footnotes, {len(bad)} failures')
    return not bad

def made(d, sh, l): return {k: [expand(x, sh)[l] for x in v] for k, v in d['notes'].items() if v}

def apply(ns):
    sh = shared(); B = batches(); E, P = load(mpath('en')), load(mpath('pa'))
    for n in ns:
        assert check(n, final=True, quiet=True), f'batch {n} does not pass check --final'
        d = load(bpath(n))
        if not d.get('applied'):   # the words of a dropped footnote stay in the record
            for k, v in d.get('dropped', {}).items():
                for x in v: x.update(en=E['footnotes'][k][x['from']], pa=P['footnotes'][k][x['from']])
        for l, M in (('en', E), ('pa', P)):
            for k in B[f'{int(n):02d}']: M['footnotes'].pop(k, None)
            M['footnotes'].update(made(d, sh, l))
            if not d.get('applied'):
                for x in d.get('meaning_fixes', []):
                    if x['lang'] == l and x.get('check') == 'confirmed': M['m'][x['id']][x['line']] = x['new']
        d['applied'] = True; save(bpath(n), d)
    for l, M in (('en', E), ('pa', P)): jsonio.dump_meanings(mpath(l), M)
    print('applied', len(ns), 'batches')

def done(): return [n for n in batches() if os.path.exists(bpath(n)) and load(bpath(n)).get('applied')]

def same():
    sh, B, bad = shared(), batches(), []
    for l in ('en', 'pa'):
        M = load(mpath(l))['footnotes']
        for n in done():
            new = made(load(bpath(n)), sh, l); bad += [(l, k) for k in B[n] if M.get(k, []) != new.get(k, [])]
    print('the footnotes are what footnotes/ makes' if not bad else f'{len(bad)} differ: {bad[:8]}'); return not bad

def status():
    row = {}
    for n, ids in batches().items():
        s = 'to do'
        if os.path.exists(bpath(n)):
            d = load(bpath(n)); s = 'applied' if d.get('applied') else 'checked' if d.get('checked') else 'written'
        row.setdefault(s, []).append(f'{n} ({ids[0]}–{ids[-1]})')
    for s, v in row.items(): print(f'{s}: {len(v)}: ' + ', '.join(v))

def find(w):
    for p in [os.path.join(F, 'shared.json')] + [bpath(n) for n in batches() if os.path.exists(bpath(n))]:
        d = load(p); it = d.items() if 'notes' not in d else [(k, x) for k, v in d['notes'].items() for x in v if 'key' not in x]
        for k, x in it:
            if w.lower() in json.dumps(x, ensure_ascii=False).lower(): print(os.path.basename(p), k, '|', x['en'], '|', '; '.join(f['source'] for f in x['facts']))

def main(a):
    c = a[0] if a else ''
    if c == 'split': split(*map(int, a[1:2]))
    elif c in ('work', 'show'):
        E, P = load(mpath('en')), load(mpath('pa'))
        if c == 'work': open(a[2], 'w', encoding='utf-8').write('\n'.join(verse(k, E, P) for k in batches()[f'{int(a[1]):02d}']) + '\n')
        else:
            g = gurmukhi(set(a[1:])); print('\n\n'.join(verse(k, E, P, g.get(k, [])) for k in a[1:]))
    elif c == 'check': sys.exit(0 if check(a[1], '--final' in a) else 1)
    elif c == 'apply': apply([n for n in batches() if os.path.exists(bpath(n)) and load(bpath(n)).get('checked')] if a[1:] == ['all'] else a[1:])
    elif c == 'same': sys.exit(0 if same() else 1)
    elif c == 'status': status()
    elif c == 'find': find(a[1])
    else: print(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
