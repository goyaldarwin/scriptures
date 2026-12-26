"""Register sources and check the library before every build (called by build.py).

For each work on the shelf (library/index.json) this:
  1. lists the meaning sources in <work>/meanings/*.json, the commentaries in <work>/commentary/*.json ("cm", each with its
     "lang") and the audio sources in <work>/audio/*.json
     and writes them into work.json → "sources" (the website reads that list; it cannot scan folders),
     and marks "glossary": true when the work has its own <work>/glossary.json;
  2. checks that every work has its folder in tools/works with the files every work has (check_folders), and that
     everything refers to things that exist (sources, plans, topics in reading order, verse languages, a meaning for
     every word of every verse (check_words, with the app's own word rule),
     dictionaries in glossary/, fallbacks, each store app's shelves in library/apps.json), and stops the build with
     a clear message if not.
A source's file name must equal its "id". The source with the lowest "order" (then id) is the default.
A work with "load": "parts" has each meaning source (and commentary) as a header plus one file per part (meanings/<id>/<part>.json) and its
own senses as glossary/<part>.json (docs/LIBRARY.md §3, §5): every part file must be there, hold only its part's verses,
and the checks below run on the parts joined (a verse's words on its own part's senses).
"""
import glob, json, os, re, sys, unicodedata
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'text')); import standard, cite
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import jsonio
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'meanings')); import examples   # the Gurbani dictionary's example lines
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'settings')); import settings   # a shelf's rules: tools/settings/shelves/

class LibraryError(Exception): pass
def _recording(m, where): settings.recording(m, where)   # refuses with SystemExit, as settings.work does

def _named(w):
    """A work's blue titles: its topics and its verses' own titles, as {id, hi, en, pa?} in reading order."""
    at = {x['id']: n for n, x in enumerate(w['items'])}
    tp = {t['id'] for t in w.get('topics', [])}   # where a topic begins at a titled verse, the topic's name is the blue title
    return sorted(list(w.get('topics', [])) + [dict(x['vt'], id=x['id']) for x in w['items'] if x.get('vt') and x['id'] not in tp], key=lambda t: at.get(t['id'], -1))

def _need(ok, msg):
    if not ok: raise LibraryError(msg)

def _bi(x):  # bilingual label
    return isinstance(x, dict) and isinstance(x.get('hi'), str) and isinstance(x.get('en'), str)

def leaves(shelf, trail=()):
    seen = set()
    for n in shelf:
        _need(isinstance(n.get('id'), str) and re.fullmatch(r'[a-z0-9-]+', n['id']), f"shelf: bad id {n.get('id')!r} under {'/'.join(trail) or 'top'} (use lowercase letters, digits, -)")
        _need(n['id'] not in seen, f"shelf: id {n['id']!r} appears twice under {'/'.join(trail) or 'top'}")
        seen.add(n['id']); _need(_bi(n.get('title')), f"shelf: {n['id']} needs title {{hi, en}}")
        if 'work' in n:
            _need('children' not in n, f"shelf: {n['id']} has both work and children")
            want = '/'.join(trail + (n['id'],))
            _need(n.get('path') == want, f"shelf: {n['id']} path must be {want!r} (the shelf ids above it, then its own id), not {n.get('path')!r}")
            _need(len(trail) >= 2, f"shelf: {want} is too shallow; a work sits at least at tradition/genre/work (e.g. hinduism/stotra/…)")
            yield n
        else:
            _need(isinstance(n.get('children'), list) and n['children'], f"shelf: {n['id']} needs children (a shelf) or work (a book)")
            yield from leaves(n['children'], trail + (n['id'],))

def word_rule():
    """The app's own rule for turning a verse token into a dictionary key (tools/site/app.js cleanWord: PUNCT, SVARA,
    NFC), read from app.js itself so the build and the app can never disagree."""
    js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app.js'), encoding='utf-8').read()
    P = re.search(r"const PUNCT = /(\[[^\n]*?\])/g;", js); S = re.search(r"const SVARA = /(\[[^\n]*?\])/g;", js)
    _need(P and S, "library.py: could not read PUNCT / SVARA from tools/site/app.js")
    P, S = re.compile(P.group(1)), re.compile(S.group(1))
    return lambda t: unicodedata.normalize('NFC', S.sub('', P.sub('', t)))

# a doubt is settled and recorded in the work's reconciliation.md, never left in the data (docs/PLAYBOOK.md §2)
# a class of beings with a capital inside a sentence, and a varṇa without one
CLASSES = re.compile(r"(?<=[a-zāīūṛṃṇṣśṭḍñṅ,;] )(?:Gaṇa|Asura|Daitya|Dānava|Rākṣasa|Rākṣasī|Yakṣa|Gandharva|Siddha|Nāga|Vidyādhara|Kinnara|Piśāca|Guhyaka|Cāraṇa|Pramatha|Vetāla|Yoginī)s\b|(?<=[a-z,;] )Apsarases\b")
VARNAS = re.compile(r'\b(?:brahmin|brāhmaṇa|kṣatriya|vaiśya|śūdra)s?\b')
DOUBT = re.compile(r'\b(?:text|reading|sense) (?:is )?(?:uncertain|unclear|doubtful)\b|\b(?:uncertain|unclear) reading\b|\b(?:prob\.|probably|likely) for\b|\btext reads\b|\(\?\)|\?\?|पाठ (?:अनिश्चित|संदिग्ध)|अर्थ (?:अनिश्चित|स्पष्ट नहीं)'
                   r'|\bTODO\b|\bFIXME\b|\bre-?gloss|\(record\b|\bplaceholder\b', re.I)   # and a helper's note or instruction
CONTEXT = re.compile(r'\(here\b[^)]*\)|(?<!के )\((?:यहाँ|यहीं)[ )]|\bhere (?:held|as an?|the poet|for)\b|\bthis (?:āratī|aarti|pada|poem|chālīsā|chalisa|stotra|hymn|work|verse|line)\b'
                     r'|इस (?:आरती|पद|पदके|स्तोत्र|ग्रन्थ|चालीसा|पंक्ति)|[—;]\s*यहाँ (?!समाप्त)|जो यहाँ |यहाँ (?:सम्बोधन|संबोधन)', re.I)
THIS = re.compile(r'[एे]त[तदम]|इदं|इदम|इमं|इमम|अयं|अयम')   # a word that says "this" itself (स्तोत्रमेतत्पठेद्भक्त्या: "this hymn")
def one_context(k, v):
    """The senses of entry v (key k) that speak of one place ("here", "this āratī"), which a shared entry may not; a word
    that says "this" or "here" itself may: one with एतत् or इदम् in its key, or joined with इह (त्वामिहस्थां, "you; staying here")."""
    if THIS.search(k or '') or any(isinstance(x, list) and x and str(x[0]).startswith('इह') for x in v.get('p', [])): return []
    return [s for s in _texts(v) if CONTEXT.search(s)]

def _texts(v):
    """Every sense of a dictionary entry: its meanings, grammar and its parts' meanings."""
    out = [s[f] for s in [v] + v.get('senses', []) for f in ('hi', 'en', 'pa', 'g') if isinstance(s.get(f), str)]
    return out + [s for part in v.get('p') or [] for s in (part if isinstance(part, list) else [part]) if isinstance(s, str)]

def _says(v):
    """An entry says what its word means: every meaning has hi or en; several are numbered, each number once (docs/LIBRARY.md §5)."""
    S = v.get('senses') if isinstance(v, dict) else None
    if S is None: return isinstance(v, dict) and ('hi' in v or 'en' in v)
    return len(S) > 1 and not {'hi', 'en', 'pa'} & set(v) and len({s.get('id') for s in S}) == len(S) and all(isinstance(s.get('id'), int) and s['id'] > 0 and ('hi' in s or 'en' in s) for s in S)

NAMES = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'text', 'names.json'), encoding='utf-8'))
_FOLDED = {}
TR_CHARS = set(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'fonts', 'gentium-tr.chars'), encoding='utf-8').read().strip('\n'))
BROKEN = re.compile('[\u093e-\u094c\u0962\u0963][\u093e-\u094c\u0962\u0963]|(?<![कखगजडढफयरलनळ])\u093c')
SCRIPT = {'Deva': r'[\u0900-\u0963\u0966-\u097F\uA8E0-\uA8FF]', 'Guru': r'[\u0A00-\u0A7F]', 'Latn': r'[A-Za-z]'}   # a script's letters (the daṇḍas । ॥ are shared)

def _folded(D, lang):
    """The lookup forms (standard.fold) of a dictionary's words."""
    key = (id(D), lang)
    if key not in _FOLDED or _FOLDED[key][0] is not D: _FOLDED[key] = (D, {standard.fold(k) for k in D.get(lang, {})})
    return _FOLDED[key][1]

def check_words(lib, name, w, LANGS, G, clean, seen=None):
    """Every word of every verse has a meaning in its language or a fallback (the work's own glossary.json first).
    seen: lang → the folded keys of the verses' words in that language, gathered for every work (check_hard)."""
    if seen is not None:
        for x in w['items']:
            S = seen.setdefault(x.get('l', w['lang']), set())
            for line in x['v']: S.update(standard.fold(clean(t)) for t in line.split())
    if w.get('words') == 'partial': return   # the owner's choice for a work whose word meanings are not all written yet (docs/LIBRARY.md §2)
    wg = os.path.join(lib, name, 'glossary.json'); WG = json.load(open(wg, encoding='utf-8')) if os.path.exists(wg) else {}
    # a work loaded by part: a verse's words are looked up in its own part's senses, as the app has only those
    PG = [json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {} for f in (os.path.join(lib, name, 'glossary', f'{k}.json') for k in range(len(w['partitions'][0]['list'])))] if w.get('load') == 'parts' else None
    miss = {}
    for x in w['items']:
        lg = x.get('l', w['lang']); chain = [lg] + LANGS[lg].get('fallback', [])
        if PG is not None: WG = PG[x['p']]
        for line in x['v']:
            for t in line.split():
                k = clean(t)
                if k and not any(k in WG.get(c, {}) or k in G.get(c, {}) or standard.fold(k) in _folded(WG, c) or standard.fold(k) in _folded(G, c) for c in chain): miss.setdefault(lg, set()).add(k)
    _need(not miss, f"{name}: words without a meaning: " + '; '.join(f"{lg}: {' '.join(sorted(ws)[:12])}{' …' if len(ws) > 12 else ''} ({len(ws)})" for lg, ws in miss.items()))

def found_in(w, x, LANGS, G, WG):
    """word → (language, key, whether it is the work's own) of its entry as the app finds it for verse x (tools/site/app.js
    lookup: the word or its fold, each language in turn, the work's own first), or None."""
    def look(k):
        for c in [x.get('l', w['lang'])] + LANGS[x.get('l', w['lang'])].get('fallback', []):
            for D in (WG, G):
                if k in D.get(c, {}): return c, k, D is WG
            for D in (WG, G):
                if standard.fold(k) in _folded(D, c): return c, next(q for q in D[c] if standard.fold(q) == standard.fold(k)), D is WG
        return None
    return look

def entry_of(w, x, LANGS, G, WG):
    """word → its entry for verse x (found_in), or None."""
    look = found_in(w, x, LANGS, G, WG)
    def entry(k):
        at = look(k); return at and (WG if at[2] else G)[at[0]][at[1]]
    return entry

def check_marks(lib, name, w, LANGS, G, clean):
    """The marks of which meaning a word has in a verse (senses.json, docs/LIBRARY.md §5): each names a verse, a word that
    verse has (its second time "word@2") and meanings its entry has. Returns (marked, places with several meanings)."""
    one, d = os.path.join(lib, name, 'senses.json'), os.path.join(lib, name, 'senses'); bypart = w.get('load') == 'parts'
    _need(not os.path.exists(one if bypart else d), f"{name}: the marks of a work loaded by part are senses/<part>.json, of any other senses.json")
    files = [one] if os.path.exists(one) else [os.path.join(d, f'{k}.json') for k in range(len(w['partitions'][0]['list']))] if os.path.isdir(d) else []
    if not files: return None
    M = {}
    for k, f in enumerate(files):
        _need(os.path.exists(f), f"{name}: senses/{k}.json is missing"); m = json.load(open(f, encoding='utf-8')); M.update(m)
        if bypart: _need(all(x['p'] == k for x in w['items'] if x['id'] in m), f"{name}/senses/{k}.json holds a verse of another part")
    own = jsonio.read_work_glossary(os.path.join(lib, name))
    _need(not set(M) - {x['id'] for x in w['items']}, f"{name}: marks of verses the work has not: {sorted(set(M) - {x['id'] for x in w['items']})[:5]}")
    done = total = 0; memo = {}
    for x in w['items']:
        look = entry_of(w, x, LANGS, G, own); count = {}; m = dict(M.get(x['id'], {}))
        for k in (clean(t) for l in x['v'] for t in l.split()):
            if not k: continue
            count[k] = count.get(k, 0) + 1; key = (x.get('l'), k)
            if key not in memo: memo[key] = {s['id'] for s in jsonio.senses(look(k) or {})}
            if len(memo[key]) > 1: total += 1; done += f'{k}@{count[k]}' in m or k in m
        for k, v in m.items():
            q, _, n = k.partition('@'); V = v if isinstance(v, list) else [v]
            _need(q in count and (not n or n.isdigit() and 2 <= int(n) <= count[q]), f"{name}: {x['id']}: {k!r} is marked, but the verse has no such word (its text changed: mark it again)")
            _need(len(memo[(x.get('l'), q)]) > 1, f"{name}: {x['id']}: {q} has one meaning: it needs no mark")
            _need(V and len(set(V)) == len(V) and set(V) <= memo[(x.get('l'), q)] and (len(V) > 1) == isinstance(v, list), f"{name}: {x['id']}: {q} is marked {v}, but its meanings are {sorted(memo[(x.get('l'), q)])}")
    return done, total

def check_hard(LANGS, seen):
    """Every hard entry (docs/LIBRARY.md §5) is underlined by a word of our meanings, or is a word of a verse whose lookup
    reaches that dictionary: an entry neither reaches is one whose meaning dropped the word or spells it otherwise."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'meanings')); import hard_words
    verse = {}
    for x, S in seen.items():
        for L in [x] + LANGS[x].get('fallback', []): verse.setdefault(L, set()).update(S)
    for lang, dead in hard_words.unreached(verse).items():
        _need(not dead, f"glossary/{lang}.json (or a work's glossary/{lang}.json): hard entries no word of our meanings reaches and no verse has: {dead[:8]}: the meaning spells the word otherwise (fix the key), or no longer has it (remove the entry)")

def unheard(confirmed, s):
    """The verses whose confirmed start (confirmed.json: {video: {verse: start or [start, end]}}) is not the published one."""
    at = lambda k: (s['tracks'][s['at'][k][0]]['yt'], s['at'][k][1]) if k in s['at'] else (None, 0)
    return [k for yt, m in confirmed.items() for k, v in m.items() if not k.endswith('.end')
            and not (at(k)[0] == yt and abs(at(k)[1] - (v[0] if isinstance(v, list) else v)) < .02)]

def check_work(lib, leaf, LANGS):
    path = leaf.get('path'); wp = os.path.join(lib, path or '', 'work.json')
    _need(path and os.path.exists(wp), f"shelf: {leaf['id']} → path {path!r} has no work.json")
    w = json.load(open(wp)); name = path
    _need(w.get('id') == leaf['work'], f"{name}: work.json id {w.get('id')!r} ≠ shelf work {leaf['work']!r}")
    items = w['items']; ids = [x['id'] for x in items]; ID = set(ids)
    # a chaupai is at most two lines, each ending in its danda: a line that ends without one was broken in two by a print or a page
    bad = [x['id'] for x in items if x['y'] == 'cau' and (len(x['v']) > 2 or any(l.rstrip()[-1:] not in ('।', '॥') for l in x['v']))]
    _need(not bad, f"{name}: a chaupai is one or two lines, each closed by its danda: {bad[:5]}")
    # an āratī's verse has no comma (its printed sources' commas are not kept: a pause within a line is a space, the owner)
    # a name's one spelling (tools/text/names.json): in the verses, titles, labels, the shelf entry and our meanings
    for N in NAMES['names']:
        if not any((path + '/').startswith(sh + '/') for sh in N['shelves']): continue
        texts = [l for x in items for l in x['v']] + [str(t) for t in _named(w)] + [str(w.get(k)) for k in ('title', 'by', 'from')] + [str(leaf.get(k)) for k in ('title', 'by', 'desc', 'intro')]
        texts += [str(v) for f in glob.glob(os.path.join(lib, path, 'meanings', 'hi-scriptures*.json')) for v in json.load(open(f, encoding='utf-8')).get('m', {}).values()]
        bad = sorted({v for t in texts for v in N['variants'] if v in t})
        _need(not bad, f"{name}: the name is {N['name']}, never {bad} (tools/text/names.json)")
        if N.get('en_variants'):
            en = [str(v) for f in glob.glob(os.path.join(lib, path, 'meanings', 'en-scriptures*.json')) for v in json.load(open(f, encoding='utf-8')).get('m', {}).values()]
            bad = sorted({v for t in en for v in N['en_variants'] if re.search(r'\b' + v + r'\b', t)})
            _need(not bad, f"{name}: our English meaning writes {N['en']}, never {bad} (tools/text/names.json)")
    # our English meanings write names in IAST, whose anusvāra is ṃ (Kaṃsa, hrīṃ); ṁ is the transliteration's ISO 15919
    # letter, and a word spelled with it is another word to the dictionary (tools/meanings/style.md §5); a work loaded by
    # part keeps its meanings in en-scriptures/<part>.json
    en = [(i, str(v)) for f in glob.glob(os.path.join(lib, path, 'meanings', 'en-scriptures*.json')) + glob.glob(os.path.join(lib, path, 'meanings', 'en-scriptures', '*.json')) for i, v in json.load(open(f, encoding='utf-8')).get('m', {}).items()]
    ours = en + [(i, str(v)) for f in glob.glob(os.path.join(lib, path, 'meanings', '*-scriptures*.json')) + glob.glob(os.path.join(lib, path, 'meanings', '*-scriptures', '*.json')) if '/en-scriptures' not in f for i, v in json.load(open(f, encoding='utf-8')).get('m', {}).items()]
    bad = [i for i, t in ours if DOUBT.search(t)]
    _need(not bad, f"{name}: our meaning keeps a doubt (\"reading uncertain\", \"(?)\"): settle it and record it in reconciliation.md: {bad[:5]}")
    seen_ = {f: open(f, encoding='utf-8').read() for d in ('commentary', 'meanings') for f in glob.glob(os.path.join(lib, path, d, '*-scriptures*.json')) + glob.glob(os.path.join(lib, path, d, '*-scriptures', '*.json'))}
    seen_['topics, labels'] = json.dumps({k: v for k, v in w.items() if k != 'items'}, ensure_ascii=False); seen_['shelf entry (desc, intro)'] = json.dumps(leaf, ensure_ascii=False)
    bad = [f'{os.path.relpath(f, lib) if os.sep in f else f}: {m.group(0)}' for f, t in seen_.items() for m in [DOUBT.search(t)] if m]
    _need(not bad, f"{name}: a doubt is left where the reader sees it (a commentary, a footnote, a topic, the introduction): settle it (reconciliation.md): {bad[:5]}")
    for g in glob.glob(os.path.join(lib, path, 'glossary.json')) + glob.glob(os.path.join(lib, path, 'glossary', '*.json')):
        bad = sorted({k for D in json.load(open(g, encoding='utf-8')).values() for k, v in D.items() if any(DOUBT.search(x) for x in _texts(v))})
        _need(not bad, f"{name}: {os.path.relpath(g, lib)} keeps a doubt in a sense: settle it (the work's reconciliation.md): {bad[:5]}")
    bad = [i for i, t in en if 'ṁ' in t]
    _need(not bad, f"{name}: our English meaning writes ṃ for the anusvāra, never ṁ: {bad[:5]}")
    bad = [i for i, t in en if re.search(r'\bOṃ\b', t)]   # the syllable is the English word Om; a lowercase IAST mantra keeps oṃ
    _need(not bad, f"{name}: our English meaning writes the syllable Om, never Oṃ: {bad[:5]}")
    if not path.startswith('sikhism/'):   # one dress for common nouns and varṇas (style.md §5); in Gurbani the Siddhas are the yogis so called
        com = en + [(i, str(v)) for f in glob.glob(os.path.join(lib, path, 'commentary', 'en-scriptures*.json')) + glob.glob(os.path.join(lib, path, 'commentary', 'en-scriptures', '*.json')) for i, v in json.load(open(f, encoding='utf-8')).get('m', {}).items()]
        bad = [i for i, t in com if CLASSES.search(t) or VARNAS.search(t)]
        _need(not bad, f"{name}: our English writes classes of beings in lower case (gaṇas, asuras, nāgas) and the varṇas Brahmin, Kṣatriya, Vaiśya, Śūdra (tools/meanings/style.md §5): {bad[:5]}")
    check_counts(leaf, w)
    RULES = settings.rules(settings.shelf_of(path))
    if RULES.get('verse_has_no_comma'):
        bad = [x['id'] for x in items if any(',' in l for l in x['v'])]
        _need(not bad, f"{name}: an āratī's verse has no comma (a pause is a space): {bad[:5]}")
    own = w.get('title') or {}   # the shelf's title is in Punjabi too; the work's own file where the work itself is (Gurbani)
    _need('title' not in leaf or {k: v for k, v in leaf['title'].items() if k != 'pa' or 'pa' in own} == own, f"{name}: the shelf title {leaf.get('title')} ≠ work.json title {w.get('title')}")
    # English titles and labels are in plain, common Indian English (Shri Ram, Sundarkand, Hanuman Chalisa); the marks of IAST
    # belong in the transliteration and the meanings (docs/PLAYBOOK.md)
    MARK = re.compile('[À-ÖØ-öø-ɏḀ-ỿ]')
    labels = [w.get(k) for k in ('title', 'by', 'from', 'edition')] + [leaf.get(k) for k in ('title', 'desc', 'by', 'edition')] + [w['partitions'][0].get('name')] + w['partitions'][0]['list'] \
        + [x for t in (w.get('types') or {}).values() for x in (t.get('name'), t.get('short'))]
    bad = sorted({l['en'] for l in labels if isinstance(l, dict) and isinstance(l.get('en'), str) and MARK.search(l['en'])})
    _need(not bad, f"{name}: English titles and labels are in plain spelling (Shri Ram, Sundarkand), not IAST: {bad[:5]}")
    # titles, section names and the names of a work's other classifications too (the owner: simple English, not accented,
    # in the whole app; a Gurbani title quoting a line is in plain letters, tools/text/standard.py → plain)
    bad = [t['en'] for t in _named(w) if MARK.search(t.get('en', ''))] + [v['en'] for v in (w.get('sections') or {}).values() if isinstance(v, dict) and MARK.search(v.get('en', ''))] \
        + [x['en'] for v in w['partitions'] if v['kind'] == 'grouping' for g in v.get('groups', []) for x in [v.get('name') or {}, g] + g.get('list', []) if MARK.search(x.get('en', ''))]
    _need(not bad, f"{name}: topics, verse titles, section names and group names in English are in plain spelling, not IAST: {bad[:3]}")
    # an āratī is titled by its opening words (docs/PLAYBOOK.md §6), unless it is known by a name of its own ("named": true, e.g. Dhūpa Āratī)
    if RULES.get('titled_by_opening_words') and not w.get('named'):
        fold = lambda s: re.sub(r'[\s\-–,।॥.;:!?\'"‘’“”()]', '', s)
        _need(fold(''.join(items[0]['v'])).startswith(fold(w['title']['hi'])),
              f"{name}: an āratī's title is its opening words: {w['title']['hi']!r} is not how {items[0]['v'][0]!r} begins (a name of its own: \"named\": true in work.json)")
    _need(w.get('lang') in LANGS, f"{name}: work.json lang {w.get('lang')!r} is not in glossary/languages.json")
    bad = sorted({x['l'] for x in items if 'l' in x} - set(LANGS)); _need(not bad, f"{name}: verse languages {bad} are not in glossary/languages.json")
    # a verse is written in its language's script (glossary/languages.json → script): a Gurmukhi line catalogued as Hindi, or a
    # Devanagari verse as Punjabi, would be looked up in the wrong dictionary and named wrongly in the word sheet (। ॥ are shared)
    bad = [x['id'] for x in items if x.get('l', w.get('lang')) in LANGS and any(re.search(r, ' '.join(x.get('v', []))) for k, r in SCRIPT.items() if k != LANGS[x.get('l', w['lang'])]['script'])]
    _need(not bad, f"{name}: verses not in their language's script (glossary/languages.json → script; set the verse's @lang): {bad[:5]}")
    # a bracket or quotation mark that opens in a verse closes in it: one that never closes is a slip of the source copy (docs/PLAYBOOK.md §2)
    bad = [x['id'] for x in items if any(' '.join(x.get('v', [])).count(a) != ' '.join(x.get('v', [])).count(b) for a, b in ('()', '[]', '‘’', '“”'))]
    _need(not bad, f"{name}: a bracket or quotation mark that does not close in its verse (a slip of the source: correct it in the generator): {bad[:5]}")
    # "load": "parts": the meanings and the work's own senses come one file per part (the app fetches a part when it opens it)
    _need(w.get('load') in (None, 'parts'), f"{name}: load must be \"parts\" or absent")
    bypart = w.get('load') == 'parts'; NP = len(w['partitions'][0]['list'])
    wg, gd = os.path.join(lib, path, 'glossary.json'), os.path.join(lib, path, 'glossary')
    gfiles = sorted(glob.glob(os.path.join(gd, '*.json')))
    if bypart:
        _need(not os.path.exists(wg), f"{name}: a work loaded by part keeps its own senses in glossary/<part>.json, not glossary.json")
        _need(not gfiles or [os.path.basename(f) for f in gfiles] == sorted(f'{k}.json' for k in range(NP)), f"{name}/glossary/: needs one file per part, 0.json … {NP - 1}.json")
    else: _need(not gfiles, f"{name}/glossary/: only a work with \"load\": \"parts\" has its own senses by part")
    for f in ([wg] if os.path.exists(wg) else []) + gfiles:
        for lg, words in json.load(open(f)).items():
            _need(lg in LANGS, f"{os.path.relpath(f, lib)}: unknown language {lg!r}")
            for k, v in words.items(): _need(_says(v) and jsonio.numbered(v) == v, f"{os.path.relpath(f, lib)}: {lg}:{k} needs hi/en, its several meanings numbered (tools/jsonio.py dump_glossary)")
    # "sections": a label for each section id ({hi, en}: सर्ग १ / Sarga 1), shown in the footer, the section picker and the home list
    SEC = w.get('sections')
    if SEC is not None:
        _need(isinstance(SEC, dict) and all(_bi(v) for v in SEC.values()), f"{name}: sections maps a section id to its label {{hi, en}}")
        bad = sorted(set(SEC) - {x['s'] for x in items}); _need(not bad, f"{name}: sections names sections no verse has: {bad[:5]}")
    _need(len(ID) == len(ids), f"{name}: item ids are not unique")
    raw = open(wp, encoding='utf-8').read(); _need(raw == unicodedata.normalize('NFC', raw), f"{name}: work.json is not in Unicode NFC (export it through the standard)")
    bad = cite.check(w); _need(not bad, f"{name}: verse numbers (work.json → cite, tools/text/cite.py): " + '; '.join(bad[:5]))
    # a verse's number never goes back within one section (PLAYBOOK §3): a verse said from another text is taken
    # without its number there (the Nārāyaṇa Sūkta's opening, the Puruṣa Sūkta's mantra 17)
    last = {}
    for x in items:
        if x['c'].isdigit():
            k = (x['p'], x['s'], x['y']); _need(int(x['c']) >= last.get(k, 0), f"{name}: {x['id']}: its number {x['c']} comes after {last.get(k)} in one section (a verse said from another text: take it unnumbered, tools/works/README.md)"); last[k] = int(x['c'])
    # the writing standard (tools/text/standard.py, PLAYBOOK §3): every verse and transliteration is what it makes
    std = standard.apply(json.loads(json.dumps(items)), w['lang'], standard.yajur(path))
    bad = [a['id'] for a, b in zip(items, std) if a['v'] != b['v'] or a.get('t') != b.get('t')]
    _need(not bad, f"{name}: {len(bad)} items are not written by the standard (export through jsonio.dump_library): {bad[:5]}")
    # every letter and mark of a transliteration is Latin and in its font (tools/fonts/gentium-tr.chars): an Indic sign
    # left in it is a letter the transliteration could not read, and a mark the font lacks is drawn apart from its vowel
    bad = sorted({ch for x in items for ch in ''.join(x.get('t') or []) if ch not in TR_CHARS and ch != '॥'})
    _need(not bad, f"{name}: transliterations use characters the transliteration's font lacks or that are not Latin: {' '.join(f'{c} U+{ord(c):04X}' for c in bad[:8])} (an Indic letter: fix tools/text/standard.py; a new mark: run tools/fonts/subset_gentium.py)")
    # a broken letter: two vowel signs on one Devanagari letter, or a nukta on a letter that takes none (a slip of the source)
    bad = [x['id'] for x in items if any(BROKEN.search(l) for l in x.get('v', []))] + [t['id'] for t in _named(w) if BROKEN.search(t.get('hi', ''))]
    _need(not bad, f"{name}: verses, topics or verse titles with a broken letter (two vowel signs on one letter, or a nukta that no letter takes): {bad[:5]}")
    for f in [wp] + glob.glob(os.path.join(lib, path, 'meanings', '**', '*.json'), recursive=True):
        _need('।।' not in open(f, encoding='utf-8').read(), f"{os.path.relpath(f, lib)}: two daṇḍas ।। where the standard writes ॥")
    for x in items:
        _need(isinstance(x.get('v'), list) and x['v'], f"{name}: item {x['id']} has no verse lines")
        _need(0 <= x['p'] < len(w['partitions'][0]['list']), f"{name}: item {x['id']} part {x['p']} out of range")
    for k, t in (w.get('types') or {}).items():
        _need(re.fullmatch(r'[a-z0-9_]+', k) and _bi(t.get('name')) and (_bi(t['short']) if 'short' in t else True), f"{name}: type {k!r} needs name {{hi, en}} (and a bilingual short if given)")
    for t in _named(w): _need(t['id'] in ID and _bi({'hi': t['hi'], 'en': t['en']}), f"{name}: topic {t} is invalid")
    tp = [ids.index(t['id']) for t in w.get('topics', []) if t['id'] in ID]   # the topics as the work lists them
    _need(tp == sorted(set(tp)), f"{name}: topics must be in reading order, one per verse at most")
    for p in (p for p in w['partitions'] if p['kind'] == 'plan'):
        _need(len(p['end']) == p['n'], f"{name}: plan {p['id']} has {len(p['end'])} ends for {p['n']} days")
        pos = [ids.index(e) if e in ID else -1 for e in p['end']]
        _need(min(pos) >= 0 and pos == sorted(pos), f"{name}: plan {p['id']} ends are missing or out of order")
        # the plan's own word for a day (विश्राम / Vishram, दिन / Day): the app names every day by it, never by another work's
        _need(_bi(p.get('unit')) and _bi(p.get('name')) and _bi(p.get('long')), f"{name}: plan {p['id']} needs name, long and unit {{hi, en}}")
        # before / after: pages read before the first day and after the reading (pūrvāṅga / uttarāṅga)
        pages = ({'vidhi'} if (w.get('vidhi') or {}).get('hi') else set()) | ({'aarti'} if (w.get('vidhi') or {}).get('aarti') else set()) | ({'visarjan'} if (w.get('vidhi') or {}).get('visarjan') else set())
        vs = (w.get('vidhi') or {}).get('visarjan')
        if vs: _need(_bi(vs.get('title')) and _bi(vs.get('when')) and all(len(x.get('v', [])) >= 1 and x.get('hi') and x.get('en') for x in vs.get('verses', [])) and vs.get('verses'), f"{name}: vidhi.visarjan needs title, when and verses [{{v, hi, en}}]")
        if vs:   # every word of the visarjan has its own meaning in context (vidhi.visarjan.g)
            ws = {x for v in vs['verses'] for l in v['v'] for x in re.findall(r'[\u0900-\u0963\u0971-\u097f]+', l)}
            _need(not (ws - set(vs.get('g') or {})), f"{name}: vidhi.visarjan.g lacks {sorted(ws - set(vs.get('g') or {}))[:8]}")
        # vidhi.open {page: work id}: a page that is a work of its own (the Mānas's āratī, with its recording) opens that work
        for pg, wid in ((w.get('vidhi') or {}).get('open') or {}).items():
            _need(pg in pages and os.path.isfile(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools', 'works', wid, 'work.json')), f"{name}: vidhi.open {pg} → {wid}: not a page of the work, or no such work")
        for k in ('before', 'after'):
            _need(all(x in pages for x in p.get(k, [])), f"{name}: plan {p['id']} {k} {p.get(k)} names a page the work lacks (has {sorted(pages)})")
            _need(all(x == 'visarjan' or _bi(((w.get('vidhi') or {}).get('titles') or {}).get(x)) for x in p.get(k, [])), f"{name}: plan {p['id']} {k}: every page needs its title in vidhi.titles {{hi, en}}")
    # groupings: other classifications of the work beside its parts (docs/LIBRARY.md §2): named groups of verses (the Granth's
    # writers), each group's verses in reading order and no verse in two groups; or one verse per numbered page (its Angs)
    IX = {x: n for n, x in enumerate(ids)}; vids = set()
    for v in (v for v in w['partitions'] if v['kind'] == 'grouping'):
        _need(re.fullmatch(r'[a-z]+', v.get('id', '')) and v['id'] != 'k' and v['id'] not in {p['id'] for p in w['partitions'] if p['kind'] == 'plan'} and v['id'] not in vids and _bi(v.get('name')), f"{name}: view {v.get('id')!r} needs a new lowercase id and name {{hi, en}}")
        vids.add(v['id'])
        _need(('groups' in v) != ('at' in v), f"{name}: partition {v["id"]} has either groups or at")
        if 'groups' in v:
            seen = set()
            for g in v['groups']:
                _need(_bi(g) and g.get('list'), f"{name}: partition {v["id"]}: a group needs hi, en and a list")
                for m in g['list']:
                    _need(re.fullmatch(r'[a-z0-9-]+', m.get('id', '')) and _bi(m) and m.get('items'), f"{name}: partition {v["id"]}: {m.get('id')!r} needs an id, hi, en and items")
                    pos = [IX.get(x, -1) for x in m['items']]
                    _need(min(pos) >= 0 and pos == sorted(set(pos)), f"{name}: partition {v["id"]}: {m['id']}'s verses are missing or out of order")
                    _need(not seen & set(m['items']), f"{name}: partition {v["id"]}: {sorted(seen & set(m['items']))[:3]} in two groups"); seen |= set(m['items'])
        else:
            pos = [IX.get(x, -1) for x in v['at']]
            _need(min(pos) >= 0 and pos == sorted(pos), f"{name}: partition {v["id"]}: its pages' verses are missing or out of order")
            if 'line' in v:   # the line each page begins with, within its verse: in the verse, and later on a page that shares it
                VL = {x['id']: len(x['v']) for x in w['items']}
                _need(len(v['line']) == len(v['at']) and all(isinstance(k, int) and 0 <= k < VL[x] for x, k in zip(v['at'], v['line'])), f"{name}: partition {v["id"]}: a page's line is not a line of its verse")
                _need(all(not (a == b and k2 <= k1) for a, b, k1, k2 in zip(v['at'], v['at'][1:], v['line'], v['line'][1:])), f"{name}: partition {v["id"]}: two pages begin at the same line or out of order")
    # sources
    # meaning languages: those with a "meaning" block in glossary/languages.json (hi, en, pa);
    # hi, en and au are always listed, another only when the work has one
    ML = sorted((k for k, L in LANGS.items() if L.get('meaning')), key=lambda k: (LANGS[k]['meaning'].get('order', 100), k))
    src = {k: [] for k in ML}; src.setdefault('hi', []); src.setdefault('en', []); src['au'] = []; src['cm'] = []
    PART = {i['id']: i['p'] for i in items}
    # meanings/<id>.json and commentary/<id>.json: one format (a commentary may be in any language; the reader picks one, or none)
    for KIND in ('meanings', 'commentary'):
        CM = KIND == 'commentary'
        heads = sorted(glob.glob(os.path.join(lib, path, KIND, '*.json')))
        stray = sorted(set(os.path.basename(d.rstrip(os.sep)) for d in glob.glob(os.path.join(lib, path, KIND, '*', ''))) - {os.path.basename(f)[:-5] for f in heads})
        _need(not stray, f"{name}/{KIND}/: part folders without their source's header: {stray}")
        for f in heads:
            s = json.load(open(f)); sid = os.path.basename(f)[:-5]; where = f"{name}/{KIND}/{sid}.json"
            _need(s.get('id') == sid, f"{where}: id {s.get('id')!r} must equal the file name")
            pd = f[:-5]
            if bypart:   # the header: the source's fields, "load": "parts" and an empty "m"; then a file per part holding only that part's verses
                _need(s.get('load') == 'parts' and s.get('m') == {} and 'p' not in s, f"{where}: a source of a work loaded by part is a header: \"load\": \"parts\", \"m\": {{}}")
                for k in range(NP):
                    pf = os.path.join(pd, f'{k}.json'); _need(os.path.exists(pf), f"{where}: no part file {KIND}/{sid}/{k}.json")
                    x = json.load(open(pf, encoding='utf-8')); pw = f"{name}/{KIND}/{sid}/{k}.json"
                    _need(all(x.get(a) == s.get(a) for a in ('id', 'lang', 'order', 'title')) and x.get('part') == k, f"{pw}: needs the header's id, lang, order and title, and \"part\": {k}")
                    bad = [i for i in list(x.get('m', {})) + list(x.get('p', {})) if PART.get(i, k) != k]; _need(not bad, f"{pw}: verses of another part: {bad[:3]}")
                _need(sorted(os.listdir(pd)) == sorted(f'{k}.json' for k in range(NP)), f"{name}/{KIND}/{sid}/: only 0.json … {NP - 1}.json")
                s = jsonio.read_meanings(f)
            else: _need('load' not in s and not os.path.isdir(pd), f"{where}: only a work with \"load\": \"parts\" has its meanings by part")
            _need(s.get('lang') in (LANGS if CM else ML), f"{where}: lang must be " + ("a language of glossary/languages.json" if CM else f"a meaning language of glossary/languages.json ({', '.join(ML)})"))
            _need(_bi(s.get('title')), f"{where}: needs title {{hi, en}}")
            if not CM and not sid.endswith('-scriptures'):   # a copied meaning is named one way: "<who> — <language> meaning" (one word for one thing: never "translation")
                LN = LANGS[s['lang']]['meaning']['name']
                _need(re.fullmatch(rf'.+ — {LN["en"]} meaning( \(.+\))?', s['title']['en']) and re.fullmatch(rf'.+ — {LN["hi"]} (अर्थ|भावार्थ)( \(.+\))?', s['title']['hi']),
                      f"{where}: a copied meaning's title is \"<who> — {LN['en']} meaning\" / \"<who> — {LN['hi']} अर्थ\", got {s['title']}")
            bad = [k for k in s['m'] if k not in ID]; _need(not bad, f"{where}: {len(bad)} unknown item ids, e.g. {bad[:3]}")
            for k, e in s['m'].items(): _need(isinstance(e, list) and e and isinstance(e[0], str), f"{where}: {k} must be [text, footnotes?]")
            # line by line: "p" gives a verse's meaning one piece per verse line, shown under its line;
            # "" where a line has no meaning of its own. The joined text in "m" stays (search, copy, a reader's correction).
            NL = {x['id']: len(x['v']) for x in items}
            for k, ps in (s.get('p') or {}).items():
                _need(k in s['m'], f"{where}: p.{k} has no meaning in m")
                _need(isinstance(ps, list) and len(ps) == NL.get(k, -1) and all(isinstance(x, str) for x in ps) and any(x.strip() for x in ps),
                      f"{where}: p.{k} must give one piece (or \"\") per verse line ({NL.get(k, '?')} lines)")
            # footnotes: shown under the meaning they belong to; the app shows its Footnotes switch only for a work with some,
            # and its "Meaning per line" switch only for a work with a meaning given line by line ("lines")
            e = {'id': sid, 'file': KIND + '/' + sid, 'title': s['title'], 'order': s.get('order', 100), **({'footnotes': True} if any(len(x) > 1 and x[1] for x in s['m'].values()) else {}), **({'lines': True} if s.get('p') and not CM else {})}
            if CM: src['cm'].append({**e, 'lang': s['lang']})
            else: src[s['lang']].append(e)
    for f in sorted(glob.glob(os.path.join(lib, path, 'audio', '*.json'))):
        s = json.load(open(f)); sid = os.path.basename(f)[:-5]; where = f"{name}/audio/{sid}.json"
        _need(s.get('id') == sid, f"{where}: id {s.get('id')!r} must equal the file name")
        _need(s.get('type') == 'youtube', f"{where}: type must be youtube")
        _need(_bi(s.get('title')), f"{where}: needs title {{hi, en}}")
        T = s['tracks']
        for t in T: _need(re.fullmatch(r'[\w-]{11}', t['yt']) and t['first'] in ID and t['last'] in ID and t['dur'] > 0 and 0 <= t.get('start', 0) < t.get('end', t['dur']) <= t['dur'], f"{where}: bad track {t}")
        lo, hi = lambda t: T[t].get('start', 0), lambda t: T[t].get('end', T[t]['dur'])   # a track's own stretch of its video ("start" / "end": a song in a jukebox)
        for k, v in s['at'].items(): _need(k in ID and len(v) in (2, 3) and 0 <= v[0] < len(T) and lo(v[0]) <= v[1] <= hi(v[0]) and (len(v) == 2 or v[1] < v[2] <= hi(v[0]) + 1), f"{where}: bad timing {k}: {v}")   # [track, start, end?]
        POS = {x: k for k, x in enumerate(ids)}
        out = [k for k, v in s['at'].items() if k in POS and not POS[T[v[0]]['first']] <= POS[k] <= POS[T[v[0]]['last']]]
        _need(not out, f"{where}: verses timed outside their recording's first..last (the player would loop on them): {out[:5]}")
        _need(all(k in s['at'] for k in s.get('to_hear', [])), f"{where}: to_hear lists verses without a time")
        _need(all(k in s['at'] for k in s.get('filled', [])), f"{where}: filled lists verses without a time")
        # the owner's times are published exactly as sent (tools/audio/METHOD.md: his times always win)
        cf = os.path.join(WORKS, w['id'], 'audio', sid, 'confirmed.json')
        if os.path.exists(cf):
            bad = unheard(json.load(open(cf)), s); _need(not bad, f"{where}: {len(bad)} starts the owner confirmed are not published as he sent them: {bad[:4]}")
        if s.get('status') == 'hidden': continue   # kept in the library, not offered to the reader (source.json "status": "hidden")
        src['au'].append({'id': sid, 'file': 'audio/' + sid, 'title': s['title'], 'order': s.get('order', 100), 'status': s.get('status', 'published')})
    for k in src:
        src[k].sort(key=lambda x: (x['order'], x['id']))
        for x in src[k]: del x['order']
    src = {k: v for k, v in src.items() if v or k in ('hi', 'en', 'au')}
    # the meaning and recording names in Sources are labels too: plain spelling
    marked = sorted({x['title']['en'] for lst in src.values() for x in lst if isinstance(x.get('title'), dict) and re.search('[\u0100-\u024f\u1e00-\u1eff]', x['title'].get('en') or '')})
    _need(not marked, f"{name}: source names are in plain spelling, not IAST: {marked[:3]}")
    has_s = os.path.exists(os.path.join(lib, path, 'senses.json')) or os.path.isdir(os.path.join(lib, path, 'senses'))   # and its marks (senses.json) the same way
    has_g = os.path.exists(wg) or bool(gfiles)   # the app fetches <work>/glossary.json (or glossary/<part>.json) only when the work says it has one
    if w.get('sources') != src or bool(w.get('glossary')) != has_g or bool(w.get('senses')) != has_s:
        w['sources'] = src
        if has_g: w['glossary'] = True
        else: w.pop('glossary', None)
        if has_s: w['senses'] = True
        else: w.pop('senses', None)
        json.dump(w, open(wp, 'w'), ensure_ascii=False, separators=(',', ':'))
    return w['id'], {k: [x['id'] for x in v] for k, v in src.items()}

WORKS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'works')
FOLDER_FILES = ['work.json', 'text.txt', 'README.md', 'reconciliation.md']   # every work's folder (tools/works/README.md)

def check_folders():
    """Every work folder in tools/works has the files every work has, and its manifest names it. Returns {id: path}."""
    out = {}
    for d in sorted(os.listdir(WORKS)):
        f = os.path.join(WORKS, d)
        if not os.path.isfile(os.path.join(f, 'work.json')): continue
        miss = [x for x in FOLDER_FILES if not os.path.isfile(os.path.join(f, x))]
        _need(not miss, f"tools/works/{d}/: missing {miss}")
        m = json.load(open(os.path.join(f, 'work.json'), encoding='utf-8'))
        _need(m.get('id') == d and m.get('path'), f"tools/works/{d}/work.json: needs id {d!r} and the work's path")
        rd = open(os.path.join(f, 'README.md'), encoding='utf-8').read()
        _need(re.search(r'^## Structure$', rd, re.M) and '**Hierarchy:**' in rd and '**Numbering:**' in rd,
              f"tools/works/{d}/README.md: needs a '## Structure' section with its **Hierarchy:** (part › section › verse) and **Numbering:** (how a verse is cited)")
        # what a README says of the work's state is what its data is: partial word meanings only where they are partial
        _need(('`"words": "partial"`' in rd) == (m.get('words') == 'partial'), f"tools/works/{d}/README.md: says `\"words\": \"partial\"` exactly when work.json does")
        # a start set by hand is checked in 5-s windows and its evidence written down (docs/PLAYBOOK.md §8): every verse of a
        # recording's repair.json is named, by its id, in the repair.md beside it
        for fx in glob.glob(os.path.join(f, 'audio', '*', 'repair.json')):
            md = os.path.join(os.path.dirname(fx), 'repair.md'); ev = open(md, encoding='utf-8').read() if os.path.exists(md) else ''
            bad = sorted({i for v in json.load(open(fx, encoding='utf-8')).values() if isinstance(v, dict) for i in v if not re.search(r'(?<![\w.])' + re.escape(i) + r'(?![\w])', ev)})
            _need(not bad, f"{os.path.relpath(fx, WORKS)}: hand starts without their evidence in repair.md (name each verse by its id beside the windows it was read from): {bad[:6]}")
        # a recording's settings are the ones tools/settings/schema.json declares, each choice one of its values (a status of the glossary's five)
        for fs in sorted(glob.glob(os.path.join(f, 'audio', '*', 'source.json'))): _recording(json.load(open(fs, encoding='utf-8')), os.path.relpath(fs, os.path.dirname(WORKS)))
        out[d] = m['path']
    return out

# The owner's decisions on the shelf (docs/PLAYBOOK.md §6), held here so a new work keeps them:
# - the genres in the tradition's own order (Śruti, Smṛti, later works, songs of worship);
# - a deity named with its salutation, the same on its shelf, as an aarti's or chalisa's subject (`by`) and in "The aarti of …";
# - a Stotra on its author's shelf (its `by` is the shelf's title);
# - a Chalisa titled "Shri <name> Chalisa", in separate words in both languages;
# - prasangs (topicWord) only in a story work: the Itihasa and the Puranas.
GENRES = settings.LIBRARY['genres']
DEITIES = json.load(open(os.path.join(os.path.dirname(settings.__file__), 'deities.json'), encoding='utf-8'))['deities']   # each deity's name with its salutation, once for every shelf
SAL_EN = re.compile(r'^(Shri |Bhagwan |Baba |Guru )|( Mata| Devi| Dev| Devta| Baba| Ji| Sarkar)( \(.+\))?$|^Rani Sati \(Dadi Ji\)$')
SAL_HI = re.compile(r'^(श्री |भगवान |बाबा |गुरु )|( माता| देवी|देव| देवता| बाबा|बाबा|जी| सरकार)( \(.+\))?$|^राणी सती \(दादीजी\)$')
# The Gurbani shelf (docs/PLAYBOOK.md §6, "The Gurbani shelf"): Sri Guru Granth Sahib and the banis of several Gurus first,
# each a card of one under its writers, then a shelf per Guru, in the Gurus' order, named "Guru <name> Ji" / "गुरु <नाम> जी";
# a bani on a Guru's shelf is by that Guru, the banis in the Granth's order; every bani of the Granth names the Angs it spans,
# as the Granth's Ang partition gives them for its first and last lines ("Sri Guru Granth Sahib, Ang 917–922").
def check_gurbani(g, GURUS):   # GURUS: the Gurus' ids in their order (the shelf's rule set, tools/settings/shelves/)
    lib = os.path.join(os.path.dirname(os.path.dirname(WORKS)), 'library')
    kids = g['children']; works = [c for c in kids if c.get('work')]
    _need(kids[:len(works)] == works and works and works[0]['work'] == 'guru-granth-sahib', f"shelf: gurbani: Sri Guru Granth Sahib first, then the banis of several Gurus, then the Gurus' shelves: {[c['id'] for c in kids]}")
    shelves = [c['id'] for c in kids[len(works):]]
    _need(set(shelves) <= set(GURUS) and shelves == [x for x in GURUS if x in shelves], f"shelf: gurbani: one shelf per Guru, in the Gurus' order {GURUS}: {shelves}")
    G = json.load(open(os.path.join(lib, works[0]['path'], 'work.json'), encoding='utf-8')); ID = {x['id']: i for i, x in enumerate(G['items'])}
    V = next(v for v in G['partitions'] if v['id'] == 'ang'); AT = [ID[i] for i in V['at']]
    WRITER = {m['id']: m for v in G['partitions'] if v['id'] == 'writer' for grp in v['groups'] for m in grp['list']}
    dev = lambda n: str(n).translate(str.maketrans('0123456789', '०१२३४५६७८९'))
    def angs(w):   # the Angs of a bani's first and last lines, from the Granth's Ang partition
        it = json.load(open(os.path.join(lib, w['path'], 'work.json'), encoding='utf-8'))['items']
        _need(all(x['id'] in ID for x in it), f"tools/works/{w['work']}: a bani of the Gurbani shelf is Sri Guru Granth Sahib's, taken from it by id: {[x['id'] for x in it if x['id'] not in ID][:3]}")
        a, b = ID[it[0]['id']], ID[it[-1]['id']]
        return (max(k for k in range(len(AT)) if AT[k] < a or (AT[k] == a and V['line'][k] == 0)) + 1, max(k for k in range(len(AT)) if AT[k] <= b) + 1)
    def credits(M, wid):
        ed = M.get('edition') or {}
        _need('Shabad OS' in ed.get('en', '') and 'Shabad OS' in ed.get('pa', '') and 'शबद ओएस' in ed.get('hi', ''), f"tools/works/{wid}/work.json: the edition credits Shabad OS in each language, as its licence asks (docs/playbook/6-library.md): {ed}")
    credits(json.load(open(os.path.join(WORKS, 'guru-granth-sahib', 'work.json'), encoding='utf-8')), 'guru-granth-sahib')
    def bani(w, by=None):
        M = json.load(open(os.path.join(WORKS, w['work'], 'work.json'), encoding='utf-8'))
        _need(not os.path.isdir(os.path.join(WORKS, w['work'], 'meanings', 'hi')), f"tools/works/{w['work']}/meanings/hi: Gurbani's meanings are Punjabi and English, no Hindi (the owner; docs/PLAYBOOK.md §4)")
        if by: _need({k: M['by'].get(k) for k in by} == by, f"tools/works/{w['work']}/work.json: a bani on a Guru's shelf is by that Guru ({by['en']!r}), not {M['by'].get('en')!r}")
        else: _need(', ' in M['by']['en'], f"tools/works/{w['work']}/work.json: a bani beside Sri Guru Granth Sahib is one of several Gurus, its by naming them; one Guru's bani goes on his shelf ({M['by']['en']!r})")
        # Shabad OS's licence asks for its credit: a bani taken from the Granth has the Granth's text, which is its database's
        if '[take guru-granth-sahib ' in open(os.path.join(WORKS, w['work'], 'text.txt'), encoding='utf-8').read(): credits(M, w['work'])
        a, b = angs(w); r = (a, b) if a != b else (a,)
        want = {'hi': 'श्री गुरु ग्रन्थ साहिब, अंग ' + '–'.join(map(dev, r)), 'en': 'Sri Guru Granth Sahib, Ang ' + '–'.join(map(str, r))}
        _need({k: (M.get('from') or {}).get(k) for k in ('hi', 'en')} == want, f"tools/works/{w['work']}/work.json: from names the Angs its verses span, {want['en']!r}, not {(M.get('from') or {}).get('en')!r}")
        return a
    # a bani takes every recording of the Granth that sings any of its verses (docs/playbook/8-audio.md)
    AUD = {os.path.basename(f)[:-5]: set(json.load(open(f, encoding='utf-8'))['at']) for f in glob.glob(os.path.join(lib, works[0]['path'], 'audio', '*.json'))}
    for w in works[1:] + [x for c in kids[len(works):] for x in c['children']]:
        mine = {x['id'] for x in json.load(open(os.path.join(lib, w['path'], 'work.json'), encoding='utf-8'))['items']}
        gone = [s for s, at in sorted(AUD.items()) if at & mine and not os.path.exists(os.path.join(WORKS, w['work'], 'audio', s, 'source.json'))]
        _need(not gone, f"tools/works/{w['work']}/audio/: the Granth's recordings {gone} sing its verses, and it does not take them (source.json: \"take\": \"guru-granth-sahib\")")
    for w in works[1:]: bani(w)
    for c in kids[len(works):]:
        _need(re.fullmatch(r'Guru \S.* Ji', c['title']['en']) and re.fullmatch(r'गुरु \S.* जी', c['title']['hi']), f"shelf: gurbani/{c['id']}: a Guru is named “Guru <name> Ji” / “गुरु <नाम> जी”, not {c['title']['en']!r} / {c['title']['hi']!r}")
        # one name for one Guru: his shelf is named as the Granth's Writer list names him
        named = WRITER.get(c['id']); _need(named and {k: c['title'][k] for k in ('hi', 'en')} == {k: named[k] for k in ('hi', 'en')}, f"shelf: gurbani/{c['id']}: the shelf is named as the Granth's Writer list names this Guru ({named and named['en']!r} / {named and named['hi']!r}), not {c['title']['en']!r} / {c['title']['hi']!r}")
        first = [bani(w, c['title']) for w in c['children']]
        _need(first == sorted(first), f"shelf: gurbani/{c['id']}: a Guru's banis go in the Granth's order: {[w['work'] for w in c['children']]}")

COUNTED = {'mantra': 'mantra', 'shloka': 'shloka', 'pauri': 'pauri', 'shabad': 'shabad', 'name': 'nama', 'chaupai': 'cau', 'doha': 'do'}   # a count's word in a work's line -> the type it counts
COUNTS_AS_SAID = {   # a number the tradition says, or a part of the work that the line names apart: read by hand
    'purusha-suktam': 18, 'narayana-suktam': 14, 'durga-saptashati': 700}
def check_counts(leaf, w):
    """A work's own line of counts ("15 mantras", "23,701 shlokas") against its verses."""
    for n, k in re.findall(r'(\d[\d,]*) (\w+?)s?\b', (leaf.get('desc') or {}).get('en', '')):
        t = COUNTED.get(k.lower()); n = int(n.replace(',', ''))
        if not t or COUNTS_AS_SAID.get(leaf['work']) == n: continue
        mine = [x for x in w['items'] if x['y'] == t]; numbered = {(x['s'], re.sub(r'\D', '', x.get('n') or x['id'].split('.')[-1])) for x in mine}; ones = {re.sub(r'\D', '', x.get('n') or x['id'].split('.')[-1]) for x in mine}
        _need(n in (len(mine), len(numbered), len(ones)), f"shelf: {leaf['work']}: its line says {n:,} {k}s, and it has {len(mine):,} (desc in library/index.json)")
def check_classes(shelf):
    def leaves(n):
        if n.get('work'): yield n
        for c in n.get('children', []): yield from leaves(c)
    for t in shelf:   # each tradition by the rules its shelves follow (tools/settings/shelves/): none is named here
        for w in leaves(t):
            ow = settings.rules(settings.shelf_of(w['path'])).get('opens_with')
            if ow: _need(w.get('salute') == ow, f"shelf: {w['work']}: every work of this shelf opens with {ow} (salute; docs/PLAYBOOK.md §6, the greeting), not {w.get('salute')!r}")
        for g in t['children']:
            sh = t['id'] + '/' + g['id']
            if settings.rules(sh).get('gurus_shelf_order'): check_gurbani(g, settings.rule_set(sh)['gurus'])
        if t['id'] in GENRES: check_genres(t, GENRES[t['id']])

def check_genres(trad, GENRES):
    """A tradition whose genres have an order (tools/settings/common.json → library.genres): the order, and each genre by its shelf's rules."""
    TR = trad['id']
    ids = [g['id'] for g in trad['children']]
    _need(ids == [g for g in GENRES if g in ids] and set(ids) <= set(GENRES), f"shelf: the genres go in the tradition's order {GENRES} (docs/PLAYBOOK.md §6); a new genre is the owner's decision, added there and here: {ids}")
    G = {g['id']: g for g in trad['children']}
    def works_of(n):
        if n.get('work'): yield n
        for c in n.get('children', []): yield from works_of(c)
    def wj(leaf): return json.load(open(os.path.join(WORKS, leaf['work'], 'work.json'), encoding='utf-8'))
    for gid in ids:
        R = settings.rules(TR + '/' + gid); EX = settings.rule_set(TR + '/' + gid).get('named_without_salutation', {})
        for d in (G[gid].get('children', []) if R.get('deity_named_with_salutation') else []):
            if d.get('work'): continue
            t = d['title']
            _need(t == DEITIES.get(d['id']), f"shelf: {gid}/{d['id']}: a deity has one name with its salutation on every shelf, that of tools/settings/deities.json ({DEITIES.get(d['id'])}), not {t}")
            _need(SAL_EN.search(t['en']) and SAL_HI.search(t['hi']), f"shelf: {gid}/{d['id']}: a deity is named with its salutation (Shri Ganesh, Durga Mata, Shani Dev, Bhairav Baba …; docs/PLAYBOOK.md §6), not {t['en']!r} / {t['hi']!r}")
            for w in works_of(d):
                b = (wj(w).get('by') or {}).get('en', '')
                if R.get('subject_named_with_salutation') and b and not b.startswith(tuple(EX.get('by_prefixes', []))) and b not in EX.get('by_names', []):
                    _need(SAL_EN.search(b), f"tools/works/{w['work']}/work.json: by {b!r}: an aarti's or chalisa's subject is the deity named with its salutation, as its shelf ({t['en']!r})")
                m = re.match(r'^The aarti of (.+)$', (w.get('desc') or {}).get('en', ''))
                if m: _need(SAL_EN.search(m.group(1)) or m.group(1).startswith(tuple(EX.get('aarti_of_prefixes', []))) or m.group(1) in EX.get('aarti_of_names', []), f"shelf: {w['work']}: “The aarti of …” names the deity with its salutation, not {m.group(1)!r}")
                if R.get('title_form') == 'shri-name-chalisa' and w['title']['en'].endswith('Chalisa'):
                    _need(w['title']['en'].startswith(('Shri ', 'Mangalmay ')) and ' (' not in w['title']['en'] and re.search(r' चालीसा$', w['title']['hi']) and not re.search(r'श्री\S', w['title']['hi']),
                          f"shelf: {w['work']}: a Chalisa is titled “Shri <name> Chalisa” in separate words in both languages (श्री हनुमान चालीसा), not {w['title']['en']!r} / {w['title']['hi']!r}")
    for a in [a for gid in ids if settings.rules(TR + '/' + gid).get('grouped_by_author') for a in G[gid].get('children', [])]:
        for w in works_of(a):
            b = (wj(w).get('by') or {}).get('en', '')
            _need(b == a['title']['en'], f"shelf: stotra/{a['id']}: the Stotras are grouped by author; {w['work']} is by {b!r}, not {a['title']['en']!r}")
    for g in trad['children']:
        for w in works_of(g):
            if wj(w).get('topicWord'): _need(settings.rules(TR + '/' + g['id']).get('topic_word'), f"tools/works/{w['work']}/work.json: topicWord (prasangs) is for a story work only, on Itihasa or Puranas, not {g['id']}")

def prepare(lib):
    bad = standard.selftest()
    _need(not bad, 'tools/text/standard.py fails its own cases: ' + '; '.join(f'{c}: wants {w!r}, makes {g!r}' for c, w, g in bad))
    bad = cite.selftest()
    _need(not bad, 'tools/text/cite.py fails its own cases: ' + '; '.join(f'{c}: wants {w!r}, makes {g!r}' for c, w, g in bad))
    LANGS = json.load(open(os.path.join(lib, 'glossary', 'languages.json')))
    for code, L in LANGS.items():
        _need(re.fullmatch(r'[a-z]{2,3}', code), f"languages.json: {code!r} must be an ISO 639 code (2–3 lowercase letters)")
        _need(_bi(L.get('name')) and isinstance(L.get('script'), str), f"languages.json: {code} needs name {{hi, en}} and script")
        bad = [f for f in L.get('fallback', []) if f not in LANGS or f == code]; _need(not bad, f"languages.json: {code} has bad fallback {bad}")
        M = L.get('meaning')
        if M: _need(isinstance(M.get('short'), str) and M['short'] and _bi(M.get('name')), f"languages.json: {code}.meaning needs short and name {{hi, en}}")
    MASTER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'glossary')   # the one dictionary of each language (docs/LIBRARY.md §5)
    for f in glob.glob(os.path.join(MASTER, '*.json')):
        code = os.path.basename(f)[:-5]
        _need(code in LANGS, f"tools/glossary/{code}.json: {code!r} is not in languages.json")
        for k, v in json.load(open(f)).items():
            _need(_says(v) and jsonio.numbered(v) == v, f"tools/glossary/{code}.json: {k!r} needs hi/en, its several meanings numbered (tools/jsonio.py dump_glossary)")
            # a hard word of our meanings (tappable in the Hindi or English meaning): both senses, simply put
            _need(v.get('hard', True) is True and (not v.get('hard') or all(s.get('hi') and s.get('en') for s in jsonio.senses(v))), f"tools/glossary/{code}.json: {k!r}: \"hard\" is true, with hi and en")
            # English is written in IAST: the anusvāra is ṃ, so the key is the word as our English meaning spells it
            if code == 'en': _need('ṁ' not in k + ''.join(s.get('en', '') for s in jsonio.senses(v)), f"tools/glossary/en.json: {k!r} writes ṁ; IAST's anusvāra is ṃ")
            # a shared entry opens in every work: it gives the word's general senses and names the work a sense belongs
            # to, never "here" or "this āratī" (docs/PLAYBOOK.md §5); a word that itself says "this" (एतत्, इदम्) may
            _need(not any(DOUBT.search(x) for x in _texts(v)), f"tools/glossary/{code}.json: {k!r} keeps a doubt in its sense: settle it")
            bad = one_context(k, v)
            _need(not bad, f"tools/glossary/{code}.json: {k!r} speaks of one context ({(bad or [''])[0][:80]!r}): name the work, or move the sense to that work's glossary/")
            # the Gurbani dictionary: pa and en always, the same senses in the same order; hi too once written (the owner:
            # the Granth's words Punjabi and English first, Hindi, grammar and root in a later pass, docs/PLAYBOOK.md §5)
            if code == 'pa': _need(all(s.get('pa') and s.get('en') and len(jsonio.several(s['pa'])) == len(jsonio.several(s['en'])) == 1 for s in jsonio.senses(v)) and len({'hi' in s for s in jsonio.senses(v)}) == 1, f"tools/glossary/pa.json: {k!r} needs pa and en (and hi, where it has one) for each of its meanings")
    G = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in glob.glob(os.path.join(lib, 'glossary', '*.json')) if not f.endswith('languages.json')}
    bad = examples.problems(json.load(open(os.path.join(MASTER, 'pa.json'), encoding='utf-8'))); _need(not bad, '; '.join(bad))
    clean = word_rule()
    shelf = json.load(open(os.path.join(lib, 'index.json')))
    # the app shows no tradition; a genre's "shelf" shows it inside another tradition's genre of that id
    genres = {g['id'] for t in shelf for g in t.get('children', []) if 'shelf' not in g}
    for t in shelf:
        _need('work' not in t and 'shelf' not in t, f"shelf: {t['id']} is a tradition: it holds genres, and has no work or shelf")
        for g in t['children']:
            _need('shelf' not in g or g['shelf'] in genres and g['shelf'] != g['id'], f"shelf: {t['id']}/{g['id']}: shelf {g.get('shelf')!r} must be the id of another genre")
            for n in g.get('children', []):
                _need('shelf' not in n, f"shelf: only a genre has shelf ({t['id']}/{g['id']}/{n['id']})")
    check_classes(shelf)
    # the app speaks Punjabi too (docs/PLAYBOOK.md §7): every name and line on the shelf is written in hi, en and pa, with no Devanagari in
    # the Punjabi; a Gurbani work's own page as well (its edition and its introduction)
    def three(n, gur):
        gur = gur or n['id'] == 'gurbani'
        for f in ('title', 'by', 'desc') + (('edition',) if gur else ()):
            v = n.get(f); _need(not isinstance(v, dict) or (v.get('pa') and not re.search('[\u0900-\u0963]', v['pa'])), f"shelf: {n['id']}: {f} needs its Punjabi (\"pa\"), in Gurmukhi")
        if gur and n.get('intro'): _need(len(n['intro'].get('pa') or []) == len(n['intro']['en']), f"shelf: {n['id']}: the introduction needs its Punjabi (\"pa\"), paragraph by paragraph")
        for c in n.get('children', []): three(c, gur)
    for t in shelf: three(t, False)
    folders = check_folders()
    # one word for one thing (docs/PLAYBOOK.md §7): a verse type has the same name and short tag in every work that declares it
    TY, TYP = {}, {}
    for d in folders:
        for k, t in (json.load(open(os.path.join(WORKS, d, 'work.json'), encoding='utf-8')).get('types') or {}).items():
            hi_en = lambda o: {f: o[f] for f in ('hi', 'en') if f in o} if isinstance(o, dict) else o   # a Gurbani work's Punjabi name ("pa") is its own addition
            key = json.dumps([hi_en(t.get('name')), hi_en(t.get('short'))], ensure_ascii=False, sort_keys=True)
            _need(TY.setdefault(k, (key, d))[0] == key, f"tools/works/{d}/work.json: type {k!r} is named {key} but {TY[k][1]} names it {TY[k][0]}; one type, one name")
            pa = json.dumps([(t.get('name') or {}).get('pa'), (t.get('short') or {}).get('pa')], ensure_ascii=False)
            if pa != '[null, null]': _need(TYP.setdefault(k, (pa, d))[0] == pa, f"tools/works/{d}/work.json: type {k!r} is named {pa} in Punjabi but {TYP[k][1]} names it {TYP[k][0]}; one type, one name")
    works = {}; seen = {}
    for leaf in leaves(shelf):
        _need(leaf['work'] not in works, f"shelf: work id {leaf['work']!r} is used twice")
        _need(folders.get(leaf['work']) == leaf['path'], f"shelf: work {leaf['work']!r} needs its folder tools/works/{leaf['work']}/ with path {leaf['path']!r} in work.json")
        wid, src = check_work(lib, leaf, LANGS); works[wid] = src
        w = json.load(open(os.path.join(lib, leaf['path'], 'work.json'), encoding='utf-8'))
        check_words(lib, leaf['path'], w, LANGS, G, clean, seen); check_marks(lib, leaf['path'], w, LANGS, G, clean)
    # a work exported but not on the shelf yet (a branch's new work) is held to the same checks, so it goes on the shelf clean
    for d, path in sorted(folders.items()):
        if d in works or not os.path.exists(os.path.join(lib, path, 'work.json')): continue
        leaf = {'id': d, 'work': d, 'path': path}; check_work(lib, leaf, LANGS)
        w = json.load(open(os.path.join(lib, path, 'work.json'), encoding='utf-8'))
        check_words(lib, path, w, LANGS, G, clean, seen); check_marks(lib, path, w, LANGS, G, clean)
    check_hard(LANGS, seen)
    # store apps (library/apps.json): each app's shelves must exist on the shelf
    ap = os.path.join(lib, 'apps.json')
    if os.path.exists(ap):
        paths = set()
        def walk(ns, at):
            for n in ns:
                p = at + [n['id']]; paths.add('/'.join(p)); walk(n.get('children', []), p)
        walk(shelf, [])
        for aid, a in json.load(open(ap)).items():
            if aid.startswith('_'): continue
            _need(a.get('shelves') and all(x in paths for x in a['shelves']), f"apps.json: {aid}: every shelf must be a path on the shelf ({a.get('shelves')})")
            _need(not a.get('store') or re.fullmatch(r'https://[^\s"<>\']+', a['store']), f"apps.json: {aid}: store must be an https link ({a.get('store')})")
            _need(not a.get('appstore') or re.fullmatch(r'https://[^\s"<>\']+', a['appstore']), f"apps.json: {aid}: appstore must be an https link ({a.get('appstore')})")
            # an app that carries every work of a shelf that is not its own tradition's (apps.json → every_work_of; the owner,
            # docs/PLAYBOOK.md §9: the Hindu app and the Gurbani shelf) lists each of them, and no other work of that tradition
            for sh in a.get('every_work_of', []):
                want = [x for x in sorted(paths) if x.startswith(sh + '/') and os.path.exists(os.path.join(lib, x, 'work.json'))]; got = sorted(x for x in a['shelves'] if x.startswith(sh.split('/')[0] + '/'))
                _need(got == want, f"apps.json: {aid}: carries every work of {sh}: missing {sorted(set(want) - set(got))}, not one {sorted(set(got) - set(want))}")
    return works
