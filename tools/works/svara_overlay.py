"""Svaras from an accented printout onto a settled text that has none, shared by the works whose text came without them
(the Taittirīya and Aitareya Upaniṣads, the Śrī Sūkta).

The settled text stays the source of truth for every letter: only the accent marks are taken from the printout, never a
letter. Both texts are reduced to their letters (Devanagari letters and signs, ꣳ; no spaces, daṇḍas, numbers or marks),
the two letter strings are aligned (difflib, the whole work at once), and each mark the printout writes after a letter
is written after the same letter of ours wherever the two agree. Where they do not (a different spelling, a word one of
them has and the other has not), no mark is taken in that stretch and the stretch is reported, so it can be read by eye
and recorded in the work's reconciliation.md. A verse of ours the printout leaves out keeps no marks.

Usage:
  python3 svara_overlay.py extract <printout.pdf> <out.txt>   the printout's text (pdftotext -raw, in reading order; its page headers, footers
                                                              and the site's document information left out)
  settle(items, raw path, fixes, expected) → items with marks  from a work's source/settle.py, before textfile.write
"""
import difflib, os, re, subprocess, sys

MARK = re.compile('[॑-॔᳐-᳹꣠-꣰]')     # udātta / svarita, anudātta, the other Vedic tone signs
LETTER = re.compile('[ऀ-ॐॕ-ॣ॰-ॿ꣱-ꣿ]')    # Devanagari letters and signs, ꣳ (not ।॥ or digits)

def extract(pdf, out, drop=()):
    """The printout's Devanagari lines, in order; a line that is a running header (the title, repeated on every page) or
    one of `drop` is left out, and so are lines with no Devanagari (the site's footers and document information)."""
    t = subprocess.run(['pdftotext', '-raw', pdf, '-'], capture_output=True, text=True, check=True).stdout
    lines = [l.strip() for l in t.split('\n')]
    heads = {l for l in lines if l and lines.count(l) > 3 and not MARK.search(l)}   # the page header
    keep = []
    for l in lines:
        if l in heads or l in drop: continue
        if LETTER.search(l): keep.append(l)
        elif MARK.search(l) and keep: keep[-1] += ''.join(MARK.findall(l))   # a mark pdftotext puts on a line of its own

    open(out, 'w', encoding='utf-8').write('\n'.join(keep) + '\n')
    return keep

def letters(text):
    """[(letter, marks written after it)] of a text."""
    out = []
    for ch in text:
        if LETTER.match(ch): out.append([ch, ''])
        elif MARK.match(ch) and out: out[-1][1] += ch
    return out

NASAL = 'ङञणनम'; STOP = re.compile('[\u0915-\u0939]')
def fold(chars):
    """[(key letter, [indices of the letters it stands for])]: a class nasal before a consonant (न्त) and ꣳ read as the
    anusvāra ं, as tools/text/standard.py's fold reads them, so a text that writes सन्दधामि and one that writes संदधामि agree."""
    out, k = [], 0
    while k < len(chars):
        c = chars[k]
        if c in NASAL and k + 2 < len(chars) and chars[k + 1] == '\u094d' and STOP.match(chars[k + 2]): out.append(('ं', [k, k + 1])); k += 2; continue
        out.append(('ं' if c == 'ꣳ' else c, [k])); k += 1
    return out

def apply(items, raw):
    """items: [{id, v: [lines]}]. The same items with the printout's marks; and the stretches where the two texts differ,
    [(id, ours, printout)], each as the words they fall in."""
    src = letters(open(raw, encoding='utf-8').read())
    ours = []   # (item index, line index, position in the line) of each of our letters
    for i, it in enumerate(items):
        for j, line in enumerate(it['v']):
            assert not MARK.search(line), (it['id'], 'already has svaras')
            ours += [(i, j, k) for k, ch in enumerate(line) if LETTER.match(ch)]
    A = fold([items[i]['v'][j][k] for i, j, k in ours]); B = fold([c for c, _ in src])
    a = ''.join(c for c, _ in A); b = ''.join(c for c, _ in B)
    put = {}    # (i, j, k) → marks
    diffs = []
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == 'equal':
            for x in range(a1 - a0):
                m = ''.join(src[y][1] for y in B[b0 + x][1])
                if not m: continue
                g = A[a0 + x][1]   # a class nasal's mark is written before it, on the vowel it follows (स॒न्त, as गं॒)
                at = ours[g[0] - 1 if len(g) > 1 and g[0] else g[-1]]; put[at] = put.get(at, '') + m
        elif a1 > a0:   # a stretch of ours the printout writes otherwise (a stretch of the printout alone is its own words)
            o0, o1 = A[a0][1][0], A[a1 - 1][1][-1] + 1; s0, s1 = (B[b0][1][0], B[b1 - 1][1][-1] + 1) if b1 > b0 else (B[min(b0, len(B) - 1)][1][0],) * 2
            diffs.append((items[ours[o0][0]]['id'], word(items, ours, o0, o1), ''.join(c + m for c, m in src[max(s0 - 6, 0):s1 + 6])))
    out = []
    for i, it in enumerate(items):
        v = []
        for j, line in enumerate(it['v']):
            # a mark before an anusvāra goes after it, as the printouts write it (गं॒, भजं᳚ति), when ours has ं for their न्
            v.append(re.sub('(%s+)ं' % MARK.pattern, r'ं\1', ''.join(ch + put.get((i, j, k), '') for k, ch in enumerate(line))))
        out.append(dict(it, v=v))
    return out, diffs

def settle(items, raw, fix=(), expected=()):
    """apply(), then the work's own fixes, [(id, as apply() leaves it, as it should be)], each a mark the printout gives
    that apply() could not place (its spelling differs there) or a repeated line given the marks the printout gives it
    once; each must occur exactly once in its verse. `expected` lists every stretch where the two texts differ,
    [(id, our words)], as recorded in the work's reconciliation.md: a new difference, or one no longer found, stops the
    script, so the record never drifts from the text."""
    out, diffs = apply(items, raw)
    got = [(i, w) for i, w, _ in diffs]
    new = [x for x in diffs if (x[0], x[1]) not in expected]; gone = [x for x in expected if x not in got]
    if new or gone:
        sys.exit('svara differences not in the record:\n' + '\n'.join('  %s  ours %s  printout %s' % x for x in new) +
                 ('\nrecorded but not found:\n' + '\n'.join('  %s  %s' % x for x in gone) if gone else ''))
    byid = {x['id']: x for x in out}
    for id_, a, b in fix:
        t = '\n'.join(byid[id_]['v']); assert t.count(a) == 1, (id_, a, t.count(a))
        byid[id_]['v'] = t.replace(a, b).split('\n')
    return out

def word(items, ours, a0, a1):
    """The words of ours a stretch of letters falls in."""
    i, j, k0 = ours[a0]; _, j1, k1 = ours[a1 - 1]
    line = items[i]['v'][j]
    if j1 != j: k1 = len(line) - 1
    s = line.rfind(' ', 0, k0) + 1; e = line.find(' ', k1); e = len(line) if e < 0 else e
    return line[s:e]

if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'extract':
        print(len(extract(sys.argv[2], sys.argv[3])), 'lines')
    else: sys.exit(__doc__)
