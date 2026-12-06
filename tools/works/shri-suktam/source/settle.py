"""Śrī Sūkta: source/sri-suktam_raw.json (the shlokam.org page's blocks) → ../text.txt (the settled text: the fifteen
ṛks of the sūkta (Ṛgveda khila 2.6), its phalaśruti, the verses in praise of Lakṣmī the page adds after them, and its
closing, numbered 1–37 as the page prints them, with the sections and our topic titles).

The Devanagari is the page's own; the page has no svaras. Its transliteration is a second witness: every line is
compared with it (tools/works/shlokam.py); here the two agree on every line. Then the page's titles are left out
(`PAGE_TITLES`) and the corrections below made (`FIX`), each recorded in ../reconciliation.md. The library's transliteration
is made by the exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py shri-suktam)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import shlokam, textfile

WITNESS = set()
# an editor's title on the page, not recited: our topics name these places
PAGE_TITLES = {'16': 'फलश्रुतिः', '17': 'स्तोत्रम्'}
FIX = [
    ('17', 'पद्म ऊरु पद्माक्षी', 'पद्म ऊरु पद्माक्षि'),     # the vocative, as पद्मदलायताक्षि (24)
    ('17', 'भजस्व पद्माक्षी', 'भजस्व पद्माक्षि'),
    ('22', 'मात्सर्य न', 'मात्सर्यं न'),                   # मात्सर्यम्, subject like क्रोधः and लोभः
    ('30', 'भजेहमाद्यां', 'भजेऽहमाद्यां'),                  # भजे + अहम्: the elided a's avagraha
    ('30', 'जगदीस्वरीं', 'जगदीश्वरीं'),                    # ईश्वरी
    ('35', 'महियते', 'महीयते'),                            # the verb महीयते
    # on the witnesses (Wikisource's two texts, GRETIL's khila 2.6: source/check.py)
    ('17', 'पद्मासम्भवे', 'पद्मसम्भवे'),                   # "lotus-born", as all three; पद्मा-, "born of Padmā", has no sense here
    ('22', 'श्रीसूक्तं जपेत्सदा', 'श्रीसूक्तं जपेत्'),        # सदा breaks the anuṣṭubh (ten syllables); the khila and Wikisource 1 lack it
    ('30', 'त्रिणेत्रां', 'त्रिनेत्रां'),                     # त्रिनेत्र, as all three: no ण in it
]

import svara_overlay
# The svaras, from the accented printout (scriptures-data: printouts/sanskritdocuments/; source/svara_raw.txt, made by
# tools/works/svara_overlay.py extract): ../reconciliation.md, "Svaras". SVARA_FIX: marks the printout gives that the
# overlay cannot place; SVARA_DIFF: every stretch where our text and the printout spell otherwise (no mark taken there).
SVARA_FIX = [
    # the refrain the text sings three times, the printout once: its marks on all three
    ('m31', 'दे॒वि॒ नारायणि नमोऽस्तु ते ॥\nनारायणि नमोऽस्तु ते ॥ ना॒', 'दे॒वि॒ ना॒राय॑णि न॒मोऽस्तु॑ ते ॥\nना॒राय॑णि न॒मोऽस्तु॑ ते ॥ ना॒'),
]
SVARA_DIFF = [
    ('m09', 'ईश्वरींग्'),   # printout: श्वरी॑ꣳसर्व॑भू
    ('m15', 'पूरुषानहम्'),   # printout: ्देयं॒पुरु॑षान॒ह
    ('m16', 'सूक्तं'),   # printout: न्व॑हम्श्रियः॑प॒
    ('m17', 'ऊरु'),   # printout: प॑द्मऊ॒रू॒प॒द्माक
    ('m17', 'पद्माक्षि'),   # printout: ्माक्षी॑पद्म॒सम
    ('m18', 'अश्वदायि'),   # printout: श्व॑दा॒यीगो॑दा॒यी॒
    ('m18', 'गोदायि'),   # printout: ीगो॑दा॒यी॒ध॒नदा॑यी
    ('m18', 'धनदायि'),   # printout: ी॒ध॒नदा॑यीम॒हाध॑ने
    ('m30', 'त्रिनेत्रां'),   # printout: ांत्रि॒णे॒त्रां॒
    ('m30', 'भजेऽहमाद्यां'),   # printout: रां॒भ॒जेहमाद्य
    ('m30', 'त्वाम्'),   # printout: ्वरींताम्स॒र्
    ('m31', 'नारायणि नमोऽस्तु ते ॥'),   # printout: केदे॒वि॒ना॒राय॑ण
    ('m34', 'धीमहि'),   # printout: ीच॑धीमहीतन्नो॑ल
]

def item(id_, s, y, n, v):
    return {'id': id_, 'p': 0, 's': s, 'y': y, 'n': n, 'v': v}

if __name__ == '__main__':
    L = shlokam.settled(os.path.join(HERE, 'sri-suktam_raw.json'), PAGE_TITLES, WITNESS, FIX)
    assert list(L) == [str(k) for k in range(1, 38)]
    I = []
    for k in range(1, 38):
        y = ('mantra' if k <= 15 else 'phalashruti' if k == 16 else 'gayatri' if k == 34 else 'uttara' if k == 37
             else 'shloka')
        s = 'sukta' if k <= 15 else 'phala' if k == 16 else 'stotra'
        I.append(item('m%02d' % k, s, y, str(k), L[str(k)]))
    topics = [{'id': 'm01', 'hi': 'लक्ष्मीका आवाहन', 'en': 'Calling Lakshmi to the home'},
              {'id': 'm16', 'hi': 'फलश्रुति', 'en': 'Phalashruti'},
              {'id': 'm17', 'hi': 'लक्ष्मीकी स्तुति', 'en': 'Verses in praise of Lakshmi'},
              {'id': 'm37', 'hi': 'समापन', 'en': 'Closing'}]
    I = svara_overlay.settle(I, os.path.join(HERE, 'svara_raw.txt'), SVARA_FIX, SVARA_DIFF)
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Śrī Sūkta (Ṛgveda khila 2.6) with its phalaśruti and the verses the page adds, shlokam.org. Made by',
        'source/settle.py from the page (scriptures-data); do not edit here. Every correction and choice: reconciliation.md.'])
    print(len(I), 'items')
