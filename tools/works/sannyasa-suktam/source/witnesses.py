"""Saṃnyāsa Sūkta: the raw witness downloads → source/witness/<site>.txt (Devanagari runs for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw downloads as stored in scriptures-data at
hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/sannyasa-suktam/printouts/wikisource/:
  तैत्तिरीय-आरण्यकम्.wiki.txt   Sanskrit Wikisource's Taittirīya Āraṇyaka with svaras (raw wikitext): the four mantras close
      the passage न कर्म॑णा … म॒हेश्व॑रः of its Mahānārāyaṇa prapāṭhaka (TA 10.10.3). Its private-use characters are read as
      tools/works/sukta_witness.py → PUA says.
  महानारायणोपनिषत्.wiki.txt   Sanskrit Wikisource's Mahānārāyaṇa Upaniṣad (Āndhra recension, unaccented): anuvāka 12,
      verses 14–17. The page holds the text twice (a run, then line by line); the run is used.
Kept: the mantra text only; the sites' numbers are dropped. Also writes source/svara_raw.txt: the Āraṇyaka's run with its svaras.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import read_raw, between, write_witness, SVARA

def write(name, runs): write_witness(os.path.join(HERE, 'witness', name), runs)

if __name__ == '__main__':
    ta = read_raw(os.path.join(sys.argv[1], 'तैत्तिरीय-आरण्यकम्.wiki.txt'))
    acc = between(ta, 'न कर्म॑णा न प्र॒जया॒', 'म॒हेश्व॑रः ।')
    # with its svaras: the source of our text's svaras (svara_raw.txt, read by tools/works/svara_overlay.py from settle.py;
    # reconciliation.md, "Svaras"); the witness itself is compared letter for letter
    open(os.path.join(HERE, 'svara_raw.txt'), 'w', encoding='utf-8').write(acc + '\n')
    write('wikisource-ta.txt', [('m01', 'm04', re.sub('[%s]' % SVARA, '', acc))])
    mn = read_raw(os.path.join(sys.argv[1], 'महानारायणोपनिषत्.wiki.txt'))
    run = mn[:mn.index('\n2\n')] if '\n2\n' in mn else mn
    write('wikisource-mnu.txt', [('m01', 'm04', between(run, 'न कर्मणा न प्रजया धनेन', 'स महेश्वरः'))])
