"""Find a story in the library's own texts, to check a fact of a footnote or a commentary.

    python3 tools/meanings/stories.py WORD [WORD ...] [--in mahabharata] [--max 20]    verses whose meaning has every word (and the citation to give)
    python3 tools/meanings/stories.py --read mahabharata 3.197.1 [COUNT]               COUNT verses (default 12) from that one

Texts: valmiki-ramayana and bhagavata-purana (hi, en), mahabharata (hi), shiva-purana (hi, en), manas (hi, en), bhagavad-gita (hi, en),
durga-saptashati and the Upanishads. Write a name as the text spells it: शिबि in Hindi, Śibi in English (accents and case do not matter).
"""
import glob, json, os, sys, unicodedata
R = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tools', 'works')
WORKS = ['valmiki-ramayana', 'bhagavata-purana', 'mahabharata', 'shiva-purana', 'manas', 'bhagavad-gita', 'durga-saptashati'] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(R, '*-upanishad')))

def plain(s): return s.lower() if any('\u0900' <= c <= '\u097f' for c in s) else ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
def text(v): return v if isinstance(v, str) else ' '.join(x or '' for x in v)
def sources(w): return sorted(glob.glob(os.path.join(R, w, 'meanings', '*', '*.json')))

def main(a):
    if not a: print(__doc__); return
    if a[0] == '--read':
        for p in sources(a[1]):
            m = json.load(open(p, encoding='utf-8')).get('m', {}); ks = list(m)
            if a[2] not in m: print(p, 'has no', a[2]); continue
            i = ks.index(a[2]); print('##', os.path.relpath(p, R))
            for k in ks[i:i + int(a[3] if len(a) > 3 else 12)]: print(k, text(m[k]))
        return
    only, mx = None, 20
    if '--in' in a: i = a.index('--in'); only = a[i + 1]; del a[i:i + 2]
    if '--max' in a: i = a.index('--max'); mx = int(a[i + 1]); del a[i:i + 2]
    ws = [plain(x) for x in a]
    for w in [only] if only else WORKS:
        for p in sources(w):
            hit = [(k, text(v)) for k, v in json.load(open(p, encoding='utf-8')).get('m', {}).items() if all(x in plain(text(v)) for x in ws)]
            if hit:
                print('##', os.path.relpath(p, R), len(hit), 'verses')
                for k, t in hit[:mx]: print(' ', k, t[:260])
if __name__ == '__main__': main(sys.argv[1:])
