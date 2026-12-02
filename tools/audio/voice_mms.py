"""Where the voice stops and starts (tools/audio/METHOD.md, "The voice"): the stretches of a recording where MMS hears no
speech sound (a pause, a breath, music between verses), one recording at a time.

    ONLY=<video id> DATA_DIR=<clone of scriptures-data> STAGE=voice python3 tools/audio/voice_mms.py tools/works/<work>/audio/<source>
        → <source>/voice/<video id>.json   {"gaps": [[start, end, loudness], …], "frame": seconds, "min_gap": seconds, "done": seconds}

Runs in the `alignment` workflow with stage "voice". MMS (torchaudio MMS_FA, the aligner's own model) gives, every 20 ms,
how likely each letter is and how likely nothing is (the blank). Over speech or singing a letter comes through every few
frames; over silence and over music without a voice the blank holds. A frame is voiced where some letter is likelier than
the blank within `REACH` of it; a gap is a run of unvoiced frames of `MIN_GAP` or more, kept from the last letter before
it to the first letter after it, with its loudness: its mean power against the median power of the voiced rest of its
10-minute piece, in decibels (music between verses is near the voice, about 0; silence or a breath far under it). The whole recording is read in 10-minute pieces (each made into emissions in 30-s pieces
with 2 s of context each side, as the aligner does); a run cut short goes on from where it stopped. The audio is only read.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alignment_results import result_path
import numpy as np
SR = 16000
PIECE = 600      # seconds of audio read at a time
MIN_GAP = 0.3    # seconds: a shorter break is within a word or a line
REACH = 0.12     # seconds: a frame this near a letter is voiced (letters come every few frames in speech or singing)

def load(path, a, b):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-to', str(b), '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def letters_at(logp):
    """Each frame: whether some letter is likelier than the blank (log-probabilities, frames × labels, the blank first)."""
    return logp[:, 1:].max(axis=1) > logp[:, 0]

def gaps(letter, sec, start=0.0, min_gap=MIN_GAP, reach=REACH):
    """The gaps of a run of frames: [[from the last letter before, to the first letter after], …] where no letter comes for
    min_gap seconds or more. A gap at the very start or end of the run is open on that side (its edge is the run's edge)."""
    idx = np.flatnonzero(letter); out = []
    if not len(idx): return [[round(start, 2), round(start + len(letter) * sec, 2)]]
    edges = [(-1, idx[0])] + list(zip(idx[:-1], idx[1:])) + [(idx[-1], len(letter))]
    for a, b in edges:
        # a and b are letter frames (or the run's edges); the voice reaches `reach` past a letter on each side
        if (b - a) * sec - 2 * reach >= min_gap or ((a < 0 or b >= len(letter)) and (b - a) * sec >= min_gap):
            out.append([round(start + (a + 1) * sec, 2), round(start + b * sec, 2)])
    return out

def join(gs):
    """Gaps of consecutive pieces, a gap across a piece's edge made one (its loudness the mean of the two, by length)."""
    out = []
    for g in sorted(gs):
        if out and g[0] <= out[-1][1] + 0.02:
            o = out[-1]; la, lb = o[1] - o[0], g[1] - g[0]
            if len(o) > 2 and len(g) > 2 and la + lb > 0: o[2] = round((o[2] * la + g[2] * lb) / (la + lb), 1)
            o[1] = max(o[1], g[1])
        else: out.append(list(g))
    return out

def loudness(x, gs, start):
    """Each gap [start, end] of a piece (samples x from `start` seconds) with its mean power against the median power of
    the piece outside its gaps, in decibels."""
    def db(y): return 10 * np.log10(float(np.mean(y * y)) + 1e-10)
    outside = np.ones(len(x), bool)
    for a, b in gs: outside[int((a - start) * SR):int((b - start) * SR)] = False
    frames = [x[k:k + SR // 10] for k in range(0, len(x) - SR // 10, SR // 10) if outside[k:k + SR // 10].all()]
    ref = float(np.median([db(f) for f in frames])) if frames else db(x)
    return [[a, b, round(db(x[int((a - start) * SR):max(int((a - start) * SR) + 1, int((b - start) * SR))]) - ref, 1)] for a, b in gs]

def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())

def main(src):
    import torch, torchaudio
    vid = os.environ['ONLY']
    rec = [r for r in json.load(open(os.path.join(src, 'recordings.json'))) if r['yt'] == vid][0]
    audio = os.path.join(os.environ.get('DATA_DIR', '.'), rec['data'])
    out_p = result_path(src, vid); os.makedirs(os.path.dirname(out_p), exist_ok=True)
    res = json.load(open(out_p)) if os.path.exists(out_p) else {'gaps': [], 'done': 0.0}   # a run cut short goes on where it stopped
    if any(len(g) < 3 for g in res['gaps']): res = {'gaps': [], 'done': 0.0}   # made before gaps had their loudness: made again
    bundle = torchaudio.pipelines.MMS_FA
    model = bundle.get_model(with_star=False).eval()
    torch.set_num_threads(int(os.environ.get('THREADS', '4')))
    end = duration(audio); t_all = time.time(); sec = None
    while res['done'] < end - 0.05:
        a = res['done']; b = min(end, a + PIECE)
        x = torch.from_numpy(load(audio, a, b))[None]
        step, ctx, ems = 30 * SR, 2 * SR, []
        with torch.inference_mode():
            for s in range(0, x.shape[1], step):
                lo, hi = max(0, s - ctx), min(x.shape[1], s + step + ctx)
                e, _ = model(x[:, lo:hi])
                fr = e.shape[1] / (hi - lo)
                ems.append(e[:, int(round((s - lo) * fr)):int(round((min(s + step, x.shape[1]) - lo) * fr))])
        em = torch.cat(ems, 1)[0]
        sec = (x.shape[1] / SR) / em.shape[0]
        g = loudness(x[0].numpy(), gaps(letters_at(torch.log_softmax(em, -1).numpy()), sec, a), a)
        res['gaps'] = join(res['gaps'] + g); res['done'] = round(b, 2); res['frame'] = round(sec, 4); res['min_gap'] = MIN_GAP
        json.dump(res, open(out_p, 'w'), separators=(',', ':'))
        print(vid, f'{b / 60:.1f} of {end / 60:.1f} min;', round((time.time() - t_all) / 60, 1), 'min in all', flush=True)
    print(vid, len(res['gaps']), 'gaps', flush=True)

if __name__ == '__main__': main(os.path.abspath(sys.argv[1]))
