"""Nārāyaṇa Upaniṣad: the raw witness copy → source/witness/sanskritdocuments.txt (Devanagari runs for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw copy as stored in scriptures-data at
hinduism/veda/yajurveda/krishna-yajurveda/upanishad/narayana-upanishad/printouts/sanskritdocuments/:
  nArAyaNopaniShat.txt   sanskritdocuments.org's नारायणोपनिषत् अथवा नारायण अथर्वशीर्ष (doc_upanishhat/nArAyaNopaniShat.html),
      the text of its pre#content as served (unaccented; encoded and proofread by Sunder Hattangadi). Its khaṇḍa headings
      and the notes it puts in brackets (एतदृग्वेदशिरोऽधीते …, a bhāṣya's reading), its "var" note, the heading
      विद्याऽध्ययनफलम् and the closing dhyāna śloka शान्ताकारं … are not the Upaniṣad's text and are left out.
Kept: the mantra text only.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import between, write_witness

if __name__ == '__main__':
    t = open(os.path.join(sys.argv[1], 'nArAyaNopaniShat.txt'), encoding='utf-8').read()
    t = re.sub(r'\([^)]*\)', ' ', t)                                     # headings and notes in brackets
    t = re.sub(r'var\s+ब्रह्मण्यो मधुसूदनओम्', ' ', t).replace('विद्याऽध्ययनफलम् ।', ' ')
    write_witness(os.path.join(HERE, 'witness', 'sanskritdocuments.txt'), [
        ('shanti.1', 'shanti.1', between(t, 'ॐ सह नाववतु', 'शान्तिः ॥')),
        ('k1', 'k3', between(t, 'ॐ अथ पुरुषो', 'य एवं वेद ॥')),                # the second khaṇḍa ends य एवं वेद । स विष्णुरेव …
        ('k4', 'phala', between(t, 'प्रत्यगानन्दं', 'इत्युपनिषत् ॥'))])
