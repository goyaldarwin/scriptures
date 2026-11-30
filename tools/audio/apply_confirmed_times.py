"""Apply audio starts the owner confirmed in the app (☰ › More settings › Audio timing › Send to the library).

Usage:  python3 tools/audio/apply_confirmed_times.py <file with the GitHub issue body>
The body carries one JSON block: {"path": "<library path of the work>", "source": "<audio source id>",
"starts": {"<video id>": {"<item id>": seconds or [start, end]}}, "lines"?: {"<video id>": {"<item id>": [[line, start, end or null], …]}},
"publish"?: true}.
It merges the starts into tools/works/<work>/audio/<source>/confirmed.json (later sends win), the lines into confirmed-alignment-lines.json
(a verse's list replaces the one before), sets "status": "confirmed" on that
source's source.json when "publish" is true, and re-makes the source's timings with make_timings.py (first, for a recording timed by MMS, its to-hear.json and the count in its alignment.md)
(and those of works that take this recording: source.json "take"; times sent from a work that takes it go to it). It prints one
line per change and exits non-zero with a reason when the body is not valid, so the workflow can say so on the issue.
"""
import glob, json, os, re, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'settings')); from settings import AUDIO   # the numbers, by name (tools/settings/common.json)

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get('SCRIPTURES_REPO') or os.path.dirname(os.path.dirname(HERE))   # SCRIPTURES_REPO: a copy to work in (tests)
def fail(msg): print('ERROR: ' + msg); sys.exit(1)
body = open(sys.argv[1]).read()
m = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', body, re.S) or re.search(r'(\{.*\})', body, re.S)
if not m: fail('no JSON block in the issue')
try: doc = json.loads(m.group(1))
except Exception as e: fail('the JSON block does not parse: %s' % e)
path, sid, starts = doc.get('path'), doc.get('source'), doc.get('starts') or {}
src = None
for sj in glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'audio', '*', 'source.json')):
    meta = json.load(open(sj))
    if meta.get('work') == path and meta.get('id') == sid: src = os.path.dirname(sj); break
if not src: fail('no audio source %r for the work %r' % (sid, path))
if meta.get('take'):   # a recording another work's (the Japji Sahib's Sehaj Path Kirtan is the Granth's): the times go to that work's
    # recording, the same videos and verse ids, and come back to every work that takes it (below)
    path = json.load(open(os.path.join(REPO, 'tools', 'works', meta['take'], 'work.json')))['path']; src = os.path.join(REPO, 'tools', 'works', meta['take'], 'audio', sid)
    if not os.path.exists(os.path.join(src, 'source.json')): fail('%s takes its timings from %s, which has no recording %r' % (sid, meta['take'], sid))
    meta = json.load(open(os.path.join(src, 'source.json'))); print('applied to the recording of', path)
    if meta.get('take'): fail('%s takes its timings from a work that takes them too' % sid)
work = json.load(open(os.path.join(REPO, 'library', path, 'work.json'))); ids = {x['id'] for x in work['items']}
vids = {r['yt'] for r in json.load(open(os.path.join(src, 'recordings.json')))}
OP = os.path.join(src, 'confirmed.json'); own = json.load(open(OP)) if os.path.exists(OP) else {}
n = 0
for vid, items in starts.items():
    if vid not in vids: fail('video %r is not a recording of %s' % (vid, sid))
    for iid, sec in items.items():
        if iid not in ids: fail('unknown verse id %r' % iid)
        ok = (isinstance(sec, (int, float)) and sec >= 0) or (isinstance(sec, list) and len(sec) == 2 and all(isinstance(x, (int, float)) for x in sec) and 0 <= sec[0] < sec[1])
        if not ok: fail('bad time for %s: %r (seconds, or [start, end])' % (iid, sec))
        own.setdefault(vid, {})[iid] = [round(float(x), 2) for x in sec] if isinstance(sec, list) else round(float(sec), 2); n += 1; print('time', vid, iid, sec)
if own or os.path.exists(OP): json.dump(own, open(OP, 'w'), ensure_ascii=False, indent=1, sort_keys=True); open(OP, 'a').write('\n')   # a send of lines alone makes no confirmed.json
# "lines": {video: {verse: [[line, start, end or null], …]}}: every line the owner confirmed in that verse on that video
# (a verse of more than 5 lines); a verse's list replaces what confirmed-alignment-lines.json had for it there, [] removes it
lines = doc.get('lines') or {}
nv = {x['id']: len(x['v']) for x in work['items']}
OLP = os.path.join(src, 'confirmed-alignment-lines.json'); ownl = json.load(open(OLP)) if os.path.exists(OLP) else {}
nl = 0
for vid, items in lines.items():
    if vid not in vids: fail('video %r is not a recording of %s' % (vid, sid))
    for iid, occ in items.items():
        if iid not in ids: fail('unknown verse id %r' % iid)
        if not isinstance(occ, list): fail('bad lines for %s: %r' % (iid, occ))
        out_l = []
        for o in occ:
            ok = isinstance(o, list) and len(o) == 3 and isinstance(o[0], int) and 0 <= o[0] < nv[iid] and isinstance(o[1], (int, float)) and o[1] >= 0 and (o[2] is None or (isinstance(o[2], (int, float)) and o[2] > o[1]))
            if not ok: fail('bad line time for %s: %r ([line, start, end or null])' % (iid, o))
            out_l.append([o[0], round(float(o[1]), 2), None if o[2] is None else round(float(o[2]), 2)])
        out_l.sort(key=lambda o: o[1])
        if out_l: ownl.setdefault(vid, {})[iid] = out_l
        else: ownl.get(vid, {}).pop(iid, None)
        if vid in ownl and not ownl[vid]: del ownl[vid]
        nl += 1; print('lines', vid, iid, len(out_l))
if lines:
    if ownl: json.dump(ownl, open(OLP, 'w'), ensure_ascii=False, indent=1, sort_keys=True); open(OLP, 'a').write('\n')
    elif os.path.exists(OLP): os.remove(OLP)
if not n and not nl and not doc.get('publish'): fail('nothing to apply: no starts and no lines')
if doc.get('publish'):
    sp = os.path.join(src, 'source.json'); meta = json.load(open(sp))
    meta['status'] = 'confirmed'   # the owner has heard it through: what is left unmarked is right as it is (no to-hear list)
    meta.pop('status_reason', None)
    open(sp, 'w').write(json.dumps(meta, ensure_ascii=False) + '\n'); print('published', sid)
print('%d starts applied' % n + (', lines of %d verses' % nl if nl else ''))
# re-make the timings, and make sure nothing changed except the verses in this issue: the rest of the published work is
# never touched by a manual correction
meta = json.load(open(os.path.join(src, 'source.json'))); out = os.path.join(REPO, 'library', path, 'audio', meta['id'] + '.json')
old = json.load(open(out)) if os.path.exists(out) else {}; before = old.get('at', {})
# a recording timed by MMS lists to hear only verses the owner has not set: re-make its to-hear.json (and alignment.json) with
# its own lean (tools/site/regen_check.py fails if it is stale), and set the count in its alignment.md's "To hear" line
if os.path.exists(os.path.join(src, 'alignment.json')) and os.path.exists(os.path.join(src, 'alignment', 'windows.json')):
    cj = os.path.join(src, 'to-hear.json'); why = json.load(open(cj, encoding='utf-8')).get('why', '') if os.path.exists(cj) else ''
    lm = re.search(r'lean ([\d.]+) s', why)
    subprocess.run([sys.executable, os.path.join(HERE, 'alignment_merge.py'), src, '--lean', lm.group(1) if lm else f"{AUDIO['lean_s']:g}"], check=True)
    AM = os.path.join(src, 'alignment.md')
    if os.path.exists(AM):
        md = open(AM, encoding='utf-8').read(); left = len(json.load(open(cj, encoding='utf-8'))['ids'])
        md2 = re.sub(r'(verses the owner has not set\): )\d+\.', lambda m: m.group(1) + '%d.' % left, md)
        if md2 != md: open(AM, 'w', encoding='utf-8').write(md2)
subprocess.run([sys.executable, os.path.join(HERE, 'make_timings.py'), src], check=True)
wid = os.path.basename(os.path.dirname(os.path.dirname(src)))   # the work's folder: works that take this recording follow
for sj in sorted(glob.glob(os.path.join(REPO, 'tools', 'works', '*', 'audio', sid, 'source.json'))):
    if json.load(open(sj)).get('take') == wid: subprocess.run([sys.executable, os.path.join(HERE, 'make_timings.py'), os.path.dirname(sj)], check=True)
new = json.load(open(out)); after = new['at']
sent = {iid for items in starts.values() for iid in items}
# neighbours placed again around the owner's times (make_timings.py "moved"), now or before this send: a verse that an
# earlier send had moved goes back to its own start when the new times leave room for it, and that is not a stray change
refit = set(new.get('ordered', [])) | set(old.get('ordered', []))
moved = sorted(k for k in set(before) | set(after) if k not in sent and k not in refit and before.get(k) != after.get(k))
if moved: fail('other verses would change too (%d, e.g. %s); nothing was applied' % (len(moved), moved[:5]))
print('only the %d verses sent changed%s' % (len(sent), ', and %d neighbours placed around them' % len(refit) if refit else ''))
