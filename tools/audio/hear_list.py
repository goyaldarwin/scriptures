"""The owner's checklist: at most 30 starts to hear in a work, chosen for what his ear teaches the stages.

    python3 tools/audio/hear_list.py tools/works/<work> [more works …]
        → <source>/asked.json   {"why": "<how they were chosen>", "ids": [item ids, in the work's order]}

The 30 go to the work's recordings in their order (source.json "order", the first the default), each taking what it
has in doubt until they are used up; a recording left without any gets an empty list (its starts stay in doubt for
the stages).

The owner hears at most 30 starts per work (the owner: "I can only hear up to 30 per work"), with Next ▸ in Audio timing
mode, which walks the published to-hear list. Where a recording has more starts in doubt than that, make_timings.py
publishes only the ones asked here (still in doubt, not yet confirmed); the rest stay in doubt for the stages
(to-hear.json), and his answers make the proofs that settle them (tools/audio/METHOD.md, "Repair by rhythm", step 6):
- after a pause of `repair_voice_gap_s` or more (voice/<video id>.json): up to 15 less his confirmed starts there, so the
  part after a pause can be proved on his times (where he puts a start after music is the recording's own habit);
- in a run of the voice: up to 15 less his confirmed starts there, so that part is proved on his times, not the self-proof;
- then, to 30, the rest: after a pause first (the riskier), spread over the recording.
Each part is spread evenly over the work. Where both parts already hold 15 of his starts, only the starts still in doubt
are asked (a recording "review" lists every start he has not confirmed; those need no ear once both parts are proved). The list is chosen once and shrinks as he confirms; a session chooses the next
when it is done (a list made again after every send would grow back: the owner, "suddenly the number I have to look at
increases"). A recording with 30 or fewer in doubt gets no asked.json: all of them are listed.
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools', 'settings')); import settings
A = settings.AUDIO
CAP, PART = 30, 15
BEFORE, AFTER = 1.5, 0.3   # as repair_rhythm.py: a pause's end this far before or after a start is the pause the start follows

def spread(xs, n):
    """n of xs, evenly over them (in their order)."""
    if n >= len(xs): return list(xs)
    if n <= 0: return []
    return [xs[int((k + 0.5) * len(xs) / n)] for k in range(n)]

def choose(src, cap=CAP):
    meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
    if meta.get('take') or meta.get('status') == 'hidden': return None
    audio = json.load(open(os.path.join(REPO, 'library', meta['work'], 'audio', meta['id'] + '.json'), encoding='utf-8'))
    listed = audio.get('to_hear') or []
    if len(listed) <= cap: return None
    order = {x['id']: k for k, x in enumerate(json.load(open(os.path.join(REPO, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items'])}
    tracks, at = audio['tracks'], audio['at']
    gaps = {}
    def pause(i):
        """Whether verse i's start follows a pause of repair_voice_gap_s or more (its published start, the lean put back)."""
        if i not in at: return False
        yt = tracks[at[i][0]]['yt']
        if yt not in gaps:
            p = os.path.join(src, 'voice', yt + '.json')
            gaps[yt] = [g for g in json.load(open(p))['gaps'] if g[1] - g[0] >= A['repair_voice_gap_s']] if os.path.exists(p) else []
        t = at[i][1] + lean
        return any(t - BEFORE <= g[1] <= t + AFTER for g in gaps[yt])
    import re
    th = os.path.join(src, 'to-hear.json'); m = re.search(r'lean ([\d.]+) s', json.load(open(th))['why']) if os.path.exists(th) else None
    lean = float(m.group(1)) if m else A['lean_s']   # this recording's steady lateness (published start + lean = the voice's time)
    own = {}
    cp = os.path.join(src, 'confirmed.json')
    if os.path.exists(cp):
        for v in json.load(open(cp, encoding='utf-8')).values():
            if isinstance(v, dict): own.update(v)
    own_p = sum(1 for i in own if pause(i)); own_r = len(own) - own_p
    cand = sorted(listed, key=order.get)
    P = [i for i in cand if pause(i)]; R = [i for i in cand if not pause(i)]
    part = min(PART, cap // 2)
    pick = spread(P, max(0, part - own_p)) + spread(R, max(0, part - own_r))
    pick = pick[:cap]
    for rest in (P, R):
        left = [i for i in rest if i not in pick]
        pick += spread(left, cap - len(pick))
    pick = sorted(set(pick), key=order.get)
    why = (f'{len(pick)} of {len(listed)} starts in doubt, for the owner to hear (at most {CAP} a work, {cap} of them in this recording): '
           f'{sum(1 for i in pick if pause(i))} after a pause of {A["repair_voice_gap_s"]} s or more (he has confirmed {own_p} there), '
           f'{sum(1 for i in pick if not pause(i))} in a run of the voice (he has confirmed {own_r}); each part spread over the recording. '
           f'His answers prove each part on his times (tools/audio/hear_list.py)')
    json.dump({'why': why, 'ids': pick}, open(os.path.join(src, 'asked.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return why

def listed_count(src):
    meta = json.load(open(os.path.join(src, 'source.json'), encoding='utf-8'))
    p = os.path.join(REPO, 'library', meta.get('work', ''), 'audio', meta.get('id', '') + '.json')
    return len(json.load(open(p, encoding='utf-8')).get('to_hear') or []) if not meta.get('take') and os.path.exists(p) else 0

def proved(src):
    """Where at least PART of his confirmed starts are in each part (after a pause, in a run of the voice), so both parts
    are proved on his times: the starts still in doubt (to-hear.json, less his), in the work's order; else None. There only
    the starts in doubt are asked, not the rest of what a recording "review" lists."""
    th = os.path.join(src, 'to-hear.json'); cp = os.path.join(src, 'confirmed.json')
    own = {}
    if os.path.exists(cp):
        for v in json.load(open(cp, encoding='utf-8')).values():
            if isinstance(v, dict): own.update(v)
    doubt = [i for i in (json.load(open(th, encoding='utf-8'))['ids'] if os.path.exists(th) else []) if i not in own]
    if len(own) < 2 * PART: return None
    import repair_rhythm as R
    IT, order, AL, OWN, FIX, TH, AA = R.load(src)
    gaps = {}
    def pause(vid, t):
        if vid not in gaps:
            p = os.path.join(src, 'voice', vid + '.json')
            gaps[vid] = [g for g in json.load(open(p))['gaps'] if g[1] - g[0] >= A['repair_voice_gap_s']] if os.path.exists(p) else []
        return any(t - BEFORE <= g[1] <= t + AFTER for g in gaps[vid])
    import re
    m = re.search(r'lean ([\d.]+) s', json.load(open(th))['why']) if os.path.exists(th) else None
    lean = float(m.group(1)) if m else A['lean_s']
    kinds = [pause(vid, (t[0] if isinstance(t, list) else t) + lean) for vid, per in OWN.items() if isinstance(per, dict) for t in per.values()]
    return sorted(doubt, key=order.get) if sum(kinds) >= PART and len(kinds) - sum(kinds) >= PART else None

def work(path):
    """Every recording of a work, the 30 shared in their order."""
    srcs = []
    for d in sorted(glob.glob(os.path.join(path, 'audio', '*', 'source.json'))):
        m = json.load(open(d, encoding='utf-8'))
        if m.get('take') or m.get('status') == 'hidden': continue
        srcs.append((m.get('order') is None, m.get('order') or 0, os.path.dirname(d)))
    left = CAP; out = []
    for _, _, src in sorted(srcs):
        ap = os.path.join(src, 'asked.json')
        if os.path.exists(ap): os.remove(ap)
        n = listed_count(src)
        if n == 0: continue
        doubt = proved(src)
        if doubt is not None:   # both parts proved on his times: only the starts in doubt are asked
            ids = doubt[:left]
            json.dump({'why': f'{len(ids)} of its {len(doubt)} starts in doubt (of {n} listed): both parts of the proof are made on the owner\'s times here, so only starts in doubt are asked; the rest of the {CAP} go to the work\'s other recordings (tools/audio/hear_list.py)', 'ids': ids},
                      open(ap, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            out.append((src, f'{len(ids)} in doubt (proved)')); left -= len(ids); continue
        if left <= 0:
            json.dump({'why': f'none of its {n} starts in doubt: the {CAP} the owner hears in this work are asked in its recordings before it (tools/audio/hear_list.py)', 'ids': []},
                      open(ap, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            out.append((src, f'0 of {n}')); continue
        w = choose(src, left); out.append((src, w or f'all {n}')); left -= min(n, left)
    return out

if __name__ == '__main__':
    for p in sys.argv[1:]:
        for src, w in work(os.path.abspath(p)):
            print(os.path.relpath(src, os.path.join(REPO, 'tools', 'works')) + ': ' + w)
