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
def deity_other(s): next(x for x in genre(s, 'chalisa')['children'] if x['id'] == 'shani')['title']['en'] = 'Shri Shani'
def writer(s): next(x for x in tradition(s, 'sikhism')['children'][0]['children'] if x['id'] == 'guru-amar-das')['title']['hi'] = 'गुरु अमर दास जी'

SHELF_PROOFS = [   # (the rule, how it is broken)
    ("the genres follow the tradition's order", genres),
    ('a deity is named with its salutation', deity),
    ('a deity has one name with its salutation on every shelf', deity_other),
    ('a chalisa is titled Shri <name> Chalisa, in separate words', chalisa),
    ("the stotras stand on their author's shelf", stotra),
    ('every Gurbani work opens with ੴ', gurbani),
    ("a writer of the Granth has one name, the Writer list's", writer)]
WORK_PROOFS = [   # (the rule, a work's settings that break it)
    ('a work leaves out what its shelf says', dict(work('shiv-chalisa'), lang='awa')),
    ("a work replaces a shelf's value only where the rule set allows it", dict(work('shiv-chalisa'), lang='hi')),
    ('every setting is declared in the schema', dict(work('shiv-chalisa'), colour='red')),
    ('a work that replaces its shelf\'s value says why', dict(work('ganesh-aarti'), types={}))]

# ---- one work, checked in a copy of its library folder with one thing broken ----
import shutil, tempfile
PATH = 'hinduism/aarti/ganesha/ganesh-aarti'; LEAF = {'id': 'ganesh-aarti', 'work': 'ganesh-aarti', 'path': PATH}
LANGS = json.load(open(os.path.join(REPO, 'library', 'glossary', 'languages.json'), encoding='utf-8'))
def leaf_of(wid):
    """The shelf's entry of a work (library/index.json)."""
    return next(dict(n) for t in SHELF for n in works(t) if n['work'] == wid)
def check_broken(brk, leaf=LEAF):
    """The refusal library.check_work gives a work (the Ganesh aarti unless another is named) with brk(work) applied
    (None: no refusal, or none when unbroken)."""
    with tempfile.TemporaryDirectory() as tmp:
        os.symlink(os.path.join(REPO, 'library', 'glossary'), os.path.join(tmp, 'glossary'))
        shutil.copytree(os.path.join(REPO, 'library', leaf['path']), os.path.join(tmp, leaf['path']))
        wp = os.path.join(tmp, leaf['path'], 'work.json'); w = json.load(open(wp, encoding='utf-8')); files = brk(w) or {}   # brk may return {another file of the work: how it is broken}
        for rel, f in files.items():
            q = os.path.join(tmp, leaf['path'], rel); d = json.load(open(q, encoding='utf-8')); f(d); json.dump(d, open(q, 'w', encoding='utf-8'), ensure_ascii=False)
        json.dump(w, open(wp, 'w', encoding='utf-8'), ensure_ascii=False)
        return refused(library.check_work, tmp, leaf, LANGS)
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
def topic_twice(w): w['topics'] = [w['topics'][0], dict(w['topics'][0])]
# rules an aarti cannot break: each is proved on a work of the kind the rule is about
def script(w): w['items'][2]['l'] = 'hi'                        # a Gurmukhi verse catalogued as Hindi
def numbers_back(w):                                             # the Purusha Suktam's mantra 17 in the hymn's own section, before its mantra 1
    next(x for x in w['items'] if x['id'] == 'm17').update(s='sukta', n='17', c='17'); w.pop('sections')
def section(w): w['sections']['no-such-section'] = {'hi': 'सर्ग', 'en': 'Sarga'}
def accents_shown(w): w['items'][1]['t'][0] = w['items'][1]['t'][0].replace('\u0320', '').replace('\u030d', '')   # the svaras left out of the transliteration
def bracket(w): line(w, lambda s: '(' + s)
def standard(w): line(w, lambda s: s.replace('ा', 'ाा', 1) if 'ा' in s else s + 'िी')   # two vowel signs on one letter
def work_id(w): w['id'] = 'another-work'
def load(w): w['load'] = 'chapters'
def plan(w): return next(p for p in w['partitions'] if p['kind'] == 'plan')
def plan_order(w): plan(w)['end'] = plan(w)['end'][::-1]
def plan_days(w): plan(w)['end'] = plan(w)['end'][:-1]
def plan_name(w): plan(w).pop('long')
def section_label(w): w['sections'][next(iter(w['sections']))] = 'Sarga'
def number(w):
    import re
    for x in w['items']:
        for k, l in enumerate(x['v']):
            m = re.search(r'॥\s*([०-९]+)\s*॥', l)
            if m: x['v'][k] = l.replace(m.group(1), '९९९'); return
def broken_line(w):   # a chaupai's last word on a line of its own, as a page's edge leaves it
    x = next(x for x in w['items'] if x['y'] == 'cau'); a, b = x['v'][-1].rsplit(' ', 2)[0], ' '.join(x['v'][-1].rsplit(' ', 2)[1:]); x['v'][-1:] = [a, b]
OTHER_WORK_PROOFS = [   # (the rule, the work it is proved on, how it is broken)
    ("a reading plan's days end in reading order", 'durga-saptashati', plan_order),
    ('a chaupai is one or two lines, each closed by its danda', 'shiv-chalisa', broken_line),
    ('a reading plan has an end for each of its days', 'durga-saptashati', plan_days),
    ('a reading plan has its name, its long name and its unit in both languages', 'durga-saptashati', plan_name),
    ('a section has its label in both languages', 'valmiki-ramayana', section_label),
    ("a verse prints the number its place in the work gives it", 'bhagavad-gita', number),
    ("a verse is written in its language's script", 'japji-sahib', script),
    ("a verse's number never goes back within one section", 'narayana-suktam', numbers_back),
    ('a section label names a section the work has', 'valmiki-ramayana', section),
    ("a Vedic verse's accents are shown in its transliteration", 'purusha-suktam', accents_shown)]
def first(m, text):   # the first meaning of a file made to say this
    k = next(iter(m)); m[k] = [text] + list(m[k][1:])
def doubt(w): w['topics'][0]['hi'] += ' (पाठ अनिश्चित)'
def doubt_footnote(w): return {'meanings/en-scriptures.json': lambda d: d['m'].__setitem__('aarti.pad1', [d['m']['aarti.pad1'][0], ['The reading is uncertain.']])}
def class_capital(w): return {'meanings/en-scriptures.json': lambda d: first(d['m'], 'The gods and the Gandharvas sing of you.')}
def varna(w): return {'meanings/en-scriptures.json': lambda d: first(d['m'], 'The brahmins praise you.')}
def recording(wid, sid): return json.load(open(os.path.join(REPO, 'tools', 'works', wid, 'audio', sid, 'source.json'), encoding='utf-8'))
REC = recording('ganesh-aarti', 'anuradha-paudwal')
def audio_number():
    """An audio number common.json holds without schema.json declaring it (restored after)."""
    settings.AUDIO['a_number_without_a_name'] = 1.5
    try: return refused(settings.check_layers)
    finally: del settings.AUDIO['a_number_without_a_name']
def count_line():
    """A work's line of counts that says another number than its verses."""
    leaf = leaf_of('isha-upanishad'); leaf['desc'] = dict(leaf['desc'], en=leaf['desc']['en'].replace('18 mantras', '19 mantras')); return check_broken(lambda w: None, leaf)
RECORDING_PROOFS = [   # (the rule, a recording's settings that break it)
    ("a recording's status is one of the glossary's five", dict(REC, status='publshed')),
    ('every setting of a recording is declared in the schema', dict(REC, to_check_only='x')),
    ('a recording without alignment says why', {k: v for k, v in dict(REC, alignment='none').items() if k != 'alignment_reason'})]
import unicodedata
WORK_FILE_PROOFS = [
    ('॥ is one character, never two dandas', danda),
    ('the transliteration is made from the verse, never typed', translit),
    ("an aarti's verse has no comma", comma),
    ('an aarti is titled by its opening words', title),
    ('English titles are in plain spelling, without accents', accents),
    ('every work has a language the library knows', language),
    ('a topic starts at a verse the work has', topic),
    ('topics are in reading order', topic_order),
    ('a verse has one topic at most', topic_twice),
    ("a topic's English name is in plain spelling", topic_accents),
    ('a verse id is used once in a work', twice),
    ('a verse has its lines', empty),
    ('a verse belongs to a part the work has', part),
    ('every verse has a language the library knows', verse_language),
    ('a verse type has its name in both languages', type_name),
    ('a bracket or a quotation mark closes in its verse', bracket),
    ('a verse is written by the text standard, no letter broken', standard),
    ('no doubt note is left in a topic', doubt),
    ('no doubt note is left in a footnote', doubt_footnote),
    ('classes of beings are in lower case in our English', class_capital),
    ('the varṇas have a capital in our English', varna),
    ("a work's id is the one its shelf gives it", work_id),
    ('a work is loaded whole or by its parts, nothing else', load)]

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
    for rule, wid, brk in OTHER_WORK_PROOFS:
        leaf = leaf_of(wid); base = check_broken(lambda w: None, leaf); assert base is None, f'the unbroken {wid} is refused: {base}'
        r = check_broken(brk, leaf)
        print(('held    ' if r else 'NOT HELD') + ' | ' + rule + f' ({wid})' + (' | ' + r[:110] if r else '')); bad += not r
    for rule, m in RECORDING_PROOFS:
        r = refused(settings.recording, m, 'source.json')
        print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    r = audio_number(); rule = 'a number of audio timing has its name in the schema'
    print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    r = count_line(); rule = "a work's line of counts agrees with its verses"
    print(('held    ' if r else 'NOT HELD') + ' | ' + rule + (' | ' + r[:110] if r else '')); bad += not r
    n = len(SHELF_PROOFS) + len(WORK_PROOFS) + len(WORK_FILE_PROOFS) + len(OTHER_WORK_PROOFS) + len(RECORDING_PROOFS) + 2
    print(f'{n - bad} of {n} rules proved held'); sys.exit(1 if bad else 0)
