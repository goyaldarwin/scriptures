"""Samāna Sūkta: the sanskritdocuments.org page text → source/samana-suktam_raw.json.

Usage: python3 extract.py <sangyaanasuukta.txt>
The page text is private (scriptures-data: hinduism/veda/rigveda/samhita/samana-suktam/printouts/sanskritdocuments/
sangyaanasuukta.txt, the pre#content of https://sanskritdocuments.org/doc_veda/sangyaanasuukta.html as served, its
SHA-256 in its .meta.json). Kept: the lines of each mantra, in order, as printed, each mantra closed by its number
(॥ १०.१९१.०१); the page's heading, its ॥ ॐ ॥, its anukramaṇī lines (ṛṣi, devatā, chandas, svara) and its credits are
not recited and are left out. settle.py makes text.txt from this file (../reconciliation.md).
"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == '__main__':
    t = unicodedata.normalize('NFC', open(sys.argv[1], encoding='utf-8').read())
    lines = [l.strip() for l in t.split('\n')]
    start = next(i for i, l in enumerate(lines) if l.startswith('संस॒मिद्यु॑वसे'))
    M, cur = [], []
    for l in lines[start:]:
        if not l: continue
        if l.startswith('Encoded'): break
        m = re.search(r'॥\s*(१०\.१९१\.०[१-४])$', l)
        cur.append(l)
        if m: M.append({'n': m.group(1), 'v': cur}); cur = []
    assert not cur and len(M) == 4, M
    json.dump(M, open(os.path.join(HERE, 'samana-suktam_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(M), 'mantras,', sum(len(m['v']) for m in M), 'lines')
