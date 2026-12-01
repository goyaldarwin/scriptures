"""How far the aligned starts stand from the owner's confirmed times, and whether a rule would find the wrong ones
(tools/audio/METHOD.md, "Proving a rule on the owner's times"; docs/ROADMAP.md, "Repair by rhythm").

    python3 tools/audio/measure_starts.py [seconds, default 1]

Every recording with alignment.json and confirmed.json. A start is wrong when it is more than the given seconds from the
owner's time, after the recording's own steady offset (the median difference) is taken off. Printed:
- the wrong starts where the verse before is of the same type, and where the type changes;
- for a pace rule (a verse's length for its letters outside 1/f … f times the median of the N nearest verses, of any
  type or of its own), how many wrong starts it finds and how many right ones it flags.
A rule is used by the checking or the repair stage only when this shows it finds wrong starts without flagging many
right ones. Nothing is written.
"""
import collections, glob, json, os, statistics, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
RULES = [('any', 20, 2.0), ('any', 20, 1.5), ('own', 20, 1.5), ('own', 20, 1.3), ('own', 10, 1.3)]   # (types pooled, N, f)

def letters(v): return sum(1 for c in ' '.join(v) if unicodedata.category(c)[0] in 'LM')
def start(x): return x[0] if isinstance(x, list) else x

def rows():
    """(recording, verse, aligned − confirmed, the type changes before it, [flagged by each rule])."""
    out = []
    for cf in sorted(glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'audio', '*', 'confirmed.json'))):
        src = os.path.dirname(cf)
        if not os.path.exists(os.path.join(src, 'alignment.json')): continue
        meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
        C = json.load(open(cf, encoding='utf-8')); A = json.load(open(os.path.join(src, 'alignment.json'), encoding='utf-8'))
        items = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']
        IT = {x['id']: x for x in items}; before = {b['id']: a['id'] for a, b in zip(items, items[1:])}
        name = src.split(os.sep)[-3] + '/' + src.split(os.sep)[-1]
        for vid, got in A.items():
            at = {i: start(v) for i, v in got.items() if i in IT and isinstance(v, (int, float, list))}
            ids = sorted(at, key=at.get)
            x = [(at[ids[k + 1]] - at[i]) / letters(IT[i]['v']) if k + 1 < len(ids) and letters(IT[i]['v']) else None for k, i in enumerate(ids)]
            def odd(k, pool, n, f):
                if k < 0 or x[k] is None: return False
                near = sorted((abs(j - k), x[j]) for j in range(len(ids)) if j != k and x[j] is not None and (pool == 'any' or IT[ids[j]].get('y') == IT[ids[k]].get('y')))[:n]
                m = statistics.median(v for _, v in near) if len(near) >= 4 else None
                return bool(m and (x[k] < m / f or x[k] > m * f))
            for k, i in enumerate(ids):
                if i in C.get(vid, {}):
                    p = before.get(i)
                    out.append((name, i, at[i] - start(C[vid][i]), bool(p) and IT[p].get('y') != IT[i].get('y'), [odd(k, *r) or odd(k - 1, *r) for r in RULES]))
    return out

def main(tol):
    R = rows(); by = collections.defaultdict(list)
    for r in R: by[r[0]].append(r[2])
    off = {k: statistics.median(v) for k, v in by.items()}
    wrong = [abs(r[2] - off[r[0]]) > tol for r in R]
    print(f'{len(R)} confirmed verses with an aligned start, in {len(by)} recordings; {sum(wrong)} more than {tol:g} s from the owner\'s time')
    for label, pick in (('the verse before is of the same type', False), ('the type changes', True)):
        w = [b for r, b in zip(R, wrong) if r[3] == pick]
        print(f'  {label}: {sum(w)} of {len(w)} wrong ({100 * sum(w) / max(1, len(w)):.0f}%)')
    for n, (pool, N, f) in enumerate(RULES):
        fl = [r[4][n] for r in R]; hit = sum(a and b for a, b in zip(fl, wrong))
        print(f'  pace, the {N} nearest of {pool} type, factor {f}: finds {hit} of {sum(wrong)} wrong ({100 * hit / max(1, sum(wrong)):.0f}%), flags {sum(fl) - hit} of {len(R) - sum(wrong)} right ones')
    for k, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print(f'    {k}: {len(v)} confirmed, {sum(abs(e - off[k]) > tol for e in v)} wrong, offset {off[k]:+.2f} s')

if __name__ == '__main__': main(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
