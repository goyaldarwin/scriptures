"""Exact verse starts and ends with Meta's MMS forced aligner (tools/audio/METHOD.md, steps 2–3), one recording at a time.

    ONLY=<video id> DATA_DIR=<clone of scriptures-data> python3 tools/audio/alignment_mms.py tools/works/<work>/audio/<source>
        → <source>/alignment/<video id>.json   {item id: [start, end, score], "_lines": {item id: [[line, start, end, score], …]}}
          (seconds in the recording; score 0–1; "_lines": each line of a verse of two lines or more, from the same alignment)

Runs in the `alignment` workflow (free in this public repository); needs ffmpeg and the CPU build of torch/torchaudio 2.8.
Reads the windows of alignment_windows.py. In each window MMS (torchaudio MMS_FA, weights from dl.fbaipublicfiles.com) is given the
verses' plain-letter text with a wildcard (*) between every two verses and at both ends, so a refrain, a pause or an
announcement that is not in the text falls into a wildcard. A verse's start is its first letter's, its end its last
letter's; its score is the mean score of its letters. Each of its lines is kept the same way (its first and last letters,
the mean of its letters), so a tall verse's page follows its lines by where they are sung, not by their length (the owner:
MMS found them and they were thrown away). Emissions are made in 30-s pieces with 2 s of context each side
(the model's attention grows with the square of the length). The raw starts are kept here; their lean against the
owner's confirmed starts is removed when they are merged (alignment_merge.py). The audio is only read.

A window that carries its verses' text ("items", a source timed line by line: alignment_windows.py) is searched line by line
instead (tools/audio/alignment_mms_repeat_search.py): every singing of every line, and the plain in-order alignment beside it; the file is
then {"verses": {item id: [start, end, score]}, "lines": {item id: [[line, start, end, score], …]} (every singing, in time
order), "inorder": {…} (each line once, in the text's order), "read": the letters MMS hears, "read_at": the same in
10-s stretches [[start, letters], …]}.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alignment_results import result_path
import numpy as np
SR = 16000

def load(path, a, b):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def by_line(res, w, em, sec, D, labels):
    """Every singing of every line of the window's verses (alignment_mms_repeat_search.py), as one text: the verses one after another."""
    import alignment_mms_repeat_search as LA
    res = res if 'verses' in res else {'verses': {}, 'lines': {}, 'inorder': {}, 'read': '', 'read_at': []}
    v, t, where = [], [], []
    for it in w['items']:
        for k, (a, b) in enumerate(zip(it['v'], it['t'])): v.append(a); t.append(b); where.append((it['id'], k))
    one = {'v': v, 't': t}
    # a piece of a long track (alignment_windows.py: "core"): free to open and end anywhere, no in-order alignment (the piece holds
    # only part of the song), and it answers only for the singings that start in its core (the pieces overlap)
    core = w.get('core')
    for key, inorder in (('lines', False),) + ((('inorder', True),) if not core else ()):
        for k, a, b, sc in LA.lines(em, sec, one, D, inorder, free=bool(core)):
            iid, kk = where[k]
            if core and not core[0] <= w['a'] + a < core[1]: continue
            res[key].setdefault(iid, []).append([kk, round(w['a'] + a, 2), round(w['a'] + b, 2), sc])
    for iid in res['lines']: res['lines'][iid].sort(key=lambda o: o[1])
    for iid, occ in res['lines'].items():
        if iid in w['keep']: res['verses'][iid] = [min(o[1] for o in occ), max(o[2] for o in occ), round(float(np.mean([o[3] for o in occ])), 3)]
    if core: res.setdefault('done', []).append(core)
    res['read'] += LA.read(em, labels)
    res['read_at'] += [[round(w['a'] + t, 1), c] for t, c in LA.read_at(em, labels, sec)]
    return res

def main(src):
    import torch, torchaudio
    vid = os.environ['ONLY']
    rec = [r for r in json.load(open(os.path.join(src, 'recordings.json'))) if r['yt'] == vid][0]
    audio = os.path.join(os.environ.get('DATA_DIR', '.'), rec['data'])
    wins = [w for w in json.load(open(os.path.join(src, 'alignment', 'windows.json'), encoding='utf-8')) if w['yt'] == vid]
    out_p = result_path(src, vid)
    # the words of each line of each verse, to give each line its own start and end (the verse's "rom" is its lines' words in order)
    from alignment_windows import rom
    meta = json.load(open(os.path.join(src, 'source.json')))
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    NW = {x['id']: [len(rom([t]).split()) for t in (x.get('t') or [])] for x in json.load(open(os.path.join(repo, 'library', meta['work'], 'work.json'), encoding='utf-8'))['items']}
    res = json.load(open(out_p)) if os.path.exists(out_p) else {}     # a run cut short goes on where it stopped
    bundle = torchaudio.pipelines.MMS_FA
    model = bundle.get_model(with_star=True).eval()
    D, aligner = bundle.get_dict(star='*'), bundle.get_aligner()
    torch.set_num_threads(int(os.environ.get('THREADS', '4')))
    t_all = time.time()
    for n, w in enumerate(wins):
        if w.get('core') and any(c[0] == w['core'][0] for c in res.get('done', [])): continue   # a piece already searched
        if not w.get('core') and all(k in res.get('verses', res) for k in w['keep']): continue
        t0 = time.time()
        x = torch.from_numpy(load(audio, w['a'], w['b']))[None]
        step, ctx, ems = 30 * SR, 2 * SR, []
        with torch.inference_mode():
            for s in range(0, x.shape[1], step):
                lo, hi = max(0, s - ctx), min(x.shape[1], s + step + ctx)
                e, _ = model(x[:, lo:hi])
                fr = e.shape[1] / (hi - lo)
                ems.append(e[:, int(round((s - lo) * fr)):int(round((min(s + step, x.shape[1]) - lo) * fr))])
        em = torch.cat(ems, 1); sec = (x.shape[1] / SR) / em.shape[1]
        if w.get('items'):
            res = by_line(res, w, em[0, :, :-1].numpy(), sec, D, bundle.get_labels(star=None))   # the star's column dropped
            json.dump(res, open(out_p, 'w'), ensure_ascii=False, separators=(',', ':'))   # every piece: a job cut short keeps them
            print(vid, f'window {n + 1}/{len(wins)}', round(time.time() - t0, 1), 's', flush=True)
            continue
        words, owner, lineof = ['*'], [None], [None]
        for k, l in enumerate(w['lines']):
            ws, nw = l['rom'].split(), NW.get(l['id'], [])
            ln = [j for j, c in enumerate(nw) for _ in range(c)] if sum(nw) == len(ws) else [None] * len(ws)   # line of each word
            for wd, j in zip(ws, ln): words.append(wd); owner.append(k); lineof.append(j)
            words.append('*'); owner.append(None); lineof.append(None)
        try: spans = aligner(em[0], [[D[c] for c in wd] for wd in words])
        except Exception as e:   # audio shorter than the text (a window cut at the recording's end): left to the transcript
            print(vid, 'window', n, 'not aligned:', e, flush=True); continue
        for k, l in enumerate(w['lines']):
            if l['id'] not in w['keep']: continue
            sp = [spans[j] for j in range(len(words)) if owner[j] == k]
            if not sp: continue
            res[l['id']] = [round(w['a'] + sp[0][0].start * sec, 2), round(w['a'] + sp[-1][-1].end * sec, 2), round(float(np.mean([t.score for s in sp for t in s])), 3)]
            lns = sorted({lineof[j] for j in range(len(words)) if owner[j] == k and lineof[j] is not None})
            if len(lns) > 1:
                res.setdefault('_lines', {})[l['id']] = [[q, round(w['a'] + sq[0][0].start * sec, 2), round(w['a'] + sq[-1][-1].end * sec, 2), round(float(np.mean([t.score for s in sq for t in s])), 3)]
                                                         for q in lns for sq in [[spans[j] for j in range(len(words)) if owner[j] == k and lineof[j] == q]]]
        if n % 10 == 0 or n == len(wins) - 1:
            json.dump(res, open(out_p, 'w'), ensure_ascii=False, separators=(',', ':'))
            print(vid, f'window {n + 1}/{len(wins)}', round(time.time() - t0, 1), 's;', round((time.time() - t_all) / 60, 1), 'min in all', flush=True)
    json.dump(res, open(out_p, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(vid, len([k for k in res.get('verses', res) if k != '_lines']), 'verses aligned', flush=True)

if __name__ == '__main__': main(os.path.abspath(sys.argv[1]))
