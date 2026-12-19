"""What the build writes into the documents: docs/WORKS.md, docs/PENDING.md (what each work still lacks) and the script list of
tools/README.md. docs/WORKS.md: every work, by tradition and genre, with its structure, numbering, sources and recordings, in one table.

    python3 tools/site/catalogue.py        (build.py runs it; the CI fails when the committed file differs)

Made from library/ (the shelf, each work.json and its sources) and tools/works/<work>/audio/ (how each recording is
timed), so it always says what the library is: never edit docs/WORKS.md by hand. Its last section lists what is not yet
the same in every work (a meaning not given line by line, word meanings still partial, a recording not yet timed by the
forced aligner), so the gaps are seen where the works are.
"""
import ast, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
LIB = os.path.join(ROOT, 'library'); WORKS = os.path.join(ROOT, 'tools', 'works')
OUT = os.path.join(ROOT, 'docs', 'WORKS.md')
BUILTIN = {'cau': 'Chaupai', 'do': 'Doha', 'so': 'Soratha', 'cha': 'Chhand', 'shloka': 'Shloka'}

def j(p): return json.load(open(p, encoding='utf-8'))

def leaves(nodes, trail=()):
    for n in nodes:
        if 'work' in n: yield n, trail
        else: yield from leaves(n.get('children', []), trail + (n,))

def covered(path, src):
    """How many verses a meaning source covers as published (library/<path>/meanings/<src>.json, and its parts for a work loaded
    by part): a work that takes verses from another (the Sundarkand from the Manas) has their meanings there, not in its own file."""
    f = os.path.join(LIB, path, 'meanings', src + '.json')
    if not os.path.exists(f): return 0
    ids = set(j(f).get('m', {}))
    for q in glob.glob(os.path.join(LIB, path, 'meanings', src, '*.json')): ids |= set(j(q).get('m', {}))
    return len(ids)

def cited(w):
    """How a verse is cited, with the work's own example: the first verse whose citation has every level."""
    C = w.get('cite') or {}; by = C.get('by', ['n'])
    name = {'part': 'part', 'sec': (C.get('sec') or {}).get('en', 'section').lower(), 'n': 'verse'}
    ex = next((it for it in w['items'] if it.get('c') and it['c'].count('.') == len(by) - 1), None)
    s = '.'.join(name[x] for x in by)
    if C.get('types'): s += '; ' + ', '.join(f"{t} by {'.'.join(name[x] for x in v)}" for t, v in sorted(C['types'].items()))
    return s + (f" (`{ex['c']}`)" if ex else '')

def audio(wid, path):
    out = []
    for f in sorted(glob.glob(os.path.join(LIB, path, 'audio', '*.json'))):
        a = j(f); d = os.path.join(WORKS, wid, 'audio', a['id']); src = j(os.path.join(d, 'source.json')) if os.path.exists(os.path.join(d, 'source.json')) else {}
        ready = [f for f in glob.glob(os.path.join(d, 'alignment', '*.json')) if not f.endswith('windows.json')]
        how = 'taken from ' + src['take'] if src.get('take') else 'confirmed by the owner, no alignment: ' + src.get('alignment_reason', {}).get('en', '') if src.get('alignment') == 'none' else 'MMS' if os.path.exists(os.path.join(d, 'alignment.json')) else 'transcript; MMS run, not yet used: alignment/score.md' if ready else 'transcript'
        own = len(a.get('confirmed') or [])
        out.append(f"{a['id']} ({how}{f', {own} confirmed' if own else ''}{', draft' if a.get('status') == 'draft' else ''}{', review' if src.get('status') == 'review' else ''})")
    return out

def main():
    shelf = j(os.path.join(LIB, 'index.json')); langs = j(os.path.join(LIB, 'glossary', 'languages.json'))
    L = lambda c: langs.get(c, {}).get('name', {}).get('en', c)
    rows, gaps = {}, {'lines': [], 'words': [], 'alignment': [], 'noaudio': []}
    for leaf, trail in leaves(shelf):
        w = j(os.path.join(LIB, leaf['path'], 'work.json')); wid = w['id']
        tradition, genre = trail[0], trail[1]
        types = {**BUILTIN, **{k: v['name']['en'] for k, v in (w.get('types') or {}).items()}}
        used = sorted({it['y'] for it in w['items']}, key=lambda t: [it['y'] for it in w['items']].index(t))
        vl = sorted({it.get('l', w['lang']) for it in w['items']}, key=lambda c: (c != w['lang'], c))
        S = w.get('sources') or {}
        mean = '; '.join(f"{k}: " + ', '.join(s['id'] for s in S[k]) for k in S if k not in ('au', 'cm') and S[k])
        if S.get('cm'): mean += '; commentary: ' + ', '.join(s['id'] for s in S['cm'])
        ours = [s for k in S if k not in ('au', 'cm') for s in S[k] if s['id'].endswith('-scriptures')]
        lines = 'one line each' if ours and not any(len(it['v']) > 1 for it in w['items']) else 'yes' if ours and all(s.get('lines') for s in ours) else 'some' if any(s.get('lines') for s in ours) else 'no' if ours else '—'
        au = audio(wid, leaf['path'])
        nsec = len({it['s'] for it in w['items']})
        struct = f"{len(w['partitions'][0]['list'])} {w['partitions'][0]['name']['en'].lower()} › {nsec} sections › {len(w['items'])} verses"
        rows.setdefault((tradition['id'], tradition['title']['en']), {}).setdefault((genre['id'], genre['title']['en']), []).append(
            f"| {leaf['title']['en']} (`{wid}`) | `{leaf['path']}` | {', '.join(L(c) for c in vl)} | {struct} | {', '.join(f'{types.get(t, t)} (`{t}`)' for t in used)} | {cited(w)} | {mean or '—'} | {lines} | {'partial' if w.get('words') == 'partial' else 'every word'} | {'; '.join(au) or 'none'} |")
        if ours and lines not in ('yes', 'one line each'): gaps['lines'].append(wid)
        if w.get('words') == 'partial': gaps['words'].append(wid)
        gaps['alignment'] += [f'{wid}/{x.split(" ")[0]}' + (' (MMS run, not yet used)' if 'MMS run' in x else '') for x in au if '(transcript' in x]
        if not au: gaps['noaudio'].append(wid)
    md = ['# The works', '', 'Generated by `tools/site/catalogue.py` from `library/` and `tools/works/` (`build.py` runs it); never edit it by hand.',
          'Every work is part › section › verse (`docs/LIBRARY.md` §2); a work\'s own README says why its levels are what they are.', '',
          'Columns: the work and its permanent id · its shelf path (tradition first, the same in `scriptures-data`) · the languages of its verses, the work\'s own first · its levels · its verse types · how a verse is cited (`work.json` → `cite`; the example is the work\'s own) · its meaning sources by language, the default first · whether our own meanings are given line by line · word meanings · its recordings and how their starts are timed (`tools/audio/METHOD.md`: MMS, the forced aligner, or the transcript alone; how many the owner confirmed).', '']
    for (tid, tname), genres in rows.items():
        md += [f'## {tname} (`{tid}`)', '']
        for (gid, gname), rs in genres.items():
            md += [f'### {gname} (`{tid}/{gid}`)', '', '| Work | Path | Languages | Levels | Verse types | Cited as | Meanings | Line by line | Word meanings | Recordings |', '|---|---|---|---|---|---|---|---|---|---|'] + rs + ['']
    md += ['## Not yet the same in every work', '',
           f"- **Our meanings not yet line by line** (\"Meaning per line\" shows only where they are): {', '.join(f'`{x}`' for x in gaps['lines']) or 'none'}.",
           f"- **Word meanings still partial** (`\"words\": \"partial\"`): {', '.join(f'`{x}`' for x in gaps['words']) or 'none'}.",
           f"- **Recordings timed from the transcript alone, not yet by MMS** (`tools/audio/METHOD.md`, step 2): {', '.join(f'`{x}`' for x in gaps['alignment']) or 'none'}.",
           f"- **Works without a recording**: {', '.join(f'`{x}`' for x in gaps['noaudio']) or 'none'}.", '']
    text = '\n'.join(md)
    if not os.path.exists(OUT) or open(OUT, encoding='utf-8').read() != text:
        open(OUT, 'w', encoding='utf-8').write(text)
    return text

PENDING = os.path.join(ROOT, 'docs', 'PENDING.md')

LINE_FLAG = {'unsung': 'with more than a quarter of their lines not found', 'title': 'perhaps not the verse the video title names',
             'beyond': 'sung on past the verse'}   # tools/audio/alignment_merge.py, to-hear.json "flags"

def pending():
    """docs/PENDING.md: what each work still lacks, so work can be picked up as time and Claude's bandwidth allow. Made from the
    same files as docs/WORKS.md; never edited by hand."""
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'meanings')); import word_marks
    shelf = j(os.path.join(LIB, 'index.json'))
    rows, count = [], {}
    def note(k): count[k] = count.get(k, 0) + 1
    for leaf, trail in leaves(shelf):
        w = j(os.path.join(LIB, leaf['path'], 'work.json')); wid = w['id']; n = len(w['items'])
        S = w.get('sources') or {}
        ours, state = {}, 'none'
        for lg in ('hi', 'en', 'pa'):
            f = os.path.join(WORKS, wid, 'meanings', lg, 'scriptures.json')
            if os.path.exists(f):
                m = j(f); ours[lg] = (covered(leaf['path'], lg + '-scriptures'), 'drafts' in (m.get('about') or '') and 'until a reviewed meaning' in (m.get('about') or ''))
        copied = [s['id'] for k in S if k not in ('au', 'cm') for s in S[k] if not s['id'].endswith('-scriptures')]
        todo = []
        if not ours:
            todo.append('our meanings: none' + (f" (copied: {', '.join(copied)})" if copied else ', and no meaning at all')); note('no meaning of ours')
        else:
            short = [lg for lg, (c, _) in ours.items() if c < n]
            if short: todo.append('our meanings: ' + ', '.join(f'{lg} {ours[lg][0]}/{n}' for lg in short)); note('our meanings incomplete')
            if any(d for _, d in ours.values()): todo.append("our meanings: the owner's drafts, not yet reviewed"); note('meanings still drafts')
            lines = [s for k in S if k not in ('au', 'cm') for s in S[k] if s['id'].endswith('-scriptures')]
            multi = any(len(it['v']) > 1 for it in w['items'])   # a work whose every verse is one line (a namavali of single names) has its meaning under its line already
            if multi and lines and not all(s.get('lines') for s in lines): todo.append('meaning not line by line'); note('meaning not line by line')
        if 'hi' not in ours and not S.get('hi') and w.get('lang') != 'pa': todo.append('no Hindi meaning'); note('no Hindi meaning')   # Gurbani needs no Hindi (the owner: no Hindi and no grammar for the Granth)
        if 'en' not in ours and not S.get('en'): todo.append('no English meaning'); note('no English meaning')
        if w.get('words') == 'partial': todo.append('word meanings partial'); note('word meanings partial')
        done, places = word_marks.marked(wid)   # a tapped word shows only the meaning it has there once its place is marked (docs/PLAYBOOK.md §5)
        if done < places: todo.append(f'which meaning a word has: {places - done:,} of {places:,} places to mark'); note('words to mark with the meaning they have in the verse')
        g = os.path.join(LIB, leaf['path'], 'glossary.json')
        if os.path.exists(g):
            G = j(g); ents = [e for lg in G.values() if isinstance(lg, dict) for e in lg.values() if isinstance(e, dict)]
            if len(ents) >= 100 and sum(1 for e in ents if not e.get("g") and not any("g" in s for s in e.get("senses", []))) > len(ents) / 2: todo.append('word meanings: root and grammar to write'); note('root and grammar to write')
        au = audio(wid, leaf['path'])
        if not au: todo.append('no recording'); note('no recording')
        else:
            if any('(transcript' in x for x in au): todo.append('a recording timed from the transcript alone'); note('recording not yet timed by MMS')
            chk = 0
            # the starts the app lists to check (the published recording's "check", tools/audio/make_timings.py): a recording
            # published for review (source.json "status": "review") lists every start not yet confirmed, beyond what to-hear.json flags
            for d in glob.glob(os.path.join(WORKS, wid, 'audio', '*', 'source.json')):
                s = j(d)
                if s.get('alignment') == 'repeat-search': continue   # timed line by line: its own entry below
                p = os.path.join(LIB, leaf['path'], 'audio', s['id'] + '.json')
                if os.path.exists(p): chk += len(j(p).get('to_hear', []))
            if chk: todo.append(f'{chk} starts to hear')
            for d in sorted(glob.glob(os.path.join(WORKS, wid, 'audio', '*', 'source.json'))):
                s = j(d); sd = os.path.dirname(d)
                if s.get('status') == 'draft': todo.append(f"recording {s['id']} a draft: {s.get('status_reason', {}).get('en', '')}"); note('recording a draft')
                if s.get('alignment') == 'repeat-search' and os.path.exists(os.path.join(sd, 'to-hear.json')):
                    # a source timed line by line (tools/audio/METHOD.md, "Line by line"): what it sings, what its checks flag
                    A = j(os.path.join(LIB, leaf['path'], 'audio', s['id'] + '.json')); c = j(os.path.join(sd, 'to-hear.json'))
                    timed = {i for v in j(os.path.join(sd, 'alignment-lines.json')).values() for i in v}
                    why = ', '.join(f"{len(v)} {LINE_FLAG.get(k, k)}" for k, v in c.get('flags', {}).items() if v)
                    todo.append(f"recording {s['id']} (line by line{', live for review' if s.get('status') == 'review' else ''}): sings {len(A['at'])} of {n} verses, "
                                f"{len(timed)} with line times; {len(c.get('ids', []))} verses to hear" + (f' ({why})' if why else ''))
                    note('recording line by line, verses to hear')
                for x in s.get('pending') or []: todo.append(f"recording {s['id']}: {x}")
                if s.get('pending'): note('recording: for the owner to decide')
        # reconciliation.md → "The recording": verses its recording sings as another written witness prints them; the text
        # changes only when a second written source, independent of that one, agrees (docs/PLAYBOOK.md §3, the witness rule)
        rc = os.path.join(WORKS, wid, 'reconciliation.md')
        if os.path.exists(rc):
            sec = open(rc, encoding='utf-8').read().split('## The recording', 1)
            m = re.search(r'Sung with words that another written witness prints[^:]*: ([^\n]*)', sec[1]) if len(sec) > 1 else None
            if m:   # an āratī and a chālīsā alike
                ids = re.findall(r'`([^`]+)`', m.group(1))
                todo.append(f"sung as one written witness prints it in {len(ids)} verse{'s' if len(ids) > 1 else ''} ({', '.join(ids)}): a second independent written source decides whether the text changes")
                note('sung as one written witness prints it: a second written source to find')
        if not leaf.get('intro'): todo.append('no About introduction'); note('no About introduction')
        if n > 50 and not w.get('topics') and not any(x.get('vt') for x in w['items']): todo.append('no topics'); note('no topics')
        rows.append(f"| {leaf['title']['en']} (`{wid}`) | {n} | {'; '.join(todo) or '—'} |")
    md = ['# What each work still lacks', '', 'Generated by `tools/site/catalogue.py` from `library/` and `tools/works/` (`build.py` runs it); never edit it by hand. Pick work from here as time and bandwidth allow; how each kind is done is in `docs/HOW-TO.md`.', '',
          '## In short', '', '| Gap | Works |', '|---|---|'] + [f'| {k} | {v} |' for k, v in sorted(count.items(), key=lambda x: -x[1])] + ['',
          '## Who does what', '',
          '- **Claude, with bandwidth:** our meanings (written, or drafts reviewed: the four steps of `docs/HOW-TO.md`), splitting a meaning line by line (`tools/meanings/LINES-BRIEF.md`), word meanings and their root and grammar, which meaning a word has in each verse (only once our reviewed meanings are there), About introductions (from the verses, the README and reliable web sources; live once checked against the verses and confirmed online), topic titles.',
          '- **Claude, when a tool allows:** a draft recording waiting for MMS (`tools/audio/METHOD.md`; its model downloads from `dl.fbaipublicfiles.com`), each draft as its row says; a second independent written source for a verse sung as one witness prints it (`docs/PLAYBOOK.md` §3, the witness rule; each work\'s `reconciliation.md` → "The recording").',
          '- **The owner:** a recording for a work that has none (its audio file into `scriptures-data`; the timing then runs by itself; for the āratīs and chālīsās, his search found none to match the text, so a link to the right video), the starts and verses to hear (☰ › More settings › Audio timing, on an admin phone), what a recording\'s `source.json` \"pending\" leaves to him (which verse a video sings, say), a source a text or a meaning needs.', '',
          '## By work', '', '| Work | Verses | Still to do |', '|---|---|---|'] + rows + ['']
    text = '\n'.join(md)
    if not os.path.exists(PENDING) or open(PENDING, encoding='utf-8').read() != text:
        open(PENDING, 'w', encoding='utf-8').write(text)

def scripts():
    """tools/README.md, "Every script": each shared script with the first words of its own description, between the markers."""
    p = os.path.join(ROOT, 'tools', 'README.md'); text = open(p, encoding='utf-8').read(); rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', '**', '*.py'), recursive=True)):
        name = os.path.relpath(f, os.path.join(ROOT, 'tools')).replace(os.sep, '/')
        if name.startswith('works/') and name.count('/') > 1: continue   # a work's own scripts: its README
        m = re.match(r'\s*(?:#[^\n]*\n\s*)*[rR]?"""(.*?)"""', open(f, encoding='utf-8').read(), re.S); P = [' '.join(x.split()) for x in (m[1] if m else '').split('\n\n')]
        d = next((x for x in P if x and not x.startswith('python3 ')), '')
        if not d: sys.exit(f'APP PROBLEM: tools/{name} does not say at its top what it does (tools/README.md lists it)')
        d = re.split(r'(?<=[a-z)\]"`”])\. (?=\S)|\.$', d)[0].rstrip(':'); rows.append(f"| `{name}` | {d.replace('|', '/')} |")
    a, z = '<!-- scripts: made by tools/site/catalogue.py from the scripts; do not edit -->', '<!-- /scripts -->'
    if a not in text or z not in text: sys.exit('APP PROBLEM: tools/README.md lacks the markers of "Every script"')
    new = text[:text.index(a) + len(a)] + '\n| Script | What it does |\n|---|---|\n' + '\n'.join(rows) + '\n' + text[text.index(z):]
    if new != text: open(p, 'w', encoding='utf-8').write(new)

if __name__ == '__main__': main(); pending(); scripts(); print('docs/WORKS.md, docs/PENDING.md and the script list of tools/README.md written')
