"""Medhā Sūkta: source/medha-suktam_raw.json (the shlokam.org page's blocks) → ../text.txt (the settled text: the opening
mantra यश्छन्दसामृषभो (the Taittirīya Āraṇyaka's 7.4, the Śikṣāvallī) with its śānti, the four mantras of the
Mahānārāyaṇa's anuvākas 41–44 as the page divides them, the Haṃsa Gāyatrī and the closing śānti, with the sections and
our topic titles).

The Devanagari, with its svaras, is the page's own. Its transliteration is a second witness: every line is compared
with it (tools/works/shlokam.py; the opening's śānti line has none on the page, so it is not compared). The corrections
below (`FIX`) are recorded in ../reconciliation.md. The library's transliteration is made by the exporter
(tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py medha-suktam)
"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import shlokam, textfile

RAW = os.path.join(HERE, 'medha-suktam_raw.json')
WITNESS = {('3', 3)}   # the page's lines whose Devanagari and transliteration differ: mantra 3's last line, where the
                       # transliteration writes ꣳ as g̱ͫ (the anudātta between g and ͫ, which tr2deva reads only as gͫ); the
                       # same letters and svaras, ꣳ॒ in both
FIX = []             # (page verse, wrong, right): see ../reconciliation.md

def item(id_, s, y, n, v):
    return {'id': id_, 'p': 0, 's': s, 'y': y, 'n': n, 'v': v}

def settled():
    B = json.load(open(RAW, encoding='utf-8'))
    assert B[0]['verse'] == '1' and len(B[0]['v']) == 10 and len(B[0]['t']) == 9 and B[0]['v'][9].startswith('ॐ शान्ति')
    C = copy.deepcopy(B); C[0]['v'] = C[0]['v'][:9]           # the śānti line the page gives no transliteration
    shlokam.compare(C, WITNESS)
    L = {b['verse']: '\n'.join(b['v']) for b in B}
    for verse, a, b in FIX:
        assert L[verse].count(a) == 1, (verse, a, L[verse])
        L[verse] = L[verse].replace(a, b)
    return {k: [shlokam.house(l) for l in t.split('\n')] for k, t in L.items()}

if __name__ == '__main__':
    L = settled()
    assert list(L) == [str(k) for k in range(1, 8)]
    I = [item('m01', 'open', 'mantra', '1', L['1'][:9]),
         item('shanti.1', 'open', 'shanti', '', L['1'][9:])]
    I += [item('m%02d' % k, 'sukta', 'mantra', str(k), L[str(k)]) for k in range(2, 6)]
    I.append(item('gayatri', 'end', 'gayatri', '', L['6']))
    I.append(item('shanti.end', 'end', 'shanti', '', L['7']))
    topics = [{'id': 'm01', 'hi': 'मेधाके लिये प्रार्थना', 'en': 'A prayer for medha'},
              {'id': 'm02', 'hi': 'मेधादेवीका आवाहन', 'en': 'Calling Medha Devi'},
              {'id': 'gayatri', 'hi': 'हंस गायत्री और शान्ति', 'en': 'Hamsa Gayatri and shanti'}]
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Medhā Sūkta (Taittirīya Āraṇyaka 7.4 and 10.41–44), shlokam.org. Made by source/settle.py from the page',
        '(scriptures-data); do not edit here. Every correction and choice: reconciliation.md.'])
    print(len(I), 'items')
