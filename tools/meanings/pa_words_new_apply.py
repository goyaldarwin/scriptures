"""python3 tools/meanings/pa_words_new_apply.py DIR [batch numbers…]

Adds the reviewed batches of new Gurbani word meanings (tools/meanings/pa_words_new.py, the briefs
pa-words-new-writer.md and pa-words-new-reviewer.md) to library/glossary/pa.json: the writer's entry, with the
reviewer's line for the word winning. A batch without its review is refused, as is an entry whose en and pa do not list
the same number of senses, that is not Gurmukhi / Latin or NFC, or that holds doubt wording. Only new words are added:
an entry the dictionary already has is never overwritten (a correction is made there directly). Words still marked
"mk" (the Mahan Kosh to check) are listed in DIR/mk.jsonl for the session; they are added all the same, with the
sense the lines take."""
import glob, json, os, re, sys, unicodedata
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [os.path.join(R, 'tools'), os.path.join(R, 'tools', 'site')]
from jsonio import dump_glossary
from library import DOUBT, CONTEXT

D = sys.argv[1]; want = set(sys.argv[2:])
P = f'{R}/library/glossary/pa.json'; G = json.load(open(P, encoding='utf-8'))
added, mk, bad = 0, [], []
for f in sorted(glob.glob(f'{D}/batch-[0-9][0-9][0-9].json')):
    n = os.path.basename(f)[6:9]
    if want and n not in want and str(int(n)) not in want: continue
    rv = f'{D}/batch-{n}.review.jsonl'
    if not os.path.exists(rv): bad.append(f'batch {n}: no review (batch-{n}.review.jsonl)'); continue
    E = json.load(open(f, encoding='utf-8'))
    keys = open(f'{D}/batch-{n}.keys', encoding='utf-8').read().split()
    if list(E) != keys: bad.append(f'batch {n}: its words are not exactly batch-{n}.keys'); continue
    for l in open(rv, encoding='utf-8'):
        if not l.strip(): continue
        r = json.loads(l)
        if r.get('k') not in E: bad.append(f'batch {n}: review names {r.get("k")!r}, not in the batch'); continue
        e = E[r['k']]
        for x in ('en', 'pa'):
            if r.get(x): e[x] = r[x]
        if 'mk' in r: e['mk'] = r['mk']
    for k, e in E.items():
        en, pa = e.get('en', ''), e.get('pa', '')
        why = []
        if not en or not pa: why.append('needs en and pa')
        elif len(en.split(' / ')) != len(pa.split(' / ')): why.append('en and pa list different numbers of senses')
        if re.search('[਀-੿]', en): why.append('Gurmukhi in en')
        if re.search('[A-Za-z]', pa): why.append('Latin in pa')
        if any(unicodedata.normalize('NFC', s) != s for s in (k, en, pa)): why.append('not NFC')
        if DOUBT.search(en + ' ' + pa) or CONTEXT.search(en + ' ' + pa): why.append('doubt or "here" wording')
        if why: bad.append(f'batch {n} {k}: ' + ', '.join(why)); continue
        if e.get('mk'): mk.append({'k': k, 'batch': n, 'en': en, 'pa': pa})
        if k in G: continue
        G[k] = {'en': en, 'pa': pa}; added += 1
if bad:
    print('\n'.join(bad)); sys.exit(1)
dump_glossary(P, G)
with open(f'{D}/mk.jsonl', 'a', encoding='utf-8') as o:
    for m in mk: o.write(json.dumps(m, ensure_ascii=False) + '\n')
print(f'{added} words added to library/glossary/pa.json; {len(mk)} marked for the Mahan Kosh ({D}/mk.jsonl)')
