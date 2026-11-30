"""The settings of a work, from three layers (tools/settings/README.md):

    common.json                 what every work shares
    shelves/<rule set>.json     what every work of one kind shares; a shelf follows the rule set that lists it
    tools/works/<work>/work.json   the work's own

The nearest layer wins. A work replaces a value its shelf sets only for a setting the rule set marks replaceable, and
says why in its "reasons"; it never says again what its shelf already says. schema.json declares every setting once.

    python3 tools/settings/settings.py <work>     the work's settings as they end up, each with the layer it came from
    python3 tools/settings/settings.py            check every work
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORKS = os.path.join(HERE, '..', 'works')

def _load(*p): return json.load(open(os.path.join(HERE, *p), encoding='utf-8'))
def need(ok, msg):
    if not ok: sys.exit('settings: ' + msg)

LANGS = json.load(open(os.path.join(HERE, '..', '..', 'library', 'glossary', 'languages.json'), encoding='utf-8'))   # the languages the library knows: the one list
SCHEMA = _load('schema.json'); _C = _load('common.json'); COMMON = _C['work']
LIBRARY = _C['library']   # the library's own order
AUDIO = _C['audio']   # the numbers of audio timing, by name (tools/audio/METHOD.md)
SETS = {os.path.basename(f)[:-5]: json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(HERE, 'shelves', '*.json')))}
ORDER = list(SCHEMA['work'])   # the order of a work's settings wherever they are written out

def _valid(key, v, where):
    d = SCHEMA['work'].get(key); need(d, f'{where}: {key!r} is not a setting (tools/settings/schema.json)')
    if d['kind'] == 'list': need(v in d['values'], f'{where}: {key} is {v!r}, not one of {d["values"]}')
    if d['kind'] == 'language': need(v in LANGS, f'{where}: {key} is {v!r}, not a language of library/glossary/languages.json')
    if d['kind'] == 'text': need(isinstance(v, dict) and all(isinstance(x, str) for x in v.values()), f'{where}: {key} is a text in each language {{"hi": …, "en": …}}')

def recording(m, where):
    """A recording's settings (its source.json, m) checked against schema.json: every setting is declared there, and a
    setting that is a choice holds one of its values. Returns m."""
    for k, v in m.items():
        d = SCHEMA['recording'].get(k); need(d, f'{where}: {k!r} is not a setting of a recording (tools/settings/schema.json)')
        if d['kind'] == 'list': need(v in d['values'], f'{where}: {k} is {v!r}, not one of {d["values"]}')
        if d['kind'] == 'language': need(v in LANGS, f'{where}: {k} is {v!r}, not a language of library/glossary/languages.json')
        if d['kind'] == 'text': need(isinstance(v, dict) and all(isinstance(x, str) for x in v.values()), f'{where}: {k} is a text in each language {{"en": …}}')
        if d['kind'] == 'number': need(isinstance(v, (int, float)) and not isinstance(v, bool), f'{where}: {k} is a number')
        if d['kind'] == 'flag': need(v is True, f'{where}: {k} is true, or left out')
    need(('alignment_reason' in m) == (m.get('alignment') == 'none'), f'{where}: a recording with "alignment": "none" says why in "alignment_reason", and no other does')
    return m

def check_layers():
    need(set(AUDIO) == set(SCHEMA['audio']) and all(isinstance(v, (int, float)) for v in AUDIO.values()), 'common.json: audio holds a number for each audio setting of schema.json, and no other')
    for k, v in COMMON.items(): _valid(k, v, 'common.json'); need('common' in SCHEMA['work'][k]['layers'], f'common.json: {k} is not a common setting')
    seen = {}
    for name, rs in SETS.items():
        for sh, own in rs['shelves'].items():
            need(sh not in seen, f'the shelf {sh} follows two rule sets: {seen.get(sh)} and {name}'); seen[sh] = name
            need(set(own) == {'settings', 'rules'}, f'shelves/{name}.json: the shelf {sh} has its settings and its rules')
            for k, v in own['rules'].items():
                d = SCHEMA['rules'].get(k); need(d, f'shelves/{name}.json: {k!r} is not a rule (schema.json)'); need(v in d['values'] if d['kind'] == 'list' else v is True, f'shelves/{name}.json: the rule {k} is {v!r}')
            for k, v in {**rs['settings'], **own['settings']}.items(): _valid(k, v, f'shelves/{name}.json'); need('shelf' in SCHEMA['work'][k]['layers'], f'shelves/{name}.json: {k} is not a shelf setting')
        need(set(rs['replaceable']) <= set(SCHEMA['work']), f'shelves/{name}.json: replaceable names an unknown setting')
        extra = set(rs) - {'name', 'settings', 'replaceable', 'shelves'}
        need(extra <= set(SCHEMA['rule_set']), f"shelves/{name}.json: {sorted(extra - set(SCHEMA['rule_set']))} is not declared (schema.json → rule_set)")
    return seen

SHELF_SET = check_layers()

def rules(shelf):
    """The rules a shelf's works follow ({rule: value}; schema.json says why), {} for a shelf no rule set lists."""
    return SETS[SHELF_SET[shelf]]['shelves'][shelf]['rules'] if shelf in SHELF_SET else {}

def rule_set(shelf):
    """The rule set a shelf follows (its whole file), {} for a shelf no rule set lists."""
    return SETS[SHELF_SET[shelf]] if shelf in SHELF_SET else {}

def shelf_of(path): return '/'.join(path.split('/')[:2])

def work(m, where=None):
    """(the work's settings as they end up, {setting: the layer it came from}) from its own work.json (m)."""
    where = where or f"tools/works/{m.get('id')}/work.json"
    sh = shelf_of(m['path']); need(sh in SHELF_SET, f'{where}: the shelf {sh} follows no rule set (tools/settings/shelves/)')
    rs = SETS[SHELF_SET[sh]]; inherited = {**COMMON, **rs['settings'], **rs['shelves'][sh]['settings']}
    out = dict(inherited); origin = {k: ('common' if k in COMMON and k not in rs['settings'] and k not in rs['shelves'][sh]['settings'] else f'shelf: {SHELF_SET[sh]}') for k in inherited}
    reasons = m.get('reasons', {})
    for k, v in m.items():
        if k == 'reasons': continue
        _valid(k, v, where)
        if k in inherited:
            need(v != inherited[k], f'{where}: {k} says again what its shelf says; leave it out')
            need(k in rs['replaceable'], f'{where}: {k} is set by the shelf ({SHELF_SET[sh]}) and a work may not replace it')
            need(isinstance(reasons.get(k), str) and reasons[k].strip(), f'{where}: {k} replaces its shelf\'s value: say why in "reasons"')
            origin[k] = 'work, replacing its shelf: ' + reasons[k]
        else: origin[k] = 'work'
        out[k] = v
    need(set(reasons) <= {k for k in m if k in inherited}, f'{where}: reasons for settings the work does not replace: {sorted(set(reasons) - {k for k in m if k in inherited})}')
    return {k: out[k] for k in ORDER if k in out}, origin

if __name__ == '__main__':
    ids = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(WORKS, '*', 'work.json')))
    for wid in ids:
        s, o = work(json.load(open(os.path.join(WORKS, wid, 'work.json'), encoding='utf-8')))
        if sys.argv[1:]:
            for k, v in s.items():
                t = json.dumps(v, ensure_ascii=False); print(f'  {k:11} {t if len(t) < 60 else t[:57] + "…":60} {o[k]}')
    if not sys.argv[1:]:
        recs = sorted(glob.glob(os.path.join(WORKS, '*', 'audio', '*', 'source.json')))
        for f in recs: recording(json.load(open(f, encoding='utf-8')), os.path.relpath(f, os.path.join(HERE, '..', '..')))
        print(f'settings: {len(ids)} works, {len(SETS)} rule sets and {len(recs)} recordings, every setting declared and in its layer')
