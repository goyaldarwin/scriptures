"""Samāna Sūkta: source/samana-suktam_raw.json (the sanskritdocuments.org page's mantras) → ../text.txt (the settled
text: the four ṛks of the Ṛgveda's last sūkta, 10.191, and the closing śānti the recording sings, taken from the Medhā
Sūkta).

The Devanagari, with its svaras, is the page's own, line for line. Each ṛk ends with its own number (॥१॥ … ॥४॥) where the
page prints its Ṛgveda address (॥ १०.१९१.०१); the address is in the work's README and `by`. The corrections below (`FIX`),
settled on the witness (source/check.py), are recorded in ../reconciliation.md. The library's transliteration is made by
the exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py samana-suktam)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import textfile

FIX = []    # (mantra number, wrong, right)
CLOSING = ['@section end', '@topic शान्ति | Shanti', '[take medha-suktam shanti.end]']   # sung after the ṛks (the transcript)
DIGITS = '०१२३४५६७८९'

if __name__ == '__main__':
    M = json.load(open(os.path.join(HERE, 'samana-suktam_raw.json'), encoding='utf-8'))
    I = []
    for k, m in enumerate(M, 1):
        assert m['n'] == '१०.१९१.०' + DIGITS[k]
        v = '\n'.join(m['v'])
        assert v.endswith('॥ ' + m['n'])
        v = v[:-len(m['n'])].rstrip() + DIGITS[k] + '॥'
        for n, a, b in FIX:
            if n == k: assert v.count(a) == 1, (k, a); v = v.replace(a, b)
        I.append({'id': 'm%02d' % k, 'p': 0, 's': 'sukta', 'y': 'mantra', 'n': str(k),
                  'v': [re.sub(r'\s+', ' ', l).strip() for l in v.split('\n')]})
    topics = [{'id': 'm01', 'hi': 'अग्निका आवाहन', 'en': 'Calling Agni'},
              {'id': 'm02', 'hi': 'एक साथ चलो, एक मन हो', 'en': 'Walk together, be of one mind'}]
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Samāna Sūkta (Ṛgveda 10.191), sanskritdocuments.org. Made by source/settle.py from the page (scriptures-data);',
        'do not edit here. Every correction and choice: reconciliation.md.'])
    t = open(os.path.join(HERE, '..', 'text.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    open(os.path.join(HERE, '..', 'text.txt'), 'w', encoding='utf-8').write('\n'.join(t + CLOSING) + '\n')
    print(len(I), 'items and the closing')
