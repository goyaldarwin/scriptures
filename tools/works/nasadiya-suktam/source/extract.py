"""Nāsadīya Sūkta: the sanskritdocuments.org page text → source/nasadiya-suktam_raw.json.

Usage: python3 extract.py <naasadiiya.txt>
The page text is private (scriptures-data: hinduism/veda/rigveda/samhita/nasadiya-suktam/printouts/sanskritdocuments/
naasadiiya.txt, the pre#content of https://sanskritdocuments.org/doc_veda/naasadiiya.html as served, its SHA-256 in its
.meta.json). Kept: the two Devanagari lines of each ṛk, in order, as printed, the second closed by its number (॥ १॥). The
page's English (A. L. Basham's, after each ṛk), its heading and its note are never kept. settle.py makes text.txt from
this file (../reconciliation.md).
"""
import json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == '__main__':
    t = unicodedata.normalize('NFC', open(sys.argv[1], encoding='utf-8').read())
    t = t[:t.index('This is the famous')]
    deva = [l.strip() for l in t.split('\n') if re.search('[॒॑]', l)]     # the ṛks' lines are the lines with svaras
    assert len(deva) == 14, deva
    M = []
    for k in range(7):
        a, b = deva[2 * k], deva[2 * k + 1]
        assert a.endswith('।') and re.search(r'॥\s*%s॥$' % '०१२३४५६७८९'[k + 1], b), (a, b)
        M.append({'n': str(k + 1), 'v': [a, b]})
    json.dump(M, open(os.path.join(HERE, 'nasadiya-suktam_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(M), 'ṛks')
