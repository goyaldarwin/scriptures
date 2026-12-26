"""Which of a word's meanings each verse has: the marks (tools/works/<work>/senses.json, docs/LIBRARY.md §5; docs/HOW-TO.md,
"Mark which meaning a word has in each verse").

    python3 tools/meanings/word_marks.py prepare OUT_DIR <work> [work…] [--places 350] [--from ID] [--to ID]
        Batches of the verses that hold an unmarked word with several meanings: OUT_DIR/batch-NN.md, each verse
        (<work>/<verse>) with our meanings of it and, for each such word, its meanings by number (in full the first time a
        batch has the word, then in English alone). Small works share a batch. A verse the work repeats word for word comes
        once, and the repeats are marked with it.
    python3 tools/meanings/word_marks.py show OUT_DIR <word> [word…]
        Each word's entry in every dictionary, and every place of it in the batches and in the works already marked, with its
        mark, its line and our meaning: for the dictionary reader (briefs/word-marks-dictionary.md).
    python3 tools/meanings/word_marks.py revise OUT_DIR FILE.jsonl
        The dictionary reader's changes, one word a line: {"lang", "w", "senses": [the whole list, {"id", "hi", "en", "pa", "r",
        "g"}], "work": the work whose own sense it is (none: the shared dictionary), "merged": {"old number": number}, "marks": {"<work>/<verse>": {"<word or word@2>": number}}, "why"}. Writes the
        shared dictionary, the batches' marks and the marks of works already done; refused where a number is dropped without
        "merged", a written-out meaning has no number at the end, or a mark names no meaning. --dry: checks only, writes nothing.
    python3 tools/meanings/word_marks.py again OUT_DIR [batch numbers…]
        Writes the batches again with the dictionary as it now is, for the second reader (those named, while others are being read).
    python3 tools/meanings/word_marks.py unsure OUT_DIR U_DIR [--only LIST.json]
        For the lighter second reading: one batch in four is read whole (04, 08, …); the places the writers were unsure of in
        the others, and those the dictionary reader gave another number, go to U_DIR as batches of their own.
    python3 tools/meanings/word_marks.py join OUT_DIR U_DIR      the reviews of U_DIR into the reviews of those batches
    python3 tools/meanings/word_marks.py phrases OUT_DIR [FILES]
        The same two words together, marked differently in different places, side by side (each batch's reader saw only his
        own): OUT_DIR/phrases/NN.md, as many files as asked (6), for a reader (briefs/word-marks-phrases.md).
    python3 tools/meanings/word_marks.py apply OUT_DIR [batch numbers…]
        batch-NN.marks.json (the writer's: {"<work>/<verse>": {"<word as the batch names it>": number, [numbers], or
        "the meaning it has here" where no meaning fits}}) with batch-NN.review.json (the second reader's, the same form,
        only the places they change; theirs wins). Refused: a batch without its review, a place missing, a number the word
        has not. The places no meaning fits are listed and left unmarked: the meaning is added to the dictionary, then the
        number put in the review.
    python3 tools/meanings/word_marks.py check OUT_DIR NN…     a batch's marks, unsure list and review as far as they are written: every
        place there, no other, every number one the word has. Changes nothing.
    python3 tools/meanings/word_marks.py count [work…]     how many places are marked
    python3 tools/meanings/word_marks.py read WORK FIRST LAST     those verses with their meanings, to see a verse in its place
"""
import argparse, collections, glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site'), os.path.join(R, 'tools', 'works')]
sys.path.insert(0, os.path.join(R, 'tools', 'meanings'))
import examples, jsonio, library, textfile
J = lambda p: json.load(open(p, encoding='utf-8'))

DICT = {}
def shared(c):   # read once, for every work
    p = f'{R}/tools/glossary/{c}.json'
    if c not in DICT: DICT[c] = J(p) if os.path.exists(p) else {}
    return DICT[c]

def load(wid):
    path = J(f'{R}/tools/works/{wid}/work.json')['path']; lib = f'{R}/library'; w = J(f'{lib}/{path}/work.json')
    L = J(f'{lib}/glossary/languages.json'); need = {c for x in w['items'] for l in [x.get('l', w['lang'])] for c in [l] + L[l].get('fallback', [])}
    G = {c: shared(c) for c in need}
    own = {os.path.basename(f)[:-5]: J(f) for f in glob.glob(f'{R}/tools/works/{wid}/glossary/*.json')}; mp = f'{R}/tools/works/{wid}/senses.json'   # the work's own list, not what the app is given
    return path, w, L, G, own, mp, J(mp) if os.path.exists(mp) else {}

COPIED = {}   # the works read by a copied meaning
def meanings_of(wid, path, w):
    """{language: {verse: its meaning}}: ours; in a work with none of ours, the copied ones (the Vālmīki Rāmāyaṇa's Gita Press),
    whose paragraph for several verses sits under the last of them ("॥१९-२२॥") and is given to each verse before it that has none."""
    d = f'{R}/library/{path}/meanings'; ours = {lg: jsonio.read_meanings(f)['m'] for lg in ('pa', 'hi', 'en') for f in [f'{d}/{lg}-scriptures.json'] if os.path.exists(f)}
    out = {lg: {i: t[0] for i, t in m.items() if t} for lg, m in ours.items()}
    if out: return out
    COPIED[wid] = 1
    for f in sorted(glob.glob(f'{d}/*.json')):
        lg = os.path.basename(f).split('-')[0]
        if lg not in ('pa', 'hi', 'en') or lg in out: continue
        m = jsonio.read_meanings(f)['m']; T = out[lg] = {}; nxt = None
        for x in reversed(w['items']):
            t = (m.get(x['id']) or [''])[0]; at = (x['p'], x['id'].rsplit('.', 1)[0])
            if t: nxt = (t, at)
            if nxt and nxt[1] == at: T[x['id']] = nxt[0]
    return out

def places(w, L, G, own):
    """(verse, [(word's name in the marks, its meanings)]) for every verse with a word of several meanings."""
    clean = library.word_rule(); memo = {}
    for x in w['items']:
        look = library.entry_of(w, x, L, G, own); count = collections.Counter(); out = []
        for k in (clean(t) for l in x['v'] for t in l.split()):
            if not k: continue
            count[k] += 1; key = (x.get('l'), k)
            if key not in memo: memo[key] = jsonio.senses(look(k) or {})
            if len(memo[key]) > 1: out.append((k if count[k] == 1 else f'{k}@{count[k]}', memo[key]))
        if out: yield x, out

def is_marked(m, k): return k in m or k.split('@')[0] in m

def write(out_dir, batches, only=()):
    for b, B in enumerate(batches, 1):
        if only and f'{b:02d}' not in only: continue
        out = [f'# Batch {b:02d} of {len(batches):02d}: {sum(len(e[3]) for e in B)} places', '']; full = set(); at = None; last = {}
        for wid, title, x, P, ms in B:
            if wid != at: out += [f'# {title} ({wid})', '']; at = wid
            out += [f"## {wid}/{x['id']}"] + [f'    {l}' for l in x['v']] + [f'- {lg}: ' + ('(the paragraph above covers this verse too)' if wid in COPIED and last.get(lg) == m else m) for lg, m in ms.items()]; last = ms
            for k, S in P:
                key = (k.split('@')[0], json.dumps(S, ensure_ascii=False)); again = key in full; full.add(key)
                out.append(f'- **{k}** ' + ' · '.join(f"[{s['id']}] " + (s.get('en') or s.get('hi')) if again else f"[{s['id']}] " + ' = '.join(s[l] for l in (('pa', 'en') if 'pa' in s else ('hi', 'en')) if s.get(l)) + (f" (root {s['r']})" if s.get('r') else '') for s in S))
            out.append('')
        open(f'{out_dir}/batch-{b:02d}.md', 'w', encoding='utf-8').write('\n'.join(out))
        json.dump([[f"{wid}/{x['id']}", k] for wid, _, x, P, _ in B for k, _ in P], open(f'{out_dir}/batch-{b:02d}.places.json', 'w', encoding='utf-8'), ensure_ascii=False)

def again(a):
    had = [J(f) for f in sorted(glob.glob(f'{a.out}/batch-*.places.json'))]; data = {}
    for wid in {v.split('/')[0] for B in had for v, _ in B}:
        path, w, L, G, own, mp, M = load(wid); ours = meanings_of(wid, path, w)
        for x, P in places(w, L, G, own): data[f"{wid}/{x['id']}"] = (wid, w['title'].get('en'), x, dict(P), {lg: m[x['id']] for lg, m in ours.items() if m.get(x['id'])})
    batches = []
    for B in had:
        rows = collections.OrderedDict()
        for v, k in B:
            if v in data and k in data[v][3]: rows.setdefault(v, []).append((k, data[v][3][k]))
        batches.append([(*data[v][:3], P, data[v][4]) for v, P in rows.items()])
    write(a.out, batches, a.batches)
    for n, B in enumerate(batches, 1):   # a word left with one meaning needs no mark
        if a.batches and f'{n:02d}' not in a.batches: continue
        f = f'{a.out}/batch-{n:02d}.marks.json'; keep = {(f"{wid}/{x['id']}", k) for wid, _, x, P, _ in B for k, _ in P}
        if os.path.exists(f): put(f, {v: {k: s for k, s in m.items() if (v, k) in keep} for v, m in J(f).items()})

def unsure(a):
    os.makedirs(a.udir, exist_ok=True); data = {}; pick = []
    for f in sorted(glob.glob(f'{a.out}/batch-*.places.json')):
        b = f[:-len('.places.json')]
        if int(b[-2:]) % 4 == 0: continue
        U = {tuple(x) for x in J(a.only)} if a.only else {tuple(x.split(' ', 1)) for x in J(b + '.unsure.json')} | ({tuple(x) for x in J(f'{a.out}/renumbered.json')} if os.path.exists(f'{a.out}/renumbered.json') else set())
        pick += [(b, v, k) for v, k in J(f) if (v, k) in U]
    for wid in dict.fromkeys(v.split('/')[0] for _, v, _ in pick):
        path, w, L, G, own, mp, M = load(wid); ours = meanings_of(wid, path, w)
        for x, P in places(w, L, G, own): data[f"{wid}/{x['id']}"] = (wid, w['title'].get('en'), x, dict(P), {lg: m[x['id']] for lg, m in ours.items() if m.get(x['id'])})
    rows = collections.OrderedDict(); marks = {}
    for b, v, k in pick:
        if v in data and k in data[v][3]: rows.setdefault(v, []).append((k, data[v][3][k])); marks.setdefault(v, {})[k] = J(b + '.marks.json')[v][k]
    batches = [[]]; n = 0
    for v, P in rows.items():
        z = len(''.join(data[v][2]['v']) + ''.join(data[v][4].values())) + 150 * len(P)   # by length: one place can carry a long verse
        if n + z > 60000: batches.append([]); n = 0
        batches[-1].append((*data[v][:3], P, data[v][4])); n += z
    write(a.udir, batches)
    for n, B in enumerate(batches, 1): put(f'{a.udir}/batch-{n:02d}.marks.json', {f"{wid}/{x['id']}": marks[f"{wid}/{x['id']}"] for wid, _, x, P, _ in B})
    print(len(batches), 'batches,', sum(len(m) for m in marks.values()), 'places')

def phrases(a):
    marks, text, en, D = {}, {}, {}, {}
    for f in sorted(glob.glob(f'{a.out}/batch-*.marks.json')):
        r = f[:-len('marks.json')] + 'review.json'; r = J(r) if os.path.exists(r) else {}
        for v, m in J(f).items(): marks.setdefault(v, {}).update({**m, **r.get(v, {})})
    for wid in dict.fromkeys(v.split('/')[0] for v in marks):
        path, w, L, G, own, mp, M = load(wid); m = meanings_of(wid, path, w).get('en', {}); D[wid] = (L, G, own)
        for x in w['items']: text[f"{wid}/{x['id']}"] = ' / '.join(x['v']); en[f"{wid}/{x['id']}"] = m.get(x['id'], '')
    P = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for v, m in marks.items():
        t = [z for z in re.split(r'[\s।॥,;:!?‘’“”\-–—()०-९੦-੯]+', text.get(v, '')) if z]; seen = collections.Counter()
        for i, z in enumerate(t):
            seen[z] += 1; n = m.get(z if seen[z] == 1 else f'{z}@{seen[z]}', m.get(z))
            if n is None: continue
            for ph in ([f'{t[i - 1]} {z}'] if i else []) + ([f'{z} {t[i + 1]}'] if i + 1 < len(t) else []): P[z][ph][str(n)].append(v)
    out = []
    for z in sorted(P):
        g = {ph: d for ph, d in P[z].items() if len(d) > 1}
        if not g: continue
        v0 = next(iter(next(iter(g.values())).values()))[0]; at = source(*v0.split('/', 1), z); e = (D[v0.split('/')[0]][2].get(at[0], {}) if at[2] else shared(at[0])).get(at[1]) if at else {}
        T = f'# {z}\n' + '; '.join(f"[{x['id']}] " + ' / '.join(x[l] for l in ('hi', 'pa', 'en') if x.get(l)) for x in jsonio.senses(e or {})) + '\n'
        for ph, d in g.items():
            T += f'## {ph}\n' + ''.join(f'- marked {n}: {v}: {text[v]} | {en[v][:330]}\n' for n, vs in d.items() for v in vs[:6]) + ''.join(f'- marked {n}: and {len(vs) - 6} more\n' for n, vs in d.items() if len(vs) > 6)
        out.append(T)
    os.makedirs(f'{a.out}/phrases', exist_ok=True); size = sum(map(len, out)) / a.files; k, n, cur = 1, 0, []
    for T in out + [None]:
        if T is None or n > size: open(f'{a.out}/phrases/{k:02d}.md', 'w', encoding='utf-8').write(''.join(cur)); k += 1; n, cur = 0, []
        if T: cur.append(T); n += len(T)
    print(sum(T.count('\n## ') for T in out), 'phrases of', len(out), 'words in', k - 1, 'files')

def join(a):
    V = {}
    for f in glob.glob(f'{a.udir}/batch-*.review.json'):
        for v, m in J(f).items(): V.setdefault(v, {}).update(m)
    for f in sorted(glob.glob(f'{a.out}/batch-*.places.json')):
        b = f[:-len('.places.json')]
        if int(b[-2:]) % 4 == 0: continue
        r = J(b + '.review.json') if os.path.exists(b + '.review.json') else {}   # an earlier round's changes stay
        for v, k in J(f):
            if k in V.get(v, {}): r.setdefault(v, {})[k] = V[v][k]
        put(b + '.review.json', r)

def put(f, m):
    with open(f, 'w', encoding='utf-8') as o: o.write('{\n' + ',\n'.join(json.dumps(v, ensure_ascii=False) + ': ' + json.dumps(x, ensure_ascii=False) for v, x in m.items() if x) + '\n}\n')

WORKS = {}
def source(wid, i, k):
    """(language, key, the work's own?) of the entry a verse's word is shown from."""
    if wid not in WORKS: path, w, L, G, own, mp, M = load(wid); WORKS[wid] = (w, L, G, own, {x['id']: x for x in w['items']}, {})
    w, L, G, own, I, memo = WORKS[wid]; key = (I[i].get('l'), k.split('@')[0])
    if key not in memo: memo[key] = library.found_in(w, I[i], L, G, own)(key[1])
    return memo[key]

def index(out_dir):
    """(language, key, the work whose own sense it is or '') of an entry → every place it is shown at: (file that holds the mark, verse as that file names it,
    the word's name there)."""
    X = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{out_dir}/batch-*.marks.json')) + sorted(glob.glob(f'{R}/tools/works/*/senses.json')):
        for v, m in J(f).items():
            wid, i = v.split('/', 1) if '/batch-' in f else (os.path.basename(os.path.dirname(f)), v)
            for k in m:
                at = source(wid, i, k)
                if at: X[(*at[:2], wid if at[2] else '')].append((f, v, k))
    return X

def sites(out_dir, word):
    """Every place of a word as spelled: (file that holds its mark, verse as that file names it, the word's name there, its mark)."""
    for f in sorted(glob.glob(f'{out_dir}/batch-*.marks.json')) + sorted(glob.glob(f'{R}/tools/works/*/senses.json')):
        for v, m in J(f).items():
            for k, s in m.items():
                if k.split('@')[0] == word: yield f, v, k, s

def show(a):
    for word in a.words:
        print(f'## {word}')
        for lg in ('awa', 'hi', 'sa', 'pa', 'mr', 'bra'):
            e = J(f'{R}/tools/glossary/{lg}.json').get(word)
            if e: print(f'{lg}:', json.dumps(e, ensure_ascii=False))
        S = list(sites(a.out, word)); n = collections.Counter()
        if len(S) > 60: print(f'({len(S)} places: up to 12 of each mark)')
        for f, v, k, s in S:
            n[str(s)] += 1
            if len(S) > 60 and n[str(s)] > 12 and not isinstance(s, str): continue
            wid, i = v.split('/', 1) if '/batch-' in f else (os.path.basename(os.path.dirname(f)), v)
            if wid not in CACHE:
                path = J(f'{R}/tools/works/{wid}/work.json')['path']; lw = J(f'{R}/library/{path}/work.json'); CACHE[wid] = ({x['id']: x for x in lw['items']}, list(meanings_of(wid, path, lw).values()))
            I, T = CACHE[wid]; line = [l for l in I[i]['v'] if word in map(library.word_rule(), l.split())]
            print(f'- {wid}/{i} ({(source(wid, i, k) or ["?"])[0]}) {k} = {json.dumps(s, ensure_ascii=False)} | ' + ' '.join(line) + ' | ' + ' | '.join(m[i][:300] for m in T if m.get(i)))
CACHE = {}

def revise(a):
    D, files, bad = {}, {}, []; X = index(a.out); EX = examples.load(); had = json.dumps(EX); rn = f'{a.out}/renumbered.json'; again_ = {tuple(x) for x in J(rn)} if os.path.exists(rn) else set()
    rows = [json.loads(l) for l in open(a.file, encoding='utf-8') if l.strip()]
    for r in rows:
        w, own = r['w'], r.get('work', ''); lg = r['lang']; d = f'{R}/tools/works/{own}/glossary/{lg}.json' if own else f'{R}/tools/glossary/{lg}.json'
        if d not in D: D[d] = J(d)
        if w not in D[d]: bad.append(f'{lg} {w}: not in the dictionary'); continue
        old = D[d][w]; S = r['senses']; merged = {int(k): int(v) for k, v in r.get('merged', {}).items()}; now = {s['id'] for s in S}
        lost = {s['id'] for s in jsonio.senses(old)} - now - set(merged)
        if lost or set(merged) & now or set(merged.values()) - now or len(now) != len(S): bad.append(f'{lg} {w}: numbers {sorted(lost)} dropped, or merged wrongly'); continue
        keep = {k: v for k, v in old.items() if k in ('p', 'hard')}; S = [{k: s[k] for k in ('id', *jsonio.SENSE) if s.get(k)} for s in S]
        D[d][w] = {'senses': S, **keep} if len(S) > 1 else {**{k: v for k, v in S[0].items() if k != 'id'}, **keep}
        if lg == 'pa' and not own and merged and w in EX:   # its example lines (pa-examples.json) go with the number they were written for
            for x, y in merged.items():
                e = EX[w].pop(str(x), None)
                if e: t = EX[w].setdefault(str(y), {}); t.update({l: '; '.join(z for z in (t.get(l), e.get(l)) if z) for l in ('en', 'pa') if e.get(l) or t.get(l)})
            EX[w] = dict(sorted(EX[w].items(), key=lambda z: int(z[0])))
        want = {(v, k): s for v, m in r.get('marks', {}).items() for k, s in m.items()}; met = set()
        for f, v, k in X[(lg, w, own)]:
            name = v if '/batch-' in f else os.path.basename(os.path.dirname(f)) + '/' + v
            n = want.get((name, k)); met.add((name, k)); cur = files[f] if f in files else files.setdefault(f, J(f)); s = cur[v][k]
            if n is None: n = s if isinstance(s, str) else [merged.get(x, x) for x in s] if isinstance(s, list) else merged.get(s, s)
            if isinstance(n, list): n = sorted(set(n)); n = n[0] if len(n) == 1 else n
            if isinstance(n, str) or not set(n if isinstance(n, list) else [n]) <= now: bad.append(f'{lg} {w}: {name} {k} is still {n!r}')
            if n != cur[v][k] and '/batch-' in f: again_.add((v, k))   # the second reader reads it (unsure)
            cur[v][k] = n
            if len(S) == 1: del cur[v][k]
        bad += [f'{lg} {w}: {v} {k} is not a place' for v, k in set(want) - met]
    if bad: sys.exit('\n'.join(bad))
    if a.dry: print(len(rows), 'words would be revised, nothing refused'); return
    for d, E in D.items():
        if open(d, encoding='utf-8').read(3) == '{\n ': json.dump(E, open(d, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); open(d, 'a').write('\n')   # a work's own list, in its own layout
        else: jsonio.dump_glossary(d, E)
    for f, m in files.items(): put(f, m)
    if json.dumps(EX) != had: examples.dump(EX)
    json.dump(sorted(again_), open(rn, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(rows), 'words revised'); left = [f'{v} {k}: {s}' for f in glob.glob(f'{a.out}/batch-*.marks.json') for v, m in J(f).items() for k, s in m.items() if isinstance(s, str)]; print(len(left), 'places still without a number'); print('\n'.join(left))

def prepare(a):
    os.makedirs(a.out, exist_ok=True); same = {}; batches = [[]]; n = 0
    for wid in a.works:
        path, w, L, G, own, mp, M = load(wid); ours = meanings_of(wid, path, w); seen = {}
        mine = {x['id'] for x in textfile.read(f'{R}/tools/works/{wid}/text.txt')}
        ids = [x['id'] for x in w['items']]; left = [i for i in ids if i not in mine]
        if left: print(f'{wid}: {len(left)} verses are taken from another work and are marked there')
        i0, i1 = ids.index(a.first) if a.first else 0, ids.index(a.last) if a.last else len(ids) - 1; rng = set(ids[i0:i1 + 1]) & mine
        for x, P in places(w, L, G, own):
            P = [p for p in P if not is_marked(M.get(x['id'], {}), p[0])]
            if x['id'] not in rng or not P: continue
            key = (x.get('l'), tuple(x['v']))
            if key in seen: same.setdefault(seen[key], []).append(x['id']); continue
            seen[key] = f"{wid}/{x['id']}"
            if n + len(P) > a.places and batches[-1]: batches.append([]); n = 0
            batches[-1].append((wid, w['title'].get('en'), x, P, {lg: m[x['id']] for lg, m in ours.items() if m.get(x['id'])})); n += len(P)
    write(a.out, batches)
    json.dump(same, open(f'{a.out}/same.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len([b for b in batches if b]), 'batches,', sum(len(e[3]) for B in batches for e in B), 'places;', sum(map(len, same.values())), 'verses repeat another and are marked with it')

def apply(a):
    same = J(f'{a.out}/same.json'); bad, none, n, got = [], [], 0, {}
    for f in sorted(glob.glob(f'{a.out}/batch-*.places.json')):
        b = f[:-len('.places.json')]; nm = os.path.basename(b); want = {tuple(p) for p in J(f)}
        if a.batches and nm[6:] not in a.batches: continue
        if not all(os.path.exists(b + e) for e in ('.marks.json', '.review.json')): bad.append(f'{nm}: no marks or no review'); continue
        g = {(v, k): s for e in ('.marks.json', '.review.json') for v, m in J(b + e).items() for k, s in m.items()}
        bad += [f'{nm}: {v} {k} is not marked' for v, k in want - set(g)] + [f'{nm}: {v} {k} is not a place of the batch' for v, k in set(g) - want]
        got.update(g)
    if bad: sys.exit('\n'.join(bad))
    by = collections.defaultdict(list)
    for (v, k), s in got.items(): wid, _, i = v.partition('/'); by[wid].append((v, i, k, s))
    for wid, rows in by.items():
        path, w, L, G, own, mp, M = load(wid); has = {(x['id'], k): {s['id'] for s in S} for x, P in places(w, L, G, own) for k, S in P}
        for v, i, k, s in rows:
            if isinstance(s, str): none.append(f'{v} {k}: {s}'); continue
            S = s if isinstance(s, list) else [s]
            if (i, k) not in has: continue   # the dictionary joined its meanings since: no mark needed
            if not S or not set(S) <= has[(i, k)]: bad.append(f'{v} {k}: {s} is not among its meanings {sorted(has[(i, k)])}'); continue
            for j in [i] + same.get(v, []): M.setdefault(j, {})[k] = S[0] if len(S) == 1 else sorted(S); n += 1
        for m in M.values():   # a word said again in the same sense needs no mark of its own
            for k in [k for k in m if '@' in k and m.get(k.split('@')[0]) == m[k]]: del m[k]
        if not bad: jsonio.dump_marks(mp, M, [x['id'] for x in w['items']])
    if bad: sys.exit('\n'.join(bad))
    print(n, 'places marked'); print('\n'.join(['No meaning fits (add it to the dictionary, then mark it):'] + none) if none else 'every place has its meaning')

def check(a):
    bad = []; has = {}
    for n in a.batches:
        b = f'{a.out}/batch-{n}'; want = {tuple(p) for p in J(b + '.places.json')}
        for wid in {v.split('/')[0] for v, _ in want}:
            if wid not in has: path, w, L, G, own, mp, M = load(wid); has[wid] = {(f"{wid}/{x['id']}", k): {s['id'] for s in S} for x, P in places(w, L, G, own) for k, S in P}
        for e in ('.marks.json', '.review.json'):
            if not os.path.exists(b + e):
                if e == '.marks.json': bad.append(f'{n}: no marks file')
                continue
            g = {(v, k): s for v, m in J(b + e).items() for k, s in m.items()}
            if e == '.marks.json': bad += [f'{n}: {v} {k} is not marked' for v, k in sorted(want - set(g))]
            bad += [f'{n}{e}: {v} {k} is not a place of the batch' for v, k in sorted(set(g) - want)]
            for (v, k), s in g.items():
                S = s if isinstance(s, list) else [s]
                if (v, k) in want and not isinstance(s, str) and (not S or not set(S) <= has[v.split('/')[0]].get((v, k), set())): bad.append(f'{n}{e}: {v} {k}: {s} is not among its meanings')
        if os.path.exists(b + '.unsure.json'): bad += [f'{n}: unsure "{x}" is not a place of the batch' for x in J(b + '.unsure.json') if tuple(x.split(' ', 1)) not in want]
    print('\n'.join(bad[:60])); print(len(bad), 'failures'); sys.exit(bool(bad))

def read(a):
    path, w, *_ = load(a.work); M = meanings_of(a.work, path, w); ids = [x['id'] for x in w['items']]; last = {}
    for x in w['items'][ids.index(a.first):ids.index(a.last) + 1]:
        print(x['id'] + ': ' + ' / '.join(x['v']))
        for lg, m in M.items():
            t = m.get(x['id'])
            if t and last.get(lg) != t: print(f'    {lg}: {t}'); last[lg] = t

def marked(wid):
    """(places marked, places) of a work; docs/PENDING.md lists what is left (tools/site/catalogue.py)."""
    path, w, L, G, own, mp, M = load(wid); T = jsonio.read_marks(f'{R}/library/{path}'); M = {i: {**T.get(i, {}), **M.get(i, {})} for i in {*T, *M}}; P = [(x['id'], k) for x, p in places(w, L, G, own) for k, _ in p]
    return sum(is_marked(M.get(i, {}), k) for i, k in P), len(P)

def count(a):
    for wid in a.works or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}/tools/works/*/work.json')):   # every work, one without a mark too
        print('{}: {} of {} places marked'.format(wid, *marked(wid)))

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('prepare'); p.add_argument('out'); p.add_argument('works', nargs='+'); p.add_argument('--places', type=int, default=350); p.add_argument('--from', dest='first'); p.add_argument('--to', dest='last')
p = sp.add_parser('apply'); p.add_argument('out'); p.add_argument('batches', nargs='*'); p = sp.add_parser('check'); p.add_argument('out'); p.add_argument('batches', nargs='+'); p = sp.add_parser('unsure'); p.add_argument('out'); p.add_argument('udir'); p.add_argument('--only', help='a list [[verse, word], …] to read instead'); p = sp.add_parser('join'); p.add_argument('out'); p.add_argument('udir'); p = sp.add_parser('show'); p.add_argument('out'); p.add_argument('words', nargs='+'); p = sp.add_parser('revise'); p.add_argument('out'); p.add_argument('file'); p.add_argument('--dry', action='store_true'); p = sp.add_parser('phrases'); p.add_argument('out'); p.add_argument('files', nargs='?', type=int, default=6); p = sp.add_parser('read'); p.add_argument('work'); p.add_argument('first'); p.add_argument('last'); p = sp.add_parser('again'); p.add_argument('out'); p.add_argument('batches', nargs='*'); p = sp.add_parser('count'); p.add_argument('works', nargs='*')
if __name__ == '__main__': a = ap.parse_args(); {'prepare': prepare, 'show': show, 'phrases': phrases, 'unsure': unsure, 'join': join, 'check': check, 'revise': revise, 'again': again, 'apply': apply, 'count': count, 'read': read}[a.cmd](a)
