"""The one dictionary of each language (tools/glossary/<lang>.json) and what the app is given of it (docs/LIBRARY.md §5).

    python3 tools/meanings/dictionary.py deliver [--lib LIB] [--out DIR]
        cuts the files the app downloads from the dictionaries: library/glossary/<lang>.json (the shared file) and each
        work's library/<path>/glossary.json, or glossary/<part>.json for a work loaded by part. tools/site/build.py runs it.

The pass that makes the Sanskrit dictionary one and whole (docs/HOW-TO.md, "Write the one Sanskrit dictionary"):
    python3 tools/meanings/dictionary.py status [--slots]
        how many Sanskrit words are still to write, by what they lack, and by slot
    python3 tools/meanings/dictionary.py move
        a work's own entry that is complete, ours, the only one of its word and met only in that work's verses goes into
        the dictionary as it is, with its numbers
    python3 tools/meanings/dictionary.py batches OUT --slot K [--size 80] [--max N]
        the next words of slot K to write: OUT/batch-NNN.md (the works and what each is about; each word with every entry it
        has now and where each is marked, and its places in every work, each with its part, section, topic, speaker, the
        verses around it and our meaning of it, a meaning of several verses together given whole), OUT/batch-NNN.keys.json
    python3 tools/meanings/dictionary.py merged OUT
        OUT/merged.json: the round's entries as they stand, for the one-voice reader
    python3 tools/meanings/dictionary.py check OUT NN [NN …]
        the written entries (review over writer, join.json over both) and their number maps
    python3 tools/meanings/dictionary.py apply OUT [NN …]
        each reviewed batch into tools/glossary/sa.json: the word leaves every work's own list, the marks of every work
        follow the number maps, and a copied gloss's record leaves the Vālmīki Rāmāyaṇa's src.json

What the app is given, and why: a phone downloads only what the work it opens can look up.
- A meaning language (languages.json → "meaning": hi, en, pa) is given whole in the shared file: the hard words of any
  meaning of any work are looked up in it, and these dictionaries are small.
- Any other language (sa, awa, mr, bra): the shared file holds the entries that the verses of the works not loaded by
  part reach; a work loaded by part is given, in each part's file, the entries its part's verses reach that the shared
  file does not hold. A word reaches the entry the app would find for it (tools/site/app.js lookup): the word, the
  words that fold alike (tools/text/standard.py fold), and for a language with suffixes the stems they leave, in each
  language of its fallback chain. So a lookup in what is given equals a lookup in the whole dictionary.
- A work's own list (tools/works/<work>/glossary/<lang>.json) is given first in the work's file, as the app looks there
  first. Own lists are being folded into the one dictionary (docs/HOW-TO.md, "Write the one Sanskrit dictionary"); a
  work's own list may only hold senses its verses (or, for a hard word, its meanings) use and that the dictionary does not
  already say.
The files are made, never edited: a change goes into tools/glossary/<lang>.json.
"""
import collections, glob, json, os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MASTER = os.path.join(ROOT, 'tools', 'glossary')
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'text'), os.path.join(ROOT, 'tools', 'meanings')]
import jsonio, standard, hard_words
J = lambda p: json.load(open(p, encoding='utf-8'))

def master_path(lang): return os.path.join(MASTER, lang + '.json')

def masters():
    """lang → the dictionary, in its file's order."""
    return {os.path.basename(f)[:-5]: J(f) for f in sorted(glob.glob(os.path.join(MASTER, '*.json')))}

def own_lists():
    """work id → lang → the work's own list (tools/works/<work>/glossary/<lang>.json)."""
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'works', '*', 'glossary', '*.json'))):
        out.setdefault(f.split(os.sep)[-3], {})[os.path.basename(f)[:-5]] = J(f)
    return out

def word_rule():
    """The app's own rule for a verse token's key (tools/site/app.js cleanWord), read from app.js."""
    js = open(os.path.join(ROOT, 'tools', 'site', 'app.js'), encoding='utf-8').read()
    P = re.compile(re.search(r"const PUNCT = /(\[[^\n]*?\])/g;", js).group(1)); S = re.compile(re.search(r"const SVARA = /(\[[^\n]*?\])/g;", js).group(1))
    return lambda t: unicodedata.normalize('NFC', S.sub('', P.sub('', t)))

def works(lib):
    """(work id, path, work.json) of every work on the shelf, by id."""
    seen = {}
    def walk(n):
        if isinstance(n, dict):
            if n.get('work') and n.get('path'): seen[n['work']] = n['path']
            for v in n.values(): walk(v)
        elif isinstance(n, list):
            for v in n: walk(v)
    walk(J(os.path.join(lib, 'index.json')))
    return [(w, p, J(os.path.join(lib, p, 'work.json'))) for w, p in sorted(seen.items()) if os.path.exists(os.path.join(lib, p, 'work.json'))]

class Reach:
    """The keys of one language's dictionary that a word reaches, as the app looks it up."""
    def __init__(self, D, L):
        self.D, self.L, self.fold, self.memo = D, L, {}, {}
        for k in D: self.fold.setdefault(standard.fold(k), []).append(k)
    def keys(self, w):
        if w not in self.memo: self.memo[w] = self._keys(w)
        return self.memo[w]
    def _keys(self, w):
        out = [w] if w in self.D else []
        out += [k for k in self.fold.get(standard.fold(w), []) if k != w]
        for sfx in self.L.get('suffixes', []):
            if len(w) > len(sfx) + 1 and w.endswith(sfx):
                for st in self.L.get('stems') or ['']:
                    b = w[:-len(sfx)] + st
                    out += ([b] if b in self.D else []) + self.fold.get(standard.fold(b), [])
        return out

FORMS = {}
def forms(q, lg):
    if (q, lg) not in FORMS: FORMS[(q, lg)] = hard_words.forms(q, lg)
    return FORMS[(q, lg)]

def meaning_words(lib, path, w):
    """lang → part (None for a work not loaded by part) → every form the app tries for a word of a meaning or commentary
    the work shows in that language (tools/meanings/hard_words.py forms)."""
    part = {x['id']: x['p'] for x in w['items']}; out = {}
    for kind in ('meanings', 'commentary'):
        for f in sorted(glob.glob(os.path.join(lib, path, kind, '*.json'))):
            s = jsonio.read_meanings(f); lg = s.get('lang') or os.path.basename(f).split('-')[0]
            if lg not in hard_words.WORD: continue
            for i, v in (s.get('m') or {}).items():
                S = out.setdefault(lg, {}).setdefault(part.get(i) if w.get('load') == 'parts' else None, set())
                for q in set(hard_words.WORD[lg].findall(json.dumps(v, ensure_ascii=False))): S.update(forms(q, lg))
    return out

def deliver(lib=os.path.join(ROOT, 'library'), out=None):
    out = out or lib; LANGS = J(os.path.join(lib, 'glossary', 'languages.json')); clean = word_rule()
    D = masters(); OWN = own_lists(); W = works(lib)
    meaning = {c for c, L in LANGS.items() if L.get('meaning')}
    R = {c: Reach(D.get(c, {}), LANGS[c]) for c in LANGS}
    shared = {c: set() for c in LANGS}; parts = {}; vwords = {}; MW = {}   # parts: work id → part → lang → keys; vwords: work id → part → lang → its verses' words, folded
    problems = []
    for wid, path, w in W:
        byp = w.get('load') == 'parts'; need = {}; V = vwords.setdefault(wid, {})
        for x in w['items']:
            lg = x.get('l', w['lang']); S = need.setdefault(x['p'] if byp else None, {}); Vp = V.setdefault(x['p'] if byp else None, {}).setdefault(lg, set())
            for line in x['v']:
                for t in line.split():
                    k = clean(t)
                    if not k: continue
                    Vp.add(standard.fold(k))
                    for c in [lg] + LANGS[lg].get('fallback', []): S.setdefault(c, set()).update(R[c].keys(k))
        if byp: parts[wid] = need
        else:
            for c, K in need.get(None, {}).items(): shared[c] |= K
        # the work's own list: only senses its verses (a hard one: its meanings) use, and never what the dictionary says
        words = {}
        for Vp in V.values():
            for lg, F in Vp.items(): words.setdefault(lg, set()).update(F)
        MW[wid] = meaning_words(lib, path, w); said = {lg: set().union(*P.values()) for lg, P in MW[wid].items()}
        for lg, O in OWN.get(wid, {}).items():
            says = (lambda v: v.get('hi') or v.get('en')) if w.get('words') == 'partial' else (lambda v: v.get('hi') and v.get('en'))
            bad = [k for k, v in O.items() if not (k in said.get(lg, ()) if v.get('hard') else standard.fold(k) in words.get(lg, ())) or not all(says(s) for s in jsonio.senses(v))]
            if bad: problems.append(f'tools/works/{wid}/glossary/{lg}.json: senses of words not in any {lg} verse (or, if hard, in its {lg} meanings), or without hi and en (en alone in a work with "words": "partial"): {bad[:5]}')
            said_ = lambda v: [(s.get('hi'), s.get('en')) for s in jsonio.senses(v)]
            same = [k for k, v in O.items() if k in D.get(lg, {}) and said_(D[lg][k]) == said_(v)]
            if same: problems.append(f'tools/works/{wid}/glossary/{lg}.json: these senses say what tools/glossary/{lg}.json already says; a work\'s own sense is only for a different one: {same[:5]}')
    if problems: sys.exit('DICTIONARY PROBLEM: ' + '; '.join(problems))
    # the shared files
    gd = os.path.join(out, 'glossary'); os.makedirs(gd, exist_ok=True)
    for f in glob.glob(os.path.join(gd, '*.json')):
        if os.path.basename(f) != 'languages.json' and os.path.basename(f)[:-5] not in D: os.remove(f)
    for c, Dc in D.items():
        keep = Dc if c in meaning else {k: v for k, v in Dc.items() if k in shared.get(c, ())}
        with open(os.path.join(gd, c + '.json'), 'w', encoding='utf-8') as f: f.write(jsonio.dumps_lines(keep))
    # each work's file
    for wid, path, w in W:
        one, pd = os.path.join(out, path, 'glossary.json'), os.path.join(out, path, 'glossary')
        if os.path.exists(one): os.remove(one)
        if os.path.isdir(pd):
            for f in glob.glob(os.path.join(pd, '*.json')): os.remove(f)
            os.rmdir(pd)
        O = OWN.get(wid, {})
        if w.get('load') != 'parts':
            if O: jsonio.dump_library(out, f'{path}/glossary.json', O)
            continue
        files = []
        for k in range(len(w['partitions'][0]['list'])):
            need = parts[wid].get(k, {}); P = {}
            seen_ = {lg: P.get(k, set()) for lg, P in MW[wid].items()}
            folded = vwords[wid].get(k, {})
            for lg, Ol in O.items():   # the own list first, as the app looks there first
                E = {q: v for q, v in Ol.items() if (q in seen_.get(lg, ()) if v.get('hard') else standard.fold(q) in folded.get(lg, ()))}
                if E: P[lg] = E
            for c, Dc in D.items():
                if c in meaning: continue
                K = need.get(c, set()) - shared[c]
                E = {q: v for q, v in Dc.items() if q in K and q not in P.get(c, {})} if K else {}
                if E: P.setdefault(c, {}).update(E)
            files.append(P)
        if any(files):   # every part has its file, as the app fetches each part's
            for k, P in enumerate(files): jsonio.dump_library(out, f'{path}/glossary/{k}.json', P)

# ---------------- the pass: one whole Sanskrit dictionary ----------------
SLOTS = os.path.join(ROOT, 'tools', 'meanings', 'dictionary-slots.json')   # the first word (folded) of each slot
SRC = os.path.join(ROOT, 'tools', 'works', 'valmiki-ramayana', 'source', 'words', 'src.json')   # whose words a Rāmāyaṇa gloss is
SAY = ('hi', 'en', 'r', 'g')

def lacks(e, key=None):
    """What an entry lacks of the standard (docs/playbook/5-word-meanings.md): a field of a meaning, or a joined word's note."""
    S = jsonio.senses(e); out = [f for f in SAY if not all(isinstance(x.get(f), str) and x[f].strip() for x in S)]
    if any(x.get('g', '').strip() == 'संधि' for x in S): out.append('g: संधि alone')
    L = _library(); T = L._texts(e)
    if any(L.DOUBT.search(x) for x in T) or L.one_context(key, e): out.append('a doubt, or one context, in its sense')
    return out

_L = None
def _library():   # the build's own rules for a dictionary entry (tools/site/library.py: DOUBT, CONTEXT)
    global _L
    if _L is None: sys.path.insert(0, os.path.join(ROOT, 'tools', 'site')); import library as _L_; _L = _L_
    return _L

def catalogue(lib=os.path.join(ROOT, 'library')):
    """Every Sanskrit word the verses look up, as one word for all its spellings that fold alike (गङ्गा, गंगा; दक्षिणाम्,
    दक्षिणां: the app finds one through the other), with every entry it has now and where it stands.
    Returns (D, OWN, words): words[key] for the word's one key (the dictionary's spelling where it has one, else the
    commonest) = {"v": {label: entry}, "keys": {label: the entry's own spelling}, "at": [(work, verse id, token)],
    "use": {(work, token): label}, "marks": {label: {work: Counter of numbers}}, "missing": bool}. A label is
    "dictionary" (the dictionary's entry of the key), "dictionary:<spelling>" (its entry of another spelling), a work id
    (the work's own entry of the key) or "<work>:<spelling>"."""
    LANGS = J(os.path.join(lib, 'glossary', 'languages.json')); clean = word_rule()
    D = J(master_path('sa')); OWN = {w: L['sa'] for w, L in own_lists().items() if 'sa' in L}
    DF = {}
    for k in D: DF.setdefault(standard.fold(k), []).append(k)
    OF = {w: {} for w in OWN}
    for w, O in OWN.items():
        for k in O: OF[w].setdefault(standard.fold(k), []).append(k)
    OTHER = {c: {standard.fold(k) for k in Dc} for c, Dc in masters().items() if c != 'sa'}   # the other languages' words, folded
    for w, L in own_lists().items():
        for c, Dc in L.items():
            if c != 'sa': OTHER[(w, c)] = {standard.fold(k) for k in Dc}
    marks = {w: J(f) for w in [x for x, _, _ in works(lib)] for f in [os.path.join(ROOT, 'tools', 'works', w, 'senses.json')] if os.path.exists(f)}
    G = {}   # fold → {"at": [...], "use": {(work, token): (source, spelling)}, "marks": {(source, spelling): {work: Counter}}, "printed": Counter}
    for wid, path, w in works(lib):
        O = OWN.get(wid, {}); M = marks.get(wid, {})
        for x in w['items']:
            lg = x.get('l', w['lang']); chain = [lg] + LANGS[lg].get('fallback', [])
            if 'sa' not in chain: continue
            m = M.get(x['id'], {}); count = collections.Counter()
            for line in x['v']:
                for t in line.split():
                    q = clean(t)
                    if not q: continue
                    count[q] += 1; f = standard.fold(q)
                    if lg != 'sa' and any(f in OTHER.get(c, ()) or f in OTHER.get((wid, c), ()) for c in chain[:chain.index('sa')]): continue   # found in its own language first
                    if q in O: src_ = (wid, q)
                    elif q in D: src_ = ('dictionary', q)
                    elif OF.get(wid, {}).get(f): src_ = (wid, OF[wid][f][0])
                    elif DF.get(f): src_ = ('dictionary', DF[f][0])
                    elif lg == 'sa': src_ = None
                    else: continue   # a word of another language that no dictionary has: that language's to write
                    g = G.setdefault(f, {'at': [], 'use': {}, 'marks': {}, 'printed': collections.Counter()})
                    g['at'].append((wid, x['id'], q)); g['printed'][q] += 1
                    if src_ is None: continue
                    g['use'][(wid, q)] = src_
                    v = m.get(f'{q}@{count[q]}', m.get(q))
                    if v is not None:
                        g['marks'].setdefault(src_, {}).setdefault(wid, collections.Counter()).update(v if isinstance(v, list) else [v])
                        g.setdefault('pm', {})[(wid, x['id'])] = v   # the place's own mark, to show the writer one place of each meaning
    for w, O in OWN.items():   # an own entry no verse looks up: still one to fold in
        for k in O: G.setdefault(standard.fold(k), {'at': [], 'use': {}, 'marks': {}, 'printed': collections.Counter()})
    words = {}
    for f, g in G.items():
        have = [('dictionary', k) for k in DF.get(f, [])] + [(w, k) for w in OWN for k in OF[w].get(f, [])]
        n = collections.Counter(g['use'].values())
        dk = [k for s_, k in have if s_ == 'dictionary']
        key = max(dk, key=lambda k: n[('dictionary', k)]) if dk else max([k for _, k in have], key=lambda k: sum(c for (s_, kk), c in n.items() if kk == k)) if have else g['printed'].most_common(1)[0][0]
        lab = lambda s_, k: s_ if k == key else f'{s_}:{k}'
        E = {'v': {}, 'keys': {}, 'at': g['at'], 'use': {}, 'marks': {}, 'pm': g.get('pm', {}), 'missing': not have}
        for s_, k in have: E['v'][lab(s_, k)] = (D if s_ == 'dictionary' else OWN[s_])[k]; E['keys'][lab(s_, k)] = k
        for wt, (s_, k) in g['use'].items(): E['use'][wt] = lab(s_, k)
        for (s_, k), C in g['marks'].items(): E['marks'][lab(s_, k)] = C
        words[key] = E
    return D, OWN, words

def copied(E, src):
    """Whether the word's Vālmīki Rāmāyaṇa entry has a copied gloss's English."""
    return any(l.split(':')[0] == 'valmiki-ramayana' and any(t in src.get(E['keys'][l], '') for t in ('iitk', 'vr')) for l in E['v'])

def reasons(key, E, src):
    """Why a word is still to write; [] when it stands as the standard asks."""
    V = E['v']; out = []
    if E['missing']: return ['no entry']
    if any(l != 'dictionary' and not l.startswith('dictionary:') for l in V): out.append('in a work\'s own list')
    if len({E['keys'][l] for l in V}) > 1: out.append('spellings that fold alike')
    if len(V) > 1: out.append(f'{len(V)} entries')
    for l, e in V.items():
        for f in lacks(e, E['keys'][l]): out.append(f'{l}: lacks {f}')
    if copied(E, src): out.append('copied gloss')
    return list(dict.fromkeys(out))

def movable(key, E, src):
    """An own entry that may go into the dictionary as it is: the only entry of its word, complete, ours, and met only in
    its own work's verses (another work's places would show it unread)."""
    V = E['v']
    if len(V) != 1 or E['missing']: return False
    (l, e), = V.items()
    return l in OWN_LABELS(E) and ':' not in l and not lacks(e, E['keys'][l]) and not copied(E, src) and all(a[0] == l for a in E['at'])

def OWN_LABELS(E): return [l for l in E['v'] if not l.startswith('dictionary')]

def order(key): return (standard.fold(key), key)

def slot_of(key, B):
    f = order(key); k = 0
    while k + 1 < len(B) and f >= tuple(B[k + 1]): k += 1
    return k

def status(slots=False):
    D, OWN, W = catalogue(); src = J(SRC) if os.path.exists(SRC) else {}
    todo = {k: r for k, E in W.items() for r in [reasons(k, E, src)] if r and not movable(k, E, src)}
    mv = [k for k, E in W.items() if movable(k, E, src)]
    C = collections.Counter(x.split(': ')[-1] if ': lacks' in x else x for r in todo.values() for x in r)
    print(f'{len(W)} Sanskrit words; {len(todo)} to write; {len(mv)} to move as they are (dictionary.py move)')
    for x, n in C.most_common(): print(f'  {n:7}  {x}')
    by = collections.Counter(w for k in todo for w in {a[0] for a in W[k]['at']} or {'(no verse)'})
    print('works whose words are to write:', ', '.join(f'{w} {n}' for w, n in by.most_common()))
    if slots:
        if not os.path.exists(SLOTS): print('no slots yet'); return todo
        B = J(SLOTS); per = collections.Counter(slot_of(k, B) for k in todo)
        print('slots:', ' '.join(f'{i}:{per[i]}' for i in range(len(B))))
    return todo

def make_slots(n):
    """n slots of about as many words to write each."""
    todo = sorted(status(), key=order); size = -(-len(todo) // n)
    B = [list(order(todo[i])) for i in range(0, len(todo), size)][:n]
    open(SLOTS, 'w', encoding='utf-8').write(json.dumps(B, ensure_ascii=False, indent=0) + '\n'); print(len(B), 'slots written to', SLOTS)

def move():
    D, OWN, W = catalogue(); src = J(SRC) if os.path.exists(SRC) else {}; n = 0
    for k, E in W.items():
        if movable(k, E, src):
            (w, e), = E['v'].items(); D[k] = e; del OWN[w][k]; n += 1
    write_back(D, OWN, src); print(n, 'entries moved into tools/glossary/sa.json as they are')

def write_back(D, OWN, src):
    jsonio.dump_glossary(master_path('sa'), D)
    for w, O in OWN.items():
        f = os.path.join(ROOT, 'tools', 'works', w, 'glossary', 'sa.json')
        if O: jsonio.dump_glossary(f, O)
        elif os.path.exists(f):
            os.remove(f)
            if not os.listdir(os.path.dirname(f)): os.rmdir(os.path.dirname(f))
    if os.path.exists(SRC):
        if src: jsonio.dump_glossary(SRC, dict(sorted(src.items())))
        else: os.remove(SRC)

FIRST = 'valmiki-ramayana'   # the work whose words and places come first (the owner: the most important work)
SPEAKER = re.compile(r'(\S*(?:उवाच|ऊचुः|ऊचतुः|ऊचे|प्रोवाच|अब्रवीत्))\s*$')

class Context:
    """What a writer needs to read one place of a work as its author meant it: the work and what it is about, its part,
    its section and the section's topic, who is speaking, the verses before and after, and our English and Hindi of the
    verse (a translation of several verses together, given whole, under the last of them)."""
    def __init__(self, lib, wid, path, w, intro):
        self.w, self.intro = w, intro; self.items = w['items']; self.at = {x['id']: n for n, x in enumerate(self.items)}
        parts = w['partitions'][0]['list']; self.part = lambda x: (parts[x['p']].get('en') if x['p'] < len(parts) else '')
        tid = {t['id']: t for t in w.get('topics', [])}; cur = None; spk = None; self.topic, self.speaker = [], []
        for x in self.items:
            if x['id'] in tid: cur = tid[x['id']]; spk = None
            if self.speaker and self.items[len(self.speaker) - 1].get('s') != x.get('s'): spk = None
            m = SPEAKER.search(x['v'][0].strip(' ।॥')) if x['v'] else None
            if m and len(x['v'][0].split()) <= 4: spk = (x['v'][0].strip(' ।॥'), x['id'])
            self.topic.append(cur); self.speaker.append(spk)
        self.M = {}
        for lg in ('en', 'hi'):
            ours = lambda f: os.path.basename(f) == f'{lg}-scriptures.json'
            for f in sorted(glob.glob(os.path.join(lib, path, 'meanings', f'{lg}-*.json')), key=lambda f: (not ours(f), f)):
                m = jsonio.read_meanings(f).get('m') or {}
                if m: self.M[lg] = (m, 'ours' if ours(f) else 'Gita Press' if 'gitapress' in f else os.path.basename(f)[:-5]); break
    def meaning(self, n, lg):
        """The meaning of the n-th verse, or of the group of verses it belongs to (said under a later verse of its section)."""
        if lg not in self.M: return None
        m, who = self.M[lg]; x = self.items[n]
        flat = lambda v: ' '.join(flat(y) for y in v) if isinstance(v, list) else str(v)
        for k in range(n, min(n + 16, len(self.items))):
            y = self.items[k]
            if y.get('s') != x.get('s'): break
            if m.get(y['id']):
                t = flat(m[y['id']]); t = t[:1600] + ' …' if len(t) > 1600 else t
                return f'{lg} ({who}' + (f'; given under {y["id"]}, the last verse of a paragraph that holds this one' if k > n else '') + f'): {t}'
        return None
    def show(self, vid, q, key, mark):
        n = self.at[vid]; x = self.items[n]; L = []
        tp = self.topic[n]; sp = self.speaker[n]
        L.append(f'- {self.w["title"]["en"]} › {self.part(x)} › {x.get("s", "")}' + (f' — "{tp["en"]}"' if tp else '') + (f' — speaking: {sp[0]} ({sp[1]})' if sp and sp[1] != vid else '')
                 + (f' — marked {mark}' if mark is not None else ''))
        if n > 0 and self.items[n - 1].get('s') == x.get('s'): L.append('    before ' + self.items[n - 1]['id'] + ': ' + ' / '.join(self.items[n - 1]['v']))
        L.append(f'    {vid}: ' + ' / '.join(x['v']) + (f'   (printed {q})' if q != key else ''))
        if n + 1 < len(self.items) and self.items[n + 1].get('s') == x.get('s'): L.append('    after ' + self.items[n + 1]['id'] + ': ' + ' / '.join(self.items[n + 1]['v']))
        for lg in ('en', 'hi'):
            t = self.meaning(n, lg)
            if t: L.append('    ' + t)
        return L

def pick_places(E, most=6):
    """Up to `most` places: first one of each meaning the works have marked, then one of each work in turn, each work's
    spread over its book."""
    A = E['at']; seen = [a for a in A if a[0] == FIRST][:2]; by_mark = {}   # the Rāmāyaṇa's places first, two of them
    for a in A:
        v = E['pm'].get((a[0], a[1]))
        if v is not None: by_mark.setdefault(json.dumps(v), a)
    for a in by_mark.values():
        if len(seen) < most and a not in seen: seen.append(a)
    byw = collections.OrderedDict()
    for a in A:
        if a not in seen: byw.setdefault(a[0], []).append(a)
    while len(seen) < most and any(byw.values()):
        for w in list(byw):
            L = byw[w]
            if L and len(seen) < most: seen.append(L.pop(len(L) // 2 if len(seen) >= len(byw) else 0))
    return seen

def batches(out, slot, size=80, most=None):
    lib = os.path.join(ROOT, 'library'); D, OWN, W = catalogue(lib); src = J(SRC) if os.path.exists(SRC) else {}
    # the Vālmīki Rāmāyaṇa's words first (the owner: the most important work), then the rest, each in the dictionary's order
    first = lambda k: (not any(a[0] == FIRST for a in W[k]['at']), *order(k))
    B = J(SLOTS); todo = sorted((k for k, E in W.items() if reasons(k, E, src) and not movable(k, E, src) and slot_of(k, B) == slot), key=first)
    if most: todo = todo[:most]
    os.makedirs(out, exist_ok=True); P = {w: (p, x) for w, p, x in works(lib)}
    intro = {}
    def walk(nd):
        if isinstance(nd, dict):
            if nd.get('work') and isinstance(nd.get('intro'), dict): intro[nd['work']] = nd['intro'].get('en') or []
            for v in nd.values(): walk(v)
        elif isinstance(nd, list):
            for v in nd: walk(v)
    walk(J(os.path.join(lib, 'index.json')))
    pick = {k: pick_places(W[k]) for k in todo}
    C = {w: Context(lib, w, P[w][0], P[w][1], intro.get(w)) for w in {a[0] for S in pick.values() for a in S}}
    groups, cur = [], []
    for k in todo:
        if len(cur) >= size and standard.fold(k) != standard.fold(cur[-1]): groups.append(cur); cur = []
        cur.append(k)
    if cur: groups.append(cur)
    start = 1 + len(glob.glob(os.path.join(out, 'batch-*.keys.json')))
    for n, G in enumerate(groups, start):
        ws = sorted({a[0] for k in G for a in pick[k]})
        L = ['# The works of this batch', '']
        for w in ws:
            t = C[w].w['title']['en']; i = ' '.join(C[w].intro or [])
            L.append(f'- **{t}** ({w}): ' + (i[:900] + ' …' if len(i) > 900 else i or 'see tools/works/' + w + '/README.md'))
        L += ['', 'Each place below names its work, part and section with the section\'s topic and who is speaking, and gives the verse with the verse before and after it in its section and our meaning of it (a translation of several verses together is given whole). Read the passage, the section and the work as the author meant them; open more of the work (`library/<path>/work.json`, `tools/works/<work>/text.txt`, `meanings/`) wherever the sense depends on more.', '']
        for k in G:
            E = W[k]; r = reasons(k, E, src)
            L.append(f'## {k}  ({len(E["at"])} places in {len({a[0] for a in E["at"]})} works; {"; ".join(r)})')
            for lab, e in E['v'].items():
                tag = []; w0, _, sp = lab.partition(':')
                if w0 == 'valmiki-ramayana' and any(t in src.get(E['keys'][lab], '') for t in ('iitk', 'vr')): tag.append(f'its English is copied ({src[E["keys"][lab]]}): write it anew in our words')
                if lacks(e, E['keys'][lab]): tag.append('lacks ' + ', '.join(lacks(e, E['keys'][lab])))
                mk = [f'{w} {", ".join(f"{i}×{c}" for i, c in sorted(C_.items()))}' for w, C_ in E['marks'].get(lab, {}).items()]
                if mk: tag.append('marked: ' + '; '.join(mk))
                name = ('the dictionary' if w0 == 'dictionary' else 'own list of ' + w0) + (f', spelt {sp}' if sp else '')
                L.append(f'- {name} [map label "{lab}"]: {json.dumps(e, ensure_ascii=False)}' + (f'  [{"; ".join(tag)}]' if tag else ''))
            for w, i, q in pick[k]:
                if i in C[w].at: L += C[w].show(i, q, k, E['pm'].get((w, i)))
            more = [f'{a[0]} {a[1]}' for a in E['at'] if a not in pick[k]]
            if more: L.append('- also: ' + ', '.join(more[:40]) + (f' … ({len(more)} in all)' if len(more) > 40 else ''))
            L.append('')
        b = os.path.join(out, f'batch-{n:03d}')
        open(b + '.md', 'w', encoding='utf-8').write('\n'.join(L))
        json.dump(G, open(b + '.keys.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(todo), 'words in', len(groups), 'batches,', f'batch-{start:03d} … batch-{start + len(groups) - 1:03d}')

DEVA = re.compile(r'[ऀ-ॿ]')
BAD = re.compile(r'\bhere (it )?means\b|\buncertain\b|\bprobably\b|\(\?\)|\bthis (verse|passage|line)\b|यहाँ इसका|इस श्लोकमें|सम्भवतः|संदिग्ध|\(in the [A-ZĀŚṢ][^)]*\)')
CONS = set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह')
PIECE = set('ँंःािीुूृॄेैोौ्')   # a word that starts with a sign is the second piece of a word a line breaks

def written(d, n):
    """The batch's entries as they stand: the second reader's over the writer's, the one-voice reader's (join.json) over
    both; and the number maps, the same way."""
    b = os.path.join(d, f'batch-{n}'); e = J(b + '.json'); r = J(b + '.review.json') if os.path.exists(b + '.review.json') else {}
    j = J(os.path.join(d, 'join.json')) if os.path.exists(os.path.join(d, 'join.json')) else {}
    E = {k: {x: y for x, y in v.items() if x != 'why'} for k, v in {**e, **r, **{k: v for k, v in j.items() if k in e}}.items()}
    mp = J(b + '.maps.json') if os.path.exists(b + '.maps.json') else {}
    rm = J(b + '.review.maps.json') if os.path.exists(b + '.review.maps.json') else {}
    jm = J(os.path.join(d, 'join.maps.json')) if os.path.exists(os.path.join(d, 'join.maps.json')) else {}   # the one-voice reader's, for the words of this batch
    return e, r, E, {**mp, **rm, **{k: v for k, v in jm.items() if k in e}}

def faults(d, n, W=None, src=None):
    keys = J(os.path.join(d, f'batch-{n}.keys.json')); first, rev, E, maps = written(d, n); out = []
    say = lambda k, m: out.append(f'{n}: {k}: {m}')
    if list(first) != keys: out.append(f'{n}: words left out {[k for k in keys if k not in first][:8]}, foreign {[k for k in first if k not in keys][:8]}, or out of order')
    for k, e in E.items():
        S = jsonio.senses(e)
        if set(e) - {'hi', 'en', 'r', 'g', 'p', 'senses'}: say(k, f'fields {sorted(set(e))}')
        for s in S:
            for f in SAY:
                if not isinstance(s.get(f), str) or not s[f].strip(): say(k, f'no {f}')
            if s.get('g', '').strip() == 'संधि': say(k, 'g says only संधि: name what joins')
            if DEVA.search(s.get('en', '')): say(k, 'Devanagari in en')
            if re.search('[A-Za-zāīūṛṅñṭḍṇśṣḥṃ]', s.get('hi', '') + s.get('r', '') + s.get('g', '')): say(k, 'Latin letters in hi, r or g')
            if BAD.search(s.get('en', '') + ' ' + s.get('hi', '')): say(k, 'speaks of one work, one place, or a doubt: the marks say where a meaning belongs')
            if ' / ' in s.get('en', '') + s.get('hi', ''): say(k, '" / " joins two meanings: number them')
            if s.get('hi', '').count(';') != s.get('en', '').count(';'): say(k, 'hi and en do not have the same pieces (;)')
        ids = [s['id'] for s in S]
        if len(set(ids)) != len(ids): say(k, 'a number twice')
        p = e.get('p')
        if ('संधि' in S[0].get('g', '') and '+' in S[0].get('g', '') or ' + ' in S[0].get('r', '')) and not p: say(k, 'joined, but no parts')
        if p is not None:
            if not all(isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) and y.strip() for y in x) for x in p) or len(p) < 2: say(k, 'parts not [[part, hindi], …]'); continue
            core = [c for x, _ in p for c in [c for c in x if c in CONS][1:-1]]
            it = iter([c for c in k if c in CONS])
            if k[0] not in PIECE and not all(c in it for c in core): say(k, f'its parts do not give back the word: {[x for x, _ in p]}')   # a piece of a word a line breaks gives the whole word's parts
        if W is not None and k in W:
            V = W[k]['v']; new = set(ids)
            if 'dictionary' in V and len(jsonio.senses(V['dictionary'])) > 1:
                old = {s['id'] for s in jsonio.senses(V['dictionary'])}
                if not old <= new: say(k, f'the dictionary\'s numbers {sorted(old)} must all stay (the marks of every work name them); give a new meaning the next number')
            for lab, byw in W[k]['marks'].items():
                if lab == 'dictionary' or len(S) == 1: continue   # the dictionary's numbers stay; one meaning: its marks go
                M = maps.get(k, {}).get(lab); C = collections.Counter()
                for c in byw.values(): C.update(c)
                if M is None: say(k, f'"{lab}" has marked places ({dict(C)}): maps.json needs {{"{k}": {{"{lab}": {{old number: new number(s)}}}}}}'); continue
                bad = [i for i in C if str(i) not in M and i not in M]
                if bad: say(k, f'{lab}: the map leaves out the marked numbers {bad}')
    for k, Mk in maps.items():
        if k not in keys: continue   # join.maps.json holds the maps of every batch of the round
        new = {s['id'] for s in jsonio.senses(E.get(k, {}))}
        for w, M in Mk.items():
            if W is not None and k in W and (w not in W[k]['v'] or w == 'dictionary'): say(k, f'a map for "{w}", which is not a label of this word\'s entries (or is the dictionary\'s, whose numbers stay)')
            tgt = [t for v in M.values() for t in (v if isinstance(v, list) else [v])]
            if not set(tgt) <= new: say(k, f'{w}: the map names numbers the entry has not: {sorted(set(tgt) - new)}')
    return out

def merged(d):
    """merged.json for the one-voice reader: every entry of the folder's batches as it stands, with its batch number."""
    out = {}
    for f in sorted(glob.glob(os.path.join(d, 'batch-*.keys.json'))):
        n = os.path.basename(f)[6:-10]
        if os.path.exists(os.path.join(d, f'batch-{n}.json')):
            for k, e in written(d, n)[2].items(): out[k] = {'batch': n, **e}
    json.dump(out, open(os.path.join(d, 'merged.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(out), 'entries in', os.path.join(d, 'merged.json'))

def ready(d, nums, W, src):
    bad = [f'{n}: not written or not reviewed' for n in nums if not (os.path.exists(os.path.join(d, f'batch-{n}.json')) and os.path.exists(os.path.join(d, f'batch-{n}.review.json')))]
    if bad: sys.exit('\n'.join(bad))
    bad = [x for n in nums for x in faults(d, n, W, src)]
    if bad: sys.exit('\n'.join(bad[:80]) + f'\n{len(bad)} failures')

def apply(d, nums=None):
    lib = os.path.join(ROOT, 'library'); D, OWN, W = catalogue(lib); src = J(SRC) if os.path.exists(SRC) else {}
    nums = nums or [os.path.basename(f)[6:-10] for f in sorted(glob.glob(os.path.join(d, 'batch-*.keys.json')))]
    ready(d, nums, W, src)
    P = {w: p for w, p, _ in works(lib)}
    plan = collections.defaultdict(dict)   # work → token → ("keep" | "drop" | map dict | ("fill", number))
    done = 0; gained = []
    for n in nums:
        _, _, E, maps = written(d, n)
        for k, e in E.items():
            if k not in W: print('no longer a word of any verse, left out:', k); continue
            info = W[k]; e = {x: e[x] for x in ('senses', 'hi', 'en', 'r', 'g', 'p') if x in e}; n_new = len(jsonio.senses(e))
            for lab, sp in info['keys'].items():   # every spelling's entry, in the dictionary and in every own list, gives way to the one
                w0 = lab.split(':')[0]
                if w0 == 'dictionary': D.pop(sp, None)
                else: OWN[w0].pop(sp, None)
                src.pop(sp, None)
            D[k] = e; done += 1
            for (w, t), lab in info['use'].items():
                if n_new == 1: plan[w][t] = 'drop'
                elif lab == 'dictionary': plan[w][t] = 'keep'
                elif maps.get(k, {}).get(lab) is not None:
                    M = maps[k][lab]
                    if lab not in info['marks'] and len(jsonio.senses(info['v'][lab])) == 1: plan[w][t] = ('fill', M.get('1', M.get(1)), [vid for ww, vid, q in info['at'] if ww == w and q == t])
                    else: plan[w][t] = M
                else: plan[w][t] = 'drop'
            if n_new > 1 and any(v != 'dictionary' for v in info['use'].values()): gained.append(k)
    # the marks: each place's number follows its entry's map; a word left with one meaning needs none
    for w, T in plan.items():
        f = os.path.join(ROOT, 'tools', 'works', w, 'senses.json'); M = J(f) if os.path.exists(f) else {}
        for vid, m in M.items():
            for tok in list(m):
                act = T.get(tok.split('@')[0])
                if act is None or act == 'keep' or isinstance(act, tuple): continue
                if act == 'drop': del m[tok]; continue
                V = m[tok] if isinstance(m[tok], list) else [m[tok]]
                new = sorted({t for i in V for x in [act.get(str(i), act.get(i))] if x is not None for t in (x if isinstance(x, list) else [x])})
                if new: m[tok] = new[0] if len(new) == 1 else new
                else: del m[tok]
        for t, a in T.items():   # an own entry of one meaning, unmarked: its map marks every place of its work
            if isinstance(a, tuple) and a[1] is not None:
                for vid in a[2]: M.setdefault(vid, {}).setdefault(t, a[1])
        if M or os.path.exists(f):
            order_ = [x['id'] for x in J(os.path.join(lib, P[w], 'work.json'))['items']]
            jsonio.dump_marks(f, {i: m for i, m in M.items() if m}, order_)
    write_back(D, OWN, src)
    print(done, 'words written into tools/glossary/sa.json')
    # the works whose marks changed are exported again, so library/ holds them (what the app is given of the
    # dictionary is cut by the build)
    import subprocess
    changed = sorted(plan)
    if changed: subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'works', 'export.py')] + changed, check=True)
    if gained: print(len(gained), 'words now have meanings to mark in some work:', ' '.join(gained[:30]))

def deliver_one(out, wid, path, lib=os.path.join(ROOT, 'library')):
    """What the app is given for one work exported into `out` (a test's copy loaded by part, tools/site/split_fixture.py),
    beside the shared files of `lib` as the build made them."""
    LANGS = J(os.path.join(lib, 'glossary', 'languages.json')); clean = word_rule(); D = masters(); O = own_lists().get(wid, {})
    meaning = {c for c, L in LANGS.items() if L.get('meaning')}
    shared = {c: set(J(f)) for c in D for f in [os.path.join(lib, 'glossary', c + '.json')] if os.path.exists(f)}
    R = {c: Reach(D.get(c, {}), LANGS[c]) for c in LANGS}; w = J(os.path.join(out, path, 'work.json')); byp = w.get('load') == 'parts'
    need, V = {}, {}
    for x in w['items']:
        lg = x.get('l', w['lang']); k = x['p'] if byp else None
        S = need.setdefault(k, {}); Vp = V.setdefault(k, {}).setdefault(lg, set())
        for line in x['v']:
            for t in line.split():
                q = clean(t)
                if not q: continue
                Vp.add(standard.fold(q))
                for c in [lg] + LANGS[lg].get('fallback', []): S.setdefault(c, set()).update(R[c].keys(q))
    MW = meaning_words(out, path, w)
    if not byp:
        if O: jsonio.dump_library(out, f'{path}/glossary.json', O)
        return
    files = []
    for k in range(len(w['partitions'][0]['list'])):
        P = {}; nd = need.get(k, {}); folded = V.get(k, {}); seen_ = {lg: P_.get(k, set()) for lg, P_ in MW.items()}
        for lg, Ol in O.items():
            E = {q: v for q, v in Ol.items() if (q in seen_.get(lg, ()) if v.get('hard') else standard.fold(q) in folded.get(lg, ()))}
            if E: P[lg] = E
        for c, Dc in D.items():
            if c in meaning: continue
            K = nd.get(c, set()) - shared.get(c, set())
            E = {q: v for q, v in Dc.items() if q in K and q not in P.get(c, {})} if K else {}
            if E: P.setdefault(c, {}).update(E)
        files.append(P)
    if any(files):
        for k, P in enumerate(files): jsonio.dump_library(out, f'{path}/glossary/{k}.json', P)

if __name__ == '__main__':
    a = sys.argv[1:]
    g = lambda f, d=None: a[a.index(f) + 1] if f in a else d
    if a[:1] == ['deliver']: deliver(lib=g('--lib') or os.path.join(ROOT, 'library'), out=g('--out'))
    elif a[:1] == ['status']: status('--slots' in a)
    elif a[:1] == ['slots']: make_slots(int(a[1]))
    elif a[:1] == ['move']: move()
    elif a[:1] == ['batches'] and len(a) > 1: batches(a[1], int(g('--slot')), int(g('--size', 80)), int(g('--max')) if g('--max') else None)
    elif a[:1] == ['check'] and len(a) > 2:
        D, OWN, W = catalogue(); src = J(SRC) if os.path.exists(SRC) else {}
        b = [x for n in a[2:] for x in faults(a[1], n, W, src)]; print('\n'.join(b[:80])); print(len(b), 'failures'); sys.exit(bool(b))
    elif a[:1] == ['apply'] and len(a) > 1: apply(a[1], a[2:] or None)
    elif a[:1] == ['merged'] and len(a) > 1: merged(a[1])
    else: sys.exit(__doc__)
