"""One exporter for every work: tools/works/<work>/ → library/<path>/. The folder's format is in tools/works/README.md.

    python3 tools/works/export.py                 every work, each after the works it takes verses from
    python3 tools/works/export.py manas sundarkand
    python3 tools/works/export.py --out DIR …     write into DIR (a copy of library/) instead of library/

Writes   library/<path>/work.json                 the manifest's fields, the verses (text.txt) and the topics
         library/<path>/meanings/<lang>-<src>.json one per meaning source (meanings/<lang>/<src>.json)
         library/<path>/commentary/<lang>-<src>.json one per commentary (commentary/<lang>/<src>.json), in the same format
         library/<path>/glossary.json             the work's own senses of words (glossary/<lang>.json), if any
         library/<path>/senses.json               which of a word's meanings each verse has (senses.json), if marked
A work with "load": "parts" (a big work, read one part at a time) has each meaning source as a header
meanings/<lang>-<src>.json plus meanings/<lang>-<src>/<part index>.json (a commentary the same, under commentary/), and its own senses as glossary/<part index>.json (its marks as senses/<part index>.json)
(docs/LIBRARY.md §3, §5), so a phone fetches only the parts it opens.
The recordings' timings (library/<path>/audio/<src>.json) are made by tools/audio/make_timings.py.
Every file goes through the writing standard (tools/jsonio.py → tools/text/standard.py). It stops on anything wrong:
an unknown verse, type, part or work; a verse without lines; a meaning for a verse the work does not have; our own
meanings missing a verse (unless the source is `partial`) or sharing a run of 10+ words with a copied source.
`sources` (and `glossary` and `senses` in work.json) are added by tools/site/build.py.
"""
import glob, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
sys.path.insert(0, HERE); import links
sys.path.insert(0, os.path.join(REPO, 'tools', 'meanings')); import versenum, overlap, hard_words
sys.path.insert(0, os.path.join(REPO, 'tools', 'text')); import standard, cite

# the title of our own meanings (source "scriptures") in each language, when its file gives none
OUR_TITLE = {'hi': {'hi': 'भावार्थ — शास्त्र', 'en': 'Hindi meaning — Scriptures'},
             'en': {'hi': 'अंग्रेज़ी अर्थ — शास्त्र', 'en': 'English meaning — Scriptures'},
             'pa': {'hi': 'पंजाबी अर्थ — शास्त्र', 'en': 'Punjabi meaning — Scriptures'}}
OUR_PA = {'cm': 'ਵਿਆਖਿਆ — ਧਰਮ ਗ੍ਰੰਥ', 'pa': 'ਪੰਜਾਬੀ ਅਰਥ — ਧਰਮ ਗ੍ਰੰਥ', 'en': 'ਅੰਗਰੇਜ਼ੀ ਅਰਥ — ਧਰਮ ਗ੍ਰੰਥ', 'hi': 'ਹਿੰਦੀ ਅਰਥ — ਧਰਮ ਗ੍ਰੰਥ'}
BUILD_ONLY = {'path', 'include', 'topics'}   # manifest keys that steer the export and are not copied into work.json

class WorkError(Exception): pass
def need(ok, msg):
    if not ok: raise WorkError(msg)

def folders():
    return sorted(d for d in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, d, 'work.json')))

def manifest(wid):
    m = json.load(open(os.path.join(HERE, wid, 'work.json'), encoding='utf-8'))
    need(m.get('id') == wid, f'{wid}/work.json: id {m.get("id")!r} must equal the folder name')
    for f in m.get('include', []):
        extra = json.load(open(os.path.join(HERE, wid, f), encoding='utf-8'))
        m['partitions'] = m['partitions'] + extra.pop('partitions', [])   # a work's other partitions (reading plans, groupings) follow the book's own
        need(not set(extra) & set(m), f'{wid}/{f}: its keys {sorted(set(extra) & set(m))} are in work.json too')
        m.update(extra)
    return settings.work(m)[0]   # with what its shelf and the common layer set (tools/settings/)

# ---- text.txt ----
from textfile import HEAD, TAKE, renumber, unnumber   # the format of text.txt
sys.path.insert(0, os.path.join(HERE, '..', 'settings')); import settings

def takes(wid):
    """The works whose verses this work's text takes."""
    return sorted({m.group('w') for l in open(os.path.join(HERE, wid, 'text.txt'), encoding='utf-8') for m in [TAKE.fullmatch(l.strip())] if m})

def order(wids):
    """Each work after the works it takes from."""
    out, seen = [], set()
    def visit(w, path=()):
        need(w not in path, f'works take from each other in a circle: {" → ".join(path + (w,))}')
        if w in seen: return
        for t in takes(w): visit(t, path + (w,))
        seen.add(w); out.append(w)
    for w in wids: visit(w)
    return out

def read_text(wid, M, lib):
    """text.txt → (items, topics, taken {item id: source work})"""
    keys = [p.get('key') for p in M['partitions'][0]['list']]
    part, sec, lang, topic, title = 0, None, M['lang'], None, None
    items, topics, taken = [], [], {}; lib.un_ = set(); lib.as_ = AS = {}   # un_: the verses taken without their number;  AS: a verse taken under this work's own number → its id in its own work
    def add_topic(iid):
        nonlocal topic
        if topic: topics.append({'id': iid, **topic}); topic = None
    for no, raw in enumerate(open(os.path.join(HERE, wid, 'text.txt'), encoding='utf-8'), 1):
        line = raw.strip(); where = f'{wid}/text.txt:{no}'
        if not line or line.startswith('#'): continue
        if line.startswith('@'):
            cmd, _, arg = line[1:].partition(' '); arg = arg.strip()
            if cmd == 'part': need(arg in keys, f'{where}: unknown part {arg!r} (work.json → partitions[0].list[].key)'); part = keys.index(arg)
            elif cmd == 'section': sec = arg
            elif cmd == 'lang': lang = arg
            elif cmd in ('topic', 'title'):   # a topic starts at the next verse; a verse title names the next verse alone
                f = [x.strip() for x in arg.split('|')]; need(len(f) in (2, 3) and all(f), f'{where}: @{cmd} hi | en [| pa]')
                name = {'hi': f[0], 'en': f[1], **({'pa': f[2]} if len(f) == 3 else {})}
                if cmd == 'topic': topic = name
                else: title = name
            else: need(False, f'{where}: unknown line {line!r}')
            continue
        m = TAKE.fullmatch(line)
        if m:
            need(title is None, f'{where}: a @title before a take; a taken verse brings its own')
            S = lib.work(m.group('w')); sid = [x['id'] for x in S['items']]
            need(m.group('a') in sid and (not m.group('b') or m.group('b') in sid), f'{where}: {m.group("w")} has no verse {m.group("a")} / {m.group("b")}')
            a = sid.index(m.group('a')); b = sid.index(m.group('b')) if m.group('b') else a
            run = S['items'][a:b + 1]
            if m.group('as'):   # a run counted as this book counts it: its ids, numbers, section and topic are this text's
                need(m.group('b') and sec, f'{where}: "as" needs a run and a @section')
                for k, x in enumerate(run, 1):
                    need(x['n'].isdigit(), f'{where}: {x["id"]} has no plain number to count')
                    it = {a_: v for a_, v in x.items() if a_ not in ('p', 's', 'l', 't', 'c', 'vt')}; it.update(id=f"{m.group('as')}.{k}", n=str(k), p=part, s=sec, v=renumber(x['v'], k - int(x['n'])))
                    items.append(it); taken[it['id']] = m.group('w'); AS[it['id']] = (x['id'], k - int(x['n']))
                add_topic(f"{m.group('as')}.1"); continue
            need(not m.group('un') or not m.group('b'), f'{where}: "unnumbered" is for a single verse')
            for x in run:
                it = {k: v for k, v in x.items() if k not in ('p', 'l', 't')}   # it keeps its citation c: its number is its place in its own work
                it['p'] = part
                if not m.group('b') and sec: it['s'] = sec   # a single verse joins this text's section; a run keeps its own
                if m.group('un'):
                    need(x['n'] and not re.search(r'॥[^॥]*[०-९੦-੯][^॥]*॥', ' '.join(x['v'])), f'{where}: {x["id"]} has no number to leave out, or prints it in the verse')
                    it['n'] = it['c'] = ''; lib.un_.add(it['id'])
                if x.get('l', S['lang']) != M['lang']: it['l'] = x.get('l', S['lang'])
                items.append(it); taken[it['id']] = m.group('w')
            own_first = topic is not None; add_topic(run[0]['id'])
            if m.group('b'):   # a run brings the source work's topics, named by this work's choice (work.json → topics)
                names = lib.topic_titles(m.group('w'), M.get('topics'))
                inside = [t for t in S['topics'] if sid.index(t['id']) in range(a, b + 1)]
                if not inside or inside[0]['id'] != run[0]['id']:   # the run starts inside a topic: it opens with that topic's name
                    cover = [t for t in S['topics'] if sid.index(t['id']) <= a]   # a topic runs until the next topic or titled verse
                    if cover and not any(x.get('vt') for x in S['items'][sid.index(cover[-1]['id']):a + 1]) \
                            and not (topics and topics[-1]['id'] == run[0]['id']): inside.insert(0, dict(cover[-1], id=run[0]['id']))
                if own_first: inside = [t for t in inside if t['id'] != run[0]['id']]   # this text's own topic names the run's start
                for t in inside:
                    nm = names.get(t['id'], t) if names is not None else t
                    need(names is None or t['id'] in names or t is inside[0], f'{where}: no title for topic {t["id"]} in {m.group("w")}/topics.json')
                    topics.append({'id': t['id'], 'hi': nm['hi'], 'en': nm['en'], **({'pa': nm['pa']} if nm.get('pa') else {})})
            continue
        m = HEAD.fullmatch(line)
        if m:
            need(sec, f'{where}: a verse before the first @section')
            it = {'id': m.group('id'), 'p': part, 's': sec, 'y': m.group('y'), 'n': m.group('n') or '', 'v': []}
            if lang != M['lang']: it['l'] = lang
            if title: it['vt'] = title; title = None
            items.append(it); add_topic(it['id']); continue
        need(items and items[-1]['id'] not in taken, f'{where}: a line outside a verse: {line[:40]!r}')
        items[-1]['v'].append(line)
    ids = [x['id'] for x in items]
    need(len(set(ids)) == len(ids), f'{wid}: verse ids repeat: {sorted({i for i in ids if ids.count(i) > 1})[:5]}')
    need(all(x['v'] for x in items), f'{wid}: verses without lines: {[x["id"] for x in items if not x["v"]][:5]}')
    known = set(M.get('types') or {}) | {'cau', 'do', 'so', 'cha', 'shloka'}
    need({x['y'] for x in items} <= known, f'{wid}: unknown verse types {sorted({x["y"] for x in items} - known)} (work.json → types)')
    return items, topics, taken

# ---- the library being written ----
class Lib:
    def __init__(self, out, register=True): self.out, self.cache, self.register = out, {}, register   # register: may add new verses to a work's links.json
    def path(self, wid): return manifest(wid)['path']
    def work(self, wid):
        p = os.path.join(self.out, self.path(wid), 'work.json'); need(os.path.exists(p), f'{wid} is not exported yet')
        return json.load(open(p, encoding='utf-8'))
    def meanings(self, wid, kind='meanings'):
        d = os.path.join(self.out, self.path(wid), kind)
        return {os.path.basename(f)[:-5]: jsonio.read_meanings(f) for f in glob.glob(os.path.join(d, '*.json'))}   # a source loaded by part, whole
    def topic_titles(self, wid, choice):
        """A work's topic titles by first verse id when a taking work shows "ours" (the work's topics.json), else None."""
        if choice != 'ours': return None
        return json.load(open(os.path.join(HERE, wid, 'topics.json'), encoding='utf-8'))
    def dump(self, rel, obj): return jsonio.dump_library(self.out, rel, obj)

def export(wid, lib):
    M = manifest(wid); WP = M['path']
    need(M.get('load') in (None, 'parts'), f'{wid}/work.json: load must be "parts" (meanings and own senses one file per part) or absent')
    BYPART = M.get('load') == 'parts'; NP = len(M['partitions'][0]['list'])
    need(not isinstance(M.get('sections'), dict) or all(isinstance(v, dict) and isinstance(v.get('hi'), str) and isinstance(v.get('en'), str) and isinstance(v.get('pa', ''), str) for v in M['sections'].values()),
         f'{wid}/work.json: sections maps a section id to its label {{hi, en, pa?}}')
    items, topics, taken = read_text(wid, M, lib)
    try: cite.compute([x for x in items if x['id'] not in taken or x['id'] in lib.as_], M)   # every verse's number as cited (tools/text/cite.py): the one source of every number shown
    except AssertionError as e: need(False, f'{wid}/work.json: {e}')
    AS = lib.as_; ids = [x['id'] for x in items]; BYID = {x['id']: x for x in items}; own = [i for i in ids if i not in taken]
    if 'sections' in M:
        bad = sorted(set(M['sections']) - {x['s'] for x in items}); need(not bad, f'{wid}/work.json: sections names sections the text does not have: {bad[:5]}')
    work = {k: v for k, v in M.items() if k not in BYID and k not in BUILD_ONLY}
    need(M['partitions'][0].get('kind') == 'book' and all(p.get('kind') in ('plan', 'grouping') for p in M['partitions'][1:]), f'{wid}/work.json: partitions are the book\'s own first, then plans and groupings')
    work['partitions'] = [{**M['partitions'][0], 'list': [{k: v for k, v in p.items() if k != 'key'} for p in M['partitions'][0]['list']]}] + M['partitions'][1:]
    tlf = os.path.join(HERE, wid, 'title-lines.json')   # a verse's title lines (the lines that name its raag, writer or form), where the work's source marks them
    if os.path.exists(tlf):
        TL = json.load(open(tlf, encoding='utf-8')); need(set(TL) <= {it['id'] for it in items}, f'{wid}/title-lines.json names a verse the work does not have')
        for it in items:
            if it['id'] in TL: need(all(0 <= k < len(it['v']) for k in TL[it['id']]), f"{wid}/title-lines.json: {it['id']} has no such line"); it['tl'] = TL[it['id']]
    work['items'] = items; work['topics'] = topics
    old = os.path.join(lib.out, WP, 'work.json')   # keep the sources list that build.py registered
    if os.path.exists(old) and 'sources' in (o := json.load(open(old, encoding='utf-8'))): work['sources'] = o['sources']   # a work not on the shelf has none
    lib.dump(WP + '/work.json', work)
    # ---- link numbers (tools/works/links.py): a shared link names a verse, section or part by its permanent number ----
    R, changed = links.update(links.load(wid), items, M)
    if changed:
        need(lib.register, f'{wid}/links.json does not register every verse, section and part: run python3 tools/works/links.py {wid} (export.py into library/ does it)')
        links.save(wid, R)
    G = links.load_global()   # its library-wide numbers too (s.craadle.org/5170)
    if links.update_global(G, wid, R):
        need(lib.register, f'tools/works/links-global.json does not number every verse and part of {wid}: run python3 tools/works/links.py (export.py into library/ does it)')
        links.save_global(G)
    shutil.rmtree(os.path.join(lib.out, WP, 'links'), ignore_errors=True)
    done = json.load(open(os.path.join(lib.out, WP, 'work.json'), encoding='utf-8'))['items']   # the verses as written, after the standard
    for rel, obj in links.library_files(R, done, M).items(): lib.dump(f'{WP}/{rel}', obj)

    # ---- meanings (meanings/<lang>/<src>.json) and commentaries (commentary/<lang>/<src>.json): one format, two kinds ----
    nsrc = {}
    for KIND in ('meanings', 'commentary'):
        CM = KIND == 'commentary'   # a commentary: no verse number to end it, and it need not cover every verse
        have = set()
        srcs = {}
        for f in sorted(glob.glob(os.path.join(HERE, wid, KIND, '*', '*.json'))):
            lg = os.path.basename(os.path.dirname(f)); src = os.path.basename(f)[:-5]
            srcs[(lg, src)] = json.load(open(f, encoding='utf-8'))
        copied = {k: v for k, v in srcs.items() if v.get('copied')}
        taken_from = {}   # source work → its meaning files in the library
        for w in set(taken.values()): taken_from[w] = lib.meanings(w, KIND)
        for (lg, src), D in srcs.items():
            sid = f'{lg}-{src}'; mine = D.get('m', {})
            # our own meanings end with the verse's number (docs/PLAYBOOK.md §4): "verse" the number the verse ends with, "cite" its
            # citation (tools/text/cite.py) where the verse prints another (the Kaṭha's ॥१॥ is mantra 1.1.1); a copied source keeps its own
            need(CM or D.get('copied') or not mine or D.get('numbers') in ('verse', 'cite'), f'{wid}/{KIND}/{lg}/{src}.json: "numbers" must be "verse" or "cite" (how the verse number ends each meaning)')
            unknown = [k for k in mine if k not in BYID or k in taken]
            need(not unknown, f'{wid}/{KIND}/{lg}/{src}.json: meanings for verses this work does not write itself: {unknown[:5]}')
            if mine and not CM and not D.get('partial') and not D.get('copied'):
                miss = [i for i in own if not mine.get(i)]
                need(not miss, f'{wid}/{KIND}/{lg}/{src}.json: no meaning for {miss[:5]} (or mark the source "partial")')
            for (clg, csrc), C in copied.items():   # our own meanings never copy a copied source
                if clg != lg or csrc == src or D.get('copied'): continue
                res = overlap.check({k: versenum.joined(v) for k, v in mine.items()}, {k: versenum.joined(v) for k, v in C.get('m', {}).items()})
                bad = [r for r in res if len(r[1]) >= 10]
                need(not bad, f'{wid}/{KIND}/{lg}/{src}.json: {len(bad)} meanings share 10+ words with {csrc}, e.g. {bad[0][0] if bad else ""}: {" ".join(bad[0][1]) if bad else ""}')
                note = [r for r in res if len(r[1]) >= 6]
                if note: print(f'{wid} {sid}: {len(note)} meanings share 6–9 words with {csrc} (read them: tools/meanings/overlap.py --report)')
            m, p = {}, {}
            for i in ids:
                if i in taken:   # a taken verse: the same source of the work it comes from
                    S = taken_from[taken[i]].get(sid)
                    j, by = AS.get(i, (i, 0))
                    if S and j in S['m']:
                        m[i] = [renumber(S['m'][j][0], by)] + S['m'][j][1:]
                        if j in S.get('p', {}): p[i] = renumber(S['p'][j], by)
                        if i in lib.un_ and not CM: m[i][0] = unnumber(m[i][0]); p.update({i: unnumber(p[i])} if i in p else {})
                    continue
                if i not in mine: continue
                v = mine[i]
                if D.get('numbers'):
                    t, pcs = versenum.text_and_pieces(v, BYID[i], lg, by_n=D['numbers'] == 'cite')
                else:
                    t, pcs = (v, None) if isinstance(v, str) else (versenum.joined(v), [x.strip() for x in v])
                m[i] = [t] + ([D['footnotes'][i]] if i in D.get('footnotes', {}) else [])
                if pcs: p[i] = pcs
            title = D.get('title') or (OUR_TITLE.get(lg) if src == 'scriptures' and not CM else None)
            if title and WP.startswith('sikhism/') and src == 'scriptures': title = dict(title, pa=OUR_PA['cm' if CM else lg])   # Gurbani's own pages are in Punjabi too
            if not title:   # a source with no entries of its own: the same source of the work its verses come from
                title = next((tf[sid]['title'] for tf in taken_from.values() if sid in tf), None)
            if not m and not mine and taken:   # a source of taken verses whose work has none for them yet (the Granth's Ramkali):
                print(f'{wid} {sid}: waits for {", ".join(sorted(set(taken.values())))} to have it for these verses')   # it joins once that work has them
                continue
            need(title, f'{wid}/{KIND}/{lg}/{src}.json: needs a title')
            need(m, f'{wid}/{KIND}/{lg}/{src}.json: no meaning for any verse')
            head = {'id': sid, 'lang': lg, 'order': D['order'], 'title': title}
            pdir = os.path.join(lib.out, WP, KIND, sid)
            if os.path.isdir(pdir): shutil.rmtree(pdir)
            if BYPART:   # a header (an empty "m", so an app that does not know parts shows no meaning rather than failing), then one file per part
                lib.dump(f'{WP}/{KIND}/{sid}.json', {**head, 'load': 'parts', 'm': {}})
                for k in range(NP):
                    part = {**head, 'part': k, 'm': {i: v for i, v in m.items() if BYID[i]['p'] == k}}
                    pk = {i: v for i, v in p.items() if BYID[i]['p'] == k}
                    if pk: part['p'] = pk
                    lib.dump(f'{WP}/{KIND}/{sid}/{k}.json', part)
            else:
                out = {**head, 'm': m}
                if p: out['p'] = p
                lib.dump(f'{WP}/{KIND}/{sid}.json', out)
            have.add(sid + '.json')
        for f in glob.glob(os.path.join(lib.out, WP, KIND, '*.json')):   # a source removed from the folder leaves the library too
            if os.path.basename(f) not in have: os.remove(f)
        for f in glob.glob(os.path.join(lib.out, WP, KIND, '*', '')):
            if os.path.basename(os.path.dirname(f)) + '.json' not in have: shutil.rmtree(f)
        nsrc[KIND] = len(srcs)
        if CM and not srcs and os.path.isdir(os.path.join(lib.out, WP, KIND)) and not os.listdir(os.path.join(lib.out, WP, KIND)): os.rmdir(os.path.join(lib.out, WP, KIND))

    # ---- the work's own senses of words: glossary/<lang>.json ----
    senses = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(HERE, wid, 'glossary', '*.json')))}
    words, pwords = {}, [{} for _ in range(NP)]   # the words of the verses (and of each part's verses), as looked up
    for x in items:
        for l in x['v']:
            for t in l.split():
                f = standard.fold(standard.SVARA.sub('', re.sub(r"[।॥|,.;:!?\-—‘’“”'\"()\[\]०-९੦-੯0-9]", '', t)))
                words.setdefault(x.get('l', M['lang']), set()).add(f); pwords[x['p']].setdefault(x.get('l', M['lang']), set()).add(f)
    # a hard word of the work's own meanings ("hard": true, tappable in the Hindi or English meaning) is reached from a word of
    # those meanings, as the app reaches it (tools/meanings/hard_words.py forms)
    said, psaid = {}, [{} for _ in range(NP)]
    for lg in senses:
        ms = [json.load(open(f, encoding='utf-8')).get('m') or {} for f in glob.glob(os.path.join(HERE, wid, 'meanings', lg, '*.json'))]
        heard = lambda text: {f for w in hard_words.WORD[lg].findall(text) for f in hard_words.forms(w, lg)} if lg in hard_words.WORD else set()
        said[lg] = heard(json.dumps(ms, ensure_ascii=False))
        if BYPART:
            for k in range(NP): psaid[k][lg] = heard(json.dumps([{i: v for i, v in m_.items() if i in BYID and BYID[i]['p'] == k} for m_ in ms], ensure_ascii=False))
    for lg, D in senses.items():   # a word as the app looks it up (standard.fold: गङ्गा and गंगा are one word)
        # a work published before its word meanings are complete ("words": "partial") may give a sense in English only
        says = (lambda v: v.get('hi') or v.get('en')) if M.get('words') == 'partial' else (lambda v: v.get('hi') and v.get('en')); has = lambda v: all(says(s) for s in jsonio.senses(v))
        bad = [k for k, v in D.items() if not (k in said[lg] if v.get('hard') else standard.fold(k) in words.get(lg, ())) or not has(v)]
        need(not bad, f'{wid}/glossary/{lg}.json: senses of words not in any {lg} verse (or, if hard, in its {lg} meanings), or without hi and en (en alone in a work with "words": "partial"): {bad[:5]}')
        shared = json.load(open(os.path.join(REPO, 'library', 'glossary', f'{lg}.json'), encoding='utf-8')) if os.path.exists(os.path.join(REPO, 'library', 'glossary', f'{lg}.json')) else {}
        said_ = lambda v: [(s.get('hi'), s.get('en')) for s in jsonio.senses(v)]
        same = [k for k, v in D.items() if k in shared and said_(shared[k]) == said_(v)]
        need(not same, f'{wid}/glossary/{lg}.json: these senses say what the shared dictionary (library/glossary/{lg}.json) already says; a work\'s own sense is only for a different one: {same[:5]}')
    gl, gd = os.path.join(lib.out, WP, 'glossary.json'), os.path.join(lib.out, WP, 'glossary')
    if os.path.exists(gl): os.remove(gl)
    if os.path.isdir(gd): shutil.rmtree(gd)
    if senses and BYPART:   # each part: the senses of the words of its verses (and the hard words of its meanings); a word in two parts is in both
        for k in range(NP):
            lib.dump(f'{WP}/glossary/{k}.json', {lg: P for lg, D in senses.items()
                for P in [{w: v for w, v in D.items() if (w in psaid[k].get(lg, ()) if v.get('hard') else standard.fold(w) in pwords[k].get(lg, ()))}] if P})
    elif senses: lib.dump(WP + '/glossary.json', senses)

    # ---- which meaning a word has in a verse: senses.json ({verse: {word: the meaning's number, or the numbers}}) ----
    mp = os.path.join(HERE, wid, 'senses.json'); marks = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {}
    bad = [i for i in marks if i not in BYID]; need(not bad, f'{wid}/senses.json: marks of verses this work does not have: {bad[:5]}')
    for s in set(taken.values()):   # a taken verse brings its marks, but for a word either work has a sense of its own for: that word this work marks itself
        d = os.path.join(lib.out, lib.path(s)); T = jsonio.read_marks(d)
        own_ = {standard.fold(w) for D in [*jsonio.read_work_glossary(d).values(), *senses.values()] for w in D}
        for i in taken:
            if taken[i] != s: continue
            m, mine = T.get(AS.get(i, (i, 0))[0], {}), marks.get(i, {})
            bad = [k for k in mine if standard.fold(k.split('@')[0]) not in own_]; need(not bad, f'{wid}/senses.json: {i} is taken from {s}, which marks these words: {bad[:5]}')
            if m or mine: marks[i] = {**{k: v for k, v in m.items() if standard.fold(k.split('@')[0]) not in own_}, **mine}
    marks = {i: m for i, m in marks.items() if m}
    sl, sd = os.path.join(lib.out, WP, 'senses.json'), os.path.join(lib.out, WP, 'senses')
    if os.path.exists(sl): os.remove(sl)
    if os.path.isdir(sd): shutil.rmtree(sd)
    if marks and BYPART:
        for k in range(NP): lib.dump(f'{WP}/senses/{k}.json', {x['id']: marks[x['id']] for x in items if x['p'] == k and x['id'] in marks})
    elif marks: lib.dump(WP + '/senses.json', {x['id']: marks[x['id']] for x in items if x['id'] in marks})

    print(f'{wid}: {len(items)} verses ({len(taken)} taken), {len(topics)} topics, {nsrc["meanings"]} meaning sources' + (f', {nsrc["commentary"]} commentaries' if nsrc['commentary'] else ''))

def main(argv):
    out = os.path.join(REPO, 'library')
    if '--out' in argv: k = argv.index('--out'); out = argv[k + 1]; argv = argv[:k] + argv[k + 2:]
    wids = argv or folders()
    unknown = [w for w in wids if w not in folders()]
    if unknown: sys.exit(f'no work folder {unknown} in tools/works')
    lib = Lib(out, register=os.path.abspath(out) == os.path.abspath(os.path.join(REPO, 'library')))   # into another folder (regen_check): read the register, never write it
    try:
        for w in order(wids): export(w, lib)
    except WorkError as e: sys.exit(f'EXPORT STOPPED: {e}')

if __name__ == '__main__': main(sys.argv[1:])
