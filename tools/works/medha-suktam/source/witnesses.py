"""Medhā Sūkta: the raw witness downloads → source/witness/<site>.txt (Devanagari runs for check.py).

Usage: python3 witnesses.py <dir>
<dir> holds the raw copies as stored in scriptures-data at
hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/medha-suktam/printouts/ (both sub-folders' files, side by side):
  medhasukta.txt                sanskritdocuments.org's मेधासूक्तम् (doc_veda/medhasukta.html), the text of its pre#content as
      served: the sūkta with svaras, then again without (निःस्वराः); the accented text is used. It has a second Gāyatrī
      (ॐ महादेव्यै च विद्महे …) before the Haṃsa Gāyatrī, which the page and the recording do not have (reconciliation.md).
  तैत्तिरीय-आरण्यकम्.wiki.txt     Sanskrit Wikisource's Taittirīya Āraṇyaka with svaras (raw wikitext): the opening mantra is its
      5.4.1 (TA 7.4, the Śikṣāvallī), the sūkta its 6.39–6.42 (the Mahānārāyaṇa), मयि मेधाम् its 7.42.3. Its private-use
      characters are read as tools/works/sukta_witness.py → PUA says.
  महानारायणोपनिषत्.wiki.txt       Sanskrit Wikisource's Mahānārāyaṇa Upaniṣad (Āndhra recension, unaccented): anuvākas 41–44.
      The page holds the text twice (a run, then line by line); the run is used.
Kept: the mantra text only; the sites' numbers and anuvāka titles are dropped.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
from sukta_witness import read_raw, between, write_witness

def write(name, runs): write_witness(os.path.join(HERE, 'witness', name), runs)

if __name__ == '__main__':
    d = sys.argv[1]
    sd = open(os.path.join(d, 'medhasukta.txt'), encoding='utf-8').read()
    sd = sd[:sd.index('निःस्वराः')]
    write('sanskritdocuments.txt', [
        ('m01', 'shanti.1', between(sd, 'ॐ यश्छन्द॑सामृष॒भो', 'शान्तिः॑ ॥')),
        ('m02', 'm05', between(sd, 'ॐ मे॒धादे॒वी', 'भ्राजो॑ दधातु ।')),
        ('gayatri', 'gayatri', between(sd, 'ॐ हं॒स॒', 'प्रचो॒दया᳚त् ।')),
        ('shanti.end', 'shanti.end', between(sd[sd.index('ॐ हं॒स॒'):], 'ॐ शान्तिः॒', 'शान्तिः॑ ॥'))])
    ta = read_raw(os.path.join(d, 'तैत्तिरीय-आरण्यकम्.wiki.txt'))
    s = ta[ta.index('मे॒धा दे॒वी जु॒षमा॑णा'):]          # the sūkta (its 6.39.1–6.42.1); an index line before it names its first words
    write('wikisource-ta.txt', [
        ('m01', 'm01', between(ta, 'यश्छन्द॑सामृष॒भो वि॒श्वरू॑पः ।', 'श्रु॒तं मे॑ गोपाय ।')),
        ('m02', 'm04', between(s, 'मे॒धा दे॒वी जु॒षमा॑णा', 'द्रवि॑णेन मेधे ।') + ' ' +
                       between(s, 'मे॒धां म॒ इन्द्रो॑', 'पुष्क॑रस्रजा ।') + ' ' +
                       between(s, 'अ॒फ्स॒रासु॑ च॒ या मे॒धा', 'सु॒रभि॑र्जुषताम् ।') + ' ' +
                       between(s, 'आ मां᳚ मे॒धा सु॒रभि॑र्वि॒श्वरू॑', 'जुषताम् ।')),
        ('m05', 'm05', between(ta, 'मयि॑ मे॒धां मयि॑ प्र॒जां मय्य॒ग्नि', 'भ्राजो॑ दधातु ।'))])
    mn = read_raw(os.path.join(d, 'महानारायणोपनिषत्.wiki.txt'))
    run = mn[:mn.index('\n2\n')] if '\n2\n' in mn else mn
    write('wikisource-mnu.txt', [
        ('m02', 'm05', between(run, 'मेधादेवी जुषमाणा', 'द्रविणेन मेधे') + ' ' +
                       between(run, 'मेधां म इन्द्रो', 'जुषताꣳ स्वाहा') + ' ' +
                       between(run, 'आ मां मेधा सुरभि', 'जुषताम्') + ' ' +
                       between(run, 'मयि मेधां मयि प्रजां मय्यग्नि', 'भ्राजो दधातु'))])
