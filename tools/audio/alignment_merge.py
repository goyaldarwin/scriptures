"""MMS's starts and ends (alignment_mms.py) → alignment.json and to-hear.json for make_timings.py (tools/audio/METHOD.md, steps 2–4).

    python3 tools/audio/alignment_merge.py tools/works/<work>/audio/<source> [--lean SECONDS]

- Each start is moved earlier by the recording's lean against the owner's confirmed starts (--lean; `lean_s` of
  tools/settings/common.json until the owner has confirmed 20 or so on this recording, then the median of MMS's start minus his).
  The numbers below are named there too: `verse_score_min`, `disagreement_s`, `pace_factor`, `line_score_min`.
- A verse MMS scores below `verse_score_min` keeps the transcript's start (it is left out of alignment.json).
- A verse's end is kept (alignment.json value [start, end]) when MMS heard it end; make_timings.py uses it only where the next
  verse starts more than 1.5 s later (a refrain, music, a pause), so a verse played alone stops when its words end; the light stays until the next verse starts.
- to-hear.json lists, for the owner's confirmation, every verse the checks of step 4 flag (none for a source the owner has heard through
  and published, source.json "status": "confirmed"):
    low score   MMS scored it below `verse_score_min`;
    disagree    MMS and the transcript's start (windows.json "rough") differ by more than `disagreement_s`;
    pace        its length (to the next start) for its letters is under 1/`pace_factor` or over `pace_factor` times the median of the 20 verses
                around it (an overrun shows as one verse too long and the next too short);
    order       it starts before the verse before it.
  A verse the owner has confirmed (confirmed.json), or a session by hand from 5-s windows (repair.json), is not listed, but for
  those the session lists itself because the windows did not settle them (to-hear.json → "also", the reason in repair.md).
Prints the counts, for the recording's alignment.md.

A source timed verse by verse whose alignment/<video id>.json has "_lines" (each line of a verse of two lines or more, from the
same alignment as its verse) also gets alignment-lines.json: each line of a verse whose start is MMS's, once, its start less the
lean, its first line at the verse's start; a line scored below `verse_score_min` is left out (the page places it by length).

A source timed line by line (alignment/<video id>.json with "verses" and "lines", from alignment_mms_repeat_search.py) also gets alignment-lines.json,
{video id: {item id: [[line, start, end], …]}}: every singing of every line kept (below), its start less the
lean, in time order; a verse's start in alignment.json is its first singing's. to-hear.json then lists, for the owner's confirmation
("ids"; each check's own list in "flags", for docs/PENDING.md):
    title       fewer than half the verse's lines have a singing, and what MMS hears (its letters) is more like another verse
                of the work: the recording may not sing the verse its title names (or sings only part of it: a stanza);
    unsung      more than a quarter of the verse's lines (not title lines) have no singing;
    beyond      MMS hears letters well after the verse's last singing (a video of several shabads: its track's "end" in
                recordings.json, with the evidence in repair.md).
The singings kept are alignment_mms_repeat_search.merge's: the search for every singing (scored `line_score_min` or more); a line it found only lower
(0.2 or more) where the lines around it in the text place it, a verse's first line just before the next;
and the in-order alignment's first singing of a line the search left out, where the lines around it place it.
Then alignment_mms_repeat_search.split_swallowed: a singing that swallowed the lines before it (they have none, it follows the line before
them without a gap and is far too long for its own line at the song's pace) is shared by length among them and its line.
"""
import collections, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from alignment_results import result_path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'settings')); from settings import AUDIO   # the numbers, by name (tools/settings/common.json)

def by_line(src, lean, W, dry=False):
    import alignment_mms_repeat_search as LA
    meta = json.load(open(os.path.join(src, 'source.json')))
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    IT = json.load(open(os.path.join(repo, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']
    TXT = {x['id']: ''.join(LA.rom(t) for t in (x.get('t') or [])) for x in IT}
    TI = LA.Titles(TXT)
    OWN = json.load(open(os.path.join(src, 'confirmed.json'))) if os.path.exists(os.path.join(src, 'confirmed.json')) else {}
    own = {k for v in OWN.values() for k in v} | repaired(src)
    aligned, lines, flags = {}, {}, collections.defaultdict(set)
    n = collections.Counter(); order = []; seen = set()
    for w in W:
        p = result_path(src, w['yt'])
        if not os.path.exists(p): print(w['yt'], 'not aligned yet'); continue
        M = json.load(open(p))
        # the recording goes on after its verses (a video of several shabads): letters heard well after the last singing
        ends = [o[2] for i in w['keep'] for o in M['lines'].get(i, []) if o[3] >= AUDIO['line_score_min']]
        if ends and not w.get('core'):   # (a piece of a long track: its song goes on after the piece)
            last = max(ends); after = sum(len(c) for t, c in M.get('read_at', []) if t > last + 30)
            if after > 150:
                flags['beyond'].add(w['keep'][-1])
                if not dry: print(w['yt'], w['keep'][-1], f'sings on after its last line ({last:.0f} s): {after} letters heard after {last + 30:.0f} s')
        for it in w['items']:
            i = it['id']
            if (i not in w['keep'] and not w.get('core')) or (w['yt'], i) in seen: continue   # a long track's pieces: each verse once
            seen.add((w['yt'], i))
            order.append(i)
            U, _ = LA.units(it)
            want = [u['k'] for u in U if u['rom'] and not u['title']]   # a title line without a time does not by itself list a verse: the aligner is what finds it
            occ, ino = M['lines'].get(i, []), M.get('inorder', {}).get(i, [])
            good, fill = LA.merge(occ, ino, {u['k']: len(u['rom']) for u in U}, AUDIO['line_score_min'])
            good, split = LA.split_swallowed(good, {u['k']: len(u['rom']) for u in U})
            n['split'] += len(split)
            n['lines'] += len(want); n['singings'] += len(good); n['dropped'] += len(occ) - len([o for o in good if o[4] in ('every', 'low')])
            n['from in-order'] += len([o for o in fill if o[4] == 'inorder']); n['low'] += len([o for o in fill if o[4] == 'low'])
            got = {o[0] for o in good}
            n['started'] += len([k for k in want if k in got])
            if len([k for k in want if k not in got]) > len(want) / 4: flags['unsung'].add(i)
            # the title: what is heard, against this verse and every other verse of the work (letter trigrams, rarer ones weigh more)
            mine, best = TI.like(M.get('read', ''), i)
            if len(w['keep']) == 1 and best[1] != i and len([k for k in want if k in got]) < len(want) / 2:   # most of its lines unfound, and it sounds like another verse
                flags['title'].add(i)
                if not dry: print(w['yt'], i, 'heard like it', round(mine, 3), '; most like', best[1], round(best[0], 3))
            if good:
                last = max(o[2] for o in good)
                aligned.setdefault(w['yt'], {})[i] = [round(max(0.0, good[0][1] - lean), 2), round(last, 2)]
                lines.setdefault(w['yt'], {})[i] = [[o[0], round(max(0.0, o[1] - lean), 2), o[2]] for o in good]
    # a session may list a verse of its own (to-hear.json → "also", the reason in repair.md): kept, and listed, until the owner confirms it
    tp = os.path.join(src, 'to-hear.json'); prev = json.load(open(tp, encoding='utf-8')) if os.path.exists(tp) else {}
    also = [i for i in prev.get('also', []) if i not in own]
    allf = ({i for s in flags.values() for i in s} - own) | set(also)
    if meta.get('status') == 'confirmed': allf = set(); also = []   # source.json "status": "confirmed": the owner heard it through and published it
    if not dry: json.dump(aligned, open(os.path.join(src, 'alignment.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    if not dry: json.dump(lines, open(os.path.join(src, 'alignment-lines.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(src, 'to-hear.json') if not dry else os.devnull, 'w', encoding='utf-8') as f:
        json.dump({'why': f"Verses the line-by-line checks flag, for the owner's confirmation: the recording may not sing the verse its title names (or only part of it), more than a quarter of its lines have no singing, or the recording sings on after the verse (tools/audio/alignment_merge.py, lean {lean} s).",
                   'ids': list(dict.fromkeys(i for i in order if i in allf)),
                   'flags': {k: list(dict.fromkeys(i for i in order if i in v - own)) for k, v in sorted(flags.items())}, **({'also': also} if also else {})}, f, ensure_ascii=False, indent=1); f.write('\n')
    print(f"{n['started']} of {n['lines']} lines have a start; {n['singings']} singings ({n['from in-order']} first singings from the in-order alignment; {n['low']} lines kept below {AUDIO['line_score_min']:g} where the text places them; {n['split']} lines shared out of a singing that swallowed them; {n['dropped']} more MMS scored below 0.35, dropped); verses flagged: " + ', '.join(f'{k} {len(v - own)}' for k, v in sorted(flags.items())) + f'; to check {len(allf)}')

def repaired(src):
    """The verses whose start the repair stage settled (repair-rhythm.json): no longer listed to hear. A start the fit
    settled (scored under `verse_score_min`) keeps its repaired time and stays listed (the owner: at those scores the audio
    does not tell one verse's words from another's, so his ear decides)."""
    p = os.path.join(src, 'repair-rhythm.json')
    return {k for v in json.load(open(p, encoding='utf-8')).values() for k, t in v.items() if t[1] >= AUDIO['verse_score_min']} if os.path.exists(p) else set()

def main(src, lean, dry=False):
    W = json.load(open(os.path.join(src, 'alignment', 'windows.json'), encoding='utf-8'))
    if any(w.get('items') for w in W): return by_line(src, lean, W, dry)   # --dry: print the figures, write nothing (alignment_report.py)
    rough, order, rom = {}, collections.defaultdict(list), {}
    for w in W:
        for l in w['lines']:
            if l['id'] in w['keep']: rough[l['id']] = l['rough']; order[w['yt']].append(l['id']); rom[l['id']] = len(l['rom'].replace(' ', ''))
    OWN = json.load(open(os.path.join(src, 'confirmed.json'))) if os.path.exists(os.path.join(src, 'confirmed.json')) else {}
    FIX = json.load(open(os.path.join(src, 'repair.json'))) if os.path.exists(os.path.join(src, 'repair.json')) else {}
    # neither a start the owner confirmed nor one set by hand from 5-s windows (repair.json, its windows in repair.md) is left to check
    own = {k for v in OWN.values() for k in v} | {k for v in FIX.values() if isinstance(v, dict) for k in v} | repaired(src)
    aligned, flags, LN = {}, collections.defaultdict(set), {}
    for yt, ids in order.items():
        p = result_path(src, yt)
        if not os.path.exists(p): print(yt, 'not aligned yet'); continue
        M = json.load(open(p))
        A = aligned[yt] = {}
        for i in ids:
            if i not in M: continue
            st, en, sc = M[i]
            if sc < AUDIO['verse_score_min']: flags['low score'].add(i); continue
            A[i] = [round(max(0.0, st - lean), 2), round(en, 2)]
            ls = [[q, round(max(0.0, a - lean), 2), round(b, 2)] for q, a, b, s in M.get('_lines', {}).get(i, []) if s >= AUDIO['verse_score_min']]
            if ls:
                if ls[0][0] == 0: ls[0][1] = A[i][0]   # its first line starts where the verse does
                LN.setdefault(yt, {})[i] = ls
            if rough[i] is not None and abs(A[i][0] - rough[i]) > AUDIO['disagreement_s']: flags['disagree'].add(i)
        # pace and order on the starts make_timings will use: MMS's, else the transcript's
        S = [(i, A[i][0] if i in A else rough[i]) for i in ids]
        S = [x for x in S if x[1] is not None]
        for k in range(1, len(S)):
            if S[k][1] <= S[k - 1][1]: flags['order'].add(S[k][0])
        r = [(S[k][0], (S[k + 1][1] - S[k][1]) / max(8, rom[S[k][0]])) for k in range(len(S) - 1)]
        for k, (i, x) in enumerate(r):
            near = [y for _, y in r[max(0, k - 10):k + 11] if y > 0]
            m = statistics.median(near) if near else 0
            if m and (x < m / AUDIO['pace_factor'] or x > AUDIO['pace_factor'] * m): flags['pace'].add(i)
    # a session may list a verse its windows did not settle (to-hear.json → "also", the reason in repair.md): kept, and listed
    prev = json.load(open(os.path.join(src, 'to-hear.json'), encoding='utf-8')) if os.path.exists(os.path.join(src, 'to-hear.json')) else {}
    also = [i for i in prev.get('also', []) if i not in {k for v in OWN.values() for k in v}]
    allf = ({i for s in flags.values() for i in s} - own) | set(also)
    if json.load(open(os.path.join(src, 'source.json'), encoding='utf-8')).get('status') == 'confirmed': allf = set()   # source.json "status": "confirmed": the owner heard it through and published it; nothing is listed
    ids_order = [i for yt in order for i in order[yt]]
    json.dump({yt: A for yt, A in aligned.items()}, open(os.path.join(src, 'alignment.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    LP = os.path.join(src, 'alignment-lines.json')
    if LN: json.dump(LN, open(LP, 'w'), ensure_ascii=False, separators=(',', ':'))
    elif os.path.exists(LP): os.remove(LP)
    with open(os.path.join(src, 'to-hear.json'), 'w', encoding='utf-8') as f:
        json.dump({'why': f"Verses the automatic checks of tools/audio/METHOD.md step 4 flag, for the owner's confirmation: MMS's score below {AUDIO['verse_score_min']:g} (the transcript's start is kept), MMS and the transcript more than {AUDIO['disagreement_s']:g} s apart, a length out of pace with the verses around it, or a start before the verse before (tools/audio/alignment_merge.py, lean {lean} s).",
                   'ids': [i for i in ids_order if i in allf], **({'also': also} if also else {})}, f, ensure_ascii=False, indent=1); f.write('\n')
    n = sum(len(A) for A in aligned.values())
    print(f'{n} starts from MMS (lean {lean} s) of {len(rough)} verses; flagged: ' + ', '.join(f'{k} {len(v - own)}' for k, v in sorted(flags.items())) + f'; to check {len(allf)}')

if __name__ == '__main__':
    a = sys.argv[1:]; lean = AUDIO['lean_s']
    if '--lean' in a: k = a.index('--lean'); lean = float(a[k + 1]); a = a[:k] + a[k + 2:]
    main(os.path.abspath([x for x in a if x != '--dry'][0]), lean, '--dry' in a)
