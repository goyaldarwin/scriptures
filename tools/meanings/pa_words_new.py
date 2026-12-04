"""python3 tools/meanings/pa_words_new.py OUT_DIR [--size 125] [--work guru-granth-sahib]   (after tools/meanings/teeka.py fetch)

Batches of the Gurbani words that have no entry yet in library/glossary/pa.json (docs/HOW-TO.md, "Write the Gurbani word
meanings"): every word of the work's verses that the build's own look-up does not find (tools/site/library.py
check_words: the app's cleanWord, then the word or its fold), in the order the Granth first uses it. Each word comes with
how often it occurs, up to five of its lines spread over the Granth (the verse id, the line, and our Punjabi and English
meaning of that line where it is written), and the Darpan/Faridkot ਪਦਅਰਥ glosses of it. A word whose every line is in a
part without our meanings yet goes last, so its batches are written once those meanings are in.

Writes OUT_DIR/batch-NN.md and batch-NN.keys (one word per line)."""
import argparse, collections, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site'), os.path.join(R, 'tools', 'text')]
import library, standard
from jsonio import read_meanings

ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--size', type=int, default=125)
ap.add_argument('--work', default='guru-granth-sahib'); a = ap.parse_args()

clean = library.word_rule()
G = json.load(open(f'{R}/library/glossary/pa.json', encoding='utf-8'))
FOLD = {standard.fold(k) for k in G}
W = json.load(open(f'{R}/tools/works/{a.work}/work.json', encoding='utf-8'))
lib = json.load(open(f'{R}/library/{W["path"]}/work.json', encoding='utf-8'))
mean = {}
for lg in ('pa', 'en'):
    f = f'{R}/tools/works/{a.work}/meanings/{lg}/scriptures.json'
    mean[lg] = json.load(open(f, encoding='utf-8')).get('m', {}) if os.path.exists(f) else {}

def piece(lg, vid, n):
    m = mean[lg].get(vid)
    if isinstance(m, list): return m[n] if n < len(m) else ''
    return m or ''

occ = collections.OrderedDict()   # word → [(verse id, line index, line)]
for x in lib['items']:
    for n, line in enumerate(x['v']):
        for t in line.split():
            k = clean(t)
            if not k or k in G or standard.fold(k) in FOLD: continue
            occ.setdefault(k, []).append((x['id'], n, line))

gl = {}
for src in ('darpan', 'faridkot'):
    p = os.path.expanduser(f'~/.cache/scriptures-dict/{src}.txt')
    if not os.path.exists(p): sys.exit(f'{p} missing: run python3 tools/meanings/teeka.py fetch <scriptures-data checkout> first')
    for l in open(p, encoding='utf-8'):
        for m in re.finditer(r'([਀-੿]+(?: [਀-੿]+)?)\s*[—–-]\s*([^।|]{1,80})', l):
            for k in {m.group(1), m.group(1).split()[0]}:
                L = gl.setdefault(k, {}).setdefault(src, [])
                g = m.group(2).strip()
                if g not in L and len(L) < 4: L.append(g)

written = lambda k: any(v in mean['pa'] for v, _, _ in occ[k])
keys = [k for k in occ if written(k)] + [k for k in occ if not written(k)]
os.makedirs(a.out, exist_ok=True)
n = a.size; nb = (len(keys) + n - 1) // n
for b in range(nb):
    with open(f'{a.out}/batch-{b + 1:03d}.md', 'w', encoding='utf-8') as f, open(f'{a.out}/batch-{b + 1:03d}.keys', 'w', encoding='utf-8') as fk:
        f.write(f'# Gurbani words, batch {b + 1:03d} of {nb}\n\nEach word: how often it occurs, up to five lines (verse id · line), our meaning of each line where written, the commentaries\' word glosses.\n\n')
        for k in keys[b * n:(b + 1) * n]:
            fk.write(k + '\n'); O = occ[k]
            pick = O if len(O) <= 5 else [O[round(i * (len(O) - 1) / 4)] for i in range(5)]
            f.write(f'## {k}\n{len(O)} occurrence{"s" if len(O) > 1 else ""}\n')
            for vid, ln, line in pick:
                f.write(f'- {vid} · {ln}: {line}\n')
                p, e = piece('pa', vid, ln), piece('en', vid, ln)
                if p or e: f.write(f'  ours: {p} | {e}\n')
            for src, L in gl.get(k, {}).items(): f.write(f'{src}: ' + ' · '.join(L) + '\n')
            f.write('\n')
print(len(keys), 'words', nb, 'batches;', sum(1 for k in keys if not written(k)), 'only in parts without our meanings (last batches)')
