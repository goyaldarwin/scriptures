"""Tests of the tools themselves: each holds a way a tool once failed, so that it cannot fail that way unseen.

    python3 tools/site/tool_test.py

- A job of the `alignment` workflow saves every result it has and fails only after (tools/audio/alignment_results.py):
  with some results, with none and with all.
- A script a workflow runs from a sparse checkout of tools/audio imports nothing outside that folder.
- A meaning file comes back the same, byte for byte, when a tool writes it again (tools/jsonio.py dump_meanings), its
  footnotes one verse per line.
- A number of audio timing that tools/settings/common.json names is typed in no script.
"""
import ast, glob, io, json, os, re, subprocess, sys, tempfile, tokenize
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

if __name__ == '__main__':
    alignment_job(); alignment_job_layout(); sparse_scripts(); meaning_files(); named_numbers(); one_word(); writers_names()
    print(f'{"all tool tests passed" if not BAD else str(len(BAD)) + " tool tests FAILED"}'); sys.exit(1 if BAD else 0)
