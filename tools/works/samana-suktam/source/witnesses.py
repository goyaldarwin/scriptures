"""Samāna Sūkta: the raw witness download → source/witness/wikisource.txt (the Devanagari run for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw download as stored in scriptures-data at hinduism/veda/rigveda/samhita/samana-suktam/printouts/wikisource/:
  ऋग्वेदः_सूक्तं_१०.१९१.wiki.txt   Sanskrit Wikisource's Ṛgveda 10.191 (raw wikitext of
      https://sa.wikisource.org/wiki/ऋग्वेदः_सूक्तं_१०.१९१): the plain saṃhitā in its <poem>, then Sāyaṇa's commentary,
      which gives each ṛk with svaras before its pada-pāṭha. The accented ṛks are used (a ṛk's two halves, the lines
      ending ॥ and a number), so the svaras are compared too.
Kept: the mantra text only; the site's numbers are dropped.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import write_witness

if __name__ == '__main__':
    t = open(os.path.join(sys.argv[1], 'ऋग्वेदः_सूक्तं_१०.१९१.wiki.txt'), encoding='utf-8').read()
    # the accented saṃhitā lines: a svara, at most one daṇḍa (the pada-pāṭha has many), and not the commentary's prose
    acc = [l for l in t.split('\n') if re.search('[॒॑]', l) and l.count('।') <= 1 and len(l) < 120]
    assert len(acc) == 8, acc
    write_witness(os.path.join(HERE, 'witness', 'wikisource.txt'), [('m01', 'm04', ' '.join(acc))])
