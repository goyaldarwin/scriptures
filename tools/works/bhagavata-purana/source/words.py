"""The Śrīmad Bhāgavata's word list held to the verses: the words no entry covers, and the batches to write them in.

    python3 tools/works/bhagavata-purana/source/words.py            how many printed words have no entry, by stage
    python3 tools/works/bhagavata-purana/source/words.py --batches OUT (--min N | --part K) [--size 130]
        the words with no entry, to write (tools/meanings/briefs/sa-words-new-writer.md): OUT/batch-NN.md, each word with
        up to four of its places, our English and Gita Press's Hindi there, and the entry another work's own list has for
        the same spelling; OUT/batch-NN.keys.json, the words alone

The order of the work (docs/HOW-TO.md, "Write a Sanskrit work's missing word meanings"): first every word met in three
verses or more (`--min 3`), then the rest skandha by skandha, the Māhātmya first (`--part mahatmya`, `--part 1` …),
a word going with the skandha where the book first has it. Within a stage the words stand in the dictionary's order, so
that the forms of one stem fall in one batch and one writer words them alike.

Every word a reader can tap needs an entry: the speakers' lines (श्रीशुक उवाच) and the closing words of an adhyāya too.
A word the shared dictionary (library/glossary/sa.json) covers needs none here; `sa_words_new.py apply` puts a word
another work's verses have too into the shared dictionary, any other into this work's own list (glossary/sa.json).
"""
import collections, glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'works'), os.path.join(ROOT, 'tools', 'text'),
                os.path.join(ROOT, 'tools', 'works', 'shiva-purana', 'source')]
import jsonio, textfile, standard
from words import tokens   # the Śiva Purāṇa's: the words as the app looks them up
J = lambda p: json.load(open(p, encoding='utf-8'))
OWN = os.path.join(HERE, '..', 'glossary', 'sa.json')
PARTS = ['mahatmya'] + [str(i) for i in range(1, 13)]

def places():
    """Each word that no entry covers, with the verses that print it, in the book's order."""
    have = {standard.fold(k) for f in (OWN, os.path.join(ROOT, 'library', 'glossary', 'sa.json')) if os.path.exists(f) for k in J(f)}
    at = {}
    for x in textfile.read(os.path.join(HERE, '..', 'text.txt')):
        for t in dict.fromkeys(tokens(x['v'])):
            if standard.fold(t) not in have: at.setdefault(t, []).append(x)
    return at

def stage(at, least, part):
    """The words of one stage, in the dictionary's order."""
    if least: W = [t for t, X in at.items() if len(X) >= least]
    else: W = [t for t, X in at.items() if X[0]['part'] == part]
    return sorted(W, key=standard.fold)

def elsewhere():
    """The entry each other work's own list has for a spelling: the sister to read first."""
    out = collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(ROOT, 'tools', 'works', '*', 'glossary', 'sa.json'))):
        w = f.split(os.sep)[-3]
        if w == 'bhagavata-purana': continue
        for k, e in J(f).items(): out[standard.fold(k)].append((w, e))
    return out

def batches(out, least, part, size):
    at = places(); words = stage(at, least, part); other = elsewhere()
    path = os.path.join(ROOT, 'library', J(os.path.join(HERE, '..', 'work.json'))['path'])
    M = {n: jsonio.read_meanings(os.path.join(path, 'meanings', f))['m'] for n, f in (('en', 'en-scriptures.json'), ('hi', 'hi-gitapress.json'))}
    os.makedirs(out, exist_ok=True)
    for b in range(0, len(words), size):
        L, n = [], f'{b // size + 1:02d}'
        for t in words[b:b + size]:
            X = at[t]; L.append(f'## {t} ({len(X)})')
            for w, e in other.get(standard.fold(t), []): L.append(f'- in {w}: ' + json.dumps(e, ensure_ascii=False))
            for x in (X if len(X) <= 4 else [X[0], X[len(X) // 3], X[2 * len(X) // 3], X[-1]]):
                L += [f"- {x['id']}: " + ' / '.join(x['v'])] + [f"    {k}: {m[x['id']][0]}" for k, m in M.items() if m.get(x['id'])]
            if len(X) > 4: L.append('- also: ' + ' '.join(x['id'] for x in X[:60]))
            L.append('')
        open(os.path.join(out, f'batch-{n}.md'), 'w', encoding='utf-8').write('\n'.join(L))
        json.dump(words[b:b + size], open(os.path.join(out, f'batch-{n}.keys.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(words), 'words in', -(-len(words) // size), 'batches')

def main():
    at = places()
    three = set(stage(at, 3, None)); rest = {t: X for t, X in at.items() if t not in three}
    print(f'{len(at)} printed words have no entry: {len(three)} met in three verses or more; the rest by part:',
          ', '.join(f'{p} {len(stage(rest, 0, p))}' for p in PARTS))

if __name__ == '__main__':
    a = sys.argv
    if '--batches' in a:
        g = lambda f, d=None: a[a.index(f) + 1] if f in a else d
        if bool(g('--min')) == bool(g('--part')): sys.exit(__doc__)
        batches(g('--batches'), int(g('--min', 0)), g('--part'), int(g('--size', 130)))
    else: main()
