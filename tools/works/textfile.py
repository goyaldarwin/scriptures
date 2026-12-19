"""The verse text of a work, tools/works/<work>/text.txt: one format for every work (tools/works/README.md).

    # a comment
    @part <key>                    the part the following verses belong to (a key of the book partition's list in work.json)
    @section <id>                  the section (page) the following verses belong to
    @lang <code>                   the language of the following verses (from the start: the work's language)
    @topic <hindi> | <english> [| <punjabi>]   a topic title that starts at the next verse (Punjabi: Gurbani's, in Gurmukhi)
    @title <hindi> | <english> [| <punjabi>]   the verse title of the next verse alone (a shabad's first line)
    [<id> <type> <number>]         a verse (the number is left out when the verse has none) …
    <line>                         … and its lines, one per line
    [take <work> <id>]             a verse of another work, unchanged; it joins this text's part and section
    [take <work> <id> unnumbered]  the same without the number it has there, where this text does not count it (a mantra of another
                                   hymn said before this one), in the verse's citation and at the end of its meanings
    [take <work> <id> .. <id>]     a run of another work's verses, with their sections and topics; it joins this text's part
    [take <work> <id> .. <id> as <section id>]   a run that has this work's own numbers: its verses are <section id>.1, .2 … in this
                                   text's section, counted and cited here as this book counts them (the Gītā in the Mahābhārata)

write() makes the file from verses; source scripts use it, so a text made from a book or a PDF reads like a typed one.
"""
import re

HEAD = re.compile(r'\[(?P<id>[^\s\]]+) (?P<y>[a-z0-9_]+)(?: (?P<n>[^\s\]]+))?\]')
TAKE = re.compile(r'\[take (?P<w>[a-z0-9-]+) (?P<a>[^\s\]]+)(?: \.\. (?P<b>[^\s\]]+))?(?: as (?P<as>[^\s\]]+))?(?P<un> unnumbered)?\]')

def renumber(v, by):
    """The numbers between ॥ … ॥ in a verse's lines, or in a meaning, moved by a number (a taken verse counted as another book counts it)."""
    if not by: return v
    if isinstance(v, list): return [renumber(x, by) for x in v]
    if not isinstance(v, str): return v
    def num(m): n = str(int(m[0]) + by); return n.translate(str.maketrans('0123456789', '०१२३४५६७८९')) if m[0][0] > '9' else n
    return re.sub('॥[^॥\u0904-\u0963]*॥', lambda m: re.sub('[०-९]+|[0-9]+', num, m[0]), v)

def unnumber(v):
    """A meaning (or its pieces) without the verse number that ends it."""
    return [unnumber(x) for x in v] if isinstance(v, list) else re.sub(r'\s*॥[^॥\u0904-\u0963]*[०-९0-9੦-੯][^॥\u0904-\u0963]*॥\s*$', '', v)

def write(path, items, topics, part_keys, lang, header):
    """items: [{id, p, s, y, n, v, l?}] in order; topics: [{id, hi, en, pa?}]; part_keys: the key of each part by index;
    lang: the work's language; header: comment lines at the top (the file's source and how it is made)."""
    T = {t['id']: t for t in topics}
    out = ['# ' + h if h else '#' for h in header]
    part = sec = None; cur = lang
    for x in items:
        if x['p'] != part: part = x['p']; out += ['', f'@part {part_keys[part]}']
        if x['s'] != sec: sec = x['s']; out.append(f'@section {sec}')
        l = x.get('l', lang)
        if l != cur: cur = l; out.append(f'@lang {l}')
        if x['id'] in T and 'take' in x: x = dict(x); t = T[x['id']]; out.append(f"@topic {t['hi']} | {t['en']}")
        elif x['id'] in T: t = T[x['id']]; out.append(f"@topic {t['hi']} | {t['en']}" + (f" | {t['pa']}" if t.get('pa') else ''))
        if 'take' in x: out.append(x['take']); continue
        out.append(f"[{x['id']} {x['y']}{' ' + x['n'] if x.get('n') else ''}]")
        out += x['v']
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')

def read(path):
    """The verses a text writes itself (taken verses are left out): [{id, part, section, lang, topic, y, n, v}], with
    part, section and lang as the text gives them (None until it does). For checks that compare a text with a source."""
    out, cur = [], {'part': None, 'section': None, 'lang': None, 'topic': None}
    for raw in open(path, encoding='utf-8'):
        line = raw.strip()
        if not line or line.startswith('#'): continue
        if line.startswith('@'):
            k, _, v = line[1:].partition(' '); cur[k] = v.strip(); continue
        if TAKE.fullmatch(line): out.append(None); continue
        m = HEAD.fullmatch(line)
        if m:
            out.append({'id': m.group('id'), 'part': cur['part'], 'section': cur['section'], 'lang': cur['lang'], 'topic': cur['topic'],
                        'y': m.group('y'), 'n': m.group('n') or '', 'v': []}); cur['topic'] = None; continue
        out[-1]['v'].append(line)
    return [x for x in out if x]
