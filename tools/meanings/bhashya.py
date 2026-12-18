"""The traditional commentaries on the Upaniṣads, verse by verse, from the IIT Kanpur printouts in scriptures-data, for writing and checking
our commentary: one file a work in ~/.cache/scriptures-dict/bhashya/ (outside the repository, always: read there, never copied).

    python3 tools/meanings/bhashya.py <scriptures-data checkout>
"""
import collections, glob, json, os, re, sys, tarfile
O = os.path.expanduser('~/.cache/scriptures-dict/bhashya')

def files(p):
    for f in sorted(glob.glob(p + '/**/batch-*.json', recursive=True)):
        if not f.endswith('.meta.json'): yield json.load(open(f, encoding='utf-8'))
    for f in glob.glob(p + '/**/*.tar.gz', recursive=True):
        t = tarfile.open(f)
        for m in sorted(t.getnames()):
            b = os.path.basename(m)
            if b.startswith('batch-') and b.endswith('.json') and not b.endswith('.meta.json'): yield json.load(t.extractfile(m))

def main(data):
    os.makedirs(O, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(data, 'hinduism', 'veda', '**', 'printouts', 'iitk'), recursive=True)):
        w = p.split(os.sep)[-3]; out, n, have = [], 0, collections.Counter()
        for b in files(p):
            for v in b.get('verses', []):
                n += 1; out.append(f"## {v['ref']}")
                for k in ('moolams', 'commentaries', 'subcommentaries'):
                    for x in v[k]:
                        if x.get('text'): have[x['label']] += 1; out.append(f"[{x['label']}]\n" + re.sub(r'<[^>]+>', '', x['text']).strip())
        open(os.path.join(O, w + '.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print(w, n, 'verses:', ', '.join(f'{k} ({c})' for k, c in have.items()))
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
