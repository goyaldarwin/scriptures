"""Checks a store listing file against its store's limits: Google Play (docs/store/*-listing.md: name 30, short 80, full
description 4000) and the App Store (docs/store/*-appstore.md: name and subtitle 30, promotional text 170, keywords 100
with no spaces and no word of the name or subtitle, description 4000).  python3 tools/store/check_listing.py <file>"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read(); ok = True
for lang in re.split(r'\n## ', s)[1:]:
    head = lang.split('\n', 1)[0]
    for sec, lim in (('App name', 30), ('Short description', 80), ('Full description', 4000), ('Subtitle', 30), ('Promotional text', 170), ('Keywords', 100), ('Description', 4000)):
        m = re.search(r'### ' + sec + r'\n(.*?)(?=\n### |\n## |\Z)', lang, re.S)
        if not m: continue
        n = len(m.group(1).strip()); bad = n > lim; ok &= not bad
        print(f'{head[:28]:28} {sec:18} {n:5} / {lim}' + ('  TOO LONG' if bad else ''))
    kw = re.search(r'### Keywords\n(.*?)(?=\n### |\n## |\Z)', lang, re.S)
    if kw:
        words = kw.group(1).strip().split(','); named = ' '.join(re.search(r'### ' + x + r'\n(.*?)\n', lang).group(1) for x in ('App name', 'Subtitle')).lower()
        bad = [w for w in words if ' ' in w or not w or re.search(r'(?<!\w)' + re.escape(w.lower()) + r'(?!\w)', named)]
        if bad: ok = False; print(f'{head[:28]:28} Keywords with a space, empty, or already in the name or subtitle: {bad}')
sys.exit(0 if ok else 1)
