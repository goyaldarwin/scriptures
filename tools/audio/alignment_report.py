"""Write a recording's alignment.md from its files: how its MMS starts were made, how many it takes, what is listed to hear,
and how good they are on the owner's confirmed starts (tools/audio/alignment_score.py, where he has set some).

    python3 tools/audio/alignment_report.py tools/works/<work>/audio/<source> [--print]

Every figure is read from the recording's own files (alignment/windows.json, alignment/<video id>.json, alignment.json, to-hear.json,
repair.json, confirmed.json, recordings.json); nothing is typed by hand, so the page says what the data is. The lean is
measured: each start in alignment.json is MMS's minus it.
"""
import json, os, re, statistics, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'settings')); from settings import AUDIO   # the numbers, by name (tools/settings/common.json)
HERE = os.path.dirname(os.path.abspath(__file__))

def load(src, f, default=None):
    p = os.path.join(src, f)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default

def by_line(src, S, REC, W, C, show):
    """alignment.md of a source timed line by line (source.json "lines": kirtan): the figures alignment_merge.py prints."""
    r = subprocess.run([sys.executable, os.path.join(HERE, 'alignment_merge.py'), src, '--lean', re.search(r'lean ([\d.]+) s', C['why']).group(1), '--dry'], capture_output=True, text=True)
    figs = r.stdout.strip().split('\n')[-1]
    title = S['title']['en']
    n = len(REC); hours = sum(x['dur'] for x in REC) / 3600
    out = ['# Line starts from Meta\'s MMS (`alignment.json`, `alignment-lines.json`)', '',
           f'**What:** for {title}\'s {n} recording{"s" if n > 1 else ""} ({hours:.1f} h; `recordings.json`), every singing of every line of '
           'the verse each sings, found in MMS\'s frame-by-frame letter probabilities (torchaudio `MMS_FA`, the whole track at once) by '
           '`tools/audio/alignment_mms_repeat_search.py`: a search through how a shabad is sung (the rahao before the first pada and after each, '
           'lines and padas sung again, a stanza on its own) with a filler for what the text does not hold (alaap, music, a '
           'dhaarna, lines of another shabad), and the plain in-order alignment beside it (`tools/audio/METHOD.md`, "Line by '
           'line"); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); '
           f'`alignment_merge.py` writes `alignment.json` (each verse\'s first singing), `alignment-lines.json` (the singings the search scores {AUDIO["line_score_min"]:g} or '
           'more, and the in-order alignment\'s first singings of lines it left out, where the lines around place them: '
           '`alignment_mms_repeat_search.merge`; a singing that swallowed the lines before it shared by length among them and its line: '
           f'`alignment_mms_repeat_search.split_swallowed`) and `to-hear.json`. Each start is MMS\'s less the lean, {AUDIO["lean_s"]:g} s until the owner has confirmed starts here.', '',
           f'**Figures:** {figs}.', '',
           '**How good:** not scored yet: the owner has not confirmed starts on these recordings, and his marks are per verse; '
           'starts heard in 5-s windows (`tools/audio/repair_clip_check.py`) are the check until then (`repair.md`, where any are recorded).', '',
           f'**To hear** (`to-hear.json`, verses the owner has not set): {len(C["ids"])}; the source is published for review '
           '(`source.json` "review"), so every verse not confirmed is on his to-hear list.']
    text = '\n'.join(out) + '\n'
    if show: print(text)
    else: open(os.path.join(src, 'alignment.md'), 'w', encoding='utf-8').write(text)

def main(src, show=False):
    S, REC = load(src, 'source.json'), load(src, 'recordings.json', [])
    if S.get('alignment') == 'repeat-search': return by_line(src, S, REC, load(src, 'alignment/windows.json', []), load(src, 'to-hear.json', {'ids': [], 'why': f'lean {AUDIO["lean_s"]:g} s'}), show)
    W, A, C = load(src, 'alignment/windows.json', []), load(src, 'alignment.json', {}), load(src, 'to-hear.json', {'ids': []})
    F, O = load(src, 'repair.json', {}), load(src, 'confirmed.json', {})
    work = json.load(open(os.path.join(os.path.dirname(os.path.dirname(src)), 'work.json'), encoding='utf-8'))
    title = S['title']['en'] if isinstance(S.get('title'), dict) else S['id']
    kept = {}
    for w in W:
        for l in w['lines']:
            if l['id'] in w['keep']: kept.setdefault(w['yt'], []).append(l['id'])
    fx = sorted({i for v in F.values() for i in (v if isinstance(v, dict) else {})}) if isinstance(F, dict) else []
    rows, leans, low = [], [], []
    for yt, ids in kept.items():
        M = load(src, f'alignment/{yt}.json', {})
        for i in ids:
            if i not in M: continue
            st, en, sc = M[i]
            if sc < AUDIO['verse_score_min']: low.append(i)
            elif i in A.get(yt, {}): leans.append(round(st - A[yt][i][0], 2))
    lean = statistics.median(leans) if leans else float(re.search(r'lean ([\d.]+) s', C.get('why', '')).group(1))
    assert all(abs(x - lean) < 0.011 or x < lean for x in leans), f'alignment.json is not MMS less one lean: {sorted(set(leans))[:8]}'
    n_all = sum(len(v) for v in kept.values()); n_al = sum(len(v) for v in A.values())
    vids = 'YouTube ' + ', '.join(f'`{r["yt"]}`' + (f', its track {r["start"]}–{r.get("end", r["dur"])} s' if 'start' in r else '') for r in REC)
    own = sum(len(v) for v in O.values()) if O else 0
    owned = {i for v in O.values() for i in v}
    out = ['# Verse starts from Meta\'s MMS forced aligner (`alignment.json`)', '',
           f'**What:** for every verse of {title}\'s recording of {work["title"]["en"]} ({vids}), the start and end found by '
           'torchaudio\'s `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every '
           'two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows '
           '`alignment_windows.py` cut from the transcript\'s rough starts (`alignment/windows.json`); one run per recording in the public '
           f'`alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean {lean:g}` writes '
           f'`alignment.json` and `to-hear.json`. Each start is MMS\'s minus {lean:g} s'
           + (', the default lean for a recording the owner has not confirmed (20 or so of his starts measure it).' if abs(lean - AUDIO['lean_s']) < 0.011 else '.')
           + f' {n_al} of the {n_all} verses MMS was given take its start; '
           + (f'{len(low)} it scored below {AUDIO["verse_score_min"]:g} and are left to the transcript' + ''.join(
                 f'{"; " if k else ": "}{t} {", ".join(x)}' for k, (t, x) in enumerate([(t, x) for t, x in (
                 ('listed to hear', [i for i in low if i in C['ids']]), ('set by hand', [i for i in low if i in fx and i not in C['ids']]),
                 ('confirmed by the owner', [i for i in low if i in owned and i not in fx and i not in C['ids']]),
                 ('not sung', [i for i in low if i not in C['ids'] and i not in fx and i not in owned])) if x])) + '.' if low else f'none scored below {AUDIO["verse_score_min"]:g}.'),
           '']
    if fx: out += [f'**By hand:** {len(fx)} start{"s" if len(fx) > 1 else ""} set by hand win over these (`repair.json`, each with the 5-s '
                   f'windows or words it was read from in `repair.md`): {", ".join(fx)}.', '']
    r = subprocess.run([sys.executable, os.path.join(HERE, 'alignment_score.py'), src], capture_output=True, text=True) if own else None
    scored = int(re.search(r'(\d+) owner starts scored', r.stdout).group(1)) if r and re.search(r'(\d+) owner starts scored', r.stdout) else 0
    if own and scored < 20:
        out += [f'**How good:** not scored yet: of the owner\'s {own} starts confirmed here, {scored} are timed by both MMS and the '
                'transcript, fewer than the 20 or so a score needs (`tools/audio/alignment_score.py`).', '']
    elif own:
        lines = r.stdout.strip().split('\n'); verdict = lines[-1].strip() if lines and lines[-1].strip() in ('switch', 'keep') else ''
        out += [f'**How good:** scored on the owner\'s {own} starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):', ''] + [l for l in lines if l.strip() not in ('switch', 'keep')] + \
               ([''] + ['MMS is better on both counts.' if verdict == 'switch' else 'MMS is not better on both counts here; his starts win over both wherever he has set them.'] if verdict else []) + ['']
    else: out += ['**How good:** not scored yet: the owner has not confirmed starts on this recording. His first 20 or so will measure '
                  'its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).', '']
    out += [f'**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): {len(C["ids"])}.',
            'The owner\'s starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.']
    text = '\n'.join(out) + '\n'
    if show: print(text)
    else: open(os.path.join(src, 'alignment.md'), 'w', encoding='utf-8').write(text)

if __name__ == '__main__': main(sys.argv[1].rstrip('/'), '--print' in sys.argv)
