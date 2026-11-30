"""Proof that a check holds a rule: break the rule on purpose, in memory, and see the check refuse it.

    python3 tools/settings/prove.py

A written rule leaves docs/PLAYBOOK.md only when it has a proof here that passes (docs/PLAYBOOK.md §10). Each proof names
the rule in the playbook's words, breaks it in a copy of the library's shelf or of a work's settings, and expects the
refusal; the unbroken library must pass first. Nothing on disk is changed.
"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(REPO, 'tools', 'site')); import settings, library

SHELF = json.load(open(os.path.join(REPO, 'library', 'index.json'), encoding='utf-8'))
def tradition(s, t): return next(x for x in s if x['id'] == t)
def genre(s, g): return next(x for x in tradition(s, 'hinduism')['children'] if x['id'] == g)
def works(n):
    if n.get('work'): yield n
    for c in n.get('children', []): yield from works(c)
def work(wid): return json.load(open(os.path.join(REPO, 'tools', 'works', wid, 'work.json'), encoding='utf-8'))

def genres(s): c = tradition(s, 'hinduism')['children']; c[0], c[1] = c[1], c[0]
def deity(s): next(x for x in genre(s, 'aarti')['children'] if not x.get('work'))['title'] = {'hi': 'गणेश', 'en': 'Ganesh'}
def chalisa(s): next(w for w in works(genre(s, 'chalisa')) if w['title']['en'].endswith('Chalisa'))['title'] = {'hi': 'शिवचालीसा', 'en': 'Shiv Chalisa'}
def stotra(s): genre(s, 'stotra')['children'][0]['title']['en'] = 'Someone Else'
def gurbani(s): next(works(tradition(s, 'sikhism')))['salute'] = 'ॐ'

SHELF_PROOFS = [   # (the rule, how it is broken)
    ("the genres follow the tradition's order", genres),
    ('a deity is named with its salutation', deity),
    ('a chalisa is titled Shri <name> Chalisa, in separate words', chalisa),
    ("the stotras stand on their author's shelf", stotra),
    ('every Gurbani work opens with ੴ', gurbani)]
WORK_PROOFS = [   # (the rule, a work's settings that break it)
    ('a work leaves out what its shelf says', dict(work('shiv-chalisa'), lang='awa')),
    ("a work replaces a shelf's value only where the rule set allows it", dict(work('shiv-chalisa'), lang='hi')),
    ('every setting is declared in the schema', dict(work('shiv-chalisa'), colour='red')),
    ('a work that replaces its shelf\'s value says why', dict(work('ganesh-aarti'), types={}))]

def refused(f, *a):
    try: f(*a)
    except (SystemExit, library.LibraryError) as e: return str(e)
    return None

if __name__ == '__main__':
    base = refused(library.check_classes, copy.deepcopy(SHELF)); assert base is None, f'the unbroken library is refused: {base}'
    bad = 0
    for rule, brk in SHELF_PROOFS:
        s = copy.deepcopy(SHELF); brk(s); r = refused(library.check_classes, s)
        print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    for rule, m in WORK_PROOFS:
        r = refused(settings.work, m)
        print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    print(f'{len(SHELF_PROOFS) + len(WORK_PROOFS) - bad} of {len(SHELF_PROOFS) + len(WORK_PROOFS)} rules proved held'); sys.exit(1 if bad else 0)
