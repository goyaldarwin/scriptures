"""Our footnotes and our commentaries, with the facts each one states and where each fact comes from.

A work's footnotes are written and corrected in tools/works/<work>/footnotes/ , its commentary in
tools/works/<work>/commentary-record/ ; the footnotes in meanings/<lang>/scriptures.json and the commentary
commentary/<lang>/scriptures.json are made from there (Hindi and English; Punjabi and English for the Granth):
    batches.json   the batches: each one's verse ids, in order
    shared.json    (footnotes) a person, story, custom or belief that comes up in many verses, written once: {key: {<lang>, en, facts}}
    NN.json        one batch: {"notes": {id: [{"key": ..} | {<lang>, "en", "facts"}]}, "dropped", "meaning_fixes", "checked"}
                   a commentary has one note a verse, and "skip": {id: why} for a verse that needs none
To correct one, change it there (a shared note once, for every verse) and run `apply`.

    python3 tools/meanings/footnotes.py [-w WORK] [-c] COMMAND ...      WORK: guru-granth-sahib when not given; -c: its commentary
    split [WORDS]          make batches.json (once; about WORDS English words each)
    work NN OUT            write batch NN's verses, meanings and present footnotes to OUT (-c: with the text and both meanings)
    show ID ...            a verse: its text, both meanings, present footnotes, commentary
    check NN [--final]     a batch's form; --final: every fact checked too
    tidy NN                a batch's Hindi in the spelling of our meanings (joined postpositions, लिये, no nukta on borrowed letters)
    apply NN ... | all     write the batches to the meanings (and settled meaning fixes) or to the commentary
    same                   the meanings' footnotes (the commentary) equal what the applied batches make
    status                 which batches are to do, written, checked, applied
    find WORD              every note and fact with a word, and where it is written
"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
GURBANI = ('guru-granth-sahib', 'japji-sahib', 'sukhmani-sahib')   # one set of shared notes, the Granth's; a bani's Hindi of a note is in it too ("hi")
def use(work='guru-granth-sahib', commentary=False):
    """The work, and which of its records: every command after this is about it."""
    global WID, W, F, CM, LANGS, B2
    WID, CM = work, commentary; W = os.path.join(REPO, 'tools', 'works', work); F = os.path.join(W, 'commentary-record' if CM else 'footnotes')
    have = [l for l in ('pa', 'hi') if os.path.exists(os.path.join(W, 'meanings', l, 'scriptures.json'))]   # a bani with a work of its own (Japji, Sukhmani) has both
    B2 = have[0] if have else 'hi'; LANGS = ('en', *(have or ['hi']))
    if CM and WID in GURBANI: LANGS = ('en', 'pa')   # a commentary on Gurbani is in Punjabi and English (the owner)
use()
OTHER = {'pa': ('\u0900-\u0963\u0966-\u097f', 'Devanagari'), 'hi': ('\u0a00-\u0a7f', 'Gurmukhi'), 'en': ('\u0900-\u097f\u0a00-\u0a7f', 'Indian letters')}
CM_HEAD = {'pa': {'title': {'hi': 'व्याख्या — शास्त्र', 'en': 'Commentary — Scriptures'}, 'order': 1},
           'hi': {'title': {'hi': 'व्याख्या — शास्त्र', 'en': 'Commentary — Scriptures'}, 'order': 1},
           'en': {'title': {'hi': 'व्याख्या — शास्त्र', 'en': 'Commentary — Scriptures'}, 'order': 2}}
CM_ABOUT = ("Our commentary, written for this library from the traditional commentaries, each named where its reading is given: made by tools/meanings/footnotes.py -c "
            "from commentary-record/, which holds the facts and the source of each.")
TYPES = ('scripture', 'commentary', 'history', 'tradition', 'language')
# bookish Punjabi the owner found hard, with the everyday word
HARD = {'ਅਪਵਿੱਤਰਤਾ': 'ਅਸ਼ੁੱਧ', 'ਸਾਮੀ ਮਤ': 'ਯਹੂਦੀ, ਈਸਾਈ ਅਤੇ ਮੁਸਲਮਾਨ', 'ਧਰਮ-ਪੁਸਤਕ': 'ਧਾਰਮਿਕ ਕਿਤਾਬ', 'ਮਨੌਤ': 'ਮੰਨਿਆ ਜਾਂਦਾ ਹੈ', 'ਮੋਏ': 'ਮਰੇ ਹੋਏ',
        'ਪ੍ਰਾਣੀ': 'ਬੰਦਾ', 'ਨਿਆਂਕਾਰ': 'ਜੱਜ', 'ਵਰਖਾ': 'ਮੀਂਹ', 'ਬਿਸਾਤ': 'ਬੋਰਡ', 'ਉਪਰੰਤ': 'ਤੋਂ ਬਾਅਦ', 'ਨਮਿਤ': 'ਦੇ ਨਾਂ ਤੇ', 'ਪਰਥਾਇ': 'ਬਾਰੇ',
        'ਦ੍ਰਿਸ਼ਟਾਂਤ': 'ਮਿਸਾਲ', 'ਪ੍ਰਤੀਕ': 'ਨਿਸ਼ਾਨੀ', 'ਲਿਖਾਰੀ': 'ਮੁਨਸ਼ੀ / ਲਿਖਣ ਵਾਲਾ', 'ਜਲ ': 'ਪਾਣੀ', 'ਇਸਤਰੀ': 'ਔਰਤ', 'ਸੰਗਿਆ': 'ਨਾਂ', 'ਚਾਵਲ': 'ਚੌਲ', 'ਪਿੰਨ': 'ਪਿੰਡ'}

# the Hindi spelling of our meanings (tools/meanings/style.md §4): (pattern, what it becomes); a letter is D, a word starts or ends where no D stands
D = '\u0900-\u0963\u0970-\u097f\u200c'
HINDI = [(r'([कखगजफ])\u093c', r'\1'), ('[\u0958-\u095b\u095e]', lambda m: dict(zip('\u0958\u0959\u095a\u095b\u095e', 'कखगजफ'))[m[0]]),
         (f'िए(?![{D}])', 'िये'), (f'(?<![{D}])जाए(?![{D}])', 'जाय'), (f'(?<![{D}])जाएँ(?![{D}])', 'जायँ'), (f'ाए(?![{D}])', 'ाये'), (f'ोए(?![{D}])', 'ोये'), (f'(?<![{D}])नए(?![{D}])', 'नये'),
         ('ाएग', 'ायेग'), (f'(?<![{D}])(ग|न)ई(?![{D}])', r'\1यी'), (f'(?<![{D}])गईं(?![{D}])', 'गयीं'), (f'(?<![{D}])आई(?![{D}])', 'आयी'), ('इसलिए', 'इसलिये'), ('चाहिए', 'चाहिये'), ('हुये', 'हुए'),
         (f'(?<![{D}])दुख', 'दुःख'), ('भगवान(?=[ ।,;?!ने को से का की के में पर]|$)(?!्)', 'भगवान्'), ('हनुमान(?=जी)', 'हनुमान्\u200c'),
         ('मंत्र', 'मन्त्र'), ('आनंद', 'आनन्द'), ('इंद्र', 'इन्द्र'), ('चंद्र', 'चन्द्र'), ('सुंदर', 'सुन्दर'), ('संबंध', 'सम्बन्ध'), ('ग्रंथ', 'ग्रन्थ'), ('शांत', 'शान्त'), ('गंधर्व', 'गन्धर्व'), ('पंडित', 'पण्डित'), ('ब्रह्मांड', 'ब्रह्माण्ड'),
         ('स्वतंत्र', 'स्वतन्त्र'), ('संपूर्ण', 'सम्पूर्ण'), ('परंपरा', 'परम्परा'), ('अंधकार', 'अन्धकार'), ('बंधन', 'बन्धन'), ('दंड', 'दण्ड'), ('अरविंद', 'अरविन्द'), ('वेदांत', 'वेदान्त'), ('कुंभ', 'कुम्भ'), ('पांडव', 'पाण्डव'), ('कांड', 'काण्ड'), (f'(?<![{D}])अंत(?![{D}])', 'अन्त'),
         (f'([{D}]) (ने|को|का|के|में)(?![{D}])', r'\1\2')]
def hindi(t):
    for a, b in HINDI: t = re.sub(a, b, t)
    return t

def load(p): return json.load(open(p, encoding='utf-8'))
def save(p, d): open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
def mpath(l): return os.path.join(W, 'meanings', l, 'scriptures.json')
def cpath(l): return os.path.join(W, 'commentary', l, 'scriptures.json')
def bpath(n): return os.path.join(F, f'{int(n):02d}.json')
def batches(): return load(os.path.join(F, 'batches.json'))
def spath(): return os.path.join(REPO, 'tools', 'works', 'guru-granth-sahib', 'footnotes', 'shared.json') if WID in GURBANI and not CM else os.path.join(F, 'shared.json')
def shared(): return load(spath()) if os.path.exists(spath()) else {}
def lines(v): return [v] if isinstance(v, str) else v
def words(v): return len(' '.join(x or '' for x in lines(v)).split())

def split(size=12000):
    m = load(mpath('en'))['m']; out, cur, n = [], [], 0
    for k in m:
        if cur and n + words(m[k]) > size: out.append(cur); cur, n = [], 0
        cur.append(k); n += words(m[k])
    out.append(cur); os.makedirs(F, exist_ok=True); save(os.path.join(F, 'batches.json'), {f'{i + 1:02d}': b for i, b in enumerate(out)}); print(len(out), 'batches')

def verse(k, E, P, gur=None):
    s = [f'## {k}']
    if gur is not None: s += gur
    s += [f'{i}. {x}' for i, x in enumerate(lines(E['m'][k])) if x]
    if gur is not None: s += [f'{i}. {x}' for i, x in enumerate(lines(P['m'].get(k, []))) if x]
    for i, (a, b) in enumerate(zip(E.get('footnotes', {}).get(k, []), P.get('footnotes', {}).get(k, []))): s += [f'  NOTE {i} en: {a}', f'  NOTE {i} {B2}: {b}']
    for l in LANGS[2:]:
        H = load(mpath(l)); s += [f'  {l.upper()} ' + ' / '.join(x or '' for x in lines(H['m'].get(k, [])))] + [f'  NOTE {i} {l}: {x}' for i, x in enumerate(H.get('footnotes', {}).get(k, []))]
    for l in LANGS:
        if os.path.exists(cpath(l)):
            t = load(cpath(l))['m'].get(k)
            if t: s.append(f'  COMMENTARY {l}: {t}')
    return '\n'.join(s)

def text(ids):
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
    d, sh, E, P = load(bpath(n)), shared(), load(mpath('en')), load(mpath(B2)); ids = set(batches()[f'{int(n):02d}']); bad, warn = [], []
    applied = d.get('applied')
    for k, notes in d['notes'].items():
        if k not in ids: bad.append(f'{k}: not in this batch')
        seen = set()
        for i, x in enumerate(notes):
            at = f'{k}[{i}]'
            if 'key' in x:
                if x['key'] not in sh: bad.append(f'{at}: no shared note {x["key"]}')
                elif any(not sh[x['key']].get(l) and not d.get('shared_hi', {}).get(x['key']) for l in LANGS): bad.append(f'{at}: the shared note {x["key"]} has no Hindi (write it in "shared_hi")')
                if x['key'] in seen: bad.append(f'{at}: {x["key"]} twice')
                seen.add(x['key']); continue
            for l in LANGS:
                t = x.get(l, '')
                if not t.strip(): bad.append(f'{at}: no {l}')
                if unicodedata.normalize('NFC', t) != t: bad.append(f'{at}: {l} not NFC')
                if WID not in GURBANI[1:] and (l != 'en' or WID != 'guru-granth-sahib') and re.search(f'[{OTHER[l][0]}]', t): bad.append(f'{at}: {OTHER[l][1]} in {l}')
                if len(t.split()) > (260 if CM else 75): warn.append(f'{at}: {l} is {len(t.split())} words')
            if 'hi' in LANGS and hindi(x.get('hi', '')) != x.get('hi', ''): bad.append(f'{at}: Hindi spelling (run tidy)')
            for l in LANGS[1:]:
                if x.get(l) and x[l][-1] not in '।)?!': bad.append(f'{at}: {l} does not end with ।')
            warn += [f'{at}: {h} → {e}' for h, e in HARD.items() if h in x.get('pa', '')]
            if not x.get('facts'): bad.append(f'{at}: no facts')
            for f in x.get('facts', []):
                if f.get('type') not in TYPES: bad.append(f'{at}: fact type {f.get("type")}')
                if not f.get('fact') or not f.get('source'): bad.append(f'{at}: a fact without its source')
                if final and f.get('check') not in ('confirmed', 'corrected'): bad.append(f'{at}: fact not checked: {f.get("fact", "")[:60]}')
    if CM:   # every verse has its one commentary, or the reason it has none
        for k in batches()[f'{int(n):02d}']:
            c = len(d['notes'].get(k, []))
            if c > 1: bad.append(f'{k}: {c} notes (a verse has one commentary)')
            if not c and not d.get('skip', {}).get(k): bad.append(f'{k}: no commentary, and no reason in "skip"')
    elif not applied:   # every footnote there before is kept (from) or dropped with a reason
        for k in ids:
            old = len(E.get('footnotes', {}).get(k, [])); got = {j for x in d['notes'].get(k, []) for j in x.get('from', [])} | {x['from'] for x in d.get('dropped', {}).get(k, [])}
            if set(range(old)) - got: bad.append(f'{k}: present footnote(s) {sorted(set(range(old)) - got)} neither kept nor dropped')
        for x in d.get('meaning_fixes', []):
            m = ({'en': E, B2: P}.get(x.get('lang')) or load(mpath(x.get('lang', 'en'))))['m'].get(x.get('id'))
            if not m or not 0 <= x['line'] < len(m) or m[x['line']] != x['now']: bad.append(f'meaning fix {x.get("id")} line {x.get("line")}: "now" is not the line there')
    if final and not d.get('checked'): bad.append('not marked checked')
    if not quiet:
        for b in bad[:60]: print('FAIL', b)
        for b in warn[:60]: print('look', b)
        print(f'batch {int(n):02d}: {len(d["notes"])} verses with {"a commentary" if CM else "footnotes"}, {sum(map(len, d["notes"].values()))} in all, {len(bad)} failures')
    return not bad

def tidy(n):
    """A batch's Hindi in the spelling of our meanings."""
    for p in [bpath(n)] + ([spath()] if os.path.exists(spath()) else []):
        d = load(p); k = 0
        for x in list(d.values()) if 'notes' not in d else [x for v in d['notes'].values() for x in v] + list(d.get('new_shared', {}).values()):
            if 'hi' in x and hindi(x['hi']) != x['hi']: x['hi'] = hindi(x['hi']); k += 1
        if k: save(p, d); print(os.path.basename(p), k, 'notes tidied')

def made(d, sh, l): return {k: [expand(x, sh)[l] for x in v] for k, v in d['notes'].items() if v}

def apply(ns):
    sh = shared(); B = batches()
    for n in ns: assert check(n, final=True, quiet=True), f'batch {n} does not pass check --final'
    if CM:
        for n in ns: d = load(bpath(n)); d['applied'] = True; save(bpath(n), d)
        for l in LANGS: os.makedirs(os.path.dirname(cpath(l)), exist_ok=True); jsonio.dump_meanings(cpath(l), commentary(l))
        print('applied', len(ns), 'batches'); return
    M2 = {l: load(mpath(l)) for l in LANGS}
    for M in M2.values(): M.setdefault('footnotes', {})
    for n in ns:
        d = load(bpath(n))
        if not d.get('applied'):   # the words of a dropped footnote stay in the record
            for k, v in d.get('dropped', {}).items():
                for x in v: x.update({l: M['footnotes'][k][x['from']] for l, M in M2.items()})
        for l, M in M2.items():
            for k in B[f'{int(n):02d}']: M['footnotes'].pop(k, None)
            M['footnotes'].update(made(d, sh, l))
            for x in d.get('meaning_fixes', []):
                if x['lang'] == l and x.get('check') == 'confirmed' and M['m'][x['id']][x['line']] == x['now']: M['m'][x['id']][x['line']] = x['new']
        d['applied'] = True; save(bpath(n), d)
    for l, M in M2.items(): jsonio.dump_meanings(mpath(l), M)
    print('applied', len(ns), 'batches')

def commentary(l):
    """The commentary file a language's applied batches make, in the order of the work."""
    m = {k: v[0][l] for n in done() for k, v in load(bpath(n))['notes'].items() if v}
    return {'about': CM_ABOUT, **CM_HEAD[l], 'm': {k: m[k] for ids in batches().values() for k in ids if k in m}}

def done(): return [n for n in batches() if os.path.exists(bpath(n)) and load(bpath(n)).get('applied')]

def same():
    sh, B, bad = shared(), batches(), []
    for l in LANGS:
        if CM:
            if done() and (not os.path.exists(cpath(l)) or load(cpath(l)) != commentary(l)): bad.append((l, 'commentary'))
            continue
        M = load(mpath(l)).get('footnotes', {})
        for n in done():
            new = made(load(bpath(n)), sh, l); bad += [(l, k) for k in B[n] if M.get(k, []) != new.get(k, [])]
    print(f'{WID}: the {"commentary is" if CM else "footnotes are"} what {os.path.basename(F)}/ makes' if not bad else f'{len(bad)} differ: {bad[:8]}'); return not bad

def status():
    row = {}
    for n, ids in batches().items():
        s = 'to do'
        if os.path.exists(bpath(n)):
            d = load(bpath(n)); s = 'applied' if d.get('applied') else 'checked' if d.get('checked') else 'written'
        row.setdefault(s, []).append(f'{n} ({ids[0]}–{ids[-1]})')
    for s, v in row.items(): print(f'{s}: {len(v)}: ' + ', '.join(v))

def find(w):
    for p in [spath()] + [bpath(n) for n in batches() if os.path.exists(bpath(n))]:
        d = load(p); it = d.items() if 'notes' not in d else [(k, x) for k, v in d['notes'].items() for x in v if 'key' not in x]
        for k, x in it:
            if w.lower() in json.dumps(x, ensure_ascii=False).lower(): print(os.path.basename(p), k, '|', x['en'], '|', '; '.join(f['source'] for f in x['facts']))

def main(a):
    w, cm = 'guru-granth-sahib', False
    while a and a[0] in ('-w', '-c'):
        if a[0] == '-w': w = a[1]; a = a[2:]
        else: cm = True; a = a[1:]
    use(w, cm); c = a[0] if a else ''
    if c == 'split': split(*map(int, a[1:2]))
    elif c in ('work', 'show'):
        E, P = load(mpath('en')), load(mpath(B2))
        if c == 'work':
            ids = batches()[f'{int(a[1]):02d}']; g = text(set(ids)) if CM or WID != 'guru-granth-sahib' else None
            open(a[2], 'w', encoding='utf-8').write('\n'.join(verse(k, E, P, g.get(k, []) if g else None) for k in ids) + '\n')
        else:
            g = text(set(a[1:])); print('\n\n'.join(verse(k, E, P, g.get(k, [])) for k in a[1:]))
    elif c == 'check': sys.exit(0 if check(a[1], '--final' in a) else 1)
    elif c == 'tidy': tidy(a[1])
    elif c == 'apply': apply([n for n in batches() if os.path.exists(bpath(n)) and load(bpath(n)).get('checked')] if a[1:] == ['all'] else a[1:])
    elif c == 'same': sys.exit(0 if same() else 1)
    elif c == 'status': status()
    elif c == 'find': find(a[1])
    else: print(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
