"""Nāsadīya Sūkta: source/nasadiya-suktam_raw.json (the sanskritdocuments.org page's ṛks) → ../text.txt (the settled
text: the seven ṛks of the Ṛgveda's sūkta 10.129, and the closing śānti the recording sings, taken from the Medhā Sūkta).

The Devanagari, with its svaras, is the page's own, line for line (the pluta ३ of आसी३त् as printed). The corrections
below (`FIX`), settled on the witness (source/check.py), are recorded in ../reconciliation.md. The library's
transliteration is made by the exporter (tools/text/standard.py).
Run: python3 settle.py   (then python3 tools/works/export.py nasadiya-suktam)
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..'))
import textfile

FIX = []    # (ṛk number, wrong, right)
CLOSING = ['@section end', '@topic शान्ति | Shanti', '[take medha-suktam shanti.end]']   # sung after the ṛks (the transcript)

if __name__ == '__main__':
    M = json.load(open(os.path.join(HERE, 'nasadiya-suktam_raw.json'), encoding='utf-8'))
    I = []
    for m in M:
        k = int(m['n']); v = '\n'.join(m['v'])
        for n, a, b in FIX:
            if n == k: assert v.count(a) == 1, (k, a); v = v.replace(a, b)
        v = re.sub(r'\s*॥\s*([०-९]+)\s*॥', r' ॥\1॥', v)
        I.append({'id': 'm%02d' % k, 'p': 0, 's': 'sukta', 'y': 'mantra', 'n': m['n'],
                  'v': [re.sub(r'\s+', ' ', l).strip() for l in v.split('\n')]})
    topics = [{'id': 'm01', 'hi': 'सृष्टिसे पहले', 'en': 'Before creation'},
              {'id': 'm04', 'hi': 'काम, सृष्टिका पहला बीज', 'en': 'Desire, the first seed'},
              {'id': 'm06', 'hi': 'कौन जानता है?', 'en': 'Who truly knows?'}]
    textfile.write(os.path.join(HERE, '..', 'text.txt'), I, topics, ['sukta'], 'sa', [
        'Nāsadīya Sūkta (Ṛgveda 10.129), sanskritdocuments.org. Made by source/settle.py from the page (scriptures-data);',
        'do not edit here. Every correction and choice: reconciliation.md.'])
    t = open(os.path.join(HERE, '..', 'text.txt'), encoding='utf-8').read().rstrip('\n').split('\n')
    open(os.path.join(HERE, '..', 'text.txt'), 'w', encoding='utf-8').write('\n'.join(t + CLOSING) + '\n')
    print(len(I), 'items and the closing')
