"""How accurate our meanings are: a blind sample of every work, read by someone who has not seen them (docs/HOW-TO.md,
"Measure the accuracy of our meanings").

    python3 tools/meanings/accuracy.py sample OUT_DIR [--seed 1] [--works a,b]
        The sample: from each work that has meanings of ours, verses it writes itself (a taken verse counts where it is
        written), drawn at random, more from a bigger work (SHARE × √verses, between LEAST and MOST). The seed makes the same
        sample again. Batches of about SIZE verses: OUT_DIR/NN.verses.md (each verse, its neighbours, no meaning),
        OUT_DIR/NN.ours.md (our meanings of them), OUT_DIR/key.json (which verse each number is).
    python3 tools/meanings/accuracy.py plant OUT_DIR PLANTS.json
        Mistakes put in on purpose, {"NN/k": {"<lang>": "the meaning, made wrong", "what": "…"}}, written into the ours
        files: how many of them the readers find says how many real mistakes they pass over. Kept in OUT_DIR/planted.json.
    python3 tools/meanings/accuracy.py teachers OUT_DIR --works manas:200,shiva-purana:350 [--seed 1] [--data CHECKOUT]
        The other way round: verses of ours beside those of the human teachers the library carries (the copied meanings, the
        Faridkot Teeka, and the Darpan from a scriptures-data checkout), OUT_DIR/NNN.md, for a reader who works out every
        difference from the words (briefs/accuracy-teachers.md) into NNN.found.json. Readers of one kind can share a blind
        spot; a teacher does not share it. OUT_DIR is another folder than the sample's, outside the repository.
    python3 tools/meanings/accuracy.py whole OUT_DIR WORK [--size 60]
        A whole work read beside its teachers, in reading order (OUT_DIR/NNN.md, about SIZE verses each, no chapter's last few
        verses cut off): where a teacher gives one passage for several verses, it stands with one of them, the first or the last (the last in the Gita Press's works).
    python3 tools/meanings/accuracy.py score OUT_DIR [--json FILE]
        From NN.read.json, and where a judge has read a finding NN.judged.json: per work and in all, verses read, wrong,
        weak, the 95% range of the share wrong, and the share of planted mistakes found; or, of a teachers' folder, the same
        from NNN.found.json. In FILE each kind keeps its own part, "blind" and "teachers".

NN.read.json, one entry a verse: {"k": {"mine": "the reader's own reading, written before ours was opened", "verdict":
"right" | "weak" | "wrong", "lang": ["hi", "en"], "why": "…", "should": "…"}}. NN.judged.json: {"k": {"verdict": …, "why": …}}.
"""
import argparse, collections, glob, json, math, os, random, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'works')]
import jsonio, textfile
SHARE, LEAST, MOST, SIZE = 1.5, 6, 240, 45
J = lambda p: json.load(open(p, encoding='utf-8'))
def dump(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def work(wid):
    path = J(f'{R}/tools/works/{wid}/work.json')['path']; w = J(f'{R}/library/{path}/work.json')
    ours = {lg: jsonio.read_meanings(f)['m'] for lg in ('pa', 'hi', 'en') for f in [f'{R}/library/{path}/meanings/{lg}-scriptures.json'] if os.path.exists(f)}
    mine = {x['id'] for x in textfile.read(f'{R}/tools/works/{wid}/text.txt')}
    return w, ours, [k for k, x in enumerate(w['items']) if x['id'] in mine and any(m.get(x['id']) for m in ours.values())]

def sample(a):
    os.makedirs(a.out, exist_ok=True); rnd = random.Random(a.seed); rows = []
    for wid in (a.works.split(',') if a.works else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f'{R}/tools/works/*/work.json'))):
        w, ours, can = work(wid)
        if not can: continue
        for k in sorted(rnd.sample(can, min(len(can), MOST, max(LEAST, round(SHARE * math.sqrt(len(can))))))): rows.append((wid, w, ours, k))
    key = {}
    for b in range(0, len(rows), SIZE):
        n = f'{b // SIZE + 1:03d}'; V, O = [f'# Sample {n}: read these before opening {n}.ours.md', ''], [f'# Our meanings of sample {n}', '']
        for j, (wid, w, ours, k) in enumerate(rows[b:b + SIZE], 1):
            I = w['items']; x = I[k]; key[f'{n}/{j}'] = [wid, x['id']]
            near = lambda q: '\n'.join('    ' + l for l in q['v'])[:700]
            V += [f"## {j} · {w['title']['en']} ({wid}) · {x['id']}"] + (['before:', near(I[k - 1])] if k and I[k - 1]['p'] == x['p'] else []) + ['**the verse:**'] + [f'    {l}' for l in x['v']] + (['after:', near(I[k + 1])] if k + 1 < len(I) and I[k + 1]['p'] == x['p'] else []) + ['']
            O += [f"## {j} · {x['id']}"] + [f'- {lg}: {m[x["id"]][0]}' + ''.join(f'\n  - footnote: {t}' for t in (m[x['id']][1] if len(m[x['id']]) > 1 else [])) for lg, m in ours.items() if m.get(x['id'])] + ['']
        open(f'{a.out}/{n}.verses.md', 'w', encoding='utf-8').write('\n'.join(V)); open(f'{a.out}/{n}.ours.md', 'w', encoding='utf-8').write('\n'.join(O))
    dump(f'{a.out}/key.json', key); c = collections.Counter(v[0] for v in key.values())
    print(len(rows), 'verses of', len(c), 'works,', (len(rows) + SIZE - 1) // SIZE, 'batches; most:', c.most_common(6))

def teachers(a):
    os.makedirs(a.out, exist_ok=True); rnd = random.Random(a.seed); key, n = {}, 0
    darpan = next((d['m'] for f in glob.glob(f'{a.data}/sikhism/gurbani/guru-granth-sahib/personal/*/*.json') for d in [J(f)] if d.get('kind') == 'scriptures-source'), {}) if a.data else {}
    for part in a.works.split(','):
        wid, many = part.split(':'); w, ours, can = work(wid); I = w['items']; path = J(f'{R}/tools/works/{wid}/work.json')['path']
        T = {os.path.basename(p)[:-5]: jsonio.read_meanings(p)['m'] for p in sorted(glob.glob(f'{R}/library/{path}/meanings/*.json') + glob.glob(f'{R}/library/{path}/commentary/pa-faridkot.json')) if not p.endswith('-scriptures.json')}
        if wid == 'guru-granth-sahib' and darpan: T['pa-darpan'] = darpan
        can = [k for k in can if any((t.get(I[k]['id']) or [''])[0] for t in T.values())]
        pick = sorted(rnd.sample(can, min(int(many), len(can)))); size = SIZE if max((len(I[k]['v']) for k in pick), default=0) < 12 else SIZE // 3   # a shabad is long
        for b in range(0, len(pick), size):
            n += 1; L = [f"# {n:03d}: {w['title']['en']} ({wid})", '']
            for j, k in enumerate(pick[b:b + size], 1):
                x = I[k]; key[f'{n:03d}/{j}'] = [wid, x['id']]
                L += [f"## {j} · {x['id']}"] + ['    ' + l for l in x['v']] + [f'- OURS {lg}: {m[x["id"]][0]}' for lg, m in ours.items() if m.get(x['id'])] + [f'- TEACHER {t}: {m[x["id"]][0]}' for t, m in T.items() if (m.get(x['id']) or [''])[0]] + ['']
            open(f'{a.out}/{n:03d}.md', 'w', encoding='utf-8').write('\n'.join(L))
        print(wid, len(pick), 'verses beside', ', '.join(T))
    dump(f'{a.out}/key.json', key); print(len(key), 'verses,', n, 'files')

def whole(a):
    os.makedirs(a.out, exist_ok=True); w, ours, can = work(a.work); I = w['items']; path = J(f'{R}/tools/works/{a.work}/work.json')['path']; mine = set(can)
    T = {os.path.basename(p)[:-5]: jsonio.read_meanings(p)['m'] for p in sorted(glob.glob(f'{R}/library/{path}/meanings/*.json')) if not p.endswith('-scriptures.json')}
    B, cur = [], []
    for k, x in enumerate(I):
        if k not in mine: continue
        same = cur and (I[cur[-1]]['p'], I[cur[-1]].get('s')) == (x['p'], x.get('s'))
        left = sum(1 for q in range(k, min(k + 13, len(I))) if (I[q]['p'], I[q].get('s')) == (x['p'], x.get('s')))
        if len(cur) >= a.size and (not same or left > 12) and any((t.get(x['id']) or [''])[0] for t in T.values()): B.append(cur); cur = []
        cur.append(k)
    if cur: B.append(cur)
    for n, b in enumerate(B, 1):
        L = [f"# {n:03d}: {w['title']['en']}, {I[b[0]]['id']} to {I[b[-1]]['id']}", '']
        for k in b:
            x = I[k]; L += [f"## {x['id']}"] + ['    ' + l for l in x['v']] + [f'- OURS {lg}: {m[x["id"]][0]}' for lg, m in ours.items() if m.get(x['id'])] + [f'- TEACHER {t}: {m[x["id"]][0]}' for t, m in T.items() if (m.get(x['id']) or [''])[0]]
        open(f'{a.out}/{n:03d}.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(sum(map(len, B)), 'verses,', len(B), 'files, beside', ', '.join(T))

def plant(a):
    P = J(a.file); key = J(f'{a.out}/key.json')
    for at, p in P.items():
        n, k = at.split('/'); f = f'{a.out}/{n}.ours.md'; L = open(f, encoding='utf-8').read().split('\n'); head = next(i for i, l in enumerate(L) if l.startswith(f'## {k} ·'))
        for lg, m in p.items():
            if lg == 'what': continue
            i = next(i for i in range(head + 1, len(L)) if L[i].startswith(f'- {lg}: ')); assert L[i] != f'- {lg}: {m}', f'{at} {lg}: unchanged'; L[i] = f'- {lg}: {m}'
        open(f, 'w', encoding='utf-8').write('\n'.join(L))
    dump(f'{a.out}/planted.json', P); print(len(P), 'planted in', len({k.split('/')[0] for k in P}), 'batches of', len({k.split('/')[0] for k in key}))

def span(k, n):   # Wilson's 95% range
    if not n: return 0, 0
    z = 1.96; p = k / n; m = p + z * z / (2 * n); s = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); d = 1 + z * z / n
    return max(0, (m - s) / d), min(1, (m + s) / d)

def score(a):
    key = J(f'{a.out}/key.json'); planted = J(f'{a.out}/planted.json') if os.path.exists(f'{a.out}/planted.json') else {}
    got = {}
    for e in ('read', 'judged'):
        for f in sorted(glob.glob(f'{a.out}/*.{e}.json')):
            for k, r in J(f).items(): got.setdefault(f"{os.path.basename(f).split('.')[0]}/{k}", {}).update(r)
    side = 'blind'
    for f in sorted(glob.glob(f'{a.out}/*.found.json')):   # beside the teachers: a verse without a line has no difference
        side = 'teachers'; n = os.path.basename(f)[:3]; F = J(f)
        for at in key:
            if at.startswith(n + '/'): v = (F.get(at.split('/')[1]) or {}).get('verdict', 'right'); got[at] = {'verdict': v[5:] if v.startswith('ours ') else 'right'}
    T = collections.defaultdict(collections.Counter); found = collections.Counter()
    for at, r in got.items():
        if at in planted: found[r['verdict']] += 1; continue   # not our meaning, so not counted for the work
        T[key[at][0]][r['verdict']] += 1; T['all'][r['verdict']] += 1
    out = {}
    for w, c in sorted(T.items(), key=lambda x: (x[0] != 'all', -x[1]['wrong'] / max(1, sum(x[1].values())))):
        n = sum(c.values()); lo, hi = span(c['wrong'], n); out[w] = {'read': n, 'wrong': c['wrong'], 'weak': c['weak'], 'wrong_from': round(lo, 4), 'wrong_to': round(hi, 4)}
        print(f"{w}: {n} read, {c['wrong']} wrong ({c['wrong'] / n:.1%}; {lo:.1%} to {hi:.1%}), {c['weak']} weak")
    if planted: n = sum(found.values()); print(f"planted: {n} read, found {found['wrong']} as wrong, {found['weak']} as weak, {found['right']} passed over"); out['planted'] = dict(found)
    left = [k for k in key if k not in got]
    if left: print(len(left), 'verses not read yet')
    if a.json:   # a round of some works takes the place of their rows alone; "all" is counted again
        old = J(a.json) if os.path.exists(a.json) else {}; out.pop('all', None); rows = {**{w: r for w, r in old.get(side, {}).items() if w != 'all'}, **out}
        real = [r for w, r in rows.items() if w != 'planted']; n, bad = sum(r['read'] for r in real), sum(r['wrong'] for r in real); lo, hi = span(bad, n)
        dump(a.json, {**old, side: {'all': {'read': n, 'wrong': bad, 'weak': sum(r['weak'] for r in real), 'wrong_from': round(lo, 4), 'wrong_to': round(hi, 4)}, **rows}})

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('sample'); p.add_argument('out'); p.add_argument('--seed', type=int, default=1); p.add_argument('--works')
p = sp.add_parser('teachers'); p.add_argument('out'); p.add_argument('--works', required=True); p.add_argument('--seed', type=int, default=1); p.add_argument('--data')
p = sp.add_parser('whole'); p.add_argument('out'); p.add_argument('work'); p.add_argument('--size', type=int, default=60)
p = sp.add_parser('plant'); p.add_argument('out'); p.add_argument('file'); p = sp.add_parser('score'); p.add_argument('out'); p.add_argument('--json')
if __name__ == '__main__': a = ap.parse_args(); {'sample': sample, 'teachers': teachers, 'whole': whole, 'plant': plant, 'score': score}[a.cmd](a)
