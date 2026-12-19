"""How shared library files are written, so that sessions working in parallel merge cleanly.

A file that many works add to (library/glossary/<lang>.json, library/index.json) must not be one long line:
two branches that each add a word would always conflict. These helpers write one entry per line, sorted,
so additions from different branches land on different lines. tools/site/build.py re-writes those files
with these helpers on every build, so the format never drifts. Per-work files stay compact.
"""
import json

def dumps_lines(d):
    """A dict as one "key": value entry per line, keys sorted."""
    items = sorted(d.items())
    return '{\n' + ',\n'.join(json.dumps(k, ensure_ascii=False) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in items) + '\n}\n'

# ---- an entry's meanings (docs/LIBRARY.md §5) ----
# A word with one meaning is {"hi", "en", "pa", "g", "r"}; a word with several is {"senses": [{"id": 1, "hi", "en", …}, …]}
# beside what all of them share ("p", "hard", a "g" or "r" that is the same for all). The tools write and read the several
# meanings joined by " / " (the same order in every language); dump_glossary numbers them.
SENSE = ('hi', 'en', 'pa', 'g', 'r')

def several(text):
    """The meanings written in one text, "a / b (c / d)" → a, b (c / d): a " / " inside a bracket is the bracket's own."""
    out, d, a = [], 0, 0
    for i, c in enumerate(text):
        d = max(0, d + (c == '(') - (c == ')'))
        if c == '/' and not d and text[i - 1:i + 2] == ' / ': out.append(text[a:i - 1]); a = i + 2
    return out + [text[a:]]

def senses(e):
    """The meanings of an entry, each {"id", and its own "hi", "en", "pa", "g", "r"}; one meaning is number 1."""
    if 'senses' in e: return [{**{k: e[k] for k in ('g', 'r') if k in e}, **s} for s in e['senses']]
    return [{'id': 1, **{k: e[k] for k in SENSE if k in e}}]

def joined(e):
    """An entry with its meanings joined by " / ", as the tools write and read it."""
    if not isinstance(e, dict) or 'senses' not in e: return e
    return {**{k: ' / '.join(s[k] for s in e['senses']) for k in SENSE if all(k in s for s in e['senses'])}, **{k: v for k, v in e.items() if k != 'senses'}}

def numbered(e, old=None):
    """The entry as it is stored: meanings joined by " / " become numbered ones. A meaning `old` (the entry on disk) has
    keeps its number, since the marks of the verses (a work's senses.json) name it; a new one takes the next. Where hi, en
    and pa do not list the same number, the " / " is another wording of one meaning, and the entry stays as it is."""
    if not isinstance(e, dict) or 'senses' in e: return e
    n = {k: several(e[k]) for k in SENSE if isinstance(e.get(k), str) and e[k]}
    size = {len(n[k]) for k in ('hi', 'en', 'pa') if k in n}
    if len(size) != 1 or size == {1}: return e
    N = size.pop(); own = [k for k in SENSE if k in n and len(n[k]) == N]
    S = [{k: n[k][i] for k in own} for i in range(N)]
    was = senses(old) if isinstance(old, dict) else []; left = {x['id']: x for x in was}; top = max(left, default=0)
    say = lambda x: {(k, x[k]) for k in ('hi', 'en', 'pa') if k in x}
    for s in S:
        hit = next((i for i, x in left.items() if say(x) & say(s)), None)
        if hit is not None: s['id'] = hit; del left[hit]
    for i, s in enumerate(S):
        if 'id' not in s and len(was) == N and was[i]['id'] in left: s['id'] = was[i]['id']; del left[s['id']]   # reworded in its place
    for s in S:
        if 'id' not in s: top += 1; s['id'] = top
        o = next((x for x in (old or {}).get('senses', []) if x['id'] == s['id']), {})   # a root or grammar only some meanings have is not in the joined form
        s.update({k: o[k] for k in ('g', 'r') if k in o and k not in s and k not in e})
    return {'senses': [{'id': s['id'], **{k: s[k] for k in SENSE if k in s}} for s in S], **{k: v for k, v in e.items() if k not in own}}

def read_glossary(path):
    """A dictionary with every entry's meanings joined by " / " (joined), for a tool that prints or compares them."""
    with open(path, encoding='utf-8') as f: return {k: joined(e) for k, e in json.load(f).items()}

def dump_glossary(path, d):
    """A dictionary, one entry per line, its meanings numbered; a meaning already on disk keeps its number."""
    import os
    old = {}
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f: old = json.load(f)
    text = dumps_lines({k: numbered(e, old.get(k)) for k, e in d.items()})
    with open(path, 'w', encoding='utf-8') as f: f.write(text)

def dump_shelf(path, tree):
    open(path, 'w').write(json.dumps(tree, ensure_ascii=False, indent=1) + '\n')

def dump_library(out, rel, obj):
    """Write one of a work's files, library/<rel> under `out`, compact, after the writing standard
    (tools/text/standard.py): a work.json's verses and transliteration, a meaning file's daṇḍas. Every exporter writes
    through this, so no work can differ from the standard. Returns the file's size."""
    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'text')); import standard
    obj = standard.finish(rel, obj)
    p = os.path.join(out, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    return os.path.getsize(p)

def dump_meanings(path, obj):
    """A meaning source in a work's folder (tools/works/<work>/meanings/<lang>/<source>.json): its settings first, then
    `m` and `footnotes` one verse per line in the text's order, so a change to one meaning is a one-line diff."""
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    head = {k: v for k, v in obj.items() if k not in ('m', 'footnotes')}
    lines = ['{'] + [json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False) + ',' for k, v in head.items()]
    blocks = [k for k in ('m', 'footnotes') if k in obj]
    for b, k in enumerate(blocks):
        rows = [json.dumps(i, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False) for i, v in obj[k].items()]
        lines.append(json.dumps(k) + ': {'); lines.append(',\n'.join(rows)); lines.append('}' + (',' if b < len(blocks) - 1 else ''))
    if not blocks: lines[-1] = lines[-1].rstrip(',')
    open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n}\n')

# ---- a work loaded by part (work.json "load": "parts", docs/LIBRARY.md §3 and §5) ----
# Its meaning sources are each a header (library/<work>/meanings/<id>.json: the source's fields, "load": "parts" and an
# empty "m") and one file per part (meanings/<id>/<part index>.json: the same fields, "part" and only that part's "m"
# and "p"); its own word senses are one file per part (glossary/<part index>.json), and the marks of which meaning a word
# has in a verse one per part (senses/<part index>.json). These read them whole.

def read_meanings(path):
    """A meaning source of the library (library/<work>/meanings/<id>.json), whole: the parts of a source loaded by part
    are joined (its header's "load" and "m" give way to them)."""
    import os
    with open(path, encoding='utf-8') as f: s = json.load(f)
    if s.get('load') != 'parts': return s
    d = path[:-5]; s = {k: v for k, v in s.items() if k != 'load'}; s['m'] = {}; p = {}
    for k in sorted((int(f[:-5]) for f in os.listdir(d) if f.endswith('.json')) if os.path.isdir(d) else []):
        with open(os.path.join(d, f'{k}.json'), encoding='utf-8') as f: x = json.load(f)
        s['m'].update(x.get('m', {})); p.update(x.get('p', {}))
    if p: s['p'] = p
    return s

def read_work_glossary(workdir):
    """A work's own senses of words (library/<work>/glossary.json, or glossary/<part>.json for a work loaded by part),
    whole: {lang: {word: entry}}; {} when it has none."""
    import os
    one = os.path.join(workdir, 'glossary.json'); d = os.path.join(workdir, 'glossary')
    files = [one] if os.path.exists(one) else sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith('.json')) if os.path.isdir(d) else []
    out = {}
    for fn in files:
        with open(fn, encoding='utf-8') as f:
            for lg, words in json.load(f).items(): out.setdefault(lg, {}).update(words)
    return out

def read_marks(workdir):
    """Which meaning each word has in a work's verses (library/<work>/senses.json, or senses/<part>.json), whole; {} when not marked."""
    import os
    one = os.path.join(workdir, 'senses.json'); d = os.path.join(workdir, 'senses'); out = {}
    for fn in [one] if os.path.exists(one) else [os.path.join(d, f) for f in os.listdir(d)] if os.path.isdir(d) else []:
        with open(fn, encoding='utf-8') as f: out.update(json.load(f))
    return out

def dump_marks(path, d, order):
    """A work's marks (tools/works/<work>/senses.json): one verse per line, in the text's order."""
    rows = [json.dumps(i, ensure_ascii=False) + ': ' + json.dumps(d[i], ensure_ascii=False) for i in order if d.get(i)]
    with open(path, 'w', encoding='utf-8') as f: f.write('{\n' + ',\n'.join(rows) + '\n}\n')
