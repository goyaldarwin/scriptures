"""The work's own word list (glossary/sa.json) held to the verses: words no entry covers, and entries no verse prints.

    python3 tools/works/shiva-purana/source/words.py            lists both; stops with an error if there are any
    python3 tools/works/shiva-purana/source/words.py --drop     takes out the entries no verse prints
    python3 tools/works/shiva-purana/source/words.py --batches OUT [--size 130]
        the words with no entry, to write (tools/meanings/briefs/sa-words-new-writer.md): OUT/batch-NN.md, each word with up to
        four of its places, our English and the book's Hindi there, and OUT/batch-NN.keys.json, the words alone
    python3 tools/works/shiva-purana/source/words.py --fill OUT --part P [--size 130]
        the entries that have English only and whose first place is in part P (the saṃhitās one at a time: mahatmya, 1,
        2.1 … 2.5, 3, 4, 5, 6, 7.1, 7.2), in the dictionary's order, each with its entry as it stands and up to four of its
        places, to be given their Hindi, root, grammar and parts (docs/HOW-TO.md, "Write the Hindi, root and grammar of a
        work's English-only word list"); with no --part, how many are left in each part

Every word a reader can tap needs an entry: the speakers' lines (विष्णुरुवाच) and the closing words of an adhyāya too.

The entries began as the owner's word-by-word English glosses (scriptures-data, meaning-records/en-scriptures/), and each
was then read against its verses and written as one good entry, with numbered senses only where a reader needs them
(docs/playbook/5-word-meanings.md). So the list is changed by hand, in glossary/sa.json. A word the shared dictionary
(library/glossary/sa.json) covers rightly has no entry here. word_notes.json gives the reason for a sense that was
settled on the book's page or its Hindi.
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'works')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'text'))
import jsonio, textfile, standard

def tokens(lines):
    out = []
    for l in lines:
        out += [t.replace('-', '').replace('—', '') for t in re.split(r'[\s।॥०-९()]+', l) if re.search(r'[ऀ-ॿ]', t)]   # the app looks a word up without its hyphens
    return out

def main(drop):
    path = os.path.join(HERE, '..', 'glossary', 'sa.json'); G = json.load(open(path, encoding='utf-8'))
    first = {}
    for x in textfile.read(os.path.join(HERE, '..', 'text.txt')):
        for t in tokens(x['v']): first.setdefault(t, x['id'])
    shared = {standard.fold(k) for k in json.load(open(os.path.join(ROOT, 'library', 'glossary', 'sa.json'), encoding='utf-8'))}
    own = {standard.fold(k) for k in G}
    none = [(t, v) for t, v in first.items() if standard.fold(t) not in own and standard.fold(t) not in shared]
    printed = {standard.fold(t) for t in first}
    gone = [w for w in G if standard.fold(w) not in printed]
    N = json.load(open(os.path.join(HERE, 'word_notes.json'), encoding='utf-8')); stale = [w for w in N if w not in G]
    print(f'{len(first)} words printed, {len(G)} entries of the work; {len(none)} with no entry, {len(gone)} entries no verse prints, {len(stale)} notes with no entry')
    for t, v in none: print('  no entry:', t, v)
    for w in gone: print('  not printed:', w)
    for w in stale: print('  note without an entry:', w)
    if drop: jsonio.dump_glossary(path, {w: e for w, e in G.items() if w not in set(gone)}); return
    if none or gone or stale: raise SystemExit(1)

def batches(out, size):
    path = os.path.join(ROOT, 'library', json.load(open(os.path.join(HERE, '..', 'work.json'), encoding='utf-8'))['path'])
    have = {standard.fold(k) for f in (os.path.join(HERE, '..', 'glossary', 'sa.json'), os.path.join(ROOT, 'library', 'glossary', 'sa.json')) for k in json.load(open(f, encoding='utf-8'))}
    M = {n: jsonio.read_meanings(os.path.join(path, 'meanings', f))['m'] for n, f in (('en', 'en-scriptures.json'), ('hi', 'hi-gitapress.json'))}
    at = {}
    for x in textfile.read(os.path.join(HERE, '..', 'text.txt')):
        for t in dict.fromkeys(tokens(x['v'])):
            if standard.fold(t) not in have: at.setdefault(t, []).append(x)
    words = list(at); os.makedirs(out, exist_ok=True)
    for b in range(0, len(words), size):
        L, n = [], f'{b // size + 1:02d}'
        for t in words[b:b + size]:
            X = at[t]; L.append(f'## {t} ({len(X)})')
            for x in (X if len(X) <= 4 else [X[0], X[len(X) // 3], X[2 * len(X) // 3], X[-1]]):
                L += [f"- {x['id']}: " + ' / '.join(x['v'])] + [f"    {k}: {m[x['id']][0]}" for k, m in M.items() if m.get(x['id'])]
            if len(X) > 4: L.append('- also: ' + ' '.join(x['id'] for x in X[:60]))
            L.append('')
        open(os.path.join(out, f'batch-{n}.md'), 'w', encoding='utf-8').write('\n'.join(L))
        json.dump(words[b:b + size], open(os.path.join(out, f'batch-{n}.keys.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(words), 'words in', -(-len(words) // size), 'batches')

PARTS = ['mahatmya', '1', '2.1', '2.2', '2.3', '2.4', '2.5', '3', '4', '5', '6', '7.1', '7.2']

def fill(out, part, size):
    G = json.load(open(os.path.join(HERE, '..', 'glossary', 'sa.json'), encoding='utf-8'))
    bare = {}   # a lookup form, and every English-only entry under it (अहं and अहम् are looked up alike)
    for k, e in G.items():
        if not any('hi' in s for s in jsonio.senses(e)): bare.setdefault(standard.fold(k), []).append(k)
    at = {}
    for x in textfile.read(os.path.join(HERE, '..', 'text.txt')):
        for t in dict.fromkeys(tokens(x['v'])):
            for k in bare.get(standard.fold(t), []): at.setdefault(k, []).append(x)
    if not part:
        n = {p: sum(X[0]['part'] == p for X in at.values()) for p in PARTS}; print(sum(n.values()), 'entries with English only:', ', '.join(f'{p} {c}' for p, c in n.items())); return
    path = os.path.join(ROOT, 'library', json.load(open(os.path.join(HERE, '..', 'work.json'), encoding='utf-8'))['path'])
    M = {n: jsonio.read_meanings(os.path.join(path, 'meanings', f))['m'] for n, f in (('en', 'en-scriptures.json'), ('hi', 'hi-gitapress.json'))}
    words = sorted((k for k, X in at.items() if X[0]['part'] == part), key=lambda k: (standard.fold(k), k)); os.makedirs(out, exist_ok=True)
    for b in range(0, len(words), size):
        L, n = [], f'{b // size + 1:02d}'
        for k in words[b:b + size]:
            X = at[k]; L += [f'## {k} ({len(X)})', '- entry: ' + json.dumps(G[k], ensure_ascii=False)]
            for x in (X if len(X) <= 4 else [X[0], X[len(X) // 3], X[2 * len(X) // 3], X[-1]]):
                L += [f"- {x['id']}: " + ' / '.join(x['v'])] + [f"    {c}: {m[x['id']][0]}" for c, m in M.items() if m.get(x['id'])]
            if len(X) > 4: L.append('- also: ' + ' '.join(x['id'] for x in X[:60]))
            L.append('')
        open(os.path.join(out, f'batch-{n}.md'), 'w', encoding='utf-8').write('\n'.join(L))
        json.dump(words[b:b + size], open(os.path.join(out, f'batch-{n}.keys.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(words), 'entries in', -(-len(words) // size), 'batches')

if __name__ == '__main__':
    a = sys.argv
    if '--fill' in a: fill(a[a.index('--fill') + 1], a[a.index('--part') + 1] if '--part' in a else None, int(a[a.index('--size') + 1]) if '--size' in a else 130)
    elif '--batches' in sys.argv: a = sys.argv; batches(a[a.index('--batches') + 1], int(a[a.index('--size') + 1]) if '--size' in a else 130)
    else: main('--drop' in sys.argv)
