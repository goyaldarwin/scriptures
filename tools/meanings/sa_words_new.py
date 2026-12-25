"""A Sanskrit work's missing word meanings: check the batches written, and put them in (docs/HOW-TO.md, "Write a Sanskrit
work's missing word meanings"; briefs/sa-words-new-writer.md, sa-words-new-reviewer.md).

    python3 tools/meanings/sa_words_new.py check DIR NN [NN…]     each batch's entries, the reviewer's changes laid over the
        writer's and the one-voice reader's (join.json) over both: every word of batch-NN.keys.json once, its fields there and of one shape, and its parts giving back the word
    python3 tools/meanings/sa_words_new.py apply DIR WORK         every batch, refused without its review: a word another work's
        verses have too goes to the shared dictionary, any other to the work's own; a word that has an entry is never replaced.
        The one-voice reader's files, where the folder has them: join.json (his whole entries, which win), place.json
        ({"<word>": "shared" or "own"}: an entry that names a person of this work alone stays in its own list). A word that
        another work's own list has stays in this work's own list too, since the export refuses a work sense the shared
        dictionary repeats.
    python3 tools/meanings/sa_words_new.py fill DIR WORK          every batch of a work's English-only entries (words.py
        --fill), refused without its review: each entry is replaced whole by the written one. The word must have an entry
        of the work's own without Hindi; a numbered entry keeps every number it had; an entry that gains numbers is listed,
        since its places are then to be marked (docs/HOW-TO.md, "Mark which meaning a word has in each verse").
"""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site'), os.path.join(R, 'tools', 'text')]
import jsonio, library, standard
J = lambda p: json.load(open(p, encoding='utf-8'))
DEVA = re.compile(r'[ऀ-ॿ]')
BAD = re.compile(r'\bhere (it )?means\b|\buncertain\b|\bprobably\b|\(\?\)|\bthis (verse|passage|line)\b|यहाँ इसका|इस श्लोकमें|सम्भवतः|संदिग्ध')   # "here" and यहाँ are the sense of इह, अत्र
CONS = set('कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह')

def merged(d, n):
    b = f'{d}/batch-{n}'; e = J(b + '.json'); r = J(b + '.review.json') if os.path.exists(b + '.review.json') else {}
    j = J(f'{d}/join.json') if os.path.exists(f'{d}/join.json') else {}   # the one-voice reader's, laid over both
    return e, {k: {x: y for x, y in v.items() if x != 'why'} for k, v in {**e, **r, **{k: v for k, v in j.items() if k in e}}.items()}, r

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

def owned(work):
    """The lookup forms of every word another work's own list has."""
    return {standard.fold(k) for f in glob.glob(f'{R}/tools/works/*/glossary/sa.json') if f.split(os.sep)[-3] != work for k in J(f)}

def ready(d):
    nums = [os.path.basename(f)[6:-10] for f in sorted(glob.glob(f'{d}/batch-*.keys.json'))]
    bad = [f'{n}: not written or not reviewed' for n in nums if not (os.path.exists(f'{d}/batch-{n}.json') and os.path.exists(f'{d}/batch-{n}.review.json'))] or [x for n in nums for x in faults(d, n)]
    if bad: sys.exit('\n'.join(bad))
    return nums

def fill(d, work):
    nums = ready(d); op = f'{R}/tools/works/{work}/glossary/sa.json'; O = J(op); join = J(f'{d}/join.json') if os.path.exists(f'{d}/join.json') else {}
    bad, gained, n_ = [], [], 0
    for n in nums:
        for k, e in merged(d, n)[1].items():
            e = {x: y for x, y in join.get(k, e).items() if x in ('senses', 'hi', 'en', 'r', 'g', 'p')}; old = O.get(k)
            if old is None or any('hi' in s for s in jsonio.senses(old)): bad.append(f'{k}: no English-only entry of the work'); continue
            a, b = [s['id'] for s in jsonio.senses(old)], [s['id'] for s in jsonio.senses(e)]
            if not set(a) <= set(b): bad.append(f'{k}: the numbers {a} are not all kept ({b})'); continue
            if len(b) > len(a): gained.append(k)
            O[k] = e; n_ += 1
    if bad: sys.exit('\n'.join(bad))
    jsonio.dump_glossary(op, O); print(n_, 'entries given their Hindi, root and grammar')
    if gained: print('numbered anew, their places to be marked:', ' '.join(gained))

def apply(d, work):
    nums = ready(d)
    sp, op = f'{R}/library/glossary/sa.json', f'{R}/tools/works/{work}/glossary/sa.json'; S, O = J(sp), J(op) if os.path.exists(op) else {}; other = elsewhere(work) - owned(work); to = [0, 0]; src = {}
    has = {standard.fold(k) for D in (S, O) for k in D}
    said = {f: J(f'{d}/{f}.json') if os.path.exists(f'{d}/{f}.json') else {} for f in ('join', 'place')}; place = {standard.fold(k): v for k, v in said['place'].items()}
    for n in nums:
        for k, e in merged(d, n)[1].items():
            e = e0 = said['join'].get(k, e)
            if standard.fold(k) in has: print('has an entry already, left as it is:', k); continue
            e = {x: e[x] for x in ('senses', 'hi', 'en', 'r', 'g', 'p') if x in e}; q = place.get(standard.fold(k), 'shared' if standard.fold(k) in other else 'own') == 'shared'
            (S if q else O)[k] = e; to[q] += 1
            if e0.get('src'): src[k] = e0['src']   # the Vālmīki Rāmāyaṇa: where the English comes from
    os.makedirs(os.path.dirname(op), exist_ok=True); jsonio.dump_glossary(sp, S); jsonio.dump_glossary(op, O)
    if src: f = f'{R}/tools/works/{work}/source/words/src.json'; jsonio.dump_glossary(f, dict(sorted({**J(f), **src}.items())))
    print(to[1], 'words into the shared dictionary,', to[0], 'into the work’s own')

if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[1] == 'check': b = [x for n in sys.argv[3:] for x in faults(sys.argv[2], n)]; print('\n'.join(b[:60])); print(len(b), 'failures'); sys.exit(bool(b))
    elif len(sys.argv) == 4 and sys.argv[1] == 'apply': apply(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == 'fill': fill(*sys.argv[2:])
    else: sys.exit(__doc__)
