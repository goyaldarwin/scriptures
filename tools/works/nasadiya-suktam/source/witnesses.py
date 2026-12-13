"""Nāsadīya Sūkta: the raw witness download → source/witness/wikisource.txt (the Devanagari run for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw download as stored in scriptures-data at hinduism/veda/rigveda/samhita/nasadiya-suktam/printouts/wikisource/:
  ऋग्वेदः_सूक्तं_१०.१२९.excerpt.wiki.txt   an excerpt of Sanskrit Wikisource's Ṛgveda 10.129 (raw wikitext of
      https://sa.wikisource.org/wiki/ऋग्वेदः_सूक्तं_१०.१२९): the page's header and plain saṃhitā, and the accented ṛks its
      Sāyaṇa commentary gives (its .meta.json says how they were chosen). The accented ṛks are used, so the svaras are
      compared too.
Kept: the mantra text only; the site's numbers are dropped.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import write_witness

if __name__ == '__main__':
    t = open(os.path.join(sys.argv[1], 'ऋग्वेदः_सूक्तं_१०.१२९.excerpt.wiki.txt'), encoding='utf-8').read()
    # the accented saṃhitā lines: a svara, at most one daṇḍa (the pada-pāṭha has many), and not the commentary's prose
    acc = [l for l in t.split('\n') if re.search('[॒॑]', l) and l.count('।') <= 1 and len(l) < 120]
    assert len(acc) == 14, acc
    write_witness(os.path.join(HERE, 'witness', 'wikisource.txt'), [('m01', 'm07', ' '.join(acc))])
