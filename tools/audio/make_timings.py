"""Make an audio source: transcripts → library/<work>/audio/<id>.json (verse start times).

Usage:  python3 tools/audio/make_timings.py tools/works/<work>/audio/<source-id>

The source folder holds:
  source.json      {"id", "work": "<library path>", "take"?: "<work id>" (then nothing else is needed: its order, title and times are that work's), "type": "youtube", "title": {"hi", "en"}, "order"?, "status"?, "status_reason"?: {"en": "<why>"}, "alignment"?, "alignment_reason"?, "placement"?: "anchors", "split"?: true, "fill"?: n, "anchor_min"?: 0.45, "estimate"?: true, "to_hear_only"?: "<why>", "unsung"?: [item ids]}
                   (tools/settings/schema.json → recording declares each setting, its values and why; settings.recording checks them)
                   "unsung": verses the recording does not sing: they get no time, whatever the transcript matched (the
                   highlight never sits on words not sung, docs/PLAYBOOK.md §8)
                   "to_hear_only": the to-hear list is to-hear.json alone (a sample the owner hears to score the timings), not
                   also the estimated starts
  recordings.json  [{"yt": video id, "file": original file name, "dur": seconds, "order": n, "from"?/"to"?: item id, "lead"?: seconds,
                   "start"?/"end"?: seconds}]
                   "start" / "end": where this work's track begins and ends inside the video (a song in a jukebox, the
                   āratī at the end of a longer recording): the track keeps them, the app plays, stops and counts the
                   length within them, and only the transcript between them is matched
  transcripts/     <video id>.jsonl from transcription_whisper.py (+ .done when finished)
  repair.json       optional hand-checked verse starts {video id: {item id: seconds}}, with the evidence in repair.md
  alignment.json     optional verse starts from a forced aligner run on the known text {video id: {item id: seconds or [start, end]}}, its lean
                   against the owner's confirmed starts already removed; they replace the starts matched from the transcript
                   (repair.json and confirmed.json still win); an end is used only where the next verse starts more than 1.5 s
                   after it (a refrain, music, a pause), as end + 0.3 s. How they were made and how good they are: alignment.md
  confirmed.json       optional starts (and ends) the owner confirmed in the app, written by apply_confirmed_times.py
  confirmed-alignment-lines.json optional {video id: {item id: [[line, start, end or null], …]}}: the lines of a long verse the owner
                   confirmed in the app (each a singing), written by apply_confirmed_times.py; they replace MMS's singings of those
                   lines on that video and are passed on in the audio file's "lines", marked as his
  to-hear.json       optional {"why": "<how the list was found>", "ids": [item ids]}: verses whose start is in doubt, listed
                   for the owner to confirm (☰ › More settings › Audio timing, Next ▸) until a start is set for them
  asked.json         optional {"why", "ids"}: of those, the at most 30 the owner is asked to hear (hear_list.py); where it is,
                   only these are listed, and the list is fixed
  alignment-lines.json       optional {video id: {item id: [[line, start, end], …]}}: every singing of every line (a source timed
                   line by line, source.json "alignment": "repeat-search"; alignment_merge.py), passed on as the audio file's "lines"; in a source
                   timed verse by verse, each line of its tall verses once, from MMS's verse alignment ("once": true in the
                   audio file); a
                   source needs no transcript: a recording without one takes its verse starts from alignment.json, those going
                   forward in the text's order (as a transcript's matches), the others spread by length between them, and the
                   order rule (ordering_forward_only.py, the app's) applied to every track
Only finished transcripts are used. The placement is kept per recording in placement/<video id>.json:
one row per transcript segment, [start, end, [[item id, characters of that half-line], …]]. Delete it to place the recording again.
A segment that covers several half-lines is shared among them by length, so a verse that begins in the
middle of a long breath gets the time it begins, not the time the breath begins.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get('SCRIPTURES_REPO') or os.path.dirname(os.path.dirname(HERE))   # SCRIPTURES_REPO: a copy to work in (tests)
sys.path.insert(0, HERE)
import placement_transcript_match as A
import ordering_forward_only as O

SRC = os.path.abspath(sys.argv[1]); TR = os.path.join(SRC, 'transcripts')
sys.path.insert(0, os.path.join(HERE, '..', 'settings')); import settings
meta = settings.recording(json.load(open(os.path.join(SRC, 'source.json'))), os.path.join(SRC, 'source.json'))   # its settings are the declared ones (tools/settings/schema.json)
if meta.get('take'):
    # source.json "take": "<work id>": the same recording as that work's source of this id, for the verses this work takes
    # from it (text.txt [take …]); its timings are copied, so a correction there reaches this work when this is run again
    work = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'))); ids = [x['id'] for x in work['items']]
    frm = json.load(open(os.path.join(HERE, '..', 'works', meta['take'], 'work.json')))['path']
    A = json.load(open(os.path.join(REPO, 'library', frm, 'audio', meta['id'] + '.json')))
    at = {i: A['at'][i] for i in ids if i in A['at']}
    assert at, f"{meta['take']}'s recording {meta['id']} has none of this work's verses"
    # a source timed line by line (kirtan) passes on the lines of the verses taken, on the tracks they are sung on (a chhant's
    # stanzas on several tracks: a track that holds only a later singing of a verse begun on another is kept for it)
    lines = {i: A['lines'][i] for i in at if i in A.get('lines', {})}
    used = sorted({t[0] for t in at.values()} | {s[0] for v in lines.values() for s in v})
    on = lambda k: [i for i in at if at[i][0] == k] or [i for i in lines if any(s[0] == k for s in lines[i])]
    tracks = [dict(A['tracks'][k], first=on(k)[0], last=on(k)[-1]) for k in used]
    # the verses taken are a stretch of the other work's recording: the track ends where that work's next verse on it starts
    # (the Hanumān Chālīsā inside the Sundarakāṇḍa's video), so playing on never runs into the rest of the video
    PO = {x['id']: n for n, x in enumerate(json.load(open(os.path.join(REPO, 'library', frm, 'work.json')))['items'])}
    for k, tr in zip(used, tracks):
        mine = on(k); lastp = max(PO[i] for i in mine)
        nxt = sorted(v[1] for i, v in A['at'].items() if v[0] == k and PO.get(i, -1) > lastp)
        tr['start'] = max(tr.get('start', 0), min(min([at[i][1]] if at[i][0] == k else [s[1] for s in lines[i] if s[0] == k]) for i in mine))
        if nxt and nxt[0] < tr.get('end', tr['dur']): tr['end'] = nxt[0]
    doc = {k: v for k, v in A.items() if k not in ('tracks', 'at', 'lines', 'to_hear', 'filled', 'ordered', 'before_ordering', 'confirmed')}
    doc.update(tracks=tracks, at={i: [used.index(t[0])] + t[1:] for i, t in at.items()})
    if lines: doc['lines'] = {i: [[used.index(s[0])] + s[1:] for s in v] for i, v in lines.items()}
    for k in ('to_hear', 'filled', 'confirmed'):
        if [i for i in A.get(k, []) if i in at]: doc[k] = [i for i in A[k] if i in at]
    out = os.path.join(REPO, 'library', meta['work'], 'audio', meta['id'] + '.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(doc, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('verses with audio', len(at), 'of', len(ids), '(from', meta['take'] + ') →', os.path.relpath(out, REPO)); sys.exit()
REC = sorted(json.load(open(os.path.join(SRC, 'recordings.json'))), key=lambda r: r['order'])
work = json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json')))
IT = work['items']; ID = {x['id']: i for i, x in enumerate(IT)}
# work.json "renamed" (old id → new id, e.g. a joint caupāī split into one item each): an old id in an alignment cache,
# repair.json, confirmed.json or recordings.json counts as its new id; the later parts of a split verse are placed by length
import re
SPLIT = {}   # old id of a split joint caupāī → its new items (indices), in order
for old, new in work.get('renamed', {}).items():
    if old not in ID and new in ID:
        ID[old] = ID[new]
        m = re.fullmatch(r'(.+\.cau)(\d+)-(\d+)', old)
        if m: SPLIT[old] = [ID[m.group(1) + str(n)] for n in range(int(m.group(2)), int(m.group(3)) + 1) if m.group(1) + str(n) in ID]
A.init(IT)

# where each reading day starts (any plan): the start of a recording may be back-filled up to it
starts = {0}
for p in (p for p in work['partitions'] if p['kind'] == 'plan'):
    for e in p['end']: starts.add(ID[e] + 1)
starts = sorted(starts)
L = lambda i: max(8, len(''.join(IT[i]['v'])))   # text length, used to spread time over unmatched verses

# repair.json (optional): {video id: {item id: seconds}} — when the verse's first word is heard, confirmed by the owner or in the transcript,
# for lines the speech recogniser missed. Write the evidence beside each fix in repair.md.
FP = os.path.join(SRC, 'repair.json'); FIX = json.load(open(FP)) if os.path.exists(FP) else {}
# repair-rhythm.json (optional): {video id: {item id: [start, score]}} — the repair stage's starts (repair_rhythm.py): proposed by the pace of
# the verses around, confirmed by the aligner in that small window, used only in a recording whose proof on the owner's times holds
RP = os.path.join(SRC, 'repair-rhythm.json'); RHYTHM = json.load(open(RP)) if os.path.exists(RP) else {}
# confirmed.json (optional): {video id: {item id: seconds or [start, end]}} — starts (and ends) the owner confirmed in the app's timing mode (sent through
# a GitHub issue and written by tools/audio/apply_confirmed_times.py). They are used exactly as given and win over everything.
ALP = os.path.join(SRC, 'alignment.json'); ALIGNED = json.load(open(ALP)) if os.path.exists(ALP) else {}
OP = os.path.join(SRC, 'confirmed.json'); OWN = json.load(open(OP)) if os.path.exists(OP) else {}
# ONLY=<ids>: just make the alignment caches of those recordings (run several in parallel), then run once without it
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]
# a track's own stretch of its video (recordings.json "start" / "end", seconds), kept on the track as given
def BOUNDS(r):
    b = {k: round(float(r[k]), 2) for k in ('start', 'end') if k in r}
    assert 0 <= b.get('start', 0) < b.get('end', r['dur']) <= r['dur'], f"{r['yt']}: start / end must lie inside the video, start before end"
    return b
tracks, at, heard = [], {}, set()   # heard: verses whose start was found in the recording (matched, or checked by hand)
for r in REC:
    v = r['yt']; p = os.path.join(TR, v + '.jsonl')
    if not os.path.exists(p + '.done') and (meta.get('estimate') or meta.get('alignment') == 'repeat-search'):
        # source.json "estimate": true and no transcript: spread the verses over the recording by their length, as a
        # starting point for the owner to confirm (☰ › More settings › Audio timing); every start is listed to be checked
        a0 = ID[r['from']] if r.get('from') else 0; a1 = ID[r['to']] if r.get('to') else len(IT) - 1
        t0, t1 = float(r.get('lead', r.get('start', 0))), r.get('end', r['dur'] * 0.98); tot = sum(L(x) for x in range(a0, a1 + 1)); acc = 0; ti = len(tracks)
        tracks.append({'yt': v, 'dur': r['dur'], **BOUNDS(r), 'first': IT[a0]['id'], 'last': IT[a1]['id']})
        for x in range(a0, a1 + 1): at.setdefault(IT[x]['id'], [ti, round(t0 + (t1 - t0) * acc / tot, 1)]); acc += L(x)
        if meta.get('alignment') == 'repeat-search' and ALIGNED.get(v):
            # a source timed line by line has no transcript: the aligner's starts, kept only where they go forward in the
            # text's order (as matches from a transcript are), the verses between placed by length between them
            mine = [x for x in range(a0, a1 + 1) if at.get(IT[x]['id'], [ti])[0] == ti]
            got, last = {}, -1.0
            for x in mine:
                t = ALIGNED[v].get(IT[x]['id'])
                if t is None: continue
                t = t[0] if isinstance(t, list) else t
                if t > last: got[x] = t; last = t
            keys = sorted(got); lo0, hi0 = t0, t1
            for x in mine:
                if x in got: at[IT[x]['id']] = [ti, got[x]]; heard.add(IT[x]['id']); continue
                pv = max((k for k in keys if k < x), default=None); nx = min((k for k in keys if k > x), default=None)
                a_, ta = (pv, got[pv]) if pv is not None else (mine[0] - 1, lo0)
                b_, tb = (nx, got[nx]) if nx is not None else (mine[-1] + 1, hi0)
                tot = sum(L(y) for y in range(max(a_, mine[0]), min(b_, mine[-1] + 1))) or 1
                acc = sum(L(y) for y in range(max(a_, mine[0]), x))
                at[IT[x]['id']] = [ti, round(ta + (tb - ta) * acc / tot, 1)]
        for iid, t in RHYTHM.get(v, {}).items(): at[iid] = [ti, t[0]]; heard.add(iid)   # the repair stage's starts
        for iid, t in FIX.get(v, {}).items(): at[iid] = [ti, round(max(0, t - 0.4), 2)]; heard.add(iid)
        print(v, 'aligned' if meta.get('alignment') == 'repeat-search' and v in ALIGNED else 'estimated by length:', a1 - a0 + 1, 'verses'); continue
    if not os.path.exists(p + '.done'): continue
    if ONLY and v not in ONLY: continue
    cache = os.path.join(SRC, 'placement', v + '.json'); os.makedirs(os.path.dirname(cache), exist_ok=True)
    if not os.path.exists(cache):
        S = A.load(p)
        if 'start' in r or 'end' in r: S = [x for x in S if x['e'] > r.get('start', 0) and x['s'] < r.get('end', r['dur'])]   # only this track's stretch of the video
        # recordings.json may say where a recording starts ("from": item id); otherwise it is located by matching words,
        # which can fail on texts whose lines repeat a lot (the Rudram's "namo … namaḥ")
        r0 = next(k for k, ref in enumerate(A.REF) if ref[0] == ID[r['from']]) if r.get('from') else A.locate(S)
        if meta.get('placement') == 'anchors':
            # source.json "placement": "anchors" — for recordings heard only in patches (placement_transcript_match.anchors). A match on a
            # verse's later line still gives its start: back by the letters before that line at the reciter's pace.
            r1 = max(k for k, ref in enumerate(A.REF) if ref[0] == ID[r['to']]) + 1 if r.get('to') else None   # "to": its last item
            R, pairs, rate = A.anchors(S, r0, thr=meta.get('anchor_min', 0.45), r1=r1)   # "anchor_min": how alike a match must be
            rows = {}
            for si, rj in pairs:
                k = rj
                while k > 0 and R[k - 1][0] == R[rj][0]: k -= 1
                rows.setdefault(si, []).append([IT[R[rj][0]]['id'], len(R[rj][2]), round(rate * sum(len(R[q][2]) for q in range(k, rj)), 2)])
        else:
            R, pairs = A.align(S, r0, split=bool(meta.get('split')))
            rows = {}
            for si, rj in pairs: rows.setdefault(si, []).append([IT[R[rj][0]]['id'], len(R[rj][2])])
        json.dump([[S[si]['s'], S[si]['e'], rows[si]] for si in sorted(rows)], open(cache, 'w'), ensure_ascii=False)
    first, halves = {}, {}
    for s0, e0, parts in json.load(open(cache)):
        tot = sum(p[1] for p in parts) or 1; acc = 0
        for p in parts:
            t = s0 + (e0 - s0) * acc / tot - (p[2] if len(p) > 2 else 0); acc += p[1]
            first[ID[p[0]]] = min(first.get(ID[p[0]], t), t)
            if p[0] in SPLIT: halves.setdefault(p[0], []).append(t)
    # a split joint caupāī whose every half-line was matched: each part starts at its own first half-line (two half-lines a line)
    for old, h in halves.items():
        h.sort(); lines = [len(IT[i]['v']) for i in SPLIT[old]]
        if len(h) == 2 * sum(lines):
            c = 0
            for i, nl in zip(SPLIT[old], lines): first[i] = h[2 * c]; c += nl
    items = {i: round(max(float(r.get('start', 0)), t - 0.4), 2) for i, t in first.items()}   # a segment may begin just before the track
    for iid in meta.get('unsung', []): items.pop(ID[iid], None)   # a verse the recording does not sing gets no time (source.json "unsung")
    for iid, t in ALIGNED.get(v, {}).items():   # the forced aligner's starts (alignment.json) replace the transcript's, never for a verse not sung
        if iid not in meta.get('unsung', []): items[ID[iid]] = t[0] if isinstance(t, list) else t
    for iid, t in RHYTHM.get(v, {}).items(): items[ID[iid]] = t[0]   # the repair stage's starts replace the aligner's first ones
    for iid, t in FIX.get(v, {}).items(): items[ID[iid]] = round(max(0, t - 0.4), 2)   # hand-checked starts win (repair.json), with the same small lead
    items = sorted(items.items())
    clean, last = [], -1                       # drop matches that go backwards in time
    for i, t in items:
        if t > last: clean.append([i, t]); last = t
    rates = sorted((clean[k + 1][1] - clean[k][1]) / L(clean[k][0]) for k in range(len(clean) - 1) if clean[k + 1][0] == clean[k][0] + 1)
    rate = rates[len(rates) // 2] if rates else 0.25
    full = []
    for k in range(len(clean)):               # fill short gaps by text length
        full.append(clean[k])
        if k + 1 < len(clean):
            a, ta = clean[k]; b, tb = clean[k + 1]
            if a + 1 < b <= a + meta.get('fill', 8):   # source.json "fill": the longest run of unheard verses to place by text length
                tot = sum(L(x) for x in range(a, b)); acc = L(a)
                for x in range(a + 1, b): full.append([x, round(ta + (tb - ta) * acc / tot, 2)]); acc += L(x)
    i0, t0 = full[0]; ds = max(s for s in starts if s <= i0)
    if r.get('from'): ds = max(ds, min(i0, ID[r['from']]))   # never back-fill verses before where the recording starts
    if 0 < i0 - ds <= 4:                      # back-fill the first verses of the day
        pre, t = [], t0
        lo = float(r.get('start', 0))          # never before the track's own start (a song inside a longer video)
        for x in range(i0 - 1, ds - 1, -1): t = max(lo, t - L(x) * rate); pre.append([x, round(t, 2)])
        full = pre[::-1] + full
    ti = len(tracks)
    tracks.append({'yt': v, 'dur': r['dur'], **BOUNDS(r), 'first': IT[full[0][0]]['id'], 'last': IT[full[-1][0]]['id']})
    heard |= {IT[i]['id'] for i, _ in clean}
    for i, t in full: at.setdefault(IT[i]['id'], [ti, t])
    print(v, len(full), tracks[-1]['first'], '→', tracks[-1]['last'])

if ONLY: sys.exit(0)
# the forced aligner's ends (alignment.json [start, end]): kept where the next verse on the recording starts more than 1.5 s later,
# so one verse played alone stops when its reciting ends (tools/audio/METHOD.md, "Ends")
for ti, tr in enumerate(tracks):
    E = {k: t[1] for k, t in ALIGNED.get(tr['yt'], {}).items() if isinstance(t, list) and len(t) > 1}
    if not E: continue
    a = sorted((ID[k], k) for k, v in at.items() if v[0] == ti)
    for (i, k), (_, k2) in zip(a, a[1:]):
        if k in E and E[k] > at[k][1] and at[k2][1] > E[k] + 1.5: at[k] = [ti, at[k][1], round(E[k] + 0.3, 2)]
own_ids = set()
for ti, tr in enumerate(tracks):
    for iid, t in OWN.get(tr['yt'], {}).items():   # seconds, or [start, end] when the owner also set where the verse ends
        if iid in ID: iid = IT[ID[iid]]['id']; at[iid] = [ti, round(float(t[0]), 2), round(float(t[1]), 2)] if isinstance(t, list) else [ti, round(float(t), 2)]; own_ids.add(iid)
# a recording covers every verse timed on it, also one the owner set after its last matched verse (the app goes on with
# the verse after a recording's "last" when it ends: a verse beyond it on the same recording would play again, a loop)
for ti, tr in enumerate(tracks):
    on = [ID[k] for k, v in at.items() if v[0] == ti]
    if on: tr['first'], tr['last'] = IT[min(on)]['id'], IT[max(on)]['id']
# keep the text's order around the owner's times — the same rule as the app (tools/site/app.js, buildAudio), kept in
# tools/audio/ordering_forward_only.py: a verse cannot start before the one before it, or before that verse's set end; a verse not set by
# ear that breaks this is placed again, by its length, between the nearest good times; a set end later than the next set
# start is cut back to it. The start each moved verse had before the rule is kept as "raw", so the app can apply the same
# rule from the same starting point and show exactly what the next send will publish.
moved, raw = [], {}
if own_ids or meta.get('alignment') == 'repeat-search':   # a source timed line by line: its aligned starts can meet out of order across a track's verses
    for ti in range(len(tracks)):
        a = sorted([[ID[k], v[1], v[2] if len(v) > 2 else None] for k, v in at.items() if v[0] == ti])
        before = {i: st for i, st, _ in a}
        rows, mv = O.keep_order(a, lambda i: IT[i]['id'] in own_ids, lambda i: IT[i]['id'] in heard, lambda i: max(8, len(''.join(IT[i]['v']))), tracks[ti].get('end', tracks[ti]['dur']))
        for i, st, en in rows: at[IT[i]['id']] = [ti, st, en] if en is not None else [ti, st]
        for i in mv: raw[IT[i]['id']] = before[i]
        moved += [IT[i]['id'] for i in mv]
# a source with "status": "draft" in source.json (its timings are not good enough yet) is written with that status: the app plays it only
# for someone reviewing timings (☰ › More settings › Audio timing), so readers never get audio that starts in the wrong place.
# The owner publishes it from the app (apply_confirmed_times.py: "status": "confirmed").
out = os.path.join(REPO, 'library', meta['work'], 'audio', meta['id'] + '.json')
os.makedirs(os.path.dirname(out), exist_ok=True)
doc = {k: meta[k] for k in ('id', 'type', 'title', 'order', 'status') if k in meta}
# "to_hear": verses whose start is only estimated (placed by text length between heard ones), or, for a draft or a source
# published for review (source.json "status": "review": the owner confirms it while readers already hear it), every verse not
# yet checked by hand; the app lists them for review in ☰ › More settings › Audio timing. Starts set by the owner never count.
byhand = set(k for v in FIX.values() for k in v) | set(k for v in OWN.values() for k in v)
check = [] if meta.get('status') == 'confirmed' or meta.get('to_hear_only') else [x['id'] for x in IT if x['id'] in at and x['id'] not in byhand and (meta.get('status') in ('draft', 'review') or x['id'] not in heard)]   # "status": "confirmed": published by the owner after hearing it through
CP = os.path.join(SRC, 'to-hear.json'); DOUBT = set(json.load(open(CP))['ids']) if os.path.exists(CP) else set()   # to-hear.json: starts in doubt, even when heard
assert DOUBT <= set(ID), f'to-hear.json: unknown verse ids {sorted(DOUBT - set(ID))[:5]}'
# a start in doubt (to-hear.json) is listed even when set by hand (a session lists one its windows did not settle), but
# never once the owner has confirmed it
ownset = set(k for v in OWN.values() for k in v)
check = [x['id'] for x in IT if x['id'] in at and ((x['id'] not in byhand and x['id'] in check) or (x['id'] in DOUBT and x['id'] not in ownset))]
# asked.json (hear_list.py): the owner hears at most 30 a work; where it is, only the starts it asks are listed (the rest stay
# in doubt for the stages, in to-hear.json), and the list is fixed: it shrinks as he confirms and never grows back by itself
AP = os.path.join(SRC, 'asked.json'); ASKED = set(json.load(open(AP))['ids']) if os.path.exists(AP) else None
if ASKED is not None: check = [i for i in check if i in ASKED]
# every verse timed on a track lies inside its stretch (a start or end outside it would play another song of the jukebox)
for k, v in at.items():
    tr = tracks[v[0]]; lo, hi = tr.get('start', 0), tr.get('end', tr['dur'])
    assert lo <= v[1] < hi and (len(v) < 3 or v[2] <= hi + 0.5), f"{k}: timed at {v[1:]}, outside its track's stretch {lo}–{hi} of {tr['yt']}"
doc.update(tracks=tracks, at=at)
# alignment-lines.json: every singing of every line, [track, start, line, end] in time order per verse (the page follows the lines)
# confirmed-alignment-lines.json: the lines the owner confirmed in the app, [track, start, line, end, 1]; on a track where he set a line
# of a verse, MMS's singings of that line there are not used (his win, tools/audio/METHOD.md step 6), and a source not timed
# line by line gets "lines" for the verses he set
LP, OLP = os.path.join(SRC, 'alignment-lines.json'), os.path.join(SRC, 'confirmed-alignment-lines.json')
TI = {tr['yt']: k for k, tr in enumerate(tracks)}
LN = {}
# a source timed verse by verse: a line is used only inside its verse as published (its start may be the owner's or a fix,
# not MMS's), its first line at the verse's start; its verse's end, else the next start on the track, closes it
nxt = {}
if not meta.get('alignment') == 'repeat-search':
    for t in range(len(tracks)):
        S = sorted((v[1], k) for k, v in at.items() if v[0] == t)
        for (a0, k), (a1, _) in zip(S, S[1:] + [(float('inf'), None)]): nxt[k] = at[k][2] if len(at[k]) > 2 else a1
if os.path.exists(LP):
    import repair_rhythm   # the repair stage's lines (repair-rhythm-lines.json) take their place among the alignment's
    for v, per in repair_rhythm.with_repaired_lines(SRC, json.load(open(LP))).items():
        if v not in TI: continue
        for iid, occ in per.items():
            if iid not in at: continue
            if meta.get('alignment') == 'repeat-search': LN.setdefault(iid, []).extend([TI[v], o[1], o[0], o[2]] for o in occ); continue
            if at[iid][0] != TI[v]: continue
            s0 = at[iid][1]; occ = [[o[0], s0 if o[0] == 0 else o[1], o[2]] for o in occ]
            occ = [o for o in occ if s0 <= o[1] < nxt[iid] and (o[0] == 0 or o[1] > s0)]
            if len(occ) > 1: LN[iid] = [[TI[v], o[1], o[0], o[2]] for o in occ]
if os.path.exists(OLP):
    for v, per in json.load(open(OLP)).items():
        assert v in TI, f'confirmed-alignment-lines.json: video {v} is not a track of this source'
        for iid, occ in per.items():
            assert iid in ID, f'confirmed-alignment-lines.json: unknown verse id {iid}'
            mine = {o[0] for o in occ}
            LN[iid] = [o for o in LN.get(iid, []) if not (o[0] == TI[v] and o[2] in mine)] + [[TI[v], o[1], o[0], o[2], 1] for o in occ]
for iid in LN: LN[iid].sort(key=lambda o: (o[0], o[1]))
if LN: doc['lines'] = {x['id']: LN[x['id']] for x in IT if x['id'] in LN}
if LN and not meta.get('alignment') == 'repeat-search': doc['once'] = True   # timed verse by verse: each line is sung once, in order, within its verse (the app's lineStarts)
if meta.get('to_hear_only') or ASKED is not None: doc['to_hear_only'] = True   # the to-hear list is a fixed sample (or the starts asked): the app does not add verses it moves
if check: doc['to_hear'] = check
guess = [x['id'] for x in IT if x['id'] in at and x['id'] not in heard and x['id'] not in own_ids]
if guess: doc['filled'] = guess   # starts only guessed by text length (never heard): guessed again around the owner's times
if own_ids: doc['confirmed'] = [x['id'] for x in IT if x['id'] in own_ids]   # verses confirmed by the owner: the app keeps them as given and links their neighbours
if moved: doc['ordered'] = sorted(set(moved), key=lambda k: ID[k]); doc['before_ordering'] = {k: raw[k] for k in doc['ordered']}   # verses placed again around the owner's times (the app shows them as moved), with the start each had before
json.dump(doc, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print('verses with audio', len(at), 'of', len(IT), '→', os.path.relpath(out, REPO), '(draft)' if meta.get('status') == 'draft' else '')
