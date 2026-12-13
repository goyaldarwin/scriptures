"""Nārāyaṇa Upaniṣad: source/narayana-upanishad_raw.json (the vignanam.org page's passages) → ../text.txt (the settled
text: the śānti सह नाववतु, the Upaniṣad in its four khaṇḍas and its phalaśruti, as the page gives them (the śānti it
prints again at the end is not an item: docs/PLAYBOOK.md §3); the khaṇḍas as sanskritdocuments.org's copy numbers them).

The Devanagari, with its svaras, is the page's own, line for line. The page runs the fourth khaṇḍa's last words into the
phalaśruti on one line (एतदथर्व शिरो॑यो-ऽधी॒ते प्रा॒तर॑धीया॒नो॒ …): the line is divided there, as the witness divides it
(`SPLIT`). The correction below (`FIX`) is recorded in ../reconciliation.md. The library's transliteration is made by the
exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py narayana-upanishad)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import textfile

FIX = [   # (passage index, wrong, right)
    # तटिदाभमात्रम्, "of the brightness of lightning" (तटित् + आभा + मात्र): तदिदावन् is no word; the page itself prints
    # [तटिदाभमात्रम्] after it, and so reads the witness; the svaras stay on the same syllables (दा॑, मा॒)
    (4, 'तस्मात्तदिदा॑वन्मा॒त्रम् [तटिदाभमात्रम्] ।', 'तस्मात्तटिदा॑भमा॒त्रम् ।'),
]
SPLIT = (4, 'एतदथर्व शिरो॑यो-ऽधी॒ते प्रा॒तर॑धीया॒नो॒ रात्रिकृत-म्पाप॑-न्नाश॒यति ।',
         ['एतदथर्व शिरो॑यो-ऽधी॒ते ॥', 'प्रा॒तर॑धीया॒नो॒ रात्रिकृत-म्पाप॑-न्नाश॒यति ।'])

def item(id_, s, y, n, v):
    return {'id': id_, 'p': 0, 's': s, 'y': y, 'n': n, 'v': [re.sub(r'\s+', ' ', l).strip() for l in v]}

if __name__ == '__main__':
    B = json.load(open(os.path.join(HERE, 'narayana-upanishad_raw.json'), encoding='utf-8'))
    assert [len(b) for b in B] == [3, 11, 11, 10, 17, 3]
    for k, a, b in FIX:
        hit = [i for i, l in enumerate(B[k]) if a in l]; assert len(hit) == 1, (k, a)
        B[k][hit[0]] = B[k][hit[0]].replace(a, b)
    k, line, two = SPLIT
    i = B[k].index(line); khanda4, phala = B[k][:i] + two[:1], two[1:] + B[k][i + 1:]
    I = [item('shanti.1', 'shanti', 'shanti', '', B[0]),
         item('k1', 'k1', 'khanda', '1', B[1]), item('k2', 'k2', 'khanda', '2', B[2]), item('k3', 'k3', 'khanda', '3', B[3]),
         item('k4', 'k4', 'khanda', '4', khanda4), item('phala', 'phala', 'phalashruti', '', phala)]
    assert B[5] == B[0]      # the śānti printed again at the end is not an item (docs/PLAYBOOK.md §3): the work ends with the phalaśruti
    topics = [{'id': 'shanti.1', 'hi': 'शान्तिपाठ', 'en': 'Shanti Paath'},
              {'id': 'k1', 'hi': 'नारायणसे सबका जन्म', 'en': 'All is born of Narayana'},
              {'id': 'k2', 'hi': 'नारायण ही सब कुछ', 'en': 'Narayana alone is all'},
              {'id': 'k3', 'hi': 'नारायणका अष्टाक्षर मन्त्र', 'en': 'The eight-syllable mantra of Narayana'},
              {'id': 'k4', 'hi': 'प्रणव और नारायण', 'en': 'Om and Narayana'},
              {'id': 'phala', 'hi': 'पाठका फल', 'en': 'The fruit of recitation'}]
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['upanishad'], 'sa', [
        'Nārāyaṇa Upaniṣad (Nārāyaṇa Atharvaśiras), vignanam.org. Made by source/settle.py from the page (scriptures-data);',
        'do not edit here. Every correction and choice: reconciliation.md.'])
    print(len(I), 'items')
