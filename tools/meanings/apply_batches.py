"""Merge written and checked batches (tools/meanings/prepare.py → writer → reviewer → copy audit → accuracy check,
docs/HOW-TO.md) into a work's meaning files.

    python3 tools/meanings/apply_batches.py BATCH_DIR [--work manas] [--doubts docs/reviews/<work>-doubts.jsonl]
            [--steps review,audit,dict] [--langs hi,en]
            (--work: the work's id, its folder in tools/works; --steps: the checks every batch must have had;
             --langs: the languages of our meaning, hi,en by default; Sri Guru Granth Sahib: pa,en)

For every batch-NN.ids in BATCH_DIR: takes the writer's batch-NN.hi.json / .en.json / .topics.json, then applies, in
this order, the fixes of batch-NN.review.jsonl (the reviewer), batch-NN.audit.jsonl (the copy audit) and
batch-NN.dict.jsonl (the accuracy and dictionary check): lines with lang "hi", "en" or "topic" and a non-empty "fix";
a later step's fix wins. Footnotes (batch-NN.notes.json, as the writer's brief names it, {id: {"hi": [..], "en": [..]}}, and checkers' lines with lang
"note" whose fix is that object) replace the verse's footnotes in both languages; a batch with neither leaves the footnotes as they are. Each step named in --steps must have its file (empty when it found nothing). A meaning is a string or, line by line, a list with one piece per verse line; a fix with
"line" (0-based) replaces that one piece. Checks that each batch covers exactly its ids, both languages, no empty value and no
verse number. Writes into the work's folder, in its reading order:
  meanings/hi/scriptures.json, meanings/en/scriptures.json   our meanings (other entries and the settings are kept)
  summary/<lang>/scriptures.json                             the summaries, where the batch has batch-NN.summary.json
  topics.json                                                our topic titles {first verse id: {hi, en}}
Appends the writers' doubts (with the checkers' comments and doubts) to --doubts, and gathers every word-meaning issue
(writer's .words.jsonl and the checkers' "word" lines) into BATCH_DIR/words-to-settle.jsonl for the dictionary step.
"""
import argparse, glob, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio
NUM = re.compile(r'(?:।।|॥)\s*[०-९0-9]|\(\d+\)\s*$')

ABOUT_SUMMARY = 'What a whole shabad says, in one to three sentences of ours, apart from its meaning (docs/MEANINGS.md, "The summary"). Kept here; the app does not show it and the library does not carry it.'

def jl(p): return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()] if os.path.exists(p) else []

DEVA = re.compile(r'[ऀ-ॿ]')

def topic_fix(r):
    """A topic line's fix as {hi?, en?}: {"hi", "en"} (or that as a JSON string), "hi | en", or one title whose
    language is "line" ("hi"/"en") or its script. "remove": true gives None (the title goes)."""
    if r.get('remove'): return None
    fx = r['fix']
    if isinstance(fx, str) and fx.strip().startswith('{'): fx = json.loads(fx)
    if isinstance(fx, str):
        if ' | ' in fx:
            h, _, e = fx.partition(' | '); fx = {'hi': h, 'en': e}
        else:
            lang = r.get('line') if r.get('line') in ('hi', 'en') else ('hi' if DEVA.search(fx) else 'en')
            fx = {lang: fx}
    assert isinstance(fx, dict) and set(fx) <= {'hi', 'en'}, f"topic fix for {r['id']}: {r['fix']!r}"
    out = {k: v.strip() for k, v in fx.items() if v and v.strip()}
    assert all(bool(DEVA.search(v)) == (k == 'hi') for k, v in out.items()), f"topic fix for {r['id']} in the wrong script: {out}"
    return out

def dump_map(p, d):
    with open(p, 'w', encoding='utf-8') as f:
        f.write('{\n' + ',\n'.join(json.dumps(k, ensure_ascii=False) + ': ' + json.dumps(v, ensure_ascii=False) for k, v in d.items()) + '\n}\n')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dir'); ap.add_argument('--work', default='manas')
    ap.add_argument('--doubts')
    ap.add_argument('--steps', default='review,audit,dict')
    ap.add_argument('--langs', default='hi,en')
    a = ap.parse_args()
    steps = [s for s in a.steps.split(',') if s]
    LG = tuple(x for x in a.langs.split(',') if x)
    sys.path.insert(0, os.path.join(REPO, 'tools', 'meanings')); import sanskrit_dict
    if sanskrit_dict.missing():   # the batches must have been written and checked with Monier-Williams and Apte (style.md §10)
        raise SystemExit('The Sanskrit dictionaries are not downloaded: run python3 tools/meanings/sanskrit_dict.py fetch, and make sure the batches were written and reviewed with them')
    folder = os.path.join(REPO, 'tools', 'works', a.work)
    path = json.load(open(os.path.join(folder, 'work.json'), encoding='utf-8'))['path']
    W = json.load(open(os.path.join(REPO, 'library', path, 'work.json'), encoding='utf-8'))
    order = [x['id'] for x in W['items']]
    mine = lambda lg: os.path.join(folder, 'meanings', lg, 'scriptures.json')
    F = {lg: json.load(open(mine(lg), encoding='utf-8')) for lg in LG}
    D = {lg: F[lg].setdefault('m', {}) for lg in LG}
    spath = lambda lg: os.path.join(folder, 'summary', lg, 'scriptures.json')
    SM = {lg: json.load(open(spath(lg), encoding='utf-8')) if os.path.exists(spath(lg)) else {'about': ABOUT_SUMMARY, 'm': {}} for lg in LG}
    tp = os.path.join(folder, 'topics.json')
    T = json.load(open(tp, encoding='utf-8')) if os.path.exists(tp) else {}
    doubts, words, fixed = [], [], {**{lg: 0 for lg in LG}, 'topic': 0}
    for idf in sorted(glob.glob(os.path.join(a.dir, 'batch-*.ids'))):
        b = idf[:-4]; ids = [l.strip() for l in open(idf) if l.strip()]
        M = {lg: json.load(open(f'{b}.{lg}.json', encoding='utf-8')) for lg in LG}
        top = json.load(open(f'{b}.topics.json', encoding='utf-8')) if os.path.exists(f'{b}.topics.json') else {}
        nf = next((f for f in (f'{b}.notes.json', f'{b}.footnotes.json') if os.path.exists(f)), None)
        notes = json.load(open(nf, encoding='utf-8')) if nf else {}   # {id: {pa|hi: [..], en: [..]}}
        has_summ = os.path.exists(f'{b}.summary.json'); summ = json.load(open(f'{b}.summary.json', encoding='utf-8')) if has_summ else {}
        for s in steps:
            assert os.path.exists(f'{b}.{s}.jsonl'), f'{b}: no {s} step yet ({b}.{s}.jsonl)'
        rev = [r for s in ('review', 'audit', 'dict') for r in jl(f'{b}.{s}.jsonl')]
        for r in rev:
            if r.get('lang') in LG and r.get('fix') is not None and not (isinstance(r['fix'], str) and not r['fix'].strip()):
                assert r['id'] in M[r['lang']], f"{b}: review fix for unknown id {r['id']}"
                cur = M[r['lang']][r['id']]
                if isinstance(cur, list) and r.get('line') is not None:   # line by line: the fix is one line's piece
                    assert 0 <= int(r['line']) < len(cur), f"{b}: review fix for {r['id']} line {r['line']} out of range"
                    cur[int(r['line'])] = r['fix'].strip()
                elif isinstance(r['fix'], list): M[r['lang']][r['id']] = [x.strip() for x in r['fix']]
                else: M[r['lang']][r['id']] = r['fix'].strip()
                fixed[r['lang']] += 1
            elif r.get('lang') in LG: pass   # a comment with no fix
            elif r.get('lang') == 'topic' and r.get('fix'):
                fx = topic_fix(r)
                if fx is None:   # an empty fix with "remove": the title goes
                    top.pop(r['id'], None); fixed['topic'] += 1; continue
                top[r['id']] = {**top.get(r['id'], {}), **fx}; fixed['topic'] += 1
            elif r.get('lang') == 'note' and isinstance(r.get('fix'), dict):   # a verse's footnotes, both languages, whole
                assert r['id'] in ids, f"{b}: note fix for unknown id {r['id']}"
                notes[r['id']] = r['fix']; fixed['note'] = fixed.get('note', 0) + 1
            elif r.get('lang') == 'summary' and isinstance(r.get('fix'), dict):   # a shabad's summary, every language; empty to remove it
                assert r['id'] in ids, f"{b}: summary fix for unknown id {r['id']}"
                summ[r['id']] = r['fix']; fixed['summary'] = fixed.get('summary', 0) + 1
            elif r.get('lang') == 'word':
                words.append({'source': 'review', 'batch': os.path.basename(b), **r})
            elif r.get('lang') == 'doubt' and r.get('issue'):   # a doubt raised by a checker
                doubts.append({k: v for k, v in r.items() if k != 'lang'})
            elif r.get('lang') == 'doubt':
                doubts.append({'review': r.get('problem'), 'id': r.get('id'), 'reviewer_fix': r.get('fix')})
        for lg in LG:
            assert list(M[lg]) == ids, f'{b}.{lg}: ids differ from the batch'
            NL = {x['id']: len(x['v']) for x in W['items']}
            for i, t in M[lg].items():
                # a meaning is a string, or (line by line, owner 2026-10-23) one piece per verse line, "" where a line has none
                ps = t if isinstance(t, list) else [t]
                assert any(p and p.strip() for p in ps), f'{b}.{lg}: empty {i}'
                assert not isinstance(t, list) or len(t) == NL[i], f'{b}.{lg}: {i} has {len(t)} pieces for {NL[i]} verse lines'
                assert not any(NUM.search(p) for p in ps), f'{b}.{lg}: verse number in {i}'
            for i in ids:
                h, e = M[LG[0]].get(i), M[lg].get(i)
                if lg != LG[0] and isinstance(h, list) and isinstance(e, list):
                    assert [not p.strip() for p in h] == [not p.strip() for p in e], f'{b}: {i}: every language must cut at the same lines'
            D[lg].update(M[lg])
            N = F[lg].setdefault('footnotes', {})
            for i in ids if nf or fixed.get('note') else []:   # the batch's footnotes replace the verse's earlier ones; a verse with none has none
                fs = [x.strip() for x in ((notes.get(i) or {}).get(lg) or []) if x and x.strip()]
                assert not any(NUM.search(x) for x in fs), f'{b}.{lg}: verse number in a footnote of {i}'
                if fs: N[i] = fs
                else: N.pop(i, None)
            assert all(len({bool((notes.get(i) or {}).get(x)) for x in LG}) == 1 for i in ids), f'{b}: a footnote in one language only'
        T.update(top)
        for i in ids:   # the shabad's summary, every language, or none
            s = {lg: (summ.get(i) or {}).get(lg, '').strip() for lg in LG}
            assert len({bool(x) for x in s.values()}) == 1, f'{b}: the summary of {i} in one language only'
            for lg in LG:
                if has_summ and s[lg]: SM[lg].setdefault('m', {})[i] = s[lg]
                elif has_summ: SM[lg].get('m', {}).pop(i, None)
        doubts += [dict(d, batch=os.path.basename(b)) for d in jl(f'{b}.doubts.jsonl')]
        words += [{'source': 'writer', 'batch': os.path.basename(b), **w} for w in jl(f'{b}.words.jsonl')]
    for lg in LG:
        F[lg]['m'] = {i: D[lg][i] for i in order if i in D[lg]}
        if F[lg].get('footnotes'): F[lg]['footnotes'] = {i: F[lg]['footnotes'][i] for i in order if i in F[lg]['footnotes']}
        else: F[lg].pop('footnotes', None)
        jsonio.dump_meanings(mine(lg), F[lg])
    for lg in LG:
        if SM[lg].get('m'):
            SM[lg]['m'] = {i: SM[lg]['m'][i] for i in order if i in SM[lg]['m']}; os.makedirs(os.path.dirname(spath(lg)), exist_ok=True); jsonio.dump_meanings(spath(lg), SM[lg])
    T = {i: T[i] for i in order if i in T}
    if T or os.path.exists(tp): dump_map(tp, T)   # a work with no titles of ours gets no topics.json
    if a.doubts:
        with open(os.path.join(REPO, a.doubts), 'a', encoding='utf-8') as f:
            for d in doubts: f.write(json.dumps(d, ensure_ascii=False) + '\n')
    with open(os.path.join(a.dir, 'words-to-settle.jsonl'), 'w', encoding='utf-8') as f:
        for w in words: f.write(json.dumps(w, ensure_ascii=False) + '\n')
    print(f"{len(D[LG[0]])} verses in our meaning ({', '.join(LG)}); fixes applied {fixed}; {len(T)} topic titles; "
          f'{len(doubts)} doubts; {len(words)} word issues to settle')

if __name__ == '__main__':
    main()
