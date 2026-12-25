"""Readers keep bookmarks, notes, progress and saved places by work id and verse id, and audio times point at verse ids:
an id that disappears silently loses them. This check compares library/ with an earlier commit (the base of a pull
request, or the previous main) and fails when

  - a work on the shelf (library/index.json) is gone, unless library/removed.json lists it under `works`;
  - a verse id of a work is gone, unless the work's work.json maps it in `renamed` (old id → new id) or lists it in
    `removed` (a verse taken out on purpose; its id is never used again);
  - a partition of a work (a reading plan, a grouping) is gone, unless library/removed.json lists it under `partitions`
    ({work id: [partition ids]});
  - a shared link's number has gone or names something else: each work's register of link numbers,
    tools/works/<work>/links.json (tools/works/links.py), only grows; an entry keeps its place, a verse's following it
    only through work.json → renamed.
  - a word's numbered meaning says what another number of the word said: the marks of the verses
    (tools/works/<work>/senses.json) name a meaning by its number, so two meanings that change numbers would turn every
    mark on them into the other. Better wording, a new number and two joined into one pass (word_marks.py revise moves
    the marks, and library.py refuses a mark whose number is gone).

    python3 tools/site/history_check.py <git ref or commit>      (default: origin/main)
"""
import json, os, re, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools')); import jsonio

def git_json(ref, path):
    r = subprocess.run(['git', 'show', f'{ref}:{path}'], cwd=REPO, capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None

def works(shelf):
    for n in shelf:
        if 'work' in n: yield n
        else: yield from works(n.get('children', []))

def said(t): return {w for l in ('hi', 'en', 'pa') for w in re.findall(r'\w[\w\u0900-\u0A7F]*', str(t.get(l) or '').lower()) if len(w) > 1}
def moved(old, new):
    """The numbers of a word whose meaning is now worded as another of its numbers was, and no longer as its own."""
    O = {t['id']: said(t) for t in jsonio.senses(old)}; N = {t['id']: said(t) for t in jsonio.senses(new)}
    if len(N) == 1: return []   # joined into one meaning, which has no number and no marks
    return [i for i in O if i in N and O[i] and not O[i] & N[i] and any(N[i] & (O[j] - O[i]) for j in O if j != i)]

def main():
    ref = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else 'origin/main'
    old_idx = git_json(ref, 'library/index.json')
    if old_idx is None: print(f'history check: {ref} has no library/index.json; nothing to compare'); return
    new_idx = json.load(open(os.path.join(REPO, 'library', 'index.json'), encoding='utf-8'))
    old_w = {n['work']: n.get('path') for n in works(old_idx)}; new_w = {n['work']: n.get('path') for n in works(new_idx)}
    rp = os.path.join(REPO, 'library', 'removed.json'); retired = set(json.load(open(rp, encoding='utf-8')).get('works', {})) if os.path.exists(rp) else set()
    dropped = json.load(open(rp, encoding='utf-8')).get('partitions', {}) if os.path.exists(rp) else {}
    bad = [f'work {w} is gone from the shelf (list it in library/removed.json → works if that is meant)' for w in old_w if w not in new_w and w not in retired]
    n = 0
    for wid, path in old_w.items():
        if wid not in new_w: continue
        a = git_json(ref, f'library/{old_w[wid]}/work.json'); p = os.path.join(REPO, 'library', new_w[wid], 'work.json')
        if a is None or not os.path.exists(p): continue
        b = json.load(open(p, encoding='utf-8'))
        keep = {x['id'] for x in b['items']} | set(b.get('renamed') or {}) | set(b.get('removed') or [])
        lost = [x['id'] for x in a['items'] if x['id'] not in keep]; n += len(a['items'])
        if lost: bad.append(f"{wid}: {len(lost)} verse ids are gone, e.g. {lost[:5]} (map them in work.json → renamed, or list them in removed)")
        # a reader's chosen reading plan, and a writer's or a bani's reading he has open, are kept by the partition's id
        gone = sorted(q['id'] for q in a.get('partitions', []) if q['id'] not in {x['id'] for x in b.get('partitions', [])} and q['id'] not in (dropped.get(wid) or []))
        if gone: bad.append(f"{wid}: the partitions {gone} are gone (a reading plan or a grouping readers have chosen; list them in library/removed.json → partitions if that is meant)")
    for f in sorted(os.listdir(os.path.join(REPO, 'tools', 'glossary'))):   # the one dictionary of each language (docs/LIBRARY.md §5)
        a = git_json(ref, f'tools/glossary/{f}')
        if a is None: a = git_json(ref, f'library/glossary/{f}')   # a ref from before the dictionaries left library/
        if a is None: continue
        b = json.load(open(os.path.join(REPO, 'tools', 'glossary', f), encoding='utf-8'))
        off = [f'{k} {m}' for k, e in a.items() if k in b for m in [moved(e, b[k])] if m]
        if off: bad.append(f'tools/glossary/{f}: {len(off)} words have a number that now says what another number said, e.g. {off[:6]} (the marks name it: tools/meanings/briefs/word-marks-dictionary.md)')
    # the link numbers of shared links (tools/works/links.py): a published number keeps naming the same verse, section, part
    for wid in sorted(new_w):
        a = git_json(ref, f'tools/works/{wid}/links.json')
        if a is None: continue
        lp = os.path.join(REPO, 'tools', 'works', wid, 'links.json'); b = json.load(open(lp, encoding='utf-8')) if os.path.exists(lp) else {}
        w = json.load(open(os.path.join(REPO, 'library', new_w[wid], 'work.json'), encoding='utf-8')); ren = w.get('renamed') or {}
        def same(x, y):
            for _ in range(20):
                if x == y: return True
                if x not in ren: return False
                x = ren[x]
            return False
        for k in ('v', 's', 'p'):
            A, B = a.get(k) or [], b.get(k) or []
            if len(B) < len(A): bad.append(f'{wid}: links.json → {k} lost entries ({len(A)} → {len(B)}): a shared link would open the wrong place'); continue
            off = [n + 1 for n, (x, y) in enumerate(zip(A, B)) if not (x == y or (k == 'v' and same(x, y)))]
            if off: bad.append(f'{wid}: links.json → {k} numbers {off[:5]} now name another {"verse" if k == "v" else "section" if k == "s" else "part"} (a number is never moved or given again; a renamed verse needs work.json → renamed)')
    # the library-wide numbers (tools/works/links-global.json): every published run keeps its place, only the last may grow
    a = git_json(ref, 'tools/works/links-global.json')
    if a is not None:
        b = json.load(open(os.path.join(REPO, 'tools', 'works', 'links-global.json'), encoding='utf-8'))
        for k in ('v', 'p'):
            A, B = a.get(k) or [], b.get(k) or []
            ok = len(B) >= len(A) and all(x == y for x, y in zip(A[:-1], B)) and (not A or (B[len(A) - 1][:2] == A[-1][:2] and B[len(A) - 1][2] >= A[-1][2]))
            if not ok: bad.append(f'links-global.json → {k}: a published library-wide number would name another verse or part (runs are only added, and only the last one grows)')
        A, B = a.get('w') or [], b.get('w') or []
        if B[:len(A)] != A: bad.append('links-global.json → w: a published work number would name another work (works are only added)')
    if bad:
        print('FAIL: ids that readers\' bookmarks, notes, places and audio times point at would be lost:'); [print('  ' + b) for b in bad]; sys.exit(1)
    print(f'history check: every work, every partition and all {n} verse ids of {ref} are still here (or renamed / removed on purpose)')

if __name__ == '__main__': main()
