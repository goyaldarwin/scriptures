"""Which of a word's meanings each verse has: the marks (tools/works/<work>/senses.json, docs/LIBRARY.md §5; docs/HOW-TO.md,
"Mark which meaning a word has in each verse").

    python3 tools/meanings/word_marks.py prepare OUT_DIR <work> [work…] [--places 350] [--from ID] [--to ID]
        Batches of the verses that hold an unmarked word with several meanings: OUT_DIR/batch-NN.md, each verse
        (<work>/<verse>) with our meanings of it and, for each such word, its meanings by number (in full the first time a
        batch has the word, then in English alone). Small works share a batch. A verse the work repeats word for word comes
        once, and the repeats are marked with it.
    python3 tools/meanings/word_marks.py apply OUT_DIR [batch numbers…]
        batch-NN.marks.json (the writer's: {"<work>/<verse>": {"<word as the batch names it>": number, [numbers], or
        "the meaning it has here" where no meaning fits}}) with batch-NN.review.json (the second reader's, the same form,
        only the places they change; theirs wins). Refused: a batch without its review, a place missing, a number the word
        has not. The places no meaning fits are listed and left unmarked: the meaning is added to the dictionary, then the
        number put in the review.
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
    os.makedirs(a.out, exist_ok=True); same = {}; batches = [[]]; n = 0
    for wid in a.works:
        path, w, L, G, own, mp, M = load(wid); ours = {}; seen = {}
        for lg in ('pa', 'hi', 'en'):
            f = f'{R}/library/{path}/meanings/{lg}-scriptures.json'
            if os.path.exists(f): ours[lg] = jsonio.read_meanings(f)['m']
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
            batches[-1].append((wid, w['title'].get('en'), x, P, {lg: m[x['id']][0] for lg, m in ours.items() if m.get(x['id'])})); n += len(P)
    for b, B in enumerate(batches, 1):
        out = [f'# Batch {b:02d} of {len(batches):02d}: {sum(len(e[3]) for e in B)} places', '']; full = set(); at = None
        for wid, title, x, P, ms in B:
            if wid != at: out += [f'# {title} ({wid})', '']; at = wid
            out += [f"## {wid}/{x['id']}"] + [f'    {l}' for l in x['v']] + [f'- {lg}: {m}' for lg, m in ms.items()]
            for k, S in P:
                key = (k.split('@')[0], json.dumps(S, ensure_ascii=False)); again = key in full; full.add(key)
                out.append(f'- **{k}** ' + ' · '.join(f"[{s['id']}] " + (s.get('en') or s.get('hi')) if again else f"[{s['id']}] " + ' = '.join(s[l] for l in (('pa', 'en') if 'pa' in s else ('hi', 'en')) if s.get(l)) + (f" (root {s['r']})" if s.get('r') else '') for s in S))
            out.append('')
        open(f'{a.out}/batch-{b:02d}.md', 'w', encoding='utf-8').write('\n'.join(out))
        json.dump([[f"{wid}/{x['id']}", k] for wid, _, x, P, _ in B for k, _ in P], open(f'{a.out}/batch-{b:02d}.places.json', 'w', encoding='utf-8'), ensure_ascii=False)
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

def count(a):
    for wid in a.works or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}/tools/works/*/senses.json')):
        path, w, L, G, own, mp, M = load(wid); M = {**jsonio.read_marks(f'{R}/library/{path}'), **M}; P = [(x['id'], k) for x, p in places(w, L, G, own) for k, _ in p]
        print(f'{wid}: {sum(is_marked(M.get(i, {}), k) for i, k in P)} of {len(P)} places marked')

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('prepare'); p.add_argument('out'); p.add_argument('works', nargs='+'); p.add_argument('--places', type=int, default=350); p.add_argument('--from', dest='first'); p.add_argument('--to', dest='last')
p = sp.add_parser('apply'); p.add_argument('out'); p.add_argument('batches', nargs='*'); p = sp.add_parser('count'); p.add_argument('works', nargs='*')
if __name__ == '__main__': a = ap.parse_args(); {'prepare': prepare, 'apply': apply, 'count': count}[a.cmd](a)
