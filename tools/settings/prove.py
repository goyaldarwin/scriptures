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

# ---- one work, checked in a copy of its library folder with one thing broken ----
import shutil, tempfile
PATH = 'hinduism/aarti/ganesha/ganesh-aarti'; LEAF = {'id': 'ganesh-aarti', 'work': 'ganesh-aarti', 'path': PATH}
LANGS = json.load(open(os.path.join(REPO, 'library', 'glossary', 'languages.json'), encoding='utf-8'))
def check_broken(brk):
    """The refusal library.check_work gives the Ganesh aarti with brk(work) applied (None: no refusal, or none when unbroken)."""
    with tempfile.TemporaryDirectory() as tmp:
        os.symlink(os.path.join(REPO, 'library', 'glossary'), os.path.join(tmp, 'glossary'))
        shutil.copytree(os.path.join(REPO, 'library', PATH), os.path.join(tmp, PATH))
        wp = os.path.join(tmp, PATH, 'work.json'); w = json.load(open(wp, encoding='utf-8')); brk(w)
        json.dump(w, open(wp, 'w', encoding='utf-8'), ensure_ascii=False)
        return refused(library.check_work, tmp, LEAF, LANGS)
def line(w, f): w['items'][1]['v'][0] = f(w['items'][1]['v'][0])
def danda(w): w['items'][0]['v'][1] = w['items'][0]['v'][1].replace('॥', '।।')
def translit(w): w['items'][0]['t'][0] = 'jay ganesh'
def comma(w): line(w, lambda s: s.replace(' ', ', ', 1))
def title(w): w['title']['hi'] = 'गणेश जी की आरती'
def accents(w): w['title']['en'] = 'Jaya Gaṇeśa'
def language(w): w['lang'] = 'xx'
def topic(w): w['topics'][0]['id'] = 'no.such.verse'
def topic_order(w): w['topics'] = [dict(w['topics'][0], id=w['items'][3]['id']), dict(w['topics'][0], id=w['items'][1]['id'])]
def topic_accents(w): w['topics'][0]['en'] = 'Jaya Gaṇeśa'
def twice(w): w['items'][2]['id'] = w['items'][1]['id']
def empty(w): w['items'][1]['v'] = []
def part(w): w['items'][1]['p'] = 5
def verse_language(w): w['items'][1]['l'] = 'xx'
def type_name(w): w['types']['pad'].pop('name')
import unicodedata
WORK_FILE_PROOFS = [
    ('॥ is one character, never two dandas', danda),
    ('the transliteration is made from the verse, never typed', translit),
    ("an aarti's verse has no comma", comma),
    ('an aarti is titled by its opening words', title),
    ('English titles are in plain spelling, without accents', accents),
    ('every work has a language the library knows', language),
    ('a topic starts at a verse the work has', topic),
    ('topics are in reading order, one per verse at most', topic_order),
    ("a topic's English name is in plain spelling", topic_accents),
    ('a verse id is used once in a work', twice),
    ('a verse has its lines', empty),
    ('a verse belongs to a part the work has', part),
    ('every verse has a language the library knows', verse_language),
    ('a verse type has its name in both languages', type_name)]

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
    base = check_broken(lambda w: None); assert base is None, f'the unbroken work is refused: {base}'
    for rule, brk in WORK_FILE_PROOFS:
        r = check_broken(brk)
        print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    n = len(SHELF_PROOFS) + len(WORK_PROOFS) + len(WORK_FILE_PROOFS)
    print(f'{n - bad} of {n} rules proved held'); sys.exit(1 if bad else 0)
