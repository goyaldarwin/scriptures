"""The example lines of the Gurbani dictionary (library/glossary/pa.json), kept apart from its meanings.

A writer proves a meaning with the lines it was read in, in brackets after it: "envy (ਕਾਮ ਕ੍ਰੋਧ … ਮਤਸਰ: lust, anger … and
envy)", "ਈਰਖਾ (ਕਾਮ ਕ੍ਰੋਧ … ਮਤਸਰ — …)". The reader sees the meaning alone, so the lines go to
tools/meanings/pa-examples.json, {word: {meaning's number: {"en": lines, "pa": lines, "hi": lines}}}, which the app never loads.

    split(text, lang)   → (the meaning, its example lines or '')
    load() / dump(d)    the file
    problems(D)         what is wrong between the file and the dictionary D (tools/site/library.py)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); PATH = os.path.join(HERE, 'pa-examples.json')
sys.path.insert(0, os.path.dirname(HERE)); import jsonio
WORDS = r'[\u0A00-\u0A7F…][\u0A00-\u0A7F\s,…\u200c\u200d\'’‘।॥]*'   # a line of Gurbani, as quoted
LINE = {'en': re.compile(WORDS + r'(?::| =| —) '), 'pa': re.compile(WORDS + r'(?: =| —) '),
        'hi': re.compile(r'(?:[\u0900-\u097F\s,…।]+ — |' + WORDS + r'(?::| —) )')}   # and what it says ("ਨਾਂਹ ਨਾਲ: …" is a note in Punjabi, not a line)

def split(text, lang):
    """The meaning without its example lines, and those lines. A note that opens the bracket stays ("ever (with a negative:
    never; ਕਬਹੀ …: …)" keeps its note), as does a bracket that is itself the meaning (it stands first, or right after a ";")."""
    out, ex, i = '', [], 0
    while True:
        a = text.find('(', i)
        if a < 0: return (out + text[i:]).strip(), '; '.join(ex)
        d = 0
        for b in range(a, len(text)):
            d += (text[b] == '(') - (text[b] == ')')
            if not d: break
        else: return (out + text[i:]).strip(), '; '.join(ex)
        before, P = (out + text[i:a]).rstrip(), text[a + 1:b].split('; ')
        n = next((n for n, x in enumerate(P) if LINE[lang].match(x)), None)
        if n is None or not before or before[-1] in ';,:—(': out += text[i:b + 1]
        else: out = before + (' (' + '; '.join(P[:n]) + ')' if n else ''); ex.append('; '.join(P[n:]))
        i = b + 1

def load():
    with open(PATH, encoding='utf-8') as f: return json.load(f)

def dump(d):
    with open(PATH, 'w', encoding='utf-8') as f: f.write(jsonio.dumps_lines(d))

def take(D, E):
    """Move the example lines out of the entries of D (meanings joined or numbered) into E; returns D numbered."""
    for k, e in D.items():
        e = jsonio.numbered(e); S = e.get('senses') or [e]; X = {}
        for n, s in enumerate(S):
            for l in ('en', 'pa', 'hi'):
                if isinstance(s.get(l), str):
                    s[l], x = split(s[l], l)
                    if x: X.setdefault(str(s.get('id', 1)), {})[l] = x
        if X: E.setdefault(k, {}).update(X)
        D[k] = e
    return D

def problems(D):
    bad = [k for k, e in D.items() for s in jsonio.senses(e) if any(split(s.get(l, ''), l)[1] for l in LINE)]
    out = [f'glossary/pa.json: example lines inside a meaning (they go to tools/meanings/pa-examples.json: tools/meanings/examples.py): {bad[:5]}'] if bad else []
    bad = [f'{k} {n}' for k, X in load().items() for n in X if int(n) not in {s['id'] for s in jsonio.senses(D.get(k, {'senses': []}))}]
    return out + ([f'tools/meanings/pa-examples.json: examples of a meaning the dictionary has not: {bad[:5]}'] if bad else [])
