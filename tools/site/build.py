"""Build the website and the single-file versions.

python3 tools/site/build.py
  1. registers each work's meaning/audio sources and checks the library (library.py), writes docs/WORKS.md (catalogue.py),
     re-writes the dictionaries (tools/glossary/) and the shelf one entry per line (tools/jsonio.py), cuts what the app is
     given of the dictionaries (tools/meanings/dictionary.py deliver) and checks that app.js parses;
     stops on any problem
  2. writes the website at the repository root: index.html, app/ (app.js, style.css, fonts.css, fonts, icons), manifest.json, sw.js,
     privacy.html, get/ (the shared link), CNAME, _config.yml (what GitHub Pages publishes) and .well-known/assetlinks.json
  3. writes dist/Scriptures-offline.html (everything in one file) and dist/Scriptures-artifact.html (for a claude.ai artifact)
Sources of the app: tools/site/app.js and tools/site/index_template.html. Never edit the generated files.
"""
import base64, json, os, glob, shutil, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))   # repository root
SITE = ROOT   # the website lives at the repository root (GitHub Pages)
F = os.environ.get('FONTS') or os.path.join(ROOT, 'tools', 'fonts')
nd = F + '/_fontsource_noto-serif-devanagari/package/files/'; lt = F + '/_fontsource_literata/package/files/'
if not os.path.isdir(nd): nd = lt = F + '/'
DEVR = 'U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF'
GURR = 'U+0A00-0A7F,U+200C-200D,U+25CC'   # Gurmukhi (Gurbani)
LX = 'U+0100-024F,U+1E00-1EFF,U+0300-036F'
FONTS = [('NSDev', nd + 'noto-serif-devanagari-devanagari-400-normal.woff2', 400, 'normal', DEVR), ('NSDev', nd + 'noto-serif-devanagari-devanagari-600-normal.woff2', 600, 'normal', DEVR), ('NSDev', nd + 'noto-serif-devanagari-devanagari-700-normal.woff2', 700, 'normal', DEVR),
         ('NSDev', lt + 'literata-latin-400-normal.woff2', 400, 'normal', 'U+0000-00FF,U+2000-206F'), ('NSDev', lt + 'literata-latin-600-normal.woff2', 600, 'normal', 'U+0000-00FF,U+2000-206F'), ('NSDev', lt + 'literata-latin-600-normal.woff2', 700, 'normal', 'U+0000-00FF,U+2000-206F'),
         ('Literata', lt + 'literata-latin-400-normal.woff2', 400, 'normal', None), ('Literata', lt + 'literata-latin-ext-400-normal.woff2', 400, 'normal', LX),
         ('Literata', lt + 'literata-latin-400-italic.woff2', 400, 'italic', None), ('Literata', lt + 'literata-latin-ext-400-italic.woff2', 400, 'italic', LX),
         ('TrLat', F + '/gentium-tr-italic.woff2', 400, 'italic', None), ('TrLat', F + '/gentium-tr-regular.woff2', 400, 'normal', None),
         ('Literata', lt + 'literata-latin-600-normal.woff2', 600, 'normal', None), ('Literata', lt + 'literata-latin-ext-600-normal.woff2', 600, 'normal', LX),
         ('NSDev', F + '/noto-serif-gurmukhi-gurmukhi-400-normal.woff2', 400, 'normal', GURR), ('NSDev', F + '/noto-serif-gurmukhi-gurmukhi-600-normal.woff2', 600, 'normal', GURR), ('NSDev', F + '/noto-serif-gurmukhi-gurmukhi-700-normal.woff2', 700, 'normal', GURR),
         ('Literata', F + '/noto-serif-gurmukhi-gurmukhi-400-normal.woff2', 400, 'normal', GURR), ('Literata', F + '/noto-serif-gurmukhi-gurmukhi-600-normal.woff2', 600, 'normal', GURR),
         # Vedic text (svara marks): Tiro Devanagari Sanskrit draws the svarita ॑ as a clear stroke; Noto's looks like an anusvāra at bold
         ('Vedic', F + '/tiro-devanagari-sanskrit-devanagari-400-normal.woff2', 400, 'normal', None)]
# Hindi and Punjabi (the meanings, the labels, every sheet) are drawn larger than their size so that they look as large as
# the English beside them: Hindi 10%, its letters then as tall as an English capital; Punjabi 5%, its letters being as tall as
# Hindi's but wider (the same titles run 8% longer), so that the two look one size. One size everywhere; only the verses and the
# topics keep their own (NSDevV, the same faces unscaled). docs/PLAYBOOK.md §7.
DEV_ADJUST, GUR_ADJUST = 110, 105
FONTS += [('NSDevV',) + f[1:] for f in FONTS if f[0] == 'NSDev']
def face(fam, url, w, st, ur):
    size = None if fam == 'NSDevV' else DEV_ADJUST if 'devanagari-devanagari' in url and fam == 'NSDev' else GUR_ADJUST if 'gurmukhi-gurmukhi' in url else None
    adj = f'size-adjust:{size}%;' if size else ''
    return f"@font-face{{font-family:'{fam}';src:url({url}) format('woff2');font-weight:{w};font-style:{st};font-display:swap;{adj}{('unicode-range:' + ur + ';') if ur else ''}}}"
tpl = open(os.path.join(HERE, 'index_template.html')).read()
app = open(os.path.join(HERE, 'app.js')).read()
# ---------- library: register sources + check ----------
import sys; sys.path.insert(0, HERE)
from library import prepare, LibraryError
# a word's several meanings are numbered and one entry stands on a line (tools/jsonio.py), so parallel branches merge cleanly
sys.path.insert(0, os.path.dirname(HERE)); import jsonio
for f in glob.glob(os.path.join(ROOT, 'tools', 'glossary', '*.json')): jsonio.dump_glossary(f, json.load(open(f)))
# what the app is given of the dictionaries: the shared files and each work's (tools/meanings/dictionary.py)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'meanings')); import dictionary; dictionary.deliver()
try: WORKS = prepare(os.path.join(ROOT, 'library'))
except LibraryError as e: sys.exit('LIBRARY PROBLEM: ' + str(e))
print('works', WORKS)
import catalogue; catalogue.main(); catalogue.pending(); catalogue.scripts()   # docs/WORKS.md: every work's structure, numbering, sources and recordings; docs/PENDING.md: what each still lacks; tools/README.md: every script
jsonio.dump_shelf(os.path.join(ROOT, 'library', 'index.json'), json.load(open(os.path.join(ROOT, 'library', 'index.json'))))
# the library-wide link numbers (tools/works/links.py): the runs of each work's numbers, one small file for the app and the preview service
with open(os.path.join(ROOT, 'library', 'links.json'), 'w', encoding='utf-8') as _f: json.dump(json.load(open(os.path.join(ROOT, 'tools', 'works', 'links-global.json'), encoding='utf-8')), _f, ensure_ascii=False, separators=(',', ':'))
# the group paath relay's address (apps/app.json → "group", tools/group/README.md), written into the app; empty: not offered
GROUP = json.load(open(os.path.join(ROOT, 'apps', 'app.json'))).get('group', '')
if GROUP and not re.fullmatch(r'wss://[A-Za-z0-9.-]+', GROUP): sys.exit('APP PROBLEM: apps/app.json → "group" must be wss://<host> (tools/group/README.md)')
if app.count("'%GROUP_URL%'") != 1: sys.exit('APP PROBLEM: tools/site/app.js must hold the placeholder \'%GROUP_URL%\' once')
app = app.replace("'%GROUP_URL%'", json.dumps(GROUP))
# the shared links' preview service (apps/app.json → "share", tools/share/README.md): https://<host>; empty: links are the site's own ?w=&l=
SHARE = json.load(open(os.path.join(ROOT, 'apps', 'app.json'))).get('share', '')
if SHARE and not re.fullmatch(r'https://[A-Za-z0-9.-]+', SHARE): sys.exit('APP PROBLEM: apps/app.json → "share" must be https://<host> (tools/share/README.md)')
if app.count("'%SHARE_URL%'") != 1: sys.exit('APP PROBLEM: tools/site/app.js must hold the placeholder \'%SHARE_URL%\' once')
app = app.replace("'%SHARE_URL%'", json.dumps(SHARE))
# ---------- the app's fixed texts (docs/PLAYBOOK.md §7): tools/site/strings.json ----------
# "places": the app's places, approved by the owner (id, Hindi, English, what it is, parent); "strings": every fixed text
# the reader sees or hears, one key each, {"hi", "en", "used": [place ids]}; "allow_same_en": keys whose English is alike
# but whose Hindi differs, each with its reason. Checked here; the app gets them as one constant, STR.
STRINGS = json.load(open(os.path.join(HERE, 'strings.json'), encoding='utf-8'))
PLACES, STRS = STRINGS['places'], STRINGS['strings']
def _strings_problems():
    bad = []
    for p, v in PLACES.items():
        if not re.fullmatch(r'[a-z]+(_[a-z]+)*', p): bad.append(f'place "{p}": its id is not lower-case words joined by _')
        if not (v.get('hi') and v.get('en') and v.get('is')): bad.append(f'place "{p}": it needs hi, en and is')
        if v.get('parent') and v['parent'] not in PLACES: bad.append(f'place "{p}": its parent "{v["parent"]}" is not a place')
    for k, v in STRS.items():
        if not re.fullmatch(r'[a-z]+(_[a-z0-9]+)*', k): bad.append(f'"{k}": a key is lower-case whole words joined by _')
        for l in ('hi', 'en', 'pa'):   # the app speaks all three (docs/PLAYBOOK.md §7)
            if not isinstance(v.get(l), str) or not v[l]: bad.append(f'"{k}": it has no {l}')
        used = v.get('used') or []
        if not used: bad.append(f'"{k}": "used" names no place')
        for u in used:
            if u not in PLACES: bad.append(f'"{k}": used in "{u}", which is not a place (a new place is added to "places" first, with the owner\'s approval)')
        if not any(k.startswith(u + '_') for u in used + ['common']): bad.append(f'"{k}": its key begins with none of its places ({", ".join(used)}) nor common_')
        if isinstance(v.get('hi'), str) and isinstance(v.get('en'), str) and sorted(re.findall(r'\{(\w+)\}', v['hi'])) != sorted(re.findall(r'\{(\w+)\}', v['en'])):
            bad.append(f'"{k}": its Hindi and English have different {{slots}}')
        if isinstance(v.get('pa'), str) and isinstance(v.get('en'), str) and (sorted(re.findall(r'\{(\w+)\}', v['pa'])) != sorted(re.findall(r'\{(\w+)\}', v['en'])) or [v['pa'][:1] == ' ', v['pa'][-1:] == ' '] != [v['en'][:1] == ' ', v['en'][-1:] == ' ']):
            bad.append(f'"{k}": its Punjabi has other {{slots}} than the English, or not its spaces at the ends')
        if isinstance(v.get('pa'), str) and k != 'header_language_hindi' and re.search('[\u0900-\u0963]', v['pa'].replace('हिं', '')): bad.append(f'"{k}": its Punjabi holds Devanagari letters')
    allowed = [set(a['keys']) for a in STRINGS.get('allow_same_en', []) if a.get('why')]
    by_en, by_both = {}, {}
    for k, v in STRS.items():
        by_en.setdefault(v.get('en'), []).append(k); by_both.setdefault((v.get('hi'), v.get('en')), []).append(k)
    for (hi, en), ks in by_both.items():
        if len(ks) > 1: bad.append(f'{", ".join(ks)}: one text under two keys ("{en}"): keep one, as common_… if it is used in several places')
    # one thing is said one way (the owner): alike English, letter case and a closing . or … aside, is one key; and one
    # Hindi does not stand for two different English (बंद करें for both Close and Stop); Hindi's one form for a singular and its
    # plural (पद: verse, verses) is one meaning
    norm = lambda t: re.sub(r'[\s.।…]+$', '', (t or '').strip()).lower()
    by_en, by_hi = {}, {}
    for k, v in STRS.items():
        by_en.setdefault(norm(v.get('en')), []).append(k); by_hi.setdefault(norm(v.get('hi')), []).append(k)
    for en, ks in by_en.items():
        if len(ks) > 1 and not any(set(ks) <= a for a in allowed): bad.append(f'{", ".join(ks)}: the same English "{en}" in two forms or with different Hindi; make them one key, or list them in "allow_same_en" with the reason')
    for hi, ks in by_hi.items():
        ks = [k for k in ks if not (k.endswith('_one') and k[:-4] in ks)]   # a count's singular (key_one) is its key's meaning
        if len({re.sub(r's$', '', norm(STRS[k]['en'])) for k in ks}) > 1 and not any(set(ks) <= a for a in allowed): bad.append(f'{", ".join(ks)}: the same Hindi "{hi}" for different English; give each meaning its own word, or list them in "allow_same_en" with the reason')
    # every key the app names is in the file, and every key in the file is named by the app (ST/STN/SP('key'), a key as a
    # string in a table of keys, data-s / data-s-ph / data-s-aria in the template)
    named = set(re.findall(r"\b(?:ST|STN|SP)\(\s*'([^']+)'", app)) | set(re.findall(r'data-s(?:-ph|-aria)?="([^"]+)"', tpl))
    lits = set(re.findall(r"'([a-z][a-z0-9_]*)'", app))
    stn = set(re.findall(r"\bSTN\(\s*'([^']+)'", app))
    for k in sorted(named - set(STRS)): bad.append(f'"{k}": the app names this key, but strings.json does not have it')
    for k in sorted(STRS):
        if k not in named and k not in lits and not (k.endswith('_one') and k[:-4] in stn): bad.append(f'"{k}": strings.json has this key, but the app never names it')
    # no fixed words outside strings.json: no T('…', '…') of two literals in app.js, no data-en in the template
    if re.search(r"(?<![\w$.])T\(\s*(['\"])(?:(?!\1)[^\\]|\\.)*\1\s*,\s*(['\"])(?:(?!\2)[^\\]|\\.)*\2\s*\)", app): bad.append('app.js holds T(\'…\', \'…\') with fixed words: put them in strings.json and use ST(\'<key>\')')
    if re.search(r'data-en(-aria|-ph)?=', tpl): bad.append('index_template.html holds data-en: use data-s="<key>" (data-s-ph, data-s-aria)')
    return bad
_bad = _strings_problems()
if _bad: sys.exit('STRINGS PROBLEM (tools/site/strings.json, docs/PLAYBOOK.md §7):\n  ' + '\n  '.join(_bad[:40]) + (f'\n  … and {len(_bad) - 40} more' if len(_bad) > 40 else ''))
if app.count("'%STRINGS%'") != 1: sys.exit('APP PROBLEM: tools/site/app.js must hold the placeholder \'%STRINGS%\' once')
app = app.replace("'%STRINGS%'", json.dumps({k: {'hi': v['hi'], 'en': v['en'], 'pa': v['pa']} for k, v in sorted(STRS.items())}, ensure_ascii=False, separators=(',', ':')))
# docs/GLOSSARY.md › The app's places: made from strings.json › places, between its markers; never edited by hand
_GL = os.path.join(ROOT, 'docs', 'GLOSSARY.md'); _gl = open(_GL, encoding='utf-8').read()
_A, _Z = '<!-- places: made by tools/site/build.py from tools/site/strings.json; do not edit -->', '<!-- /places -->'
# a place's display name: its parent's and its own, "Reader › Verse menu" (never written by hand)
PLACE_NAME = lambda p, l: (PLACE_NAME(PLACES[p]['parent'], l) + ' › ' if PLACES[p].get('parent') else '') + PLACES[p][l]
_rows = '\n'.join(f'| `{p}` | {PLACE_NAME(p, "en")} | {PLACE_NAME(p, "hi")} | {v["is"]} |' for p, v in PLACES.items())
_sec = _A + '\n| Place | English | Hindi | What it is |\n|---|---|---|---|\n' + _rows + '\n' + _Z
if _A not in _gl or _Z not in _gl: sys.exit('APP PROBLEM: docs/GLOSSARY.md lacks the markers of "The app\'s places"')
_new = _gl[:_gl.index(_A)] + _sec + _gl[_gl.index(_Z) + len(_Z):]
if _new != _gl: open(_GL, 'w', encoding='utf-8').write(_new)
# the app must at least parse: a syntax error would leave every reader with a blank page
import subprocess
r = subprocess.run(['node', '--check', os.path.join(HERE, 'app.js')], capture_output=True, text=True)
if r.returncode: sys.exit('APP PROBLEM: tools/site/app.js does not parse\n' + r.stderr)
# one word for one thing (docs/PLAYBOOK.md §7): the app's English labels (strings.json) never say "translation" (a meaning), "listen" or "hear" (play; "to hear" names the to-hear list), "text" (a verse) or "colophon"
_labels = [v['en'] for v in STRS.values()]
_bad = sorted({l for l in _labels if re.search(r'\btranslat|\bcolophon', l, re.I) or (len(l.split()) <= 4 and re.search(r'\b(listen|hear|text)\b', re.sub(r'\bto hear\b', '', l, flags=re.I), re.I))})
if _bad: sys.exit('APP PROBLEM: labels outside the vocabulary of docs/PLAYBOOK.md §7 (meaning, play, verse, closing words): ' + '; '.join(_bad[:5]))
# ---------- website ----------
if os.path.isdir(os.path.join(SITE, 'app')): shutil.rmtree(os.path.join(SITE, 'app'))
APPD = os.path.join(SITE, 'app'); os.makedirs(os.path.join(APPD, 'fonts'), exist_ok=True)
css = ''
for fam, path, w, st, ur in FONTS:
    name = os.path.basename(path); shutil.copy(path, os.path.join(APPD, 'fonts', name)); css += face(fam, 'fonts/' + name, w, st, ur) + '\n'
open(os.path.join(APPD, 'fonts.css'), 'w').write(css)
m = re.search(r'<style>\n/\*FONTS\*/\n(.*?)</style>', tpl, re.S)
open(os.path.join(APPD, 'style.css'), 'w').write(m.group(1))
open(os.path.join(APPD, 'app.js'), 'w').write(app)
# version every asset by its content, so a page never runs a cached app.js from an older release
import hashlib
hv = lambda name: hashlib.sha1(open(os.path.join(APPD, name), 'rb').read()).hexdigest()[:10]
VJS, VCSS, VF = 'app/app.js?v=' + hv('app.js'), 'app/style.css?v=' + hv('style.css'), 'app/fonts.css?v=' + hv('fonts.css')
# the card a chat app (WhatsApp …) shows under a shared link to the site: title, description and icon (Open Graph)
HOST = json.load(open(os.path.join(ROOT, 'apps', 'app.json')))['host']
SHARE_DESC = 'Shri Ramcharitmanas, Vedas, Puranas, Upanishads, Gurbani'   # the line under a shared link's card: the shelves, English only (the owner; the picture carries the Hindi)
OG = ('<meta property="og:type" content="website"><meta property="og:site_name" content="शास्त्र · Scriptures"><meta property="og:title" content="शास्त्र · Scriptures">'
      '<meta property="og:description" content="' + SHARE_DESC + '"><meta property="og:image" content="https://' + HOST + '/app/share-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
      '<meta property="og:url" content="https://' + HOST + '/"><meta name="description" content="' + SHARE_DESC + '">'
      # the one address of the library for search engines: /, /index.html, ?w=<work> and the /get link (which only sends a
      # visitor on) are the same page; without it Google reported "Duplicate without user-selected canonical"
      '<link rel="canonical" href="https://' + HOST + '/">\n')
head = OG + '<link rel="manifest" href="manifest.json"><link rel="icon" href="app/icon.svg"><link rel="apple-touch-icon" href="app/apple-touch-icon.png"><link rel="stylesheet" href="' + VF + '"><link rel="stylesheet" href="' + VCSS + '">\n'
html = tpl.replace(m.group(0), head).replace('/*BUNDLE*/\n', '').replace('<script>\n/*APP*/\n</script>', '<script src="' + VJS + '"></script>')
open(os.path.join(SITE, 'index.html'), 'w').write(html)
# installable app (web, Android, iPhone): PNG icons made by tools/store/make_icons.py; one shortcut per work (?w=<work id>)
ICONS = os.path.join(ROOT, 'tools', 'store', 'icons')
for n in ('icon-192.png', 'icon-512.png', 'maskable-512.png', 'apple-touch-icon.png', 'share-card.png'): shutil.copy(os.path.join(ICONS, n), os.path.join(APPD, n))   # share-card: the picture under a shared link (og:image)
_works = []
def _walk(ns):
    for n in ns:
        if 'work' in n: _works.append(n)
        else: _walk(n.get('children', []))
_walk(json.load(open(os.path.join(SITE, 'library', 'index.json'))))
# today's verse (the iPhone app's widget and its daily reminder, docs/APPS.md): per store app, app/verses-<app>.json, a year of
# short verses whose Hindi and English meanings are both our own (source "scriptures", as for the store pictures, PLAYBOOK §9),
# from the works on that app's shelves, in a fixed order (by a hash of work and verse id). Day d (local days since 2000-01-01)
# shows verse d mod the list's length, the same on every phone; app.js todayVerse() and the widget count alike.
import hashlib as _hl
_APPS = {k: v for k, v in json.load(open(os.path.join(SITE, 'library', 'apps.json'))).items() if isinstance(v, dict) and v.get('shelves')}
def _onshelf(path, shelves): return any(path == s or path.startswith(s + '/') for s in shelves)
_trail = re.compile(r'\s*॥\s*[0-9०-९.]+\s*॥\s*$')
_paths = {}
def _pwalk(ns, at):
    for n in ns:
        p = at + [n['id']]
        if 'work' in n: _paths[n['work']] = '/'.join(p)
        else: _pwalk(n.get('children', []), p)
_pwalk(json.load(open(os.path.join(SITE, 'library', 'index.json'))), [])
for _a, _cfg in _APPS.items():
    _pool = []
    for _n in _works:
        if not _onshelf(_paths[_n['work']], _cfg['shelves']): continue
        _d = os.path.join(SITE, 'library', _n['path'])
        _mf = {l: os.path.join(_d, 'meanings', l + '-scriptures.json') for l in ('hi', 'en')}
        if not all(os.path.exists(f) for f in _mf.values()): continue
        _w = json.load(open(os.path.join(_d, 'work.json'), encoding='utf-8'))
        _m = {l: json.load(open(f, encoding='utf-8'))['m'] for l, f in _mf.items()}
        for _x in _w.get('items', []):
            _i = _x['id']; _hi, _en = _m['hi'].get(_i), _m['en'].get(_i)
            if not (_hi and _en and len(_hi) == 1 and len(_en) == 1 and len(_x['v']) <= 2 and sum(map(len, _x['v'])) <= 90): continue
            _hi, _en = _trail.sub('', _hi[0]), _trail.sub('', _en[0])
            if len(_hi) <= 170 and len(_en) <= 150:
                _pool.append({'w': _n['work'], 'id': _i, 'v': _x['v'], 'title': _n['title'], 'm': {'hi': _hi, 'en': _en}})
    _pool.sort(key=lambda x: _hl.sha1((x['w'] + '/' + x['id']).encode()).hexdigest())
    if len(_pool) < 30: sys.exit('APP PROBLEM: app "' + _a + '" has only ' + str(len(_pool)) + " verses for today's verse (verses-" + _a + '.json)')
    open(os.path.join(APPD, 'verses-' + _a + '.json'), 'w', encoding='utf-8').write(json.dumps(_pool[:366], ensure_ascii=False, separators=(',', ':')))
# ☰ › Downloads (the iPhone app): every library file a work reads, so the app can fetch them all and the service worker keeps
# them (LIB cache) for reading offline. {"shared": [paths], "works": {work id: [bytes, [paths]]}}, paths as getJSON takes them
_LIBD = os.path.join(SITE, 'library')
_rel = lambda f: os.path.relpath(f, _LIBD)[:-5]
_dl = {'shared': sorted(_rel(f) for f in glob.glob(_LIBD + '/glossary/*.json')) + ['index', 'apps'], 'works': {}}
for _n in _works:
    _fs = sorted(f for f in glob.glob(os.path.join(_LIBD, _n['path'], '**', '*.json'), recursive=True) if '/links/' not in f)   # a shared link's numbers are read online only
    _dl['works'][_n['work']] = [sum(os.path.getsize(f) for f in _fs), [_rel(f) for f in _fs]]
open(os.path.join(APPD, 'downloads.json'), 'w', encoding='utf-8').write(json.dumps(_dl, ensure_ascii=False, separators=(',', ':')))
json.dump({'id': './', 'name': 'शास्त्र · Scriptures', 'short_name': 'Scriptures', 'description': 'Read and listen to the scriptures: Ramcharitmanas, Sundarkand, Shri Rudram and more, with Hindi and English meanings and word-by-word meanings.',
           'lang': 'hi', 'start_url': './', 'scope': './', 'display': 'standalone', 'orientation': 'portrait', 'background_color': '#F6F6F2', 'theme_color': '#2B3A8C', 'categories': ['books', 'education', 'lifestyle'],
           'icons': [{'src': 'app/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'app/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                     {'src': 'app/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}, {'src': 'app/icon.svg', 'sizes': 'any', 'type': 'image/svg+xml'}],
           'shortcuts': [{'name': w['title']['en'], 'short_name': w['title']['en'][:12], 'url': './?w=' + w['work'], 'icons': [{'src': 'app/icon-192.png', 'sizes': '192x192'}]} for w in _works[:4]]},
          open(os.path.join(SITE, 'manifest.json'), 'w'), ensure_ascii=False, indent=1)
open(os.path.join(APPD, 'icon.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#2B3A8C"/><text x="32" y="44" text-anchor="middle" font-size="34" fill="#F2A653" font-family="serif">ॐ</text></svg>')
files = list(dict.fromkeys(['./', 'index.html', 'manifest.json', 'app/icon.svg', 'app/icon-192.png', 'app/icon-512.png', 'app/apple-touch-icon.png', VJS, VCSS, VF] + ['app/fonts/' + os.path.basename(p[1]) for p in FONTS]))   # each file once: cache.addAll refuses a duplicate, and the worker would never install
ver = hashlib.sha1((VJS + VCSS + VF).encode()).hexdigest()[:10]
# The service worker (offline reading). Two caches: V holds the app shell (CORE) and is renewed on every
# build; LIB holds the library's files (texts, meanings, word lists, audio times) and survives every deploy, so a work opened
# once stays readable offline (a work loaded by part: each part file as it is fetched). Library files are network-first with a short wait — fresh text whenever the phone is online
# (accuracy first; a published correction is seen at the next open) — and from the cache when offline or the network is slow.
open(os.path.join(SITE, 'sw.js'), 'w').write("""const V='s-%s';const LIB='lib-v1';const CORE=%s;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)));self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V&&k!==LIB).map(k=>caches.delete(k)))));self.clients.claim();});
function netFirst(req,name,ms){
 const net=fetch(req,{cache:'no-cache'}).then(r=>{if(r.ok){const c=r.clone();caches.open(name).then(x=>x.put(req,c));}return r;});
 const timed=ms?Promise.race([net,new Promise((_,rej)=>setTimeout(()=>rej('slow'),ms))]):net;
 return timed.catch(()=>caches.match(req,{ignoreSearch:req.mode==='navigate'}).then(c=>c||(req.mode==='navigate'?caches.match('index.html'):undefined)).then(c=>c||net));
}
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(u.origin!==location.origin||e.request.method!=='GET')return;
 e.respondWith(u.pathname.includes('/library/')?netFirst(e.request,LIB,2500):netFirst(e.request,V,0));});
""" % (ver, json.dumps(files)))
open(os.path.join(SITE, '_config.yml'), 'w').write('''# The site GitHub Pages publishes from main: the app and the library it reads, and nothing else. What we work with (tools, the
# sources, the records, the notes) stays in the repository and is not published: it is more than half the size, and GitHub's
# limit for a site is 1 GB. tools/site/published.py checks what is published, and how big it is.
include: [".well-known"]
exclude: [tools, docs, apps, dist, CLAUDE.md, README.md, requirements.txt]
''')
shutil.copy(os.path.join(ROOT, 'tools', 'site', 'privacy.html'), os.path.join(SITE, 'privacy.html'))   # the privacy policy the app stores link to
# /get: the one link ☰ › Share the app sends. An Android phone goes on to the store app's page (library/apps.json → "store"),
# an iPhone or iPad to its App Store page ("appstore", once the app is there); ?app=<id> picks the app, else the first that has
# one; anything else goes to the website. A chat app shows the same card as the site's
_stores = {k: v['store'] for k, v in json.load(open(os.path.join(SITE, 'library', 'apps.json'))).items() if isinstance(v, dict) and v.get('store')}
_istores = {k: v['appstore'] for k, v in json.load(open(os.path.join(SITE, 'library', 'apps.json'))).items() if isinstance(v, dict) and v.get('appstore')}
os.makedirs(os.path.join(SITE, 'get'), exist_ok=True)
import html as _html
open(os.path.join(SITE, 'get', 'index.html'), 'w').write('<!doctype html>\n<html lang="hi" translate="no"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    '<meta name="google" content="notranslate"><title>शास्त्र · Scriptures</title>' + OG.replace('content="https://' + HOST + '/"', 'content="https://' + HOST + '/get"') +
    '<script>const S=' + json.dumps(_stores).replace('</', '<\\/') + ',I=' + json.dumps(_istores).replace('</', '<\\/') + ',a=new URLSearchParams(location.search).get("app"),h=(o,k)=>k&&Object.prototype.hasOwnProperty.call(o,k),s=h(S,a)?S[a]:Object.values(S)[0],i=h(I,a)?I[a]:Object.values(I)[0],u=navigator.userAgent;'
    # opened inside the app (it holds the library's links, /get too): the library itself, never the store (the owner: a friend
    # who tapped /get after installing saw the app open, go to the Play Store and back, flickering, until it settled)
    'let p=false;try{p=/^android-app:\\/\\//.test(document.referrer)||matchMedia("(display-mode: standalone)").matches||matchMedia("(display-mode: fullscreen)").matches}catch(e){}'
    'location.replace(p?"/":/Android/i.test(u)&&s?s:/iPhone|iPad|iPod/i.test(u)&&i?i:"/");</script></head>'
    '<body style="font-family:serif;text-align:center;padding:40px 16px"><p><a href="/">शास्त्र · Scriptures</a></p>' +
    ''.join('<p><a href="' + _html.escape(u, quote=True) + '">Android</a></p>' for u in list(_stores.values())[:1]) + ''.join('<p><a href="' + _html.escape(u, quote=True) + '">iPhone</a></p>' for u in list(_istores.values())[:1]) + '</body></html>\n')
# the site's own address (GitHub Pages custom domain): apps/app.json host; DNS CNAME <host> → goyaldarwin.github.io (Cloudflare, DNS only)
open(os.path.join(SITE, 'CNAME'), 'w').write(json.load(open(os.path.join(ROOT, 'apps', 'app.json')))['host'] + '\n')
# Android: the apps that may open this site full screen (Digital Asset Links), from apps/app.json
_apps = json.load(open(os.path.join(ROOT, 'apps', 'app.json')))['apps']
os.makedirs(os.path.join(SITE, '.well-known'), exist_ok=True)
json.dump([{'relation': ['delegate_permission/common.handle_all_urls'], 'target': {'namespace': 'android_app', 'package_name': a['packageId'], 'sha256_cert_fingerprints': a['sha256']}}
           for a in _apps.values() if a.get('sha256')], open(os.path.join(SITE, '.well-known', 'assetlinks.json'), 'w'), indent=1)
# ---------- single-file bundle ---------- (every library file, the part files of a work loaded by part included: the app's getJSON reads them by path;
# not the link numbers, links/, which only a shared link opened online reads)
LIBD = os.path.join(SITE, 'library')
bundle = {'files': {}}
# a work exported but not on the shelf yet is left out: the app cannot open it
_off = [os.path.dirname(os.path.relpath(f, LIBD)) + '/' for f in glob.glob(LIBD + '/**/work.json', recursive=True)
        if os.path.dirname(os.path.relpath(f, LIBD)) not in {n['path'] for n in _works}]
for f in glob.glob(LIBD + '/**/*.json', recursive=True):
    if '/links/' not in f and not any(os.path.relpath(f, LIBD).startswith(o) for o in _off): bundle['files'][os.path.relpath(f, LIBD)[:-5]] = json.load(open(f))
css64 = ''.join(face(fam, 'data:font/woff2;base64,' + base64.b64encode(open(path, 'rb').read()).decode(), w, st, ur) for fam, path, w, st, ur in FONTS)
js = 'window.__BUNDLE=' + json.dumps(bundle, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';'
one = tpl.replace('/*FONTS*/', css64).replace('/*BUNDLE*/\n', '<script>' + js + '</script>\n').replace('/*APP*/', app)
out = os.path.join(ROOT, 'dist'); os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'Scriptures-offline.html'), 'w').write(one)
a = re.sub(r'^<!doctype html>\s*<html[^>]*>\s*<head>\s*', '', one, flags=re.I)
a = a.replace('<meta charset="utf-8">\n', '').replace('<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n', '')
a = a.replace('</head>\n<body>', '', 1).replace('</body>\n</html>', '')
m = re.search(r'<title>.*?</title>\n', a); art = m.group(0) + '<meta name="claude:viewport-fit-sides" content="cover">\n' + a.replace(m.group(0), '', 1)
open(os.path.join(out, 'Scriptures-artifact.html'), 'w').write(art)
print('site', round(sum(os.path.getsize(p) for p in glob.glob(SITE + '/**', recursive=True) if os.path.isfile(p)) / 1e6, 2), 'MB; bundle', round(len(one.encode()) / 1e6, 2), 'MB')
