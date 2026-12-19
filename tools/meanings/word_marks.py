"""Which of a word's meanings each verse has: the marks (tools/works/<work>/senses.json, docs/LIBRARY.md §5; docs/HOW-TO.md,
"Mark which meaning a word has in each verse").

    python3 tools/meanings/word_marks.py prepare <work> OUT_DIR [--places 150] [--from ID] [--to ID]
        Batches of the verses that hold an unmarked word with several meanings: OUT_DIR/batch-NN.md, each verse with our
        meanings of it and, for each such word, its meanings by number; a verse or line with the same words in the same
        work comes once (the others are marked with it).
    python3 tools/meanings/word_marks.py apply <work> OUT_DIR
        batch-NN.marks.jsonl (the writer's, one line per place: {"v": verse, "w": word as the batch names it, "s": number
        or [numbers]}; {"v", "w", "none": "the meaning it has here"} where no meaning fits) with batch-NN.review.jsonl
        (the second reader's, the same form, only the places they change; its line wins). Refused: a batch without its
        review, a place missing, a number the word has not. The "none" places are listed and left unmarked: the meaning
        is added to the dictionary, then marked.
    python3 tools/meanings/word_marks.py count [work…]     how many places are marked
"""
import argparse, collections, glob, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site'), os.path.join(R, 'tools', 'works')]
import jsonio, library, textfile
J = lambda p: json.load(open(p, encoding='utf-8'))

def load(wid):
    path = J(f'{R}/tools/works/{wid}/work.json')['path']; lib = f'{R}/library'; w = J(f'{lib}/{path}/work.json')
    L = J(f'{lib}/glossary/languages.json'); need = {c for x in w['items'] for l in [x.get('l', w['lang'])] for c in [l] + L[l].get('fallback', [])}
    G = {c: J(f'{lib}/glossary/{c}.json') if os.path.exists(f'{lib}/glossary/{c}.json') else {} for c in need}
    own = jsonio.read_work_glossary(f'{lib}/{path}'); mp = f'{R}/tools/works/{wid}/senses.json'
    return path, w, L, G, own, mp, J(mp) if os.path.exists(mp) else {}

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

def prepare(a):
    path, w, L, G, own, mp, M = load(a.work); ours = {}
    for lg in ('pa', 'hi', 'en'):
        f = f'{R}/library/{path}/meanings/{lg}-scriptures.json'
        if os.path.exists(f): ours[lg] = jsonio.read_meanings(f)['m']
    mine = {x['id'] for x in textfile.read(f'{R}/tools/works/{a.work}/text.txt')}
    ids = [x['id'] for x in w['items']]; left = [i for i in ids if i not in mine]
    if left: print(len(left), 'verses are taken from another work and are marked there')
    i0, i1 = ids.index(a.first) if a.first else 0, ids.index(a.last) if a.last else len(ids) - 1; rng = set(ids[i0:i1 + 1]) & mine
    os.makedirs(a.out, exist_ok=True); seen = {}; same = {}; batches = [[]]; n = 0
    for x, P in places(w, L, G, own):
        P = [p for p in P if not is_marked(M.get(x['id'], {}), p[0])]
        if x['id'] not in rng or not P: continue
        key = (x.get('l'), tuple(x['v']))
        if key in seen: same.setdefault(seen[key], []).append(x['id']); continue
        seen[key] = x['id']
        if n + len(P) > a.places and batches[-1]: batches.append([]); n = 0
        batches[-1].append((x, P)); n += len(P)
    for b, B in enumerate(batches, 1):
        out = [f"# {w['title'].get('en')}: batch {b:02d} of {len(batches):02d}, {sum(len(P) for _, P in B)} places", '']
        for x, P in B:
            out += [f"## {x['id']}"] + [f'    {l}' for l in x['v']]
            for lg, m in ours.items():
                v = m.get(x['id'])
                if v: out.append(f'- {lg}: {v[0]}')
            for k, S in P: out.append(f'- **{k}** ' + ' · '.join(f"[{s['id']}] " + ' = '.join(s[l] for l in ('pa', 'hi', 'en') if s.get(l)) + (f" (root {s['r']})" if s.get('r') else '') + (f" ({s['g']})" if s.get('g') else '') for s in S))
            out.append('')
        open(f'{a.out}/batch-{b:02d}.md', 'w', encoding='utf-8').write('\n'.join(out))
        json.dump([[x['id'], k] for x, P in B for k, _ in P], open(f'{a.out}/batch-{b:02d}.places.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(same, open(f'{a.out}/same.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len([b for b in batches if b]), 'batches,', sum(len(P) for B in batches for _, P in B), 'places;', sum(map(len, same.values())), 'verses repeat another and are marked with it')

def apply(a):
    path, w, L, G, own, mp, M = load(a.work); has = {(x['id'], k): {s['id'] for s in S} for x, P in places(w, L, G, own) for k, S in P}
    same = J(f'{a.out}/same.json'); bad, none, n = [], [], 0
    for f in sorted(glob.glob(f'{a.out}/batch-*.places.json')):
        b = f[:-len('.places.json')]; want = [tuple(p) for p in J(f)]
        if not all(os.path.exists(b + e) for e in ('.marks.jsonl', '.review.jsonl')): bad.append(f'{os.path.basename(b)}: no marks or no review'); continue
        got = {}
        for e in ('.marks.jsonl', '.review.jsonl'):
            for l in open(b + e, encoding='utf-8'):
                if l.strip(): r = json.loads(l); got[(r['v'], r['w'])] = r
        bad += [f'{os.path.basename(b)}: {v} {k} is not marked' for v, k in want if (v, k) not in got] + [f'{os.path.basename(b)}: {v} {k} is not a place of the batch' for v, k in got if (v, k) not in set(want)]
        for (v, k), r in got.items():
            if r.get('none'): none.append(f"{v} {k}: {r['none']}"); continue
            s = r.get('s'); S = s if isinstance(s, list) else [s]
            if (v, k) in has and not (S and set(S) <= has[(v, k)]): bad.append(f'{v} {k}: {s} is not among its meanings {sorted(has[(v, k)])}'); continue
            for i in [v] + same.get(v, []): M.setdefault(i, {})[k] = S[0] if len(S) == 1 else sorted(S); n += 1
    if bad: sys.exit('\n'.join(bad))
    for m in M.values():   # a word said again in the same sense needs no mark of its own
        for k in [k for k in m if '@' in k and m.get(k.split('@')[0]) == m[k]]: del m[k]
    jsonio.dump_marks(mp, M, [x['id'] for x in w['items']])
    print(n, 'places marked'); print('\n'.join(['No meaning fits (add it to the dictionary, then mark it):'] + none) if none else 'every place has its meaning')

def count(a):
    for wid in a.works or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}/tools/works/*/senses.json')):
        path, w, L, G, own, mp, M = load(wid); M = {**jsonio.read_marks(f'{R}/library/{path}'), **M}; P = [(x['id'], k) for x, p in places(w, L, G, own) for k, _ in p]
        print(f'{wid}: {sum(is_marked(M.get(i, {}), k) for i, k in P)} of {len(P)} places marked')

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('prepare'); p.add_argument('work'); p.add_argument('out'); p.add_argument('--places', type=int, default=150); p.add_argument('--from', dest='first'); p.add_argument('--to', dest='last')
p = sp.add_parser('apply'); p.add_argument('work'); p.add_argument('out'); p = sp.add_parser('count'); p.add_argument('works', nargs='*')
if __name__ == '__main__': a = ap.parse_args(); {'prepare': prepare, 'apply': apply, 'count': count}[a.cmd](a)
