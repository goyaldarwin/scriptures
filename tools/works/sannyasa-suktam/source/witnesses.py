"""Saṃnyāsa Sūkta: the raw witness downloads → source/witness/<site>.txt (Devanagari runs for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw downloads as stored in scriptures-data at
hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/sannyasa-suktam/printouts/wikisource/:
  तैत्तिरीय-आरण्यकम्.wiki.txt   Sanskrit Wikisource's Taittirīya Āraṇyaka with svaras (raw wikitext): the four mantras close
      the passage न कर्म॑णा … म॒हेश्व॑रः of its Mahānārāyaṇa prapāṭhaka (TA 10.10.3). Its private-use characters are read as
      tools/works/sukta_witness.py → PUA says.
  महानारायणोपनिषत्.wiki.txt   Sanskrit Wikisource's Mahānārāyaṇa Upaniṣad (Āndhra recension, unaccented): anuvāka 12,
      verses 14–17. The page holds the text twice (a run, then line by line); the run is used.
Kept: the mantra text only; the sites' numbers are dropped.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import read_raw, between, write_witness, SVARA

def write(name, runs): write_witness(os.path.join(HERE, 'witness', name), runs)

if __name__ == '__main__':
    ta = read_raw(os.path.join(sys.argv[1], 'तैत्तिरीय-आरण्यकम्.wiki.txt'))
    # its svaras are dropped: our text has none (its base, the shlokam.org page, has none; reconciliation.md, "Svaras"),
    # so the Āraṇyaka is compared letter for letter only
    run = re.sub('[%s]' % SVARA, '', between(ta, 'न कर्म॑णा न प्र॒जया॒', 'म॒हेश्व॑रः ।'))
    write('wikisource-ta.txt', [('m01', 'm04', run)])
    mn = read_raw(os.path.join(sys.argv[1], 'महानारायणोपनिषत्.wiki.txt'))
    run = mn[:mn.index('\n2\n')] if '\n2\n' in mn else mn
    write('wikisource-mnu.txt', [('m01', 'm04', between(run, 'न कर्मणा न प्रजया धनेन', 'स महेश्वरः'))])
