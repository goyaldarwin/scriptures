"""Nārāyaṇa Upaniṣad: the vignanam.org page text → source/narayana-upanishad_raw.json.

Usage: python3 extract.py <narayana-upanishad-devanagari.txt>
The page text is private (scriptures-data: hinduism/veda/yajurveda/krishna-yajurveda/upanishad/narayana-upanishad/
printouts/vignanam/narayana-upanishad-devanagari.txt, the stotram span of https://vignanam.org/devanagari/narayana-upanishad.html
as served, its <br> as line breaks, its SHA-256 in its .meta.json). The page writes a blank line between the lines of a
passage and none between passages; kept: each passage's lines, in order, as printed. settle.py makes text.txt from this
file (../reconciliation.md).
"""
import json, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == '__main__':
    t = unicodedata.normalize('NFC', open(sys.argv[1], encoding='utf-8').read()).strip('\n')
    B, cur, prev_blank = [], [], False
    for l in t.split('\n'):
        if not l.strip(): prev_blank = True; continue
        if cur and not prev_blank: B.append(cur); cur = []      # a line straight after another starts a new passage
        cur.append(l.strip()); prev_blank = False
    B.append(cur)
    json.dump(B, open(os.path.join(HERE, 'narayana-upanishad_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(B), 'passages:', [len(b) for b in B])
