"""Where the owner's confirmed starts sit against where the voice stops and starts (tools/audio/METHOD.md, "The voice").

    python3 tools/audio/measure_voice.py [tools/works/<work>/audio/<source> …]

Every recording with confirmed.json and voice/<video id>.json (voice_mms.py), or the sources named. For each owner start:
the nearest voice onset (a gap's end: the first letter after a pause or music) and the nearest voice offset (a gap's
start: the last letter before it), each less the owner's time; and the same for the aligner's raw start
(alignment/<video id>.json), where it is more than 1 s from the owner's (the aligner wrong). Printed per source, split
where the verse before is of the same type and where the type changes: the median of each, and how many are within
0.5 s of it. A rule may use the voice only where this shows the owner's starts keep to it. Nothing is written.
"""
import bisect, glob, json, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))

def start(x): return x[0] if isinstance(x, list) else x

def nearest(xs, t):
    """The member of the sorted list xs nearest to t, less t (None when xs is empty)."""
    k = bisect.bisect_left(xs, t); c = [xs[j] for j in (k - 1, k) if 0 <= j < len(xs)]
    return min((x - t for x in c), key=abs) if c else None

def near_share(ds, w=0.5):
    if not ds: return '—'
    m = statistics.median(ds); return f'median {m:+.2f} s, {sum(abs(d - m) <= w for d in ds)} of {len(ds)} within {w} s of it'

def measure(src):
    meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
    items = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']
    Y = {x['id']: x.get('y') for x in items}; before = {b['id']: a['id'] for a, b in zip(items, items[1:])}
    C = json.load(open(os.path.join(src, 'confirmed.json'), encoding='utf-8'))
    out = {'same': {'on': [], 'off': [], 'al_on': []}, 'change': {'on': [], 'off': [], 'al_on': []}}
    AJ = json.load(open(os.path.join(src, 'alignment.json'), encoding='utf-8')) if os.path.exists(os.path.join(src, 'alignment.json')) else {}
    def aligned(vid):
        """The aligner's raw starts of a recording ({verse: [start, …]}); else alignment.json's (its lean then off already)."""
        rp = os.path.join(src, 'alignment', vid + '.json'); raw = json.load(open(rp)) if os.path.exists(rp) else None
        return raw if isinstance(raw, dict) and raw else {i: [start(x)] for i, x in AJ.get(vid, {}).items()}
    diffs = []   # the aligner's steady lateness against the owner (its median), to tell its wrong starts
    for vid, per in C.items():
        raw = aligned(vid)
        if isinstance(per, dict): diffs += [raw[i][0] - start(t) for i, t in per.items() if isinstance(raw.get(i), list)]
    lean = statistics.median(diffs) if diffs else 0.5
    wrong = {'same': [0, 0], 'change': [0, 0]}
    for vid, per in C.items():
        p = os.path.join(src, 'voice', vid + '.json')
        if not os.path.exists(p) or not isinstance(per, dict): continue
        G = json.load(open(p))['gaps']; on = [g[1] for g in G]; off = [g[0] for g in G]
        raw = aligned(vid)
        for i, t in per.items():
            t = start(t); k = 'change' if Y.get(before.get(i)) != Y.get(i) else 'same'
            out[k]['on'].append(nearest(on, t)); out[k]['off'].append(nearest(off, t))
            a = raw.get(i) if isinstance(raw, dict) else None
            if isinstance(a, list):
                wrong[k][1] += 1
                if abs(a[0] - t - lean) > 1: wrong[k][0] += 1; out[k]['al_on'].append(nearest(on, a[0]))
    return out, wrong

if __name__ == '__main__':
    srcs = sys.argv[1:] or sorted({os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'audio', '*', 'voice', '*.json'))})
    for src in srcs:
        src = os.path.abspath(src)
        if not os.path.exists(os.path.join(src, 'confirmed.json')): continue
        out, wrong = measure(src)
        print(os.path.relpath(src, os.path.join(REPO, 'tools', 'works')))
        for k in ('same', 'change'):
            o = out[k]
            if not o['on']: continue
            print(f'  {k} type ({len(o["on"])} owner starts): voice onset {near_share([d for d in o["on"] if d is not None])}; '
                  f'voice offset {near_share([d for d in o["off"] if d is not None])}; '
                  f'aligner more than 1 s off {wrong[k][0]} of {wrong[k][1]}, its start to the nearest onset {near_share([d for d in o["al_on"] if d is not None])}')
