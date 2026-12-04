"""A work's link numbers: the permanent numbers a shared link names a verse, a section or a part by
(docs/LIBRARY.md §6, docs/PLAYBOOK.md §6, "A shared link").

A link never carries a verse id: ids are ours to change (renamed in work.json), a link sent on a phone lives for ever.
So each work keeps a register, tools/works/<work>/links.json, of three lists that only grow:

    {"v": [verse ids], "s": [sections, "<part key>/<section id>"], "p": [part keys]}

The number of an entry is its place in its list, from 1: link v/37 is the 37th verse ever registered in the work, and it
stays that verse. A verse added later gets the next number; a verse renamed (work.json → renamed) keeps its number, its
entry following the new id; a verse removed keeps its entry (its number is never given again), and a link to it opens
the work. export.py registers new verses as it writes the library (and refuses, with --out, a register that lacks
them: regen_check.py); history_check.py refuses a published number that has gone or now names another verse.

    python3 tools/works/links.py [work …]      register what is new (export.py does this too)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CHUNK = 1000   # verses per library file of links (library/<path>/links/<k>.json): a phone or the preview service fetches one

def path(wid): return os.path.join(HERE, wid, 'links.json')

def load(wid):
    p = path(wid)
    R = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    return {k: list(R.get(k) or []) for k in ('v', 's', 'p')}

def keys(items, M):
    """What a work has to register, in reading order: its verse ids, its sections, its part keys."""
    pk = [p['key'] for p in M['partitions'][0]['list']]
    secs = []
    for x in items:
        s = pk[x['p']] + '/' + str(x['s'])
        if not secs or secs[-1] != s: secs.append(s)
    seen = set(); secs = [s for s in secs if not (s in seen or seen.add(s))]
    return [x['id'] for x in items], secs, pk

def update(R, items, M):
    """R with every verse, section and part of the work registered: a renamed verse's entry follows its new id, a new one
    is appended. Returns (R, changed)."""
    v, s, p = keys(items, M); ren = M.get('renamed') or {}
    changed = False
    have = set(v)
    for i, old in enumerate(R['v']):   # a renamed verse keeps its number (renamed may chain: a → b → c)
        new = old; hops = 0
        while new not in have and new in ren and hops < 20: new = ren[new]; hops += 1
        if new != old and new in have: R['v'][i] = new; changed = True
    for k, cur in (('v', v), ('s', s), ('p', p)):
        known = set(R[k])
        add = [x for x in cur if x not in known]
        if add: R[k] += add; changed = True
    return R, changed

def save(wid, R):
    with open(path(wid), 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(f'"{k}": [\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in R[k]) + '\n]' for k in ('v', 's', 'p')) + '\n}\n')

DEVDIG = str.maketrans('०१२३४५६७८९੦੧੨੩੪੫੬੭੮੯', '01234567890123456789')
BUILTIN = {'cau': 'Chaupai', 'do': 'Doha', 'so': 'Soratha', 'cha': 'Chhand', 'shloka': 'Shloka'}

def label(x, M):
    """A verse's place as the player names it, in English: its type (the work's shorter word where it has one) and its
    citation ("Doha 2", "Verse 106.3", "Shabad 795.1"); the preview card and the shared message's line."""
    y = x.get('y'); cw = ((M.get('cite') or {}).get('word') or {}).get(y)
    t = (cw or {}).get('en') or (((M.get('types') or {}).get(y) or {}).get('name') or {}).get('en') or BUILTIN.get(y, 'Verse')
    c = str(x.get('c') or '').translate(DEVDIG)
    return (t + ' ' + c).strip()

def first_line(x):
    tl = set(x.get('tl') or [])
    for k, l in enumerate(x['v']):
        if k not in tl: return l
    return x['v'][0]

def library_files(R, items, M):
    """The library's link files, {relative path: object}: links/index.json (the sections and parts, how many verses) and
    links/<k>.json (CHUNK verses each: number → [verse id, place, first line]). A removed verse's number is left out: a link
    to it opens the work."""
    BY = {x['id']: x for x in items}; P = M['partitions'][0]['list']; pk = {p['key']: k for k, p in enumerate(P)}
    secname = M.get('sections') or {}; cs = (M.get('cite') or {}).get('sec')
    first = {}
    for x in items: first.setdefault(P[x['p']]['key'] + '/' + str(x['s']), x)
    S = {}
    for n, key in enumerate(R['s'], 1):
        if key not in first: continue
        x = first[key]; s = key.split('/', 1)[1]
        lab = (secname.get(s) or {}).get('en') or ((cs['en'] + ' ' + s.translate(DEVDIG)) if cs and re.fullmatch(r'[0-9०-९੦-੯]+', s) else label(x, M))
        S[n] = [x['p'], s, P[x['p']].get('en', ''), lab, x['id']]
    Pp = {n: [pk[k], P[pk[k]].get('en', '')] for n, k in enumerate(R['p'], 1) if k in pk}
    out = {'links/index.json': {'chunk': CHUNK, 'v': len(R['v']), 's': S, 'p': Pp}}
    for b in range(0, len(R['v']), CHUNK):
        out[f'links/{b // CHUNK}.json'] = {str(n): [i, P[BY[i]['p']].get('en', '') + ' · ' + label(BY[i], M), first_line(BY[i])[:120]]
                                          for n, i in enumerate(R['v'][b:b + CHUNK], b + 1) if i in BY}
    return out

if __name__ == '__main__':
    import export
    for w in (sys.argv[1:] or export.folders()):
        M = export.manifest(w)
        items, _, _ = export.read_text(w, M, export.Lib(os.path.join(export.REPO, 'library')))
        R, ch = update(load(w), items, M)
        if ch: save(w, R); print(f'{w}: {len(R["v"])} verses, {len(R["s"])} sections, {len(R["p"])} parts registered')
