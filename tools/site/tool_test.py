"""Tests of the tools themselves: each holds a way a tool once failed, so that it cannot fail that way unseen.

    python3 tools/site/tool_test.py

- A job of the `alignment` workflow saves every result it has and fails only after (tools/audio/alignment_results.py):
  with some results, with none and with all.
- A script a workflow runs from a sparse checkout of tools/audio imports nothing outside that folder.
- A meaning file comes back the same, byte for byte, when a tool writes it again (tools/jsonio.py dump_meanings), its
  footnotes one verse per line.
- A number of audio timing that tools/settings/common.json names is typed in no script.
- A verse a recording does not sing (source.json "unsung") has no start in its published timings.
- The app's fixed words are only in tools/site/strings.json: app.js has no T('…', '…') of two literals, the template no
  data-en, and every key either names is in the file.
- Every document of docs/ has its place in the owners' table of docs/START-HERE.md, and every file the main documents name exists.
"""
import ast, contextlib, glob, io, json, os, re, shutil, subprocess, sys, tempfile, tokenize
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
sys.path.insert(0, os.path.join(REPO, 'tools', 'audio')); import alignment_results
sys.path.insert(0, os.path.join(REPO, 'tools', 'settings')); import settings

BAD = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{detail}]' if detail and not ok else ''))
    if not ok: BAD.append(name)

def alignment_job():
    script = os.path.join(REPO, 'tools', 'audio', 'alignment_results.py')
    for label, have, want_rc in (('some results', ['A', 'B'], 3), ('no result', [], 3), ('every result', ['A', 'B', 'C'], 0)):
        with tempfile.TemporaryDirectory() as src:
            os.makedirs(os.path.join(src, 'alignment'))
            for v in have: open(alignment_results.result_path(src, v), 'w').write('{}')
            r = subprocess.run([sys.executable, script, src, 'A', 'B', 'C'], capture_output=True, text=True)
            found = [os.path.basename(l)[:-5] for l in r.stdout.split('\n') if l]
            check(f'alignment job, {label}: every result there is is named for saving, and the job fails only when one is missing',
                  found == have and r.returncode == want_rc, f'named {found}, exit code {r.returncode}')

def alignment_job_layout():
    """A job has the scripts in one checkout (pub: tools/audio only) and the source folder in another (src), with the
    work's folder of the library added beside it. Everything the aligner opens must be found from the source folder."""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, 'src', 'tools', 'works', 'w', 'audio', 's'); os.makedirs(src)
        json.dump({'work': 'tradition/shelf/w'}, open(os.path.join(src, 'source.json'), 'w'))
        r = subprocess.run([sys.executable, os.path.join(REPO, 'tools', 'audio', 'alignment_results.py'), '--work-folder', src], capture_output=True, text=True)
        check('alignment job: the work folder to check out beside the source is named', r.stdout.strip() == 'library/tradition/shelf/w', r.stdout + r.stderr)
        want = os.path.join(tmp, 'src', 'library', 'tradition', 'shelf', 'w', 'work.json')
        check('alignment job: the work is read in the source\'s checkout, not the scripts\'', os.path.realpath(alignment_results.work_file(src)) == os.path.realpath(want), alignment_results.work_file(src))
    wf = open(os.path.join(REPO, '.github', 'workflows', 'alignment.yml'), encoding='utf-8').read()
    check('alignment job: the workflow checks the work folder out', 'alignment_results.py --work-folder' in wf and 'sparse-checkout add' in wf)
    reads = [n for n in ('alignment_mms', 'alignment_mms_repeat_search') if re.search(r"__file__[^\n]*\n?[^\n]*'library'|'library'[^\n]*__file__", open(os.path.join(REPO, 'tools', 'audio', n + '.py'), encoding='utf-8').read())]
    src_text = open(os.path.join(REPO, 'tools', 'audio', 'alignment_mms.py'), encoding='utf-8').read()
    check('alignment job: the aligner finds the library from the source folder', not reads and "'library'" not in src_text and 'work_file(src)' in src_text, str(reads))

def sparse_scripts():
    """The scripts a workflow runs as pub/tools/audio/<name>.py, where only tools/audio is checked out."""
    used = set()
    for wf in glob.glob(os.path.join(REPO, '.github', 'workflows', '*.yml')):
        text = open(wf, encoding='utf-8').read()
        if 'sparse-checkout: tools/audio' in text: used |= set(re.findall(r'pub/tools/audio/(\w+)\.py', text))
    local = {os.path.basename(f)[:-3] for f in glob.glob(os.path.join(REPO, 'tools', 'audio', '*.py'))}
    check('every script a workflow runs from tools/audio exists', used and used <= local, str(sorted(used - local)))
    seen, todo, outside = set(), list(used & local), []
    while todo:
        name = todo.pop()
        if name in seen: continue
        seen.add(name); src = open(os.path.join(REPO, 'tools', 'audio', name + '.py'), encoding='utf-8').read()
        if re.search(r"sys\.path\.insert\([^\n]*'\.\.'", src): outside.append(name + ' (reaches outside tools/audio)')
        for node in ast.walk(ast.parse(src)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
            todo += [m.split('.')[0] for m in mods if m.split('.')[0] in local]
    check('a script run from a sparse checkout of tools/audio imports nothing outside it', not outside, str(outside))

def meaning_files():
    changed, n = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        for f in sorted(glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'meanings', '**', '*.json'), recursive=True)):
            d = json.load(open(f, encoding='utf-8'))
            if not isinstance(d, dict) or 'm' not in d: continue
            n += 1; out = os.path.join(tmp, 'm.json'); jsonio.dump_meanings(out, d)
            if open(out, encoding='utf-8').read() != open(f, encoding='utf-8').read(): changed.append(os.path.relpath(f, REPO))
    check(f'a meaning file written again is the same file ({n} files)', n > 0 and not changed, f'{len(changed)} differ: {changed[:5]}')

def named_numbers():
    """lean_s and line_score_min are values no other number of these scripts has, so a typed copy is always a second
    home for them; the other named numbers (0.5, 2) are too common as plain numbers to tell apart."""
    named = {settings.AUDIO[k]: k for k in ('lean_s', 'line_score_min')}; typed = []
    for f in sorted(glob.glob(os.path.join(REPO, 'tools', 'audio', '*.py'))) + [os.path.join(HERE, 'regen_check.py'), os.path.join(HERE, 'catalogue.py')]:
        for tok in tokenize.generate_tokens(io.StringIO(open(f, encoding='utf-8').read()).readline):
            if tok.type == tokenize.NUMBER:
                try: v = float(tok.string)
                except ValueError: continue
                if v in named and '# not ' + named[v] not in tok.line: typed.append(f'{os.path.relpath(f, REPO)}:{tok.start[0]} {tok.string} ({named[v]})')
    check('a named number of audio timing is typed in no script', not typed, str(typed[:6]))

def writers_names():
    """A writer of the Granth has one spelling (docs/PLAYBOOK.md §6): our own meanings of the Gurbani works do not
    write a Writer's name with its nukta dropped, or with "Das" joined where the name parts it or parted where the
    name joins it. (A verse's own word ਰਾਮਦਾਸ, the Lord's servant, is not the writer's name: English "Ramdas".)"""
    P = json.load(open(os.path.join(REPO, 'library', 'sikhism', 'gurbani', 'guru-granth-sahib', 'work.json'), encoding='utf-8'))['partitions']
    names = [(l, re.sub(r'^(Guru|गुरु|ਗੁਰੂ) | (Ji|जी|ਜੀ)$', '', x[l])) for p in P if p['id'] == 'writer' for g in p['groups'] for x in g['list'] if x['id'].startswith('guru-') for l in ('hi', 'pa', 'en')]
    wrong = {}
    for l, n in names:
        for das in ('Das', 'दास', 'ਦਾਸ'):
            if n.endswith(' ' + das): wrong.setdefault(l, set()).add(n[:-len(das) - 1] + das.lower() if l == 'en' else n[:-len(das) - 1] + das)
            elif n.endswith(das) and l != 'en': wrong.setdefault(l, set()).add(n[:-len(das)] + ' ' + das)
        bare = n.replace('\u093c', '').replace('\u0a3c', '')
        if bare != n: wrong.setdefault(l, set()).add(bare)
    said = []
    for f in glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'meanings', '*', 'scriptures.json')):
        l = f.split(os.sep)[-2]; text = open(f, encoding='utf-8').read()
        if '"path": "sikhism/' not in open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(f))), 'work.json'), encoding='utf-8').read(): continue
        said += [f'{os.path.relpath(f, REPO)}: {w}' for w in sorted(wrong.get(l, ())) if (('Guru ' + w) if l == 'en' else w) in text]
    check('our Gurbani meanings spell each writer of the Granth as its Writer list does', bool(wrong) and not said, str(said[:6]))

def repair_by_rhythm():
    """The repair stage (tools/audio/METHOD.md, "Repair by rhythm"): the proposal shares the time between the fixed points
    by letters at each type's pace; a stage's windows and results have their own folder; a result that scores low, or
    sits on the window's edge, repairs nothing; and a recording whose proof does not hold uses none of its repairs."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'audio')); import repair_rhythm as R
    # ten verses, two types: a letter takes 0.5 s in type a and 1 s in type b; verse 5's start is hidden
    Y = ['a', 'a', 'b', 'a', 'a', 'b', 'a', 'a', 'b', 'a', 'a', 'b', 'a', 'a', 'b', 'a']; L = [10, 12, 8, 10, 14, 8, 10, 12, 8, 10, 12, 8, 10, 12, 8, 10]
    ids = [str(k) for k in range(len(Y))]; t = 0.0; at = {}
    for i, y, n in zip(ids, Y, L): at[i] = t; t += n * (0.5 if y == 'a' else 1.0)
    truth = at['5']; at['5'] = truth + 9
    p = R.propose(ids, at, L, Y, {5})
    check('repair: the pace of the verses around proposes the hidden start', 5 in p and abs(p[5][0] - truth) < 0.01, str(p.get(5)))
    at2 = dict(at); at2['6'] = at['4'] - 1
    check('repair: no proposal between fixed points that are out of order', 5 not in R.propose(ids, at2, L, Y, {5}))
    old = os.environ.get('STAGE')
    try:
        os.environ['STAGE'] = 'repair'
        check('repair: the stage\'s windows and results are in its own folder', alignment_results.windows_path('s').replace(os.sep, '/') == 's/repair/windows.json' and alignment_results.result_path('s', 'v').replace(os.sep, '/') == 's/repair/v.json')
        os.environ.pop('STAGE'); check('repair: a run is the alignment\'s unless it says repair', alignment_results.result_path('s', 'v').replace(os.sep, '/') == 's/alignment/v.json')
    finally:
        if old is None: os.environ.pop('STAGE', None)
        else: os.environ['STAGE'] = old
    with tempfile.TemporaryDirectory() as tmp:
        real = os.path.join(REPO, 'tools', 'works', 'ganesh-aarti', 'audio'); src = os.path.join(tmp, 's'); os.makedirs(os.path.join(src, 'repair'))
        one = sorted(d for d in os.listdir(real) if os.path.exists(os.path.join(real, d, 'source.json')))[0]
        shutil.copy(os.path.join(real, one, 'source.json'), src)
        def run(results, own, more={}):
            wins = [{'yt': 'v', 'a': 10.0, 'b': 30.0, 'proposal': 15.0, 'lines': [{'id': k, 'rom': 'x'}], 'keep': [k], **more.get(k, {}), **({'proof': True} if k in own else {})} for k in results]
            json.dump(wins, open(os.path.join(src, 'repair', 'windows.json'), 'w')); json.dump(results, open(os.path.join(src, 'repair', 'v.json'), 'w'))
            json.dump({'v': own}, open(os.path.join(src, 'confirmed.json'), 'w'))
            if os.path.exists(os.path.join(src, 'repair-rhythm.json')): os.remove(os.path.join(src, 'repair-rhythm.json'))   # each try alone: a round adds to the rounds before
            with contextlib.redirect_stdout(io.StringIO()): R.apply(src)
            p = os.path.join(src, 'repair-rhythm.json'); return json.load(open(p))['v'] if os.path.exists(p) else {}
        good = {f'o{k}': [15.5, 20.0, 0.8] for k in range(20)}; own = {k: 15.0 for k in good}
        got = run({**good, 'u1': [16.0, 20.0, 0.9], 'u2': [16.0, 20.0, 0.2], 'u3': [10.1, 20.0, 0.9]}, own)
        check('repair: a start the audio confirms is repaired, less the recording\'s lean; a low score or the window\'s edge repairs nothing', set(got) == {'u1'} and got['u1'][0] == 15.5, str(got))
        low = {'u4': [16.0, 20.0, 0.4], 'u5': [16.0, 20.0, 0.4], 'u6': [16.0, 20.0, 0.25]}; FIT = {'u4': {'next': 35.4, 'takes': 20.0}, 'u5': {'next': 45.0, 'takes': 20.0}, 'u6': {'next': 35.4, 'takes': 20.0}}
        got = run({**good, **low}, own, FIT)
        check('repair: a lower score settles a start only where the verse then runs up to the start of the verse after', set(got) == {'u4'}, str(sorted(got)))
        os.makedirs(os.path.join(src, 'alignment'), exist_ok=True); json.dump({'u4': [12.0, 20.0, 0.9]}, open(os.path.join(src, 'alignment', 'v.json'), 'w'))
        got = run({**good, **low}, own, FIT); os.remove(os.path.join(src, 'alignment', 'v.json'))
        check('repair: the fit never moves a start the aligner itself scored 0.5 or more (Bhagavata Purana m.6.103)', got == {}, str(sorted(got)))
        bad = {k: [15.5 + 3 * (n % 2), 20.0, 0.8] for n, k in enumerate(good)}
        check('repair: a recording whose proof does not hold uses none of its repairs', run({**bad, 'u1': [16.0, 20.0, 0.9]}, own) == {})
        # the self-proof, where the owner has confirmed too few starts: sure starts hidden and found again, decoys refused
        used = R.SELF_PROOF_USED; R.SELF_PROOF_USED = True
        def runself(results, more):
            wins = [{'yt': 'v', 'a': 10.0, 'b': 30.0, 'proposal': 15.0, 'lines': [{'id': k, 'rom': 'x'}], 'keep': [k], **more.get(k, {})} for k in results]
            json.dump(wins, open(os.path.join(src, 'repair', 'windows.json'), 'w')); json.dump(results, open(os.path.join(src, 'repair', 'v.json'), 'w'))
            json.dump({}, open(os.path.join(src, 'confirmed.json'), 'w'))
            if os.path.exists(os.path.join(src, 'repair-rhythm.json')): os.remove(os.path.join(src, 'repair-rhythm.json'))
            with contextlib.redirect_stdout(io.StringIO()): R.apply(src)
            p = os.path.join(src, 'repair-rhythm.json'); return json.load(open(p))['v'] if os.path.exists(p) else {}
        hidden = {f's{k}': [15.5, 20.0, 0.8] for k in range(20)}; SELF = {k: {'self': 15.0} for k in hidden}
        refused = {f's{k}#decoy': [12.0, 20.0, 0.2] for k in range(20)}; DEC = {k: {'decoy': True} for k in refused}
        got = runself({**hidden, **refused, 'u1': [16.0, 20.0, 0.9]}, {**SELF, **DEC})
        check('repair: with too few of the owner\'s starts, the self-proof gates the source: hidden sure starts found again, decoys refused', set(got) == {'u1'} and got['u1'][0] == 15.5, str(got))
        fooled = {k: [16.0, 20.0, 0.58 if n < 3 else 0.2] for n, k in enumerate(refused)}
        got = runself({**hidden, **fooled, 'u1': [16.0, 20.0, 0.55], 'u2': [16.0, 20.0, 0.7]}, {**SELF, **DEC})
        check('repair: the confirming score is learned from the decoys (three of twenty confirmed at 0.58: the score must be 0.6)', set(got) == {'u2'}, str(sorted(got)))
        check('repair: a source whose decoys are not refused uses none of its repairs', runself({**hidden, **{k: [16.0, 20.0, 0.99] for k in refused}, 'u1': [16.0, 20.0, 0.99]}, {**SELF, **DEC}) == {})
        lost = {k: [15.5 + 3 * (n % 2), 20.0, 0.8] for n, k in enumerate(hidden)}
        check('repair: a source whose hidden sure starts are not found again where they were uses none of its repairs', runself({**lost, **refused, 'u1': [16.0, 20.0, 0.9]}, {**SELF, **DEC}) == {})
        fitd = {k: [16.0, 20.0, 0.35 if n < 3 else 0.2] for n, k in enumerate(refused)}; FD = {k: {'decoy': True, 'next': 35.4, 'takes': 20.0} for k in refused}
        got = runself({**hidden, **fitd, 'u4': [16.0, 20.0, 0.4]}, {**SELF, **FD, 'u4': {'next': 35.4, 'takes': 20.0}})
        check('repair: the fit is not used in a source whose decoys pass it', got == {}, str(got))
        os.makedirs(os.path.join(src, 'voice'), exist_ok=True)
        json.dump({'gaps': [[12.0, 15.9, -3.0]]}, open(os.path.join(src, 'voice', 'v.json'), 'w'))   # music, then u1's voice at 16.0
        got = runself({**hidden, **refused, 'u1': [16.0, 20.0, 0.9]}, {**SELF, **DEC})
        check('repair: in a recording the owner has not confirmed, a start after a pause of 2 s or more is left to him', got == {}, str(got))
        os.remove(os.path.join(src, 'voice', 'v.json'))
        R.SELF_PROOF_USED = False
        check('repair: the self-proof is not used where it is switched off (SELF_PROOF_USED)', runself({**hidden, **refused, 'u1': [16.0, 20.0, 0.9]}, {**SELF, **DEC}) == {})
        R.SELF_PROOF_USED = used
    # the self-proof's windows, on a real recording: each sure start hidden gets a window, with a decoy of other words
    src = os.path.join(REPO, 'tools', 'works', 'katha-upanishad', 'audio', 'smvedroad')
    IT, order, AL, OWN, FIX, TH, AU = R.load(src); unsure = R.unsure_of(TH); S = R.sure_of(src, AL, OWN, unsure, AU)
    v = sorted(S)[0]; w, _ = R.recording(v, IT, order, AL[v], dict(OWN.get(v, {})), unsure, AU, S[v], R.decoys(IT, order))
    selfw = [x for x in w if 'self' in x]; dec = {x['keep'][0][:-len('#decoy')]: x for x in w if x.get('decoy')}
    check('repair: the self-proof hides sure starts (aligned, not to hear, not the owner\'s) and asks a decoy in each one\'s window',
          len(selfw) >= 15 and all(x['keep'][0] in S[v] and x['keep'][0] not in OWN.get(v, {}) and x['keep'][0] not in unsure for x in selfw)
          and all(x['keep'][0] in dec and dec[x['keep'][0]]['a'] == x['a'] and dec[x['keep'][0]]['lines'][0]['rom'] != x['lines'][0]['rom'] for x in selfw), f'{len(selfw)} hidden, {len(dec)} decoys')
    import alignment_merge
    with tempfile.TemporaryDirectory() as tmp:
        json.dump({'v': {'a': [10.0, 0.9, 9.0], 'b': [20.0, 0.4, 19.0]}}, open(os.path.join(tmp, 'repair-rhythm.json'), 'w'))
        check('repair: a start the fit settled keeps its time and stays on the owner\'s list', alignment_merge.repaired(tmp) == {'a'}, str(alignment_merge.repaired(tmp)))
    # a refrain: the opening the aligner is given is sung word for word in a verse near it (Durga Saptashati 5.21,
    # नमस्तस्यै, which 5.20 and 5.22 also sing), so repair settles nothing there; a verse of its own words is settled
    ds = os.path.join(REPO, 'tools', 'works', 'durga-saptashati', 'audio', 'braja-beats'); IT2, order2 = R.load(ds)[:2]; ids2 = sorted(IT2, key=order2.get)
    check('repair: a verse whose opening repeats in the verses around it (a refrain) is not settled', R.repeats('5.21', IT2, order2, ids2) and not R.repeats('1.2', IT2, order2, ids2))
    A = {'repair_run_min': 0.6, 'repair_run_max': 1.8}
    # the owner's case: lines 0-3 sung, then a singing called line 6 where line 5 is sung, then line 7; lines 4 and 5 have no time
    rows = [[0, 0, 4], [1, 4, 8], [2, 8, 14], [3, 14, 24], [6, 31, 38], [7, 47, 54]]; Ln = [10, 12, 20, 40, 30, 30, 30, 30]
    runs = R.line_runs(rows, Ln, 54, 0.25, A)
    check('repair: a singing that jumps over lines no singing has opens a run of those lines and the one after', runs == [(24, 47, [4, 5, 6])], str(runs))
    sh = R.share(24, 47, [4, 5, 6], Ln)
    check('repair: the run\'s time is shared out by letters', [round(sh[k][0], 2) for k in (4, 5, 6)] == [24, 31.67, 39.33], str(sh))
    check('repair: no run where the time is too short for the lines (the recording does not sing them)', R.line_runs([[3, 14, 24], [6, 25, 32], [7, 33, 40]], Ln, 40, 0.25, A) == [])
    with tempfile.TemporaryDirectory() as tmp:
        json.dump({'v': {'x': [[5, 31.0, 38.0, 0.8], [6, 39.2, 46.0, 0.7]]}}, open(os.path.join(tmp, 'repair-rhythm-lines.json'), 'w'))
        LN = R.with_repaired_lines(tmp, {'v': {'x': [list(r) for r in rows]}})
        check('repair: a repaired line takes its place, and the singing that was it under another line\'s name gives way',
              LN['v']['x'] == [[0, 0, 4], [1, 4, 8], [2, 8, 14], [3, 14, 24], [5, 31.0, 38.0], [6, 39.2, 46.0], [7, 47, 54]], str(LN['v']['x']))

def voice_gaps():
    """Where the voice stops and starts (tools/audio/voice_mms.py): a gap runs from the last letter before it to the first
    after it, only where no letter comes for the gap's least length; gaps of pieces read one after another are joined."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'audio')); import numpy as np, voice_mms as V
    L = np.zeros(500, bool)
    for t in list(range(10, 100, 4)) + list(range(150, 300, 5)) + list(range(320, 480, 4)): L[t] = True
    g = V.gaps(L, 0.02, 100.0)
    check('voice: a gap is from the last letter before to the first after; a short break and a start shorter than a gap are not gaps', g == [[101.98, 103.0], [109.54, 110.0]], str(g))
    check('voice: gaps across the edge of two pieces are one', V.join([[1, 2], [2.01, 3], [5, 6]]) == [[1, 3], [5, 6]])
    SR = V.SR; rng = np.random.default_rng(1)
    x = np.concatenate([rng.normal(0, 0.3, SR * 2), rng.normal(0, 0.001, SR), rng.normal(0, 0.3, SR * 2), rng.normal(0, 0.2, SR), rng.normal(0, 0.3, SR)]).astype(np.float32)
    L = V.loudness(x, [[2.0, 3.0], [5.0, 6.0]], 0.0)
    check('voice: a silent gap is far under the voice, music between verses near it', L[0][2] < -30 and -6 < L[1][2] < 0, str(L))

def hear_list():
    """The owner's checklist (tools/audio/hear_list.py): each part spread evenly over the recording, never more than asked."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'audio')); import hear_list as H
    xs = list(range(100))
    check('to hear: a part is spread evenly over the recording', H.spread(xs, 4) == [12, 37, 62, 87] and H.spread(xs[:3], 5) == [0, 1, 2] and H.spread(xs, 0) == [])
    check('to hear: at most 30 a work', H.CAP == 30 and H.PART == 15)

def unsung_untimed():
    """A verse a recording does not sing (source.json "unsung") gets no start, whatever the transcript or the aligner
    found (docs/PLAYBOOK.md §8): the forced aligner's starts once put an unsung verse back (tools/audio/make_timings.py)."""
    bad = []
    for sj in glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'audio', '*', 'source.json')):
        s = json.load(open(sj, encoding='utf-8'))
        if not s.get('unsung'): continue
        lib = os.path.join(REPO, 'library', s['work'], 'audio', s['id'] + '.json')
        if not os.path.exists(lib): continue
        at = json.load(open(lib, encoding='utf-8')).get('at', {})
        bad += [f"{s['work'].split('/')[-1]}/{s['id']}: {i}" for i in s['unsung'] if i in at]
    check('a verse the recording does not sing has no start', not bad, str(bad[:8]))

def no_merge_marks():
    """A merge left unfinished leaves its marks in a file; none is committed."""
    r = subprocess.run(['git', 'grep', '-l', '-E', '^(<<<<<<<|>>>>>>>) ', '--', 'tools', 'docs', '.github', 'CLAUDE.md'], cwd=REPO, capture_output=True, text=True).stdout.split()
    check('no file holds the marks of an unfinished merge', not r, str(r[:5]))

def one_word():
    """docs/GLOSSARY.md: nothing is called a heading. The shared code, the docs and the settings say topic, verse title,
    title line or title; a work's own source scripts may still name a field of the book they read."""
    core = [f for d in ('docs', 'tools/site', 'tools/audio', 'tools/settings', 'tools/text', 'tools/meanings', 'tools/sweep', '.github') for f in
            glob.glob(os.path.join(REPO, d, '**', '*'), recursive=True) if os.path.isfile(f) and f.endswith(('.py', '.md', '.js', '.json', '.html', '.yml'))
            and os.sep + 'reviews' + os.sep not in f and os.sep + 'fixtures' + os.sep not in f and os.sep + 'node_modules' + os.sep not in f]
    core += glob.glob(os.path.join(REPO, 'tools', 'works', '*.py')) + glob.glob(os.path.join(REPO, 'tools', 'works', '*.md')) + glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'work.json'))
    said = [os.path.relpath(f, REPO) for f in core if os.path.abspath(f) != os.path.abspath(__file__) and 'docs/GLOSSARY.md' not in f.replace(os.sep, '/')
            and re.search(r'heading', open(f, encoding='utf-8').read(), re.I)]
    check('nothing in the shared code, the docs or a work\'s settings is called a heading', not said, str(said[:8]))

def fixed_texts():
    """docs/PLAYBOOK.md §7: every fixed text lives in tools/site/strings.json; app.js asks for it by key (ST, STN, SP) and
    the template by data-s, data-s-ph, data-s-aria. T() is left only for text made from data."""
    app = open(os.path.join(HERE, 'app.js'), encoding='utf-8').read(); tpl = open(os.path.join(HERE, 'index_template.html'), encoding='utf-8').read()
    lit = r"(['\"])(?:(?!\1)[^\\]|\\.)*\1"
    two = [m.group(0)[:80] for m in re.finditer(r"(?<![\w$.])T\(\s*" + lit + r"\s*,\s*" + lit.replace('1', '2') + r"\s*\)", app)]
    check('app.js has no T(\'…\', \'…\') with fixed words (they are in strings.json)', not two, str(two[:3]))
    check('the template has no data-en (its words come from strings.json by data-s)', not re.search(r'data-en(-aria|-ph)?=', tpl))
    strs = json.load(open(os.path.join(HERE, 'strings.json'), encoding='utf-8'))['strings']
    named = set(re.findall(r"\b(?:ST|STN|SP)\(\s*'([^']+)'", app)) | set(re.findall(r'data-s(?:-ph|-aria)?="([^"]+)"', tpl))
    check('every key app.js and the template name is in strings.json', named <= set(strs), str(sorted(named - set(strs))[:5]))
    check('every string has Hindi, English and Punjabi', all(v.get('hi') and v.get('en') and v.get('pa') for v in strs.values()), str([k for k, v in strs.items() if not (v.get('hi') and v.get('en') and v.get('pa'))][:5]))

def summaries():
    """docs/MEANINGS.md, "The summary": summary/<lang>/scriptures.json holds one for a verse of the work, in every language or in none."""
    for p in sorted(glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'summary'))):
        w = os.path.basename(os.path.dirname(p)); S = {os.path.basename(os.path.dirname(f)): json.load(open(f, encoding='utf-8'))['m'] for f in glob.glob(os.path.join(p, '*', 'scriptures.json'))}
        ids = set.union(*map(set, S.values())); path = json.load(open(os.path.join(REPO, 'tools', 'works', w, 'work.json'), encoding='utf-8'))['path']
        known = {x['id'] for x in json.load(open(os.path.join(REPO, 'library', path, 'work.json'), encoding='utf-8'))['items']}
        bad = [i for i in ids if i not in known or any(not m.get(i, '').strip() for m in S.values())]
        check(f'{w}: every summary is of a verse of the work and in every language', not bad, str(bad[:5]))

def notes_and_commentaries():
    """docs/HOW-TO.md, "Write footnotes or a commentary": they are made from the work's footnotes/ or commentary-record/ (each note with
    its facts and sources), never edited in the meanings or the commentary; every batch there passes its own check."""
    sys.path.insert(0, os.path.join(REPO, 'tools', 'meanings')); import footnotes as F
    for d, cm in [('footnotes', False), ('commentary-record', True)]:
        for p in sorted(glob.glob(os.path.join(REPO, 'tools', 'works', '*', d, 'batches.json'))):
            w = p.split(os.sep)[-3]; F.use(w, cm)
            check(f'{w}: its {"commentary is" if cm else "footnotes are"} what {d}/ makes', F.same(), f'run tools/meanings/footnotes.py -w {w} {"-c " if cm else ""}apply all')
            bad = [n for n in F.done() if not F.check(n, final=True, quiet=True)]
            check(f'{w}: every note in {d}/ has its facts, each with a source and checked', not bad, str(bad))

def numbers_keep_their_meaning():
    """docs/PLAYBOOK.md §5: a meaning is numbered once and for all; the marks name it (history_check.py → moved)."""
    import history_check as h
    old = {'senses': [{'id': 1, 'hi': 'हाथ', 'en': 'hand'}, {'id': 2, 'hi': 'किरण', 'en': 'ray'}]}
    swapped = {'senses': [{'id': 1, 'hi': 'किरण', 'en': 'ray'}, {'id': 2, 'hi': 'हाथ', 'en': 'hand'}]}
    reworded = {'senses': [{'id': 1, 'hi': 'हाथ, भुजा', 'en': 'hand, arm'}, {'id': 2, 'hi': 'किरण', 'en': 'ray of light'}, {'id': 3, 'hi': 'का', 'en': 'of'}]}
    joined = {'senses': [{'id': 1, 'hi': 'हाथ', 'en': 'hand'}]}
    check('two meanings that change numbers are refused', h.moved(old, swapped) == [1, 2])
    check('a meaning worded better, a new one and two joined pass', h.moved(old, reworded) == h.moved(old, joined) == [])

def owners_times_published():
    """tools/audio/METHOD.md: the owner's times win; library.py refuses a published start that is not his."""
    import library
    s = {'tracks': [{'yt': 'a'}, {'yt': 'b'}], 'at': {'1': [0, 5.0], '2': [1, 7.5, 9]}}
    check('confirmed starts published as sent pass', library.unheard({'a': {'1': 5.0}, 'b': {'2': [7.5, 9], '2.end': 9}}, s) == [])
    check('a confirmed start that moved, went to another video or is missing is refused', library.unheard({'a': {'1': 5.4, '2': 7.5, '3': 1}}, s) == ['1', '2', '3'])

def workflows():
    """docs/PLAYBOOK.md §8, §10: long runs leave room for the other jobs, and the relay is tested before it is deployed."""
    import re
    for f in sorted(glob.glob(os.path.join(REPO, '.github', 'workflows', '*.yml'))):
        t = open(f, encoding='utf-8').read()
        if re.search(r'^\s+matrix:', t, re.M): check(f'{os.path.basename(f)}: its parallel jobs are capped at 14', all(int(n) <= 14 for n in re.findall(r'max-parallel: *(\d+)', t)) and len(re.findall(r'max-parallel:', t)) == len(re.findall(r'^\s+matrix:', t, re.M)))
    g = open(os.path.join(REPO, '.github', 'workflows', 'group.yml'), encoding='utf-8').read()
    check('the relay is tested before it is deployed', 0 < g.find('node tools/group/test.mjs') < g.find('wrangler@4 deploy'))

def one_owner():
    """docs/START-HERE.md says which document owns what (docs/PLAYBOOK.md §10): none is left out, and no pointer leads nowhere."""
    table = open(os.path.join(REPO, 'docs', 'START-HERE.md'), encoding='utf-8').read().split('## Two repositories')[0]
    names = [f'docs/{x}' + ('/' if os.path.isdir(os.path.join(REPO, 'docs', x)) else '') for x in sorted(os.listdir(os.path.join(REPO, 'docs')))]
    lost = [n for n in names if f'`{n}`' not in table and n not in ('docs/START-HERE.md', 'docs/store/')]   # docs/store/: the listings, docs/APPS.md
    check('every document has its place in the owners\' table', not lost, ', '.join(lost))
    pb = open(os.path.join(REPO, 'docs', 'PLAYBOOK.md'), encoding='utf-8').read(); files = sorted(os.listdir(os.path.join(REPO, 'docs', 'playbook')))
    lost = [f for f in files if f'`docs/playbook/{f}`' not in pb]; check("every section of the playbook is named on docs/PLAYBOOK.md", not lost, ', '.join(lost))
    gone = []
    for p in ['README.md', 'CLAUDE.md'] + [f'docs/{x}.md' for x in ('START-HERE', 'MEANINGS', 'PLAYBOOK', 'HOW-TO', 'LIBRARY', 'GLOSSARY', 'ROADMAP', 'APPS')] + [f'docs/playbook/{f}' for f in files] + ['tools/meanings/style.md', 'tools/audio/README.md', 'tools/README.md']:
        for m in re.findall(r'`((?:docs|tools)/[\w./-]+\.(?:md|py|json|js))`', open(os.path.join(REPO, p), encoding='utf-8').read()):
            if not os.path.exists(os.path.join(REPO, m)) and not m.startswith('docs/reviews/dictionary-doubts') and m != 'tools/site/breaking.json': gone.append(f'{p}: {m}')   # files that are there only while they hold something
    check('every file the documents name exists', not gone, '; '.join(gone[:5]))

if __name__ == '__main__':
    notes_and_commentaries(); summaries(); alignment_job(); alignment_job_layout(); sparse_scripts(); meaning_files(); named_numbers(); one_word(); writers_names(); repair_by_rhythm(); voice_gaps(); hear_list(); unsung_untimed(); no_merge_marks(); fixed_texts(); numbers_keep_their_meaning(); owners_times_published(); workflows(); one_owner()
    print(f'{"all tool tests passed" if not BAD else str(len(BAD)) + " tool tests FAILED"}'); sys.exit(1 if BAD else 0)
