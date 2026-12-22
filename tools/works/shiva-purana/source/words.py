"""The work's own word list (glossary/sa.json) held to the verses: words no entry covers, and entries no verse prints.

    python3 tools/works/shiva-purana/source/words.py            lists both; stops with an error if there are any
    python3 tools/works/shiva-purana/source/words.py --drop     takes out the entries no verse prints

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

SP = re.compile(r'(वाच|ऊचुः|ऊचतुः|उचुः|ूचतुः|ूचुः|वाच्)$')

def tokens(lines):
    out = []
    for l in lines:
        if SP.search(l) and len(l.split()) <= 3: continue          # a speaker's line
        out += [t.replace('-', '').replace('—', '') for t in re.split(r'[\s।॥०-९()]+', l) if re.search(r'[ऀ-ॿ]', t)]   # the app looks a word up without its hyphens
    return out

def main(drop):
    path = os.path.join(HERE, '..', 'glossary', 'sa.json'); G = json.load(open(path, encoding='utf-8'))
    first, closing = {}, set()
    for x in textfile.read(os.path.join(HERE, '..', 'text.txt')):
        if x['y'] == 'iti': closing.update(tokens(x['v'])); continue   # an adhyāya's title in its closing words need not have an entry
        for t in tokens(x['v']): first.setdefault(t, x['id'])
    shared = {standard.fold(k) for k in json.load(open(os.path.join(ROOT, 'library', 'glossary', 'sa.json'), encoding='utf-8'))}
    own = {standard.fold(k) for k in G}
    none = [(t, v) for t, v in first.items() if standard.fold(t) not in own and standard.fold(t) not in shared]
    printed = {standard.fold(t) for t in [*first, *closing]}
    gone = [w for w in G if standard.fold(w) not in printed]
    N = json.load(open(os.path.join(HERE, 'word_notes.json'), encoding='utf-8')); stale = [w for w in N if w not in G]
    print(f'{len(first)} words printed, {len(G)} entries of the work; {len(none)} with no entry, {len(gone)} entries no verse prints, {len(stale)} notes with no entry')
    for t, v in none: print('  no entry:', t, v)
    for w in gone: print('  not printed:', w)
    for w in stale: print('  note without an entry:', w)
    if drop: jsonio.dump_glossary(path, {w: e for w, e in G.items() if w not in set(gone)}); return
    if none or gone or stale: raise SystemExit(1)

if __name__ == '__main__': main('--drop' in sys.argv)
