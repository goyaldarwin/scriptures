"""Two machine witnesses for a Sanskrit word's division, stem, root and grammar, beside Monier-Williams and Apte
(tools/meanings/sanskrit_dict.py), for the writers and second readers of the dictionary (docs/HOW-TO.md, "Write the one
Sanskrit dictionary"). They are evidence to weigh, never an answer to copy: the verse decides.

    python3 tools/meanings/witness.py fetch          download both (~80 MB and ~1.4 GB) and index the corpus (a few minutes)
    python3 tools/meanings/witness.py check          exit 1 unless both are ready
    python3 tools/meanings/witness.py look WORD …    each word (Devanagari, as printed): what each witness says of it

- The Digital Corpus of Sanskrit (Oliver Hellwig, github.com/OliverHellwig/sanskrit, CC BY): about 4.8 million words of
  some 270 texts (the Mahābhārata, the Rāmāyaṇa, the Bhāgavata, Śiva, Viṣṇu and other Purāṇas, the Devīmāhātmya, the
  Upaniṣads …) divided by hand, each with its lemma and its grammar. `look` gives how a printed word was divided and
  analysed wherever the corpus has it, with how often and in which texts. Its editions are not always ours (the critical
  edition of the Mahābhārata), so a word printed alike is the same word, and a reading it lacks proves nothing.
- Vidyut (the Ambuda project, github.com/ambuda-org/vidyut, MIT): every form its Pāṇinian generator makes of the stems
  and roots it knows, with stem or root, gender, case and number, or tense, person and number. It has no compounds and no
  sandhi between words: a joined word is looked up part by part.
Both live outside the repository (CACHE); a new session runs `fetch` first.
"""
import collections, glob, gzip, json, os, re, sys, unicodedata
CACHE = os.environ.get('SANSKRIT_WITNESS_DIR', os.path.expanduser('~/.cache/scriptures-witness'))
VID, DCS, IDX = os.path.join(CACHE, 'vidyut'), os.path.join(CACHE, 'dcs'), os.path.join(CACHE, 'dcs-index.json.gz')
DCS_URL = 'https://github.com/OliverHellwig/sanskrit'
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'text')); import standard

def _lipi():
    from vidyut.lipi import transliterate, Scheme
    return transliterate, Scheme

def fetch():
    import subprocess
    os.makedirs(CACHE, exist_ok=True)
    try: import vidyut
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '--break-system-packages', '-q', 'vidyut==0.4.0'], check=True); import vidyut
    if not os.path.isdir(os.path.join(VID, 'kosha')): vidyut.download_data(VID)
    if not os.path.isdir(os.path.join(DCS, 'dcs')):
        subprocess.run(['git', 'clone', '--depth', '1', '--filter=blob:none', '--sparse', DCS_URL, DCS], check=True)
        subprocess.run(['git', '-C', DCS, 'sparse-checkout', 'set', '--no-cone', 'dcs/data/conllu/files/**/*.conllu'], check=True)
    if not os.path.exists(IDX): index()
    print('witnesses ready:', CACHE)

def index():
    """Every printed word of the corpus (Devanagari, folded as the app folds) → how it was divided and analysed, how
    often, and in which texts."""
    tr, S = _lipi(); out = collections.defaultdict(collections.Counter); texts = collections.defaultdict(collections.Counter)
    files = sorted(glob.glob(os.path.join(DCS, 'dcs', 'data', 'conllu', 'files', '**', '*.conllu'), recursive=True))
    memo = {}
    def dev(x, fold=True):   # a printed word is keyed as the app folds it; a lemma is shown as written
        if (x, fold) not in memo:
            d = unicodedata.normalize('NFC', tr(x, S.Iast, S.Devanagari)); memo[(x, fold)] = standard.fold(d) if fold else d
        return memo[(x, fold)]
    for n, f in enumerate(files):
        text = os.path.basename(os.path.dirname(f)); chunk = None
        for line in open(f, encoding='utf-8'):
            if not line.strip() or line.startswith('#'): chunk = None; continue
            c = line.rstrip('\n').split('\t')
            if len(c) < 10: continue
            if '-' in c[0]:
                a, b = map(int, c[0].split('-')); chunk = [dev(c[1]), b, []]; continue
            feats = c[5] if c[5] != '_' else c[3]
            piece = f'{dev(c[2], False)} ({feats})'
            if chunk:
                chunk[2].append(piece)
                if int(c[0]) == chunk[1]:
                    out[chunk[0]][' + '.join(chunk[2])] += 1; texts[chunk[0]][text] += 1; chunk = None
            else: out[dev(c[1])][piece] += 1; texts[dev(c[1])][text] += 1
        if n % 500 == 0: print(f'{n}/{len(files)} files', file=sys.stderr)
    with gzip.open(IDX, 'wt', encoding='utf-8') as g:
        json.dump({k: [dict(v.most_common(8)), dict(texts[k].most_common(5))] for k, v in out.items()}, g, ensure_ascii=False)

def check():
    ok = os.path.exists(IDX) and os.path.isdir(os.path.join(VID, 'kosha'))
    print('witnesses ready' if ok else f'witnesses missing: run python3 {sys.argv[0]} fetch'); sys.exit(0 if ok else 1)

_K = None
def vidyut_look(w):
    """Vidyut's analyses of one word (pausal form tried for a final visarga or anusvāra and for ो before a voiced sound)."""
    global _K
    from vidyut.kosha import Kosha
    tr, S = _lipi()
    if _K is None: _K = Kosha(os.path.join(VID, 'kosha'))
    s = tr(w, S.Devanagari, S.Slp1); tries = [s]
    if s.endswith('H'): tries.append(s[:-1] + 's')
    if s.endswith('M'): tries.append(s[:-1] + 'm')
    if s.endswith('o'): tries.append(s[:-1] + 'as')
    if s.endswith('d') or s.endswith('g') or s.endswith('q') or s.endswith('b'): tries.append(s[:-1] + {'d': 't', 'g': 'k', 'q': 'w', 'b': 'p'}[s[-1]])
    out = []
    for t in tries:
        for e in _K.get(t):
            x = str(e)
            stem = re.findall(r"(?:text|clean_text)='([^']+)'", x)
            g = [m.split('.')[1] for m in re.findall(r'(?:Linga|Vibhakti|Vacana|Lakara|Purusha|Prayoga|Krt)\.\w+', x)]
            out.append(f"{'+'.join(tr(z, S.Slp1, S.Devanagari) for z in stem[-1:])} ({', '.join(dict.fromkeys(g))})")
    return list(dict.fromkeys(out))[:10]

_I = None
def dcs_look(w):
    global _I
    if _I is None:
        with gzip.open(IDX, 'rt', encoding='utf-8') as g: _I = json.load(g)
    return _I.get(standard.fold(w))

def look(words):
    for w in words:
        print(f'## {w}')
        d = dcs_look(w)
        if d: print('  corpus:', '; '.join(f'{a} ×{n}' for a, n in d[0].items()), '| texts:', ', '.join(f'{t} {n}' for t, n in d[1].items()))
        else: print('  corpus: not printed so')
        v = vidyut_look(w); print('  vidyut:', '; '.join(v) if v else 'no form')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['fetch']: fetch()
    elif a[:1] == ['check']: check()
    elif a[:1] == ['look'] and a[1:]: look(a[1:])
    else: sys.exit(__doc__)
