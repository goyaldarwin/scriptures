"""Repair by rhythm (tools/audio/METHOD.md, "Repair by rhythm"): the pace of nearby verses proposes where an unsure start
should be, and the aligner looks again in that small window; a start is moved only where the audio confirms it.

    python3 tools/audio/repair_rhythm.py windows tools/works/<work>/audio/<source>   → <source>/repair/windows.json
    (the `alignment` workflow, stage "repair": alignment_mms.py aligns each window → <source>/repair/<video id>.json)
    python3 tools/audio/repair_rhythm.py apply   tools/works/<work>/audio/<source>   → <source>/repair-rhythm.json, and the proof printed

What is learned, in each recording, from the verses near the one in question (never from the whole recording: a reciter
changes pace and style part-way): the seconds a letter takes in a verse of each type.

Which starts are unsure: every verse on the to-hear list (to-hear.json: the checks' signs, and a session's own "also"). The owner's confirmed starts (confirmed.json) and a session's hand-checked ones
(repair.json) are never unsure; they and the other aligned starts are the fixed points.

The proposal: between the fixed points before and after an unsure verse, the time is shared out by each verse's letters at
its type's pace; the unsure verse's share begins at the proposal. The window is the proposal less and plus the recording's
own spread (how far the same proposal lands from the aligned start of the verses that are not unsure, nine times in ten;
`repair_window_min_s` to `repair_window_max_s`), and on by the time the verse's first line takes.

The audio confirms: MMS is given the verse's opening (its first line, and the next while the opening is under 25 letters, a
title line being too short to place alone) between two wildcards in that window. Its start is the repaired
start when it does not sit on the window's edge and its score is `verse_score_min` or more, or `repair_fit_score_min` or more
where the verse then runs, at its type's pace, up to the start of the verse after (`fits`); else the verse stays on the
owner's to-hear list. A repaired start is written with its score to repair-rhythm.json ({video id: {verse: [start, score, the start it had before]}}: the list of what this stage settled, kept)
and is no longer listed to hear.

Rounds: what a round settles is a fixed point of the next, so the proposals for the rest come closer; `windows` and the
run are repeated until a round settles nothing more.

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
    for sure, typed in ((True, True), (False, True), (False, False)):   # where the sure verses of its type are too few: the median of all of its type, then of all
        pool = sorted((abs(j - k), dur[j] / L[j]) for j in range(len(dur)) if dur[j] and dur[j] > 0 and L[j] and (Y[j] == Y[k] or not typed)
                      and (not sure or (j not in hidden and j + 1 not in hidden)))[:n]
        if len(pool) >= 4: return statistics.median(v for _, v in pool)
    return None

def propose(ids, at, L, Y, hidden):
    """{k: (proposal, seconds the first fixed point before it, the first after)} for each hidden index k: the time between
    the fixed points on each side shared out by letters at each verse's type's pace."""
    n = len(ids); dur = [at[ids[k + 1]] - at[ids[k]] if k + 1 < n and at[ids[k]] is not None and at[ids[k + 1]] is not None else None for k in range(n)]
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
        # … and, where the verse after is a fixed point, its start and the time this verse takes at its type's pace (the fit)
        out[k] = (lo + (hi - lo) * sum(share[:k - a]) / sum(share), lo, hi, need[k - a], at[ids[k + 1]] if b == k + 1 else None, need[k - a] * L[k])
    return out

def recording(vid, IT, order, aligned, own, unsure, A):
    """The windows of one recording: its unsure verses, and the owner's confirmed ones as the proof."""
    from alignment_windows import rom
    at = {i: start(v) for i, v in aligned.items() if i in IT}
    if not at: return [], None
    at.update({i: start(t) for i, t in own.items() if i in IT})
    # in the text's order; an unsure verse with no aligned start (the aligner scored it low) is in its place among them, hidden
    lo, hi = min(order[i] for i in at), max(order[i] for i in at)
    ids = sorted(set(at) | {i for i in unsure if i in order and lo < order[i] < hi}, key=order.get); pos = {i: k for k, i in enumerate(ids)}
    L = [letters(IT[i]['v']) for i in ids]; Y = [IT[i].get('y') for i in ids]
    hid = {pos[i] for i in unsure if i in pos and i not in own}
    at = {**{i: None for i in ids}, **at}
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
                     'lines': [{'id': i, 'rom': first}], 'keep': [i], **({'next': round(p[4], 2), 'takes': round(p[5], 2)} if p[4] is not None else {}), **({'proof': True} if proof else {})})
    for k, p in propose(ids, at, L, Y, hid).items(): window(k, p, False)
    for i in own:                                             # the proof: each confirmed start hidden in its turn, proposed from the aligned starts around it
        if i not in pos or i not in aligned: continue
        k = pos[i]; p = propose(ids, at, L, Y, hid | {k}).get(k)
        if p: window(k, p, True)
    return wins, spread

# --- the lines of a recording timed line by line (alignment-lines.json: every singing of every line, in time order) ---
LINE_PROOF = 150   # hidden pairs of lines, and as many decoys, a source's proof is made of at most

def line_runs(rows, L, end, pace, A):
    """The unsure runs of one verse. rows: its singings [[line, start, end], …] in time order. A run is where the singing
    jumps over lines no singing has (a line took the time of two: the one after the jump may be one of those it jumped):
    (the time the run opens, the time it closes, its lines). It is proposed only where the time is what those lines take
    at the pace of the lines around (`repair_run_min` to `repair_run_max` times): less, and the recording does not sing them."""
    have = {r[0] for r in rows}; out = []
    for j in range(len(rows) - 1):
        a, b = rows[j], rows[j + 1]
        miss = [k for k in range(a[0] + 1, b[0]) if k not in have]
        if not miss or b[0] <= a[0]: continue
        close = rows[j + 2][1] if j + 2 < len(rows) else end
        run = miss + [b[0]]; need = sum(pace * L[k] for k in run)
        if close is None or close <= a[2] or not need or not A['repair_run_min'] <= (close - a[2]) / need <= A['repair_run_max']: continue
        out.append((a[2], close, run))
    return out

def share(lo, hi, run, L):
    """Each line of a run: (its proposed start, the time it takes), the run's time shared out by letters."""
    tot = sum(L[k] for k in run) or 1; t = lo; out = {}
    for k in run: d = (hi - lo) * L[k] / tot; out[k] = (t, d); t += d
    return out

def line_window(vid, iid, k, p, d, lo, hi, text, **more):
    w = max(2.0, 0.5 * d)
    return {'yt': vid, 'a': round(max(0.0, lo - 1, p - w), 2), 'b': round(min(hi + 1, p + d + w), 2), 'proposal': round(p, 2),
            'lines': [{'id': f'{iid}#{k}', 'rom': text}], 'keep': [f'{iid}#{k}'], 'line': [iid, k], **more}

def lines_windows(src, IT, AL, A):
    """The windows of a source timed line by line: each line of each unsure run; and, as the proof, pairs of lines the
    alignment found one after the other, hidden and proposed the same way, each with a decoy (another verse's line of
    about its length asked for in the same window: the audio must not confirm it)."""
    from alignment_windows import rom
    p = os.path.join(src, 'alignment-lines.json')
    if not os.path.exists(p): return []
    LN = json.load(open(p, encoding='utf-8')); wins, pairs = [], []
    for vid, per in LN.items():
        rates = sorted((r[2] - r[1]) / letters([IT[i]['v'][r[0]]]) for i, rows in per.items() if i in IT for r in rows
                       if r[0] < len(IT[i]['v']) and letters([IT[i]['v'][r[0]]]) and r[2] > r[1])
        if len(rates) < 20: continue
        pace = rates[len(rates) // 2]
        for i, rows in per.items():
            if i not in IT or not IT[i].get('t'): continue
            L = [letters([l]) for l in IT[i]['v']]; T = IT[i]['t']
            end = start(AL.get(vid, {}).get(i, [None, None])[1:] or [None]) if isinstance(AL.get(vid, {}).get(i), list) else None
            for lo, hi, run in line_runs(rows, L, end, pace, A):
                for k, (t, d) in share(lo, hi, run, L).items():
                    if rom([T[k]]).strip(): wins.append(line_window(vid, i, k, t, d, lo, hi, rom([T[k]])))
            for j in range(1, len(rows) - 2):   # the proof's pairs: four singings in the text's order, the middle two hidden
                q = rows[j - 1:j + 3]
                if [r[0] for r in q] == list(range(q[0][0], q[0][0] + 4)) and all(L[r[0]] >= 8 for r in q[1:3]): pairs.append((vid, i, q))
    ids = [i for i in IT]; step = max(1, len(pairs) // LINE_PROOF)
    for n, (vid, i, q) in enumerate(pairs[::step][:LINE_PROOF]):
        L = [letters([l]) for l in IT[i]['v']]; lo, hi = q[0][2], q[3][1]
        other = IT[ids[(ids.index(i) + 7) % len(ids)]]
        for r, (k, (t, d)) in zip(q[1:3], share(lo, hi, [q[1][0], q[2][0]], L).items()):
            wins.append(line_window(vid, i, k, t, d, lo, hi, rom([IT[i]['t'][k]]), proof=r[1]))
        k = q[1][0]; t, d = share(lo, hi, [q[1][0], q[2][0]], L)[k]
        decoy = next((x for x in (other.get('t') or []) if rom([x]).strip() and abs(letters([x]) - L[k]) <= 0.5 * L[k] + 4), None)
        if decoy: wins.append({**line_window(vid, i, k, t, d, lo, hi, rom([decoy]), decoy=True), 'keep': [f'{i}#{k}#decoy'], 'lines': [{'id': f'{i}#{k}#decoy', 'rom': rom([decoy])}]})
    return wins

def apply_lines(src, write=True):
    """The proof for the lines, then the repaired lines (repair-rhythm-lines.json: {video id: {verse: [[line, start, end, score], …]}})."""
    import settings; A = settings.AUDIO
    wins = [w for w in json.load(open(os.path.join(src, 'repair', 'windows.json'), encoding='utf-8')) if w.get('line')]
    if not wins: return None
    res = {}
    def raw(w):
        p = os.path.join(src, 'repair', w['yt'] + '.json')
        if w['yt'] not in res: res[w['yt']] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        r = res[w['yt']].get(w['keep'][0])
        return r if r and r[0] - w['a'] > 0.3 else None
    # the score a line must reach is learned from the source's own decoys: the lowest (from `line_score_min`, by 0.05) at
    # which the audio confirms no more than `repair_decoy_share` of them
    D = [raw(w) for w in wins if w.get('decoy')]; need = A['line_score_min']
    while need < 0.95 and sum(1 for r in D if r and r[2] >= need) > A['repair_decoy_share'] * len(D): need = round(need + 0.05, 2)
    def got(w): r = raw(w); return r if r and r[2] >= need else None
    true = [(w, got(w)) for w in wins if 'proof' in w]; decoys = [(w, got(w)) for w in wins if w.get('decoy')]
    heard = [(w, r) for w, r in true if r]
    lean = statistics.median(r[0] - w['proof'] for w, r in heard) if len(heard) >= 5 else A['lean_s']
    near = sum(abs(r[0] - lean - w['proof']) <= A['repair_proof_s'] for w, r in heard); fooled = sum(1 for _, r in decoys if r)
    held = (len(heard) >= A['repair_proof_min'] and near >= A['repair_proof_share'] * len(heard)
            and len(decoys) >= A['repair_proof_min'] and fooled <= A['repair_decoy_share'] * len(decoys))
    out = {}
    for w in wins:
        if 'proof' in w or w.get('decoy'): continue
        r = got(w)
        if r: out.setdefault(w['yt'], {}).setdefault(w['line'][0], []).append([w['line'][1], round(max(0.0, r[0] - lean), 2), round(r[1], 2), r[2]])
    for per in out.values():       # a run's lines in the text's order must also be in time order: else the run is left as it was
        for i in [i for i, rows in per.items() if [r[1] for r in sorted(rows)] != sorted(r[1] for r in rows)]: del per[i]
    out = {v: per for v, per in out.items() if per}
    n = len({(w['yt'], w['line'][0]) for w in wins if 'proof' not in w and not w.get('decoy')})
    print(f'the lines\' proof: of {len(true)} hidden lines the audio confirmed {len(heard)}, {near} of them within {A["repair_proof_s"]} s of where the alignment had them; '
          f'of {len(decoys)} decoys (another verse\'s line) it confirmed {fooled}; a line is confirmed at a score of {need} or more')
    print(f'the lines\' proof {"holds" if held else "does not hold"}: lines repaired in {sum(len(p) for p in out.values())} of {n} verses with an unsure run' + ('' if held else ', none used'))
    if write:
        p = os.path.join(src, 'repair-rhythm-lines.json')
        if held and out: json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        elif os.path.exists(p): os.remove(p)
    return held, out

def with_repaired_lines(src, LN):
    """alignment-lines.json with the repaired lines in: a repaired line's singing is put in; a singing of another line that
    begins within 1.5 s of it gives way (that singing was this line), and so do the line's own singings inside its run."""
    p = os.path.join(src, 'repair-rhythm-lines.json')
    if not os.path.exists(p): return LN
    for vid, per in json.load(open(p, encoding='utf-8')).items():
        for i, rep in per.items():
            rows = LN.get(vid, {}).get(i)
            if rows is None: continue
            lo, hi = min(r[1] for r in rep) - 1.5, max(r[2] for r in rep) + 1.5; lines = {r[0] for r in rep}
            keep = [r for r in rows if not any(abs(r[1] - x[1]) <= 1.5 for x in rep) and not (r[0] in lines and lo <= r[1] <= hi)]
            LN[vid][i] = sorted(keep + [[r[0], r[1], r[2]] for r in rep], key=lambda r: r[1])
    return LN

def load(src):
    import settings
    meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
    def opt(name): p = os.path.join(src, name); return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    items = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']
    return {x['id']: x for x in items}, {x['id']: k for k, x in enumerate(items)}, opt('alignment.json'), opt('confirmed.json'), opt('repair.json'), opt('to-hear.json'), settings.AUDIO

def unsure_of(th):
    """Every verse on the to-hear list: the checks' (a low score, alignment and placement apart, out of pace, out of order,
    a singing the line-by-line checks doubt) and a session's own. One sign is enough to look again, because looking again
    moves nothing by itself: the audio must confirm, and the recording's proof must hold."""
    return set(th.get('ids', [])) | set(th.get('also', []))

def windows(src):
    IT, order, AL, OWN, FIX, TH, A = load(src); unsure = unsure_of(TH); wins = []; spreads = {}
    RP = os.path.join(src, 'repair-rhythm.json'); DONE = json.load(open(RP, encoding='utf-8')) if os.path.exists(RP) else {}
    for vid in AL:
        AL[vid] = {**AL[vid], **{i: t[0] for i, t in DONE.get(vid, {}).items()}}   # what a round before settled is a fixed point of this one
        own = {**{i: t for i, t in OWN.get(vid, {}).items()}, **{i: t for i, t in (FIX.get(vid) or {}).items()}} if isinstance(FIX.get(vid, {}), dict) else dict(OWN.get(vid, {}))
        w, s = recording(vid, IT, order, AL[vid], own, unsure, A)
        proofs = {x['keep'][0] for x in w if x.get('proof')} & set(OWN.get(vid, {}))
        w = [x for x in w if not x.get('proof') or x['keep'][0] in proofs]
        wins += w
        if s is not None: spreads[vid] = round(s, 2)
    lw = lines_windows(src, IT, AL, A); wins += lw
    os.makedirs(os.path.join(src, 'repair'), exist_ok=True)
    with open(os.path.join(src, 'repair', 'windows.json'), 'w', encoding='utf-8') as f:
        f.write('[\n' + ',\n'.join(json.dumps(w, ensure_ascii=False, separators=(',', ':')) for w in wins) + '\n]\n')
    vw = [w for w in wins if not w.get('line')]; n = sum(1 for w in vw if not w.get('proof'))
    if lw: print(f'lines: {sum(1 for w in lw if "proof" not in w and not w.get("decoy"))} in unsure runs, {sum(1 for w in lw if "proof" in w)} hidden as the proof and {sum(1 for w in lw if w.get("decoy"))} decoys')
    print(f'{n} unsure starts and {len(vw) - n} of the owner\'s as the proof, in {len({w["yt"] for w in wins})} recordings; {round(sum(w["b"] - w["a"] for w in wins) / 60)} minutes of audio; the window is the proposal ± {min(spreads.values(), default=0)}–{max(spreads.values(), default=0)} s')
    return wins

def fits(r, w, A):
    """A second look that scores under `verse_score_min` still settles the start where the rhythm is its second witness: the
    verse is known to lie between two fixed points, and from the start found it runs, at its type's pace, up to the start
    of the verse after (within `repair_fit_share` of the time it takes). The score must still be `repair_fit_score_min`."""
    return (w.get('next') is not None and r[2] >= A['repair_fit_score_min']
            and abs(r[0] - A['lean_s'] + w['takes'] - w['next']) <= A['repair_fit_share'] * w['takes'])

def apply(src, write=True):
    IT, order, AL, OWN, FIX, TH, A = load(src)
    wins = [w for w in json.load(open(os.path.join(src, 'repair', 'windows.json'), encoding='utf-8')) if not w.get('line')]
    got, proof = {}, []
    for w in wins:
        p = os.path.join(src, 'repair', w['yt'] + '.json'); i = w['keep'][0]
        r = (json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}).get(i)
        ok = bool(r) and r[0] - w['a'] > 0.3 and (r[2] >= A['verse_score_min'] or fits(r, w, A))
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
        # the list of what this stage settled, kept: [the start, its score, the start it had before (null: none)]
        out = {v: {i: [round(max(0.0, t - lean), 2), s, start(AL[v][i]) if i in AL.get(v, {}) else None] for i, (t, s) in d.items()} for v, d in got.items()} if held else {}
        # a later round adds to what the rounds before settled (those starts are its fixed points)
        p = os.path.join(src, 'repair-rhythm.json'); had = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        for v, d in out.items(): had.setdefault(v, {}).update(d)
        if had: json.dump(had, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return proof, got, held

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('windows', 'apply'): sys.exit(__doc__)
    src = os.path.abspath(sys.argv[2])
    if sys.argv[1] == 'windows': windows(src)
    else: apply(src); apply_lines(src)
