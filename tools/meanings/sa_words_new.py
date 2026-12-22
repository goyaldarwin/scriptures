"""A Sanskrit work's missing word meanings: check the batches written, and put them in (docs/HOW-TO.md, "Write a Sanskrit
work's missing word meanings"; briefs/sa-words-new-writer.md, sa-words-new-reviewer.md).

    python3 tools/meanings/sa_words_new.py check DIR NN [NN…]     each batch's entries, the reviewer's changes laid over the
        writer's: every word of batch-NN.keys.json once, its fields there and of one shape, and its parts giving back the word
    python3 tools/meanings/sa_words_new.py apply DIR WORK         every batch, refused without its review: a word another work's
        verses have too goes to the shared dictionary, any other to the work's own; a word that has an entry is never replaced.
        The one-voice reader's files, where the folder has them: join.json (his whole entries, which win), place.json
        ({"<word>": "shared" or "own"}: an entry that names a person of this work alone stays in its own list)
"""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site'), os.path.join(R, 'tools', 'text')]
import jsonio, library, standard
J = lambda p: json.load(open(p, encoding='utf-8'))
DEVA = re.compile(r'[ऀ-ॿ]')
BAD = re.compile(r'\bhere\b|\buncertain\b|\bprobably\b|\(\?\)|\bthis verse\b|यहाँ|सम्भवतः|संदिग्ध')
CONS = set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह')

def merged(d, n):
    b = f'{d}/batch-{n}'; e = J(b + '.json'); r = J(b + '.review.json') if os.path.exists(b + '.review.json') else {}
    return e, {k: {x: y for x, y in v.items() if x != 'why'} for k, v in {**e, **r}.items()}, r

def inorder(a, b):
    it = iter(b); return all(c in it for c in a)

def faults(d, n):
    keys = J(f'{d}/batch-{n}.keys.json'); first, E, rev = merged(d, n); out = []
    if list(first) != keys: out.append(f'{n}: words left out {[k for k in keys if k not in first][:8]}, foreign {[k for k in first if k not in keys][:8]}, or out of order')
    out += [f'{n}: {k}: the review names a word the batch has not' for k in rev if k not in keys]
    for k, e in E.items():
        S = jsonio.senses(e); say = lambda m: out.append(f'{n}: {k}: {m}')
        if set(e) - {'hi', 'en', 'r', 'g', 'p', 'senses', 'src'}: say(f'fields {sorted(set(e))}')
        for s in S:
            for f in ('hi', 'en', 'r', 'g'):
                if not isinstance(s.get(f), str) or not s[f].strip(): say(f'no {f}')
            if DEVA.search(s.get('en', '')): say('Devanagari in en')
            if re.search('[A-Za-zāīūṛṅñṭḍṇśṣḥṃ]', s.get('hi', '') + s.get('r', '') + s.get('g', '')): say('Latin letters in hi, r or g')
            if BAD.search(s.get('en', '') + ' ' + s.get('hi', '')): say('speaks of one place, or a doubt')
            if ' / ' in s.get('en', '') + s.get('hi', ''): say('" / " joins two meanings: number them')
            if s.get('hi', '').count(';') != s.get('en', '').count(';'): say('hi and en do not have the same pieces (;)')
        if len(S) > 1 and [s['id'] for s in S] != list(range(1, len(S) + 1)): say('numbers not 1, 2, …')
        p = e.get('p')
        if ('संधि' in S[0].get('g', '') and '+' in S[0].get('g', '') or ' + ' in S[0].get('r', '')) and not p: say('joined, but no parts')
        if p is not None:
            if not all(isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) and y.strip() for y in x) for x in p) or len(p) < 2: say('parts not [[part, hindi], …]'); continue
            core = [c for x, _ in p for c in [c for c in x if c in CONS][1:-1]]   # each part's inner consonants: its ends change in sandhi
            if not inorder(core, [c for c in k if c in CONS]): say(f'its parts do not give back the word: {[x for x, _ in p]}')
    return out

def elsewhere(work):
    """The lookup forms of every Sanskrit word another work's verses have."""
    clean = library.word_rule(); out = set()
    for f in glob.glob(f'{R}/tools/works/*/work.json'):
        m = J(f); p = f"{R}/library/{m['path']}/work.json"
        if m['id'] == work or not os.path.exists(p): continue
        w = J(p)
        for x in w['items']:
            if x.get('l', w['lang']) == 'sa': out.update(standard.fold(clean(t)) for l in x['v'] for t in l.split())
    return out

def apply(d, work):
    nums = [os.path.basename(f)[6:-10] for f in sorted(glob.glob(f'{d}/batch-*.keys.json'))]
    bad = [f'{n}: not written or not reviewed' for n in nums if not (os.path.exists(f'{d}/batch-{n}.json') and os.path.exists(f'{d}/batch-{n}.review.json'))] or [x for n in nums for x in faults(d, n)]
    if bad: sys.exit('\n'.join(bad))
    sp, op = f'{R}/library/glossary/sa.json', f'{R}/tools/works/{work}/glossary/sa.json'; S, O = J(sp), J(op); other = elsewhere(work); to = [0, 0]; src = {}
    has = {standard.fold(k) for D in (S, O) for k in D}
    said = {f: J(f'{d}/{f}.json') if os.path.exists(f'{d}/{f}.json') else {} for f in ('join', 'place')}; place = {standard.fold(k): v for k, v in said['place'].items()}
    for n in nums:
        for k, e in merged(d, n)[1].items():
            e = e0 = said['join'].get(k, e)
            if standard.fold(k) in has: print('has an entry already, left as it is:', k); continue
            e = {x: e[x] for x in ('senses', 'hi', 'en', 'r', 'g', 'p') if x in e}; q = place.get(standard.fold(k), 'shared' if standard.fold(k) in other else 'own') == 'shared'
            (S if q else O)[k] = e; to[q] += 1
            if e0.get('src'): src[k] = e0['src']   # the Vālmīki Rāmāyaṇa: where the English comes from
    jsonio.dump_glossary(sp, S); jsonio.dump_glossary(op, O)
    if src: f = f'{R}/tools/works/{work}/source/words/src.json'; jsonio.dump_glossary(f, dict(sorted({**J(f), **src}.items())))
    print(to[1], 'words into the shared dictionary,', to[0], 'into the work’s own')

if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[1] == 'check': b = [x for n in sys.argv[3:] for x in faults(sys.argv[2], n)]; print('\n'.join(b[:60])); print(len(b), 'failures'); sys.exit(bool(b))
    elif len(sys.argv) == 4 and sys.argv[1] == 'apply': apply(*sys.argv[2:])
    else: sys.exit(__doc__)
