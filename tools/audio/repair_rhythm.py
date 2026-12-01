"""Repair by rhythm (tools/audio/METHOD.md, "Repair by rhythm"): the pace of nearby verses proposes where an unsure start
should be, and the aligner looks again in that small window; a start is moved only where the audio confirms it.

    python3 tools/audio/repair_rhythm.py windows tools/works/<work>/audio/<source>   → <source>/repair/windows.json
    (the `alignment` workflow, stage "repair": alignment_mms.py aligns each window → <source>/repair/<video id>.json)
    python3 tools/audio/repair_rhythm.py apply   tools/works/<work>/audio/<source>   → <source>/repair-rhythm.json, and the proof printed

What is learned, in each recording, from the verses near the one in question (never from the whole recording: a reciter
changes pace and style part-way): the seconds a letter takes in a verse of each type.

Which starts are unsure: a verse the checks flag for two reasons or more (to-hear.json → "flags"), and a verse a session
listed itself (to-hear.json → "also"). The owner's confirmed starts (confirmed.json) and a session's hand-checked ones
(repair.json) are never unsure; they and the other aligned starts are the fixed points.

The proposal: between the fixed points before and after an unsure verse, the time is shared out by each verse's letters at
its type's pace; the unsure verse's share begins at the proposal. The window is the proposal less and plus the recording's
own spread (how far the same proposal lands from the aligned start of the verses that are not unsure, nine times in ten;
`repair_window_min_s` to `repair_window_max_s`), and on by the time the verse's first line takes.

The audio confirms: MMS is given the verse's opening (its first line, and the next while the opening is under 25 letters, a
title line being too short to place alone) between two wildcards in that window. Its start is the repaired
start when its score is `verse_score_min` or more and it does not sit on the window's edge; else the verse stays on the
owner's to-hear list. A repaired start is written with its score to repair-rhythm.json and is no longer listed to hear.

The proof: every start the owner confirmed is also put through the same steps as if it were unsure (its own aligned start
hidden). `apply` prints how many the audio confirmed and how far those land from the owner's time, the recording's steady
offset taken off. A recording's repaired starts are used only where this shows them within `repair_proof_s` of the
owner's time `repair_proof_share` of the time, on at least `repair_proof_min` of his starts.
"""
import collections, json, os, statistics, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'tools', 'settings'))

OPENING_LETTERS = 25   # a verse's opening given to the aligner: its first line, and the next while this many letters are not reached (three lines at most)

def letters(v): return sum(1 for c in ' '.join(v) if unicodedata.category(c)[0] in 'LM')
def start(x): return x[0] if isinstance(x, list) else x

def pace(k, dur, L, Y, hidden, n=12):
    """Seconds a letter takes in verses of k's type, the n nearest to k whose length does not rest on a hidden start."""
    pool = sorted((abs(j - k), dur[j] / L[j]) for j in range(len(dur)) if dur[j] and dur[j] > 0 and L[j] and Y[j] == Y[k]
                  and j not in hidden and j + 1 not in hidden)[:n]
    return statistics.median(v for _, v in pool) if len(pool) >= 4 else None

def propose(ids, at, L, Y, hidden):
    """{k: (proposal, seconds the first fixed point before it, the first after)} for each hidden index k: the time between
    the fixed points on each side shared out by letters at each verse's type's pace."""
    n = len(ids); dur = [at[ids[k + 1]] - at[ids[k]] if k + 1 < n else None for k in range(n)]
    out = {}
    for k in sorted(hidden):
        a = k - 1
        while a >= 0 and a in hidden: a -= 1
        b = k + 1
        while b < n and b in hidden: b += 1
        if a < 0 or b >= n: continue
        need = [pace(j, dur, L, Y, hidden) for j in range(a, b)]
        if any(p is None for p in need) or not all(L[j] for j in range(a, b)): continue
        share = [p * L[j] for p, j in zip(need, range(a, b))]
        lo, hi = at[ids[a]], at[ids[b]]
        if hi <= lo: continue   # the recording does not sing these in the text's order: no proposal
        out[k] = (lo + (hi - lo) * sum(share[:k - a]) / sum(share), lo, hi, need[k - a])
    return out

def recording(vid, IT, order, aligned, own, unsure, A):
    """The windows of one recording: its unsure verses, and the owner's confirmed ones as the proof."""
    from alignment_windows import rom
    at = {i: start(v) for i, v in aligned.items() if i in IT}
    at.update({i: start(t) for i, t in own.items() if i in IT})
    ids = sorted(at, key=order.get); pos = {i: k for k, i in enumerate(ids)}   # in the text's order
    L = [letters(IT[i]['v']) for i in ids]; Y = [IT[i].get('y') for i in ids]
    hid = {pos[i] for i in unsure if i in pos and i not in own}
    # the recording's own spread: the same proposal for each sure verse, one at a time, against its aligned start
    sure = [k for k in range(1, len(ids) - 1) if k not in hid and ids[k] not in own]
    step = max(1, len(sure) // 300); miss = []
    for k in sure[::step]:
        p = propose(ids, at, L, Y, hid | {k}).get(k)
        if p: miss.append(abs(p[0] - at[ids[k]]))
    if len(miss) < 10: return [], None
    miss.sort(); spread = min(A['repair_window_max_s'], max(A['repair_window_min_s'], miss[int(len(miss) * 0.9)]))
    wins = []
    def window(k, p, proof):
        i = ids[k]; n = 1
        while n < min(3, len(IT[i]['v'])) and letters(IT[i]['v'][:n]) < OPENING_LETTERS: n += 1
        first = rom(IT[i]['t'][:n]) if IT[i].get('t') else ''
        if not first.strip(): return
        line = min(60.0, max(4.0, 1.5 * p[3] * letters(IT[i]['v'][:n])))
        wins.append({'yt': vid, 'a': round(max(0.0, p[1], p[0] - spread), 2), 'b': round(min(p[2] + line, p[0] + spread + line), 2), 'proposal': round(p[0], 2),
                     'lines': [{'id': i, 'rom': first}], 'keep': [i], **({'proof': True} if proof else {})})
    for k, p in propose(ids, at, L, Y, hid).items(): window(k, p, False)
    for i in own:                                             # the proof: each confirmed start hidden in its turn, proposed from the aligned starts around it
        if i not in pos or i not in aligned: continue
        k = pos[i]; p = propose(ids, at, L, Y, hid | {k}).get(k)
        if p: window(k, p, True)
    return wins, spread

def load(src):
    import settings
    meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
    def opt(name): p = os.path.join(src, name); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    items = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']
    return {x['id']: x for x in items}, {x['id']: k for k, x in enumerate(items)}, opt('alignment.json'), opt('confirmed.json'), opt('repair.json'), opt('to-hear.json'), settings.AUDIO

def unsure_of(th):
    n = collections.Counter(i for ids in (th.get('flags') or {}).values() for i in ids)
    return {i for i, c in n.items() if c >= 2} | set(th.get('also', []))

def windows(src):
    IT, order, AL, OWN, FIX, TH, A = load(src); unsure = unsure_of(TH); wins = []; spreads = {}
    for vid in AL:
        own = {**{i: t for i, t in OWN.get(vid, {}).items()}, **{i: t for i, t in (FIX.get(vid) or {}).items()}} if isinstance(FIX.get(vid, {}), dict) else dict(OWN.get(vid, {}))
        w, s = recording(vid, IT, order, AL[vid], own, unsure, A)
        proofs = {x['keep'][0] for x in w if x.get('proof')} & set(OWN.get(vid, {}))
        w = [x for x in w if not x.get('proof') or x['keep'][0] in proofs]
        wins += w
        if s is not None: spreads[vid] = round(s, 2)
    os.makedirs(os.path.join(src, 'repair'), exist_ok=True)
    with open(os.path.join(src, 'repair', 'windows.json'), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(w, ensure_ascii=False, separators=(',', ':')) for w in wins) + '\n]\n')
    n = sum(1 for w in wins if not w.get('proof'))
    print(f'{n} unsure starts and {len(wins) - n} of the owner\'s as the proof, in {len({w["yt"] for w in wins})} recordings; {round(sum(w["b"] - w["a"] for w in wins) / 60)} minutes of audio; the window is the proposal ± {min(spreads.values(), default=0)}–{max(spreads.values(), default=0)} s')
    return wins

def apply(src, write=True):
    IT, order, AL, OWN, FIX, TH, A = load(src)
    wins = json.load(open(os.path.join(src, 'repair', 'windows.json'), encoding='utf-8'))
    got, proof = {}, []
    for w in wins:
        p = os.path.join(src, 'repair', w['yt'] + '.json'); i = w['keep'][0]
        r = (json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}).get(i)
        ok = bool(r) and r[2] >= A['verse_score_min'] and r[0] - w['a'] > 0.3
        if w.get('proof'): proof.append((w['yt'], i, ok, r and r[0] - start(OWN[w['yt']][i]), w['proposal'] - start(OWN[w['yt']][i])))
        elif ok: got.setdefault(w['yt'], {})[i] = [r[0], r[2]]
    heard = [p for p in proof if p[2]]
    lean = statistics.median(p[3] for p in heard) if len(heard) >= 5 else A['lean_s']
    near = [abs(p[3] - lean) for p in heard]
    held = len(heard) >= A['repair_proof_min'] and sum(d <= A['repair_proof_s'] for d in near) >= A['repair_proof_share'] * len(near)
    n = sum(1 for w in wins if not w.get('proof'))
    print(f'the proof: of {len(proof)} starts the owner confirmed, the audio confirmed {len(heard)}; of those {sum(d <= A["repair_proof_s"] for d in near)} are within {A["repair_proof_s"]} s of his time'
          + (f' (median {statistics.median(near):.2f} s, nine in ten within {sorted(near)[int(len(near) * 0.9)]:.2f} s; lean {lean:+.2f} s)' if near else '')
          + f'; the proposal alone: median {statistics.median(abs(p[4]) for p in proof):.2f} s' * bool(proof))
    print(f'the proof {"holds" if held else "does not hold"}: {sum(len(v) for v in got.values())} of {n} unsure starts repaired' + ('' if held else ', none used'))
    if write:
        out = {v: {i: [round(max(0.0, t - lean), 2), s] for i, (t, s) in d.items()} for v, d in got.items()} if held else {}
        p = os.path.join(src, 'repair-rhythm.json')
        if out: json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        elif os.path.exists(p): os.remove(p)
    return proof, got, held

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('windows', 'apply'): sys.exit(__doc__)
    (windows if sys.argv[1] == 'windows' else apply)(os.path.abspath(sys.argv[2]))
