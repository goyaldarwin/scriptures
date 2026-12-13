"""Saṃnyāsa Sūkta: source/sannyasa-suktam_raw.json (the shlokam.org page's blocks) → ../text.txt (the settled text: the
four mantras न कर्मणा …, यो वेदादौ … of the Mahānārāyaṇa (the Taittirīya Āraṇyaka's tenth prapāṭhaka, its 10.3), as the
page divides them, and the closing śānti the recording sings, taken from the Medhā Sūkta).

The Devanagari is the page's own; the page has no svaras: they are the Taittirīya Āraṇyaka's (source/svara_raw.txt, made
by source/witnesses.py), laid on its letters by tools/works/svara_overlay.py (reconciliation.md, "Svaras"). Its
transliteration is a second witness: every line is compared with it (tools/works/shlokam.py). The corrections below
(`FIX`), settled on the witnesses (source/check.py), are recorded in ../reconciliation.md. The library's transliteration
is made by the exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py sannyasa-suktam)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import shlokam, textfile, svara_overlay

WITNESS = {('1', 1), ('3', 3)}   # lines where the page's transliteration divides the words before a vowel (amṛtatvam ānaśuḥ,
                                 # yad antas tad upāsitavyam) as its Devanagari joins them: the same letters
PAGE_TITLES = {}
FIX = [
    ('3', 'दहरं विपापं', 'दह्रं विपापं'),          # दह्रम्: the triṣṭubh needs 11 syllables (दहरम् gives 12); both witnesses दह्रं
    ('3', 'सग्म्स्थम्', 'सꣳस्थम्'),                 # सꣳस्थम्, "abiding in" (सम् + स्थ): the typed ग्ं broken into ग्म्; both witnesses
    ('3', 'तत्रापि दहरं गगनं विशोक', 'तत्रापि दह्रं गगनं विशोकम्'),   # दह्रम् (the metre, both witnesses); विशोक has lost its
                                                   # ending: विशोकम्, with गगनम् (the Mahānārāyaṇa; the Āraṇyaka विशोकस्)
]
# The svaras, from the Āraṇyaka (source/svara_raw.txt): ../reconciliation.md, "Svaras". SVARA_DIFF: every stretch where
# our text and the Āraṇyaka spell otherwise (the reciters join the words: नाक॒न्निहि॑त॒ङ्गुहा॑याव्विँ॒भ्राज॑ते), so no mark is
# taken there by the overlay; SVARA_FIX: the marks it gives there that fall on letters of ours all the same
SVARA_DIFF = [
    ('m01', 'गुहायां'), ('m01', 'तद्यतयो'),            # Āraṇyaka: गुहा॑याव्विँ॒भ्राज॑ते॒ यद्यत॑यो (यद्, our page तद्)
    ('m02', 'वेदान्तविज्ञानसुनिश्चितार्थाः'), ('m02', 'संन्यासयोगाद्यतयः'), ('m02', 'शुद्धसत्त्वाः'),   # ॒र्थास्सन्न्या॑ …यश्शुद्ध॒सत्वाः᳚
    ('m03', 'दह्रं'), ('m03', 'परवेश्मभूतं'), ('m03', 'गगनं'), ('m03', 'विशोकम्'),   # द॒ह्र॒व्विँ॒पा॒प्मं …भूत॒य्यँत् …ग॒गन॑व्विँशोक॒स्
    ('m04', 'यो'), ('m04', 'परः'),                     # Āraṇyaka: यद्वेदादौ; पर॑स्स
]
SVARA_FIX = [
    ('m01', 'विभ्राज॑ते॒', 'वि॒भ्राज॑ते॒'),             # व्विँ॒भ्राज॑ते: the mark of its वि
    ('m03', 'विपा॒पं', 'वि॒पा॒पं'),                   # व्विँ॒पा॒प्मं
    ('m04', 'पर॑ः', 'परः॑'),                           # पर॑स्स: the syllable रः is marked; a mark goes after its visarga (शान्तिः॑)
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
    I = svara_overlay.settle(I, os.path.join(HERE, 'svara_raw.txt'), SVARA_FIX, SVARA_DIFF)
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Saṃnyāsa Sūkta (Mahānārāyaṇa, Taittirīya Āraṇyaka 10.10.3), shlokam.org. Made by source/settle.py from the page',
        '(scriptures-data); do not edit here. Every correction and choice: reconciliation.md.'])
    t = open(os.path.join(HERE, '..', 'text.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    open(os.path.join(HERE, '..', 'text.txt'), 'w', encoding='utf-8').write('\n'.join(t + CLOSING) + '\n')
    print(len(I), 'items and the closing')
