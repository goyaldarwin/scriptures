"""Saṃnyāsa Sūkta: source/sannyasa-suktam_raw.json (the shlokam.org page's blocks) → ../text.txt (the settled text: the
four mantras न कर्मणा …, यो वेदादौ … of the Mahānārāyaṇa (the Taittirīya Āraṇyaka's tenth prapāṭhaka, its 10.3), as the
page divides them, and the closing śānti the recording sings, taken from the Medhā Sūkta).

The Devanagari is the page's own; the page has no svaras, and the text keeps none (reconciliation.md, "Svaras"). Its
transliteration is a second witness: every line is compared with it (tools/works/shlokam.py). The corrections below
(`FIX`), settled on the witnesses (source/check.py), are recorded in ../reconciliation.md. The library's transliteration
is made by the exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py sannyasa-suktam)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import shlokam, textfile

WITNESS = {('1', 1), ('3', 3)}   # lines where the page's transliteration divides the words before a vowel (amṛtatvam ānaśuḥ,
                                 # yad antas tad upāsitavyam) as its Devanagari joins them: the same letters
PAGE_TITLES = {}
FIX = [
    ('3', 'दहरं विपापं', 'दह्रं विपापं'),          # दह्रम्: the triṣṭubh needs 11 syllables (दहरम् gives 12); both witnesses दह्रं
    ('3', 'सग्म्स्थम्', 'सꣳस्थम्'),                 # सꣳस्थम्, "abiding in" (सम् + स्थ): the typed ग्ं broken into ग्म्; both witnesses
    ('3', 'तत्रापि दहरं गगनं विशोक', 'तत्रापि दह्रं गगनं विशोकम्'),   # दह्रम् (the metre, both witnesses); विशोक has lost its
                                                   # ending: विशोकम्, with गगनम् (the Mahānārāyaṇa; the Āraṇyaka विशोकस्)
]
# the recording sings ॐ शान्तिः शान्तिः शान्तिः after the mantras (its transcript): taken from the Medhā Sūkta
CLOSING = ['@section end', '@topic शान्ति | Shanti', '[take medha-suktam shanti.end]']

def item(id_, n, v):
    return {'id': id_, 'p': 0, 's': 'sukta', 'y': 'mantra', 'n': n, 'v': v}

if __name__ == '__main__':
    L = shlokam.settled(os.path.join(HERE, 'sannyasa-suktam_raw.json'), PAGE_TITLES, WITNESS, FIX)
    assert list(L) == ['1', '2', '3', '4']
    I = [item('m%02d' % k, str(k), L[str(k)]) for k in range(1, 5)]
    topics = [{'id': 'm01', 'hi': 'त्यागसे अमृतत्व', 'en': 'Immortality through renunciation'},
              {'id': 'm03', 'hi': 'हृदय-कमलमें उपासना और प्रणव', 'en': 'Meditation in the lotus of the heart, and Om'}]
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Saṃnyāsa Sūkta (Mahānārāyaṇa, Taittirīya Āraṇyaka 10.10.3), shlokam.org. Made by source/settle.py from the page',
        '(scriptures-data); do not edit here. Every correction and choice: reconciliation.md.'])
    t = open(os.path.join(HERE, '..', 'text.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    open(os.path.join(HERE, '..', 'text.txt'), 'w', encoding='utf-8').write('\n'.join(t + CLOSING) + '\n')
    print(len(I), 'items and the closing')
