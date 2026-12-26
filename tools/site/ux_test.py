"""End-to-end test of navigation and the reading experience, at phone size, for every work on the shelf.

Usage:  python3 tools/site/ux_test.py [--shots DIR] [--shard K/N] [--works a,b] [--sample a,b]   (serves the repository root on a free port)
        python3 tools/site/check.py runs it as shards side by side, with every other check
        --works a,b runs only these works' per-work checks (python3 tools/site/check.py --works a,b)
Needs:  pip install playwright (Chromium; set CHROMIUM=/path/to/chrome if it is not found)

Each check prints PASS/FAIL with what it saw; the run fails if any check fails or the page logs a script error.
--shots saves a screenshot after each step, for a person to look at.
"""
import asyncio, functools, http.server, json, os, random, re, shutil, socketserver, subprocess, sys, tempfile, threading
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'site')); import split_fixture   # a work loaded by part (the Kaṭha, exported again with "load": "parts")
sys.path.insert(0, os.path.join(ROOT, 'tools', 'audio')); import ordering_forward_only as ORDER   # the order rule, shared with make_timings.py
from playwright.async_api import async_playwright

SHOTS = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None
# --shard K/N: the per-work checks (one work at a time, as a reader goes through it; most of the run) are shared among N
# processes run side by side: shard 0 runs every other check and none of them, shards 1 … N-1 a share of the works each
SHARD, NSHARD = (map(int, sys.argv[sys.argv.index('--shard') + 1].split('/')) if '--shard' in sys.argv else (0, 1))
# --works a,b: the per-work checks of these works only (a change to their data); the checks of the whole app are left out
ONLY = set(sys.argv[sys.argv.index('--works') + 1].split(',')) if '--works' in sys.argv else None
# --sample a,b: every check of the whole app, and the per-work checks of these works only (tools/site/check.py --quick)
SAMPLE = set(sys.argv[sys.argv.index('--sample') + 1].split(',')) if '--sample' in sys.argv else None
# the checks of the whole app (shard 0) take about as long as 15% of all the per-work checks (measured: 654 s against
# 1,350–1,580 s for each of three shards of the works), so shard 0 takes a share of the works too, after them
APP_SHARE = 0.15
def mine(works):
    """This shard's share of the works, balanced by size: the biggest first, each to the shard with the least so far (a
    work's checks take longer the more parts and verses it has: the Valmiki's alone are a shard's worth); shard 0 starts
    with the checks of the whole app as its load (APP_SHARE)."""
    if SAMPLE is not None: return [w for w in works if w[0]['work'] in SAMPLE]
    if ONLY is not None:
        works = [w for w in works if w[0]['work'] in ONLY]
        if NSHARD == 1: return works
    if NSHARD == 1: return works
    size = lambda w: 1 + os.path.getsize(os.path.join(ROOT, 'library', w[0]['path'], 'work.json')) / 2e6   # a work's checks: ~15 s, and more with its size (the Valmiki's 11 MB: as 6 small works)
    if ONLY is not None:   # --works: the app-wide checks are left out, so the works are shared among shards 1 … N-1 only
        if not SHARD: return []
        load, first = [0.0] * NSHARD, 1; load[0] = float('inf')
    else: load, first = [APP_SHARE * sum(size(w) for w in works)] + [0.0] * (NSHARD - 1), 0
    out = []
    for k in sorted(range(len(works)), key=lambda k: -size(works[k])):
        s = min(range(first, NSHARD), key=lambda j: load[j]); load[s] += size(works[k])
        if s == SHARD: out.append(k)
    return [works[k] for k in sorted(out)]
results = []

def YT_ERR(e):
    """An error thrown inside YouTube's own player scripts, not the app's (its stack names only YouTube's files)."""
    st = getattr(e, 'stack', '') or ''
    return ('youtube.com' in st or 'ytimg.com' in st) and '/app/app.js' not in st

def check(name, ok, seen=''):
    results.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{seen}]' if seen != '' else ''), flush=True)

def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=ROOT)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s

def leaves(nodes, trail=()):
    for n in nodes:
        if 'work' in n: yield n, trail
        else: yield from leaves(n['children'], trail + (n['id'],))

DUP_IDS = "(() => { const c = {}; for (const e of document.querySelectorAll('[id]')) c[e.id] = (c[e.id] || 0) + 1; return Object.keys(c).filter(k => c[k] > 1); })()"   # docs/PLAYBOOK.md §10: an element id is used once
async def main():
    srv = serve(); url = f'http://127.0.0.1:{srv.server_address[1]}/'
    shelf = json.load(open(os.path.join(ROOT, 'library', 'index.json')))
    async with async_playwright() as p:
        kw = {'executable_path': os.environ['CHROMIUM']} if os.environ.get('CHROMIUM') else {}
        b = await p.chromium.launch(**kw)
        ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
        pg = await ctx.new_page(); errs = []
        await pg.add_init_script('window.__SALUTE_MS = 0')   # the 1.5 s greeting is tested on its own
        pg.on('pageerror', lambda e: None if YT_ERR(e) else errs.append(str(e)))   # YouTube's own script errors (the real player on the CI runner) are not the app's
        n = 0
        async def shot(tag):
            nonlocal n
            if SHOTS: n += 1; os.makedirs(SHOTS, exist_ok=True); await pg.screenshot(path=os.path.join(SHOTS, f'{n:02d}-{tag}.png'))
        ev = pg.evaluate
        async def until(js, most=15000):
            """Wait for what the next step needs to see, never a fixed time: a slow runner only takes longer (and a check
            that follows still fails if it never comes); then a frame for the page to settle."""
            try: await pg.wait_for_function(js, timeout=most)
            except Exception: pass
            await pg.wait_for_timeout(60)
        # every check of one work, as a reader goes through it; with --shard K/N the works are shared among N processes (tools/site/check.py)
        async def per_work(leaf, trail):
            wid = leaf['work']; tag = wid
            # walk the shelf exactly as a reader would: tap down the path, as many levels at a time as a page shows
            await ev("libPath=[]; show('library')"); await pg.wait_for_timeout(200)
            path = await ev(f"(() => {{ let r = null; (function w(ns, at){{ ns.forEach(n => n.work === {json.dumps(leaf['work'])} ? r = at.concat(n.id) : w(n.children || [], at.concat(n.id))); }})(LIB, []); return r; }})()")   # its place in the library the reader sees
            k = 0; opened = False
            while k < len(path):
                row = await pg.query_selector(f'#libList [data-open-work="{wid}"]')   # the work's own row, where this page lists it
                if row:
                    await row.click(); await until(f"document.querySelector('#home').classList.contains('on') && W && W.id === {json.dumps(wid)} && !!document.querySelector('#orgList [data-open]')"); opened = True; break
                btn = None   # the deepest shelf (or the work) this page shows a button for: a title may stand for several levels
                for j in range(len(path), k, -1):
                    key = '/'.join(path[k:j]); btn = await pg.query_selector(f'#libList [data-node="{key}"]')
                    if btn: break
                if not btn: break
                await btn.click()
                if k + key.count('/') + 1 >= len(path): await until(f"document.querySelector('#home').classList.contains('on') && W && W.id === {json.dumps(wid)} && !!document.querySelector('#orgList [data-open]')")
                else: await pg.wait_for_timeout(300)
                k += key.count('/') + 1
                if k >= len(path): opened = True
            on_home = await ev("document.querySelector('#home').classList.contains('on') && W && W.id")
            check(f'{tag}: reached from the library by tapping its shelves', opened and on_home == wid, ' › '.join(path))
            if on_home != wid: await ev(f"openWork({json.dumps(wid)})"); await until("!!document.querySelector('#orgList [data-open]')")
            await shot(f'{tag}-home')
            title = await ev("document.querySelector('#hTitle').textContent")
            check(f'{tag}: home shows the title', title.strip() != '', title)
            single = await ev("PARTS.length === 1")
            seg_hidden = await ev("document.querySelector('#orgSeg').hidden")
            check(f'{tag}: plan switch only when there are plans or other views', seg_hidden == (await ev("PLANS.length === 0 && GROUPINGS.length === 0")))
            nrows = await ev("document.querySelectorAll('#orgList [data-open]').length")
            want = await ev("PARTS.length === 1 ? null : PARTS.length")
            check(f'{tag}: home lists {"its sections" if single else "its parts"}', nrows > 0 and (want is None or nrows == want), nrows)
            has_au = await ev("firstAu(0, IT.length - 1) != null")
            pa = await ev("!document.querySelector('#hPlayAll').hidden")
            check(f'{tag}: “play the complete work” only when there is audio', pa == has_au, f'audio={has_au}')
            # each plan shows the pages it names before its first day and after its last (pūrvāṅga / uttarāṅga)
            for pid in await ev("PLANS.map(p => p.id)"):
                await ev(f"WS().org = {json.dumps(pid)}; renderHome()"); await pg.wait_for_timeout(200)
                got = await ev("[...document.querySelectorAll('#orgList [data-page]')].map(b => b.dataset.page)")
                want_pg = await ev(f"(PLAN[{json.dumps(pid)}].before || []).concat(PLAN[{json.dumps(pid)}].after || [])")
                first = await ev("(document.querySelector('#orgList .it') || {}).dataset ? document.querySelector('#orgList .it').dataset.page || 'day' : ''")
                check(f'{tag}: plan {pid} lists its before/after pages in place', got == want_pg and (first == (want_pg[0] if (await ev(f"(PLAN[{json.dumps(pid)}].before || []).length")) else 'day')), f'{got} first={first}')
                # each day is named by the plan's own word (विश्राम / Vishram, दिन / Day), and a day read as one part whole says the part once
                days = await ev(f"[...document.querySelectorAll('#orgList [data-mark]')].map(b => b.closest('li').querySelector('.ti').textContent)")
                unit = await ev(f"TT(PLAN[{json.dumps(pid)}].unit)")
                twice = await ev("[...document.querySelectorAll('#orgList .ds')].map(d => d.innerHTML.split('<br>')).flat().filter(l => { const m = /^(.+?): (.+)$/.exec(l); return m && m[1] === m[2]; })")
                check(f'{tag}: plan {pid} names each day “{unit} N” and never a part twice', len(days) == await ev(f"PLAN[{json.dumps(pid)}].n") and all(unit in d for d in days) and not twice, f'{days[:2]} {twice[:2]}')
            # a plan's page that is a work of its own (the Mānas's āratī: vidhi.open) opens that work's reading, with its recording; ‹ comes back
            opens = await ev("Object.entries((W.vidhi || {}).open || {})")
            if opens:
                me, pid = await ev("W.id"), await ev("PLANS.find(p => (p.after || []).concat(p.before || []).length).id")
                for pgk, wk in opens:
                    await ev(f"WS().org = {json.dumps(pid)}; renderHome()"); await pg.wait_for_timeout(200)
                    await pg.click(f'#orgList [data-page="{pgk}"]', timeout=3000); await pg.wait_for_timeout(2500)
                    op = await ev("[W.id, CURVIEW, document.querySelectorAll('#pages .verse').length, document.querySelectorAll('#pages .vplay').length]")
                    await pg.click('#rBack', timeout=3000); await pg.wait_for_timeout(2500)
                    op.append(await ev("[W.id, CURVIEW, homeOrg()]"))
                    check(f'{tag}: the plan\'s {pgk} page opens the work {wk} with ▶ on its verses, and ‹ returns to the plan', op[:2] == [wk, 'reader'] and op[2] > 0 and op[3] == op[2] and op[4] == [me, 'home', pid], op)
                    # its row has ▶ with its time, as a day has; the end of the last day offers it as the next button, with its time, and ‹ comes back to that day
                    await ev(f"WS().org = {json.dumps(pid)}; renderHome()"); await pg.wait_for_timeout(1200)
                    row = await ev(f"[!!document.querySelector('#orgList [data-ppg=\"{pgk}\"]'), (document.querySelector('#orgList [data-pdur=\"{pgk}\"]') || {{}}).textContent]")
                    await ev(f"openReader({json.dumps(pid)}, PLAN[{json.dumps(pid)}].ends[PLAN[{json.dumps(pid)}].n - 1])"); await pg.wait_for_timeout(1500)
                    await pg.locator(f'#endB [data-after="{pgk}"]').scroll_into_view_if_needed(timeout=3000); await pg.wait_for_timeout(300)
                    end = await ev(f"(document.querySelector('#endB [data-pdur=\"{pgk}\"]') || {{}}).textContent")
                    await pg.click(f'#endB [data-after="{pgk}"]', timeout=3000); await pg.wait_for_timeout(2500)
                    went = await ev("[W.id, CURVIEW]"); await pg.click('#rBack', timeout=3000); await pg.wait_for_timeout(2500)
                    went.append(await ev("[W.id, CURVIEW, R.org]"))
                    check(f'{tag}: the plan\'s {pgk} row has ▶ with its time, and the end of the last day opens it as the next button; ‹ returns to that day',
                          row[0] and bool(re.search(r'\d', row[1] or '')) and (end or '').startswith('▶ ') and went[:2] == [wk, 'reader'] and went[2] == [me, 'reader', pid], [row, end, went])
            if await ev("PLANS.length"): await ev("WS().org = 'k'; renderHome()"); await pg.wait_for_timeout(200)
            # timing review: drafts only with ☰ › More settings › Audio timing on; a start and an end confirmed take effect at once
            drafts = await ev("(W.sources.au || []).filter(s => s.status === 'draft').map(s => s.id)")
            if drafts:
                check(f'{tag}: a draft recording is not played to readers', (await ev("SRC.au ? SRC.au.meta.id : null")) not in drafts)
            await ev("S.timing.on = true; applyTiming()"); await ev("loadSources()"); await pg.wait_for_timeout(600)
            if await ev("!!SRC.au && !!(AUT[0] || []).length"):   # a draft not yet timed (still being transcribed) has no verse to set
                # a verse after the recording's last timed one, with no time of its own (a closing śānti the transcript missed): its
                # first start can be set, and the recording's first verse, set by you, is not taken for the one after it (the owner)
                un = await ev("(() => { const a = AUT[0], m = Math.max(...a.map(x => x[0])); for (let q = m + 1; q < IT.length; q++) if (!SRC.au.at[IT[q].id]) return [q, a.find(x => x[0] === m)[1], SRC.au.tracks[0].dur]; return null; })()")
                if un and un[2] - un[1] > 4:
                    q, ls, du = un
                    got = await ev(f"(() => {{ PL.on = true; PL.t = 0; ytOK = true; const f = AUT[0][0]; setTime(f[0], 1, f[1] + 0.2); const r = setTime({q}, 1, {(ls + du) / 2}); PL.on = false; ytOK = false; return [r !== false, !!SRC.au.at[IT[{q}].id]]; }})()")
                    check(f'{tag}: a verse after the last timed one, with no time yet, takes its first start', got == [True, True], got)
                    await ev(f"delete S.timing.fix[tkey()][IT[{q}].id]; delete S.timing.fix[tkey()][IT[AUT[0][0][0]].id]; save(); loadSources()"); await pg.wait_for_timeout(600)
                j = await ev("AUT[0][1] ? AUT[0][1][0] : AUT[0][0][0]")
                await ev(f"setTime({j}, 1, AUT[0].find(x => x[0] === {j})[1] + 0.5); setTime({j}, 2, AUT[0].find(x => x[0] === {j})[1] + 3)")
                ent = await ev(f"AUT[0].find(x => x[0] === {j})")
                check(f'{tag}: a start and an end confirmed apply at once', ent[2] is not None and abs(ent[2] - ent[1] - 3) < 0.05, ent)
                await ev(f"openReader('k', {j})"); await pg.wait_for_timeout(800)
                check(f'{tag}: every verse shows its own timing buttons', await ev("document.querySelectorAll('#rBody .verse .tmark [data-a=tstart]').length") == await ev("document.querySelectorAll('#rBody .verse').length"))
                await ev("show('home')"); await pg.wait_for_timeout(300)
                # an end set past the next verse's start moves that verse to begin where this one ends
                k2 = await ev(f"AUT[0].findIndex(x => x[0] === {j})")
                if await ev(f"AUT[0].length > {k2} + 2"):
                    nx = await ev(f"AUT[0][{k2} + 1][0]"); nxs = await ev(f"AUT[0][{k2} + 1][1]")
                    await ev(f"S.timing.flags[tkey()] = Object.assign(S.timing.flags[tkey()] || {{}}, {{[IT[{nx}].id]: 1}}); syncFlags()")
                    await ev(f"setTime({j}, 1, AUT[0][{k2}][1]); setTime({j}, 2, {nxs} + 2)")
                    got = await ev(f"SRC.au.at[IT[{nx}].id][1]")
                    check(f'{tag}: the next verse starts where an end confirmed says this one ends', abs(got - (nxs + 2)) < 0.11, [nxs, got])
                    nxm = await ev(f"[!!flagsNow()[IT[{nx}].id], markBar({nx}).includes(playLabel({j}))]")
                    check(f'{tag}: the verse an end gave its start loses its ⚑ and says whose end it came from', nxm == [False, True], nxm)
                # the lighting rule: a verse is lit from its start until the next verse's start; an end between the two does not move the light; the bar moves
                a0 = await ev("AUT[0][1] ? AUT[0][1] : AUT[0][0]")
                if await ev("AUT[0].length > 3"):
                    v1, s1 = await ev("[AUT[0][1][0], AUT[0][1][1]]"); v2 = await ev("AUT[0][2][0]"); s2 = await ev("AUT[0][2][1]")
                    if s2 - s1 > 2:
                        await ev(f"PL.on = true; PL.t = 0; PL.end = null; ytOK = true; ytInfo.t = {s1} + 1; setTime({v1}, 2, {s1} + 0.5); setTime({v2}, 1, {s2})")   # the end gives v2 its start; put v2 back at its own, later start
                        check(f'{tag}: after an end is set, the verse stays lit until the next verse starts', await ev("PL.cur") == v1, [await ev("PL.cur"), v1])
                        check(f'{tag}: the progress bar moves while playing', (await ev("document.querySelector('#pProg').style.width")) not in ('', '0%'))
                        await ev("S.timing.on = false; PL.cur = -1; tick()")
                        check(f'{tag}: outside review mode too, a verse whose end has passed stays lit until the next verse starts', await ev("PL.cur") == v1, [await ev("PL.cur"), v1])
                        await ev(f"ytInfo.t = {s1} + 0.2; PL.cur = -1; tick()")
                        check(f'{tag}: outside review mode, before the end the verse itself is lit', await ev("PL.cur") == v1, [await ev("PL.cur"), v1])
                        # playing begun from the work's page (the reader not yet open): the reader opened on the verse lights it at once (the owner)
                        await ev(f"openReader('k', {v1})"); await pg.wait_for_timeout(300)
                        check(f'{tag}: the reader opened while a verse plays lights that verse at once', await ev(f"document.getElementById('v{v1}').classList.contains('now')"), await ev(f"document.getElementById('v{v1}').className"))
                        await ev("show('home')"); await pg.wait_for_timeout(200)
                        await ev("S.timing.on = true; PL.on = false; ytOK = false")
                # only the owner's own act confirms a start (✓ Confirm, or setting a time): playing a start and moving on to the next verse confirms nothing
                if await ev("AUT[0].length > 6"):
                    va, sa = await ev("[AUT[0][4][0], AUT[0][4][1]]"); vb, sb = await ev("[AUT[0][5][0], AUT[0][5][1]]")
                    if sb - sa > 3 and not await ev(f"!!ownAt(IT[{va}].id)"):
                        await ev("S.timing.on = true; PL.on = true; PL.t = 0; PL.end = null; PL.snip = null; ytOK = true; PL.cur = -1; " + ' '.join(f'ytInfo.t = {x}; tick();' for x in (sa + 0.4, sa + 1.2, sa + 1.9, sb + 0.4)) + " PL.on = false; ytOK = false")
                        check(f'{tag}: a start played for a second, then the next verse: not confirmed (only ✓ Confirm or a set time confirms)', not await ev(f"!!ownAt(IT[{va}].id)"))
                # guessed starts after a verse you place later than guessed move with it (in order, after its end)
                g = await ev("""(() => { const a = AUT[0]; for (let k = 0; k + 3 < a.length; k++){ const ids = [0,1,2,3].map(d => IT[a[k + d][0]].id); if (ids.every(x => SRC.au.filledSet.has(x))) return k; } return -1; })()""")
                if g >= 0:
                    await ev("S.timing.fix[tkey()] = {}; save(); buildAudio()")
                    vi, s0, s2 = await ev(f"[AUT[0][{g}][0], AUT[0][{g}][1], AUT[0][{g} + 2][1]]")
                    await ev(f"setTime({vi}, 1, {s0}); setTime({vi}, 2, {s2} + 5)")
                    nxt = await ev(f"[1, 2, 3].map(d => AUT[0][{g} + d][1])")
                    check(f'{tag}: guessed starts after your end follow it, in order', nxt[0] >= s2 + 5 - 0.05 and nxt[0] < nxt[1] < nxt[2], [s2 + 5, nxt])
                    # the light follows a predicted start too: it moves on from the verse you marked when the next one's guessed start comes
                    await ev("S.timing.fix[tkey()] = {}; save(); buildAudio()")
                    va, sa = await ev(f"[AUT[0][{g}][0], AUT[0][{g}][1]]"); vb, sb = await ev(f"[AUT[0][{g} + 1][0], AUT[0][{g} + 1][1]]")
                    await ev(f"PL.on = true; PL.t = 0; PL.end = null; ytOK = true; ytInfo.t = {sa} + 0.2; setTime({va}, 1, {sa})")
                    await ev(f"ytInfo.t = {sb} + 1; tick()")
                    held = await ev("PL.cur")
                    await ev(f"setTime({vb}, 1, {sb} + 0.8)")
                    check(f'{tag}: the light moves to the next verse at its predicted start, and marking it keeps it there', held == vb and await ev("PL.cur") == vb, [held, va, await ev("PL.cur"), vb])
                    await ev("PL.on = false; ytOK = false")
                    await ev("delete S.timing.fix[tkey()]; save(); buildAudio()")
                # a helper's file: saved from the marks, opened by the owner as marks "from <helper>" that are not sent until checked
                await ev("S.timing.fix[tkey()] = {}; S.timing.from = {}; save(); buildAudio()")
                await ev(f"(() => {{ const x = AUT[0].find(x => x[0] === {j}); setTime({j}, 1, x[1] + (x[2] != null ? Math.min(0.7, (x[2] - x[1]) / 2) : 0.7)); }})()")   # moved, but still before an end confirmed
                doc = await ev("timingDoc('Asha')")
                await ev("delete S.timing.fix[tkey()]; delete S.timing.sent[tkey()]; save(); buildAudio()")
                await ev("importTiming(JSON.parse(JSON.stringify(Object.assign({}, " + json.dumps(doc) + ", {path: 'nowhere'}))))"); await pg.wait_for_timeout(300)
                check(f'{tag}: a helper file for another work is refused', not await ev("Object.keys(myStarts()).length"))
                await ev("importTiming(" + json.dumps(doc) + ")"); await pg.wait_for_timeout(500)
                await (await pg.query_selector('#tiAll')).click(); await pg.wait_for_timeout(300)
                jid = await ev(f"IT[{j}].id")
                check(f'{tag}: a helper file loads as marks to check, not sent', await ev(f"fromOf({json.dumps(jid)})") == 'Asha' and not await ev("Object.keys(pendingStarts()).length") and await ev(f"(() => {{ rerenderItem({j}); const v = document.getElementById('v{j}'); return !v || !!v.querySelector('.vundo [data-a=tok]') && !v.querySelector('[data-a=tundo]'); }})()"), await ev("pendingStarts()"))
                await ev(f"unfrom({json.dumps(jid)}); save()")
                check(f'{tag}: a checked helper mark is sent with yours', jid in await ev("pendingStarts()"))
                await ev("delete S.timing.fix[tkey()]; S.timing.from = {}; save()")
                # a single verse that has ended offers “Continue ▶”, which goes on from the next verse, like “Play all”
                if await ev("AUT[0].length > 3"):
                    v1 = await ev("AUT[0][1][0]"); v2 = await ev("firstAu(AUT[0][1][0] + 1, IT.length - 1)")
                    await ev(f"S.timing.on = false; PL.on = true; PL.t = 0; PL.end = {v1}; PL.whole = false; PL.endMsg = ''; ytOK = true; ytInfo.t = AUT[0][2][1] + 0.5; tick()")
                    shown = await ev("!!document.querySelector('#toast .tact')")
                    check(f'{tag}: a played verse that ends offers Continue', shown and not await ev("PL.on"))
                    if shown:
                        await ev("document.querySelector('#toast .tact').click()"); await pg.wait_for_timeout(300)
                        check(f'{tag}: Continue plays on from the next verse to the end', await ev("PL.on && PL.end == null") and await ev("PL.cur") == v2, [await ev("PL.cur"), v2])
                    # Repeat (🔁 in the player): a verse played alone starts again at its end, and ✕ turns Repeat off
                    await ev(f"S.timing.on = false; PL.on = true; PL.t = 0; PL.end = {v1}; PL.from = {v1}; PL.loop = true; PL.whole = false; PL.endMsg = ''; ytOK = true; ytInfo.t = AUT[0][2][1] + 0.5; tick()")
                    again = await ev(f"[PL.on, PL.end === {v1}, PL.from === {v1}, PL.cur === {v1}, PL.loop]")
                    await ev("document.querySelector('#pClose').click()")
                    off = await ev("!PL.on && !PL.loop && !document.querySelector('#pLoop').classList.contains('on')")
                    check(f'{tag}: with Repeat on, a verse that ends plays again; ✕ turns Repeat off', again == [True, True, True, True, True] and off, [again, off])
                    await ev("stopAudio(); ytOK = false; S.timing.on = true; show('home')"); await pg.wait_for_timeout(300)
            await ev("S.timing.on = false; applyTiming()"); await ev("loadSources()"); await pg.wait_for_timeout(400)
            # continue and play sit on one line
            await ev("WS().last = {org: 'k', i: 0}; renderHome()"); await pg.wait_for_timeout(200)
            tops = await ev("[...document.querySelectorAll('.heroacts .btn:not([hidden])')].map(b => Math.round(b.getBoundingClientRect().top))")
            check(f'{tag}: continue and play share one line', len(set(tops)) <= 1, tops)

            # ---- reader ----
            await (await pg.query_selector('#orgList [data-open]')).click(); await until("document.querySelector('#reader').classList.contains('on') && document.querySelectorAll('#reader .verse').length > 0 && wReady"); await pg.wait_for_timeout(300); await shot(f'{tag}-reader')
            nv = await ev("document.querySelectorAll('#reader .verse').length")
            check(f'{tag}: reader opens with verses', nv > 0, nv)
            hdr = await ev("document.querySelector('#rMid').innerText")
            check(f'{tag}: the bottom bar names where you are', len(hdr.strip()) > 2, hdr.replace('\n', ' / '))
            # the bottom bar fits the screen and where you are stays in its middle, with or without a part before or after, however
            # long the names (the owner: Aparadh Kshamapan Stotram pushed "Devi Suktam" off the screen)
            fb = await ev("(() => { const w = document.querySelector('#reader .navbar .wrap'), m = document.querySelector('#rMid').getBoundingClientRect(), n = document.querySelector('#rNext').getBoundingClientRect(); return [w.scrollWidth <= w.clientWidth + 1, n.right <= innerWidth + 1, Math.abs((m.left + m.right) / 2 - innerWidth / 2) < 3]; })()")
            check(f'{tag}: the bottom bar fits the screen, where you are in its middle', fb == [True, True, True], fb)
            # text size: A+ and A− change it and keep the reader at the same verse
            at = await ev("topVisibleItem()"); sz = await ev("S.settings.size")
            await (await pg.query_selector('#rBigger')).click(); await pg.wait_for_timeout(500)
            sz2 = await ev("S.settings.size"); at2 = await ev("topVisibleItem()")
            await (await pg.query_selector('#rSmaller')).click(); await pg.wait_for_timeout(500)
            check(f'{tag}: A+ / A− change the text size and keep your place', sz2 == sz + 2 and await ev("S.settings.size") == sz and abs(at2 - at) <= 1, f'{sz}→{sz2}, verse {at}→{at2}')
            # icons never overlap the verse text
            overlap = await ev("""(() => { let bad = 0; document.querySelectorAll('#reader .vtext p').forEach(p => {
                const r = p.getBoundingClientRect(), pad = 0;
                p.querySelectorAll('.vt, .vbm, .vend, .vplay').forEach(ic => { const a = ic.getBoundingClientRect();
                  p.querySelectorAll('.w').forEach(w => { const c = w.getBoundingClientRect();
                    if (a.width && c.width && a.left < c.right - 1 && a.right > c.left + 1 && a.top < c.bottom - 1 && a.bottom > c.top + 1) bad++; }); }); }); return bad; })()""")
            check(f'{tag}: verse icons never touch the words', overlap == 0, overlap)
            # the verse type is a title shown only where the type changes (never twice in a row for the same type)
            dup = await ev("""(() => { const els = [...document.querySelectorAll('#reader .pg > .vtype, #reader .pg > .verse')]; let bad = 0, last = null, prevHead = false;
              els.forEach(e => { if (e.classList.contains('vtype')){ if (prevHead) bad++; prevHead = true; } else { const i = +e.dataset.i, y = IT[i].y; if (!prevHead && last != null && y !== last && TYPEN[y]) bad++;
                if (prevHead && last != null && y === last && i !== R.a && IT[i - 1] && IT[i - 1].p === IT[i].p && !RG()) bad++;   // a run of one type is headed once (forty chaupais: one title)
                last = y; prevHead = false; } }); return bad; })()""")
            check(f'{tag}: the verse type heads each run of one type, once', dup == 0, dup)
            wide = await ev("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(f'{tag}: nothing runs off the side of the screen', wide <= 0, f'{wide}px')
            # continuous scroll loads the next pages
            before = await ev("document.querySelectorAll('#reader .pg').length")
            for _ in range(6): await ev("window.scrollTo(0, document.body.scrollHeight)"); await pg.wait_for_timeout(400)
            after = await ev("document.querySelectorAll('#reader .pg').length")
            more = await ev("(() => { const v = [...document.querySelectorAll('#reader .verse')]; return v.length && +v[v.length - 1].dataset.i < R.b; })()")   # verses left in this part (the reader shows one part at a time)
            check(f'{tag}: scrolling down keeps loading the text', after > before or not more, f'{before}→{after}')
            # section picker
            await ev("sectionSheet()"); await pg.wait_for_timeout(400); await shot(f'{tag}-sections')
            secs = await ev("document.querySelectorAll('#sheetBody .secs button').length")
            check(f'{tag}: section picker lists sections', secs > 0, secs)
            last = await pg.query_selector_all('#sheetBody .secs button')
            if last:
                await last[-1].click(); await pg.wait_for_timeout(1200)
                where = await ev("topVisibleItem()")
                check(f'{tag}: picking a section jumps there', where is not None, where)
            # meaning layers
            # a pair chosen in another work never names a language this work lacks (a reader's ਪੰ · हिं from the Sukhmani Sahib hid the Granth's English)
            badpair = await ev("""(() => { const old = S.settings.pair, ks = workKinds(), bad = [];
              for (const p of ['pa,hi', 'pa,en', 'hi,en', 'sa,hi']) { S.settings.pair = p; const c = capKinds(); if (ks.length >= 2 && c.some(k => !ks.includes(k))) bad.push(p + '→' + c); }
              S.settings.pair = old; return bad; })()""")
            check(f'{tag}: the meaning pair names only languages the work has', not badpair, badpair)
            for lang, sel in (('h', '.layer.h'), ('e', '.layer.e')):
                # a work with a third meaning language shows a chosen pair: choose one with this language
                await ev(f"S.settings.layers.{lang} = true; {{ const k = '{'hi' if lang == 'h' else 'en'}', o = pairOptions().find(p => p.includes(k)); if (workKinds().length > 2 && o) S.settings.pair = o.join(','); }} syncLayers(); refreshReader()"); await pg.wait_for_timeout(500)
                cnt = await ev(f"document.querySelectorAll('#reader {sel}').length")
                srcs = await ev(f"((W.sources||{{}})['{'hi' if lang == 'h' else 'en'}']||[]).length")
                check(f'{tag}: {"Hindi" if lang == "h" else "English"} meanings show', cnt > 0 or srcs == 0, f'{cnt} on screen, {srcs} sources')
            # word meaning
            w = await pg.query_selector('#reader .vtext .w')
            if w:
                await w.click(); await pg.wait_for_timeout(500); await shot(f'{tag}-word')
                sheet = await ev("document.querySelector('#sheetBody h2') && document.querySelector('#sheetBody h2').textContent")
                check(f'{tag}: tapping a word opens its meaning sheet', bool(sheet), sheet)
                await ev("closeSheet()")
            # bookmark round trip
            bm = await pg.query_selector('#reader .vbm')
            if bm:
                await bm.click(); await pg.wait_for_timeout(300)
                k = await ev("Object.keys(ME().bm).filter(k => k.startsWith(W.id + ':')).length")
                check(f'{tag}: bookmark is saved', k > 0, k)
                await ev("show('bookmarks')"); await pg.wait_for_timeout(500); await shot(f'{tag}-bookmarks')
                listed = await ev("document.querySelectorAll('#bookmarks [data-i], #bookmarks .res, #bookmarks li').length")
                check(f'{tag}: bookmark appears in Bookmarks', listed > 0, listed)
                # the bookmark names its verse by the player's number (docs/PLAYBOOK.md §3: one number per verse), as Resume does
                bw = await ev("(() => { const r = document.querySelector('#bmBody .bmrow .res'); if (!r) return null; const i = +r.dataset.i; return [r.querySelector('.where').textContent, playLabel(i)]; })()")
                check(f'{tag}: a bookmark is named by the number the player shows', bw and bw[0].endswith(bw[1]), bw)
                await ev("history.back()"); await pg.wait_for_timeout(500)
                await ev("Object.keys(ME().bm).filter(k => k.startsWith(W.id + ':')).forEach(k => delete ME().bm[k]); save()")
            # search for a word of the first verse
            word = await ev("cleanWord((IT[0].v[0].split(/\\s+/).find(x => cleanWord(x).length > 2)) || '')")
            if word:
                await ev("openSearch('text')"); await pg.fill('#q', word); await until("document.querySelectorAll('#sRes .res').length > 0"); await pg.wait_for_timeout(300); await shot(f'{tag}-search')
                hits = await ev("document.querySelectorAll('#sRes .res').length")
                check(f'{tag}: search finds a word of its first verse', hits > 0, f'{word}: {hits}')
                if hits:
                    # a locator, found again at the tap: a work loaded by part draws its results again as each part's meanings come
                    await pg.locator('#sRes .res').first.click(); await until("document.querySelector('#reader').classList.contains('on')"); await pg.wait_for_timeout(300)
                    check(f'{tag}: a search result opens the reader', await ev("document.querySelector('#reader').classList.contains('on')"))
            # English interface
            await ev("S.settings.ui = 'en'; S.settings.layers.e = true; S.settings.layers.h = false; applyLang(); refreshReader()"); await pg.wait_for_timeout(500)
            en_hdr = await ev("document.querySelector('#rMid').innerText")
            check(f'{tag}: English interface works in the reader', bool(en_hdr.strip()), en_hdr)
            # recitation mode is the fourth button of the reader's capsule: it hides the meanings; a meaning turned on ends it
            await ev("S.settings.recite = false; S.settings.layers.h = true; S.settings.layers.e = true; if (workKinds().length > 2) S.settings.pair = 'pa,hi'; save(); applyRecite(); syncLayers(); refreshReader()")
            size0 = await ev("getComputedStyle(document.querySelector('.vtext')).fontSize")
            await (await pg.query_selector('#rLayers [data-l=r]')).click(); await pg.wait_for_timeout(400)
            ok1 = await ev("S.settings.recite && !S.settings.layers.h && !S.settings.layers.e && !S.settings.layers.w && document.body.classList.contains('recite') && document.querySelector('#rLayers [data-l=r]').classList.contains('on')")
            size1 = await ev("getComputedStyle(document.querySelector('.vtext')).fontSize")
            check(f'{tag}: recitation mode keeps the reader’s letter size', size0 == size1, [size0, size1])
            await (await pg.query_selector('#rLayers [data-l=r]')).click(); await pg.wait_for_timeout(400)
            ok2 = await ev("!S.settings.recite && S.settings.layers.h && S.settings.layers.e")
            await (await pg.query_selector('#rLayers [data-l=r]')).click(); await pg.wait_for_timeout(300)
            if await ev("!!document.querySelector('#rLayers [data-l=h]:not([hidden])')"):   # a work without a Hindi meaning has no हिं to end it
                await (await pg.query_selector('#rLayers [data-l=h]')).click(); await pg.wait_for_timeout(300)
                ok3 = await ev("!S.settings.recite && S.settings.layers.h && !document.body.classList.contains('recite')")
            else:
                await (await pg.query_selector('#rLayers [data-l=r]')).click(); await pg.wait_for_timeout(300)
                ok3 = await ev("!S.settings.recite && !document.body.classList.contains('recite')")
            check(f'{tag}: recitation mode from the capsule hides meanings and restores them; a meaning ends it', ok1 and ok2 and ok3, [ok1, ok2, ok3])
            await ev("delete S.settings.pair; save(); syncLayers()")
            wide2 = await ev("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(f'{tag}: the reader header still fits', wide2 <= 0, wide2)
            # English app, Hindi meaning only inside the work: the reader's words are Hindi; back on the work page, English
            await ev("S.settings.ui = 'en'; S.settings.layers.e = false; S.settings.layers.h = true; applyLang(); refreshReader()"); await pg.wait_for_timeout(400)
            # (in Gurbani, which has no Hindi, they follow the Punjabi meaning: a हिं left on in another work means nothing there)
            check(f'{tag}: inside the work the words follow the Hindi meaning', await ev("LANG() === (capKinds().includes('hi') ? 'hi' : paOn() ? 'pa' : 'en')"))
            await ev("(document.querySelector('#rLayers [data-l=e]') || {click(){ S.settings.layers.e = true; S.settings.ui = 'en'; }}).click()"); await pg.wait_for_timeout(300)   # English meaning on → the app is English, in the work page too
            await ev("show('home')"); await pg.wait_for_timeout(200)
            check(f'{tag}: a meaning chosen inside the work sets the app language (both on → English)', await ev("[S.settings.ui, LANG()]") == ['en', 'en'])
            own = 'pa' if await ev("workKinds().includes('pa')") else 'hi'   # the page's other language: Punjabi in Gurbani, Hindi elsewhere
            await ev(f"document.querySelector('#home .lyr.uilang [data-u={own}]').click()"); await pg.wait_for_timeout(300)
            check(f'{tag}: हिं (ਪੰ in Gurbani) on the work page → its meaning only', await ev("[S.settings.ui, S.settings.layers[LK(S.settings.ui)], S.settings.layers.e]") == [own, True, False])
            await ev("S.settings.ui = 'en'; S.settings.layers.e = true; S.settings.layers.h = false; applyLang(); syncLayers()")
            await ev("show('reader')"); await pg.wait_for_timeout(200)
            await ev("S.settings.ui = 'hi'; S.settings.layers.h = true; S.settings.layers.e = false; applyLang()")
            # the capsule's meaning switches: only languages the work has a meaning in, at most two (none for a work without meanings)
            sw = await ev("[[...document.querySelectorAll('#rLayers button')].slice(0, 2).filter(b => !b.hidden).map(b => b.dataset.l), workKinds().map(LK)]")
            check(f'{tag}: the reader shows a meaning switch only for a meaning the work has (at most two)', len(sw[0]) == min(2, len(sw[1])) and set(sw[0]) <= set(sw[1]), sw)
            # the work menu (☰) leads to bookmarks and settings
            await ev("show('home')"); await pg.wait_for_timeout(300)
            await (await pg.query_selector('#hMenu')).click(); await pg.wait_for_timeout(300)
            items = await ev("Array.from(document.querySelectorAll('#sheetBody [data-m], #sheetBody [data-tour], #sheetBody #mth, #sheetBody #mtm')).map(b => b.dataset.m || (b.dataset.tour != null ? 'tour' : b.id === 'mtm' ? 'timing' : 'dark-theme'))")
            want_m = ['bm', 'dark-theme'] + (['group'] if await ev('gpOn()') else []) + ['share', 'tour', 'set']   # Group paath where a relay is set (apps/app.json → group)
            check(f'{tag}: ☰ holds Bookmarks, Dark theme, (Group paath,) Share the app, Take the tour and More settings — nothing else', items == want_m and not await ev("!!document.querySelector('#sheetBody [data-rate], #sheetBody [data-m=sec], #sheetBody #mtr')"), items)
            await ev("closeSheet()")
            # More settings belongs to the page it is opened from: the work's (Transliteration, Sources), then the library's
            # (never the work last opened, and no shelves: they are the Shelves sheet's, from the library's header)
            await ev("show('settings')"); await pg.wait_for_timeout(300)
            check(f'{tag}: More settings from the work is the work\'s', await ev("document.querySelector('#setBody').dataset.page === 'work' && !document.querySelector('#setBody [id^=ssh-]')"))
            await ev("show('library')"); await pg.wait_for_timeout(300); await ev("show('settings')"); await pg.wait_for_timeout(300)
            libset = await ev("[document.querySelector('#setBody').dataset.page !== 'library', !!document.querySelector('#setBody [data-src]'), document.querySelectorAll('#setBody [id^=ssh-]').length, !document.querySelector('#setBody [data-fold=dr], #setBody #srem')]")
            check(f'{tag}: More settings from the library is the library\'s, after a work was opened: no shelves, no Daily reading on the website', not libset[0] and not libset[1] and libset[2] == 0 and libset[3], libset)
            # the Shelves sheet (docs/PLAYBOOK.md §6): the library's header button, a switch per shelf; turning one off hides its card
            # at once, the last cannot be turned off, Show all while any is off; no eye on the cards
            hid = await ev("""(() => { const lp = libPath; libPath = []; show('library'); const btn = !!document.querySelector('#libCrumbs #shelvesBtn'), eyes = document.querySelectorAll('#libList [data-hide], #libList .lhide').length;
              document.querySelector('#shelvesBtn').click(); const rows = document.querySelectorAll('#sheetBody [id^=ssh-]').length, all0 = !!document.querySelector('#sheetBody #shAll');
              const nm = [...document.querySelectorAll('#sheetBody .sw .shn')].map(e => [e.textContent, getComputedStyle(e).fontSize]), one = LIB.every((c, k) => nm[k] && nm[k][0] === TT(c.title) && nm[k][1] === getComputedStyle(document.querySelector('#sheetBody .sw')).fontSize);
              const ids = LIB.map(c => c.id); ids.forEach(id => { const e = document.getElementById('ssh-' + id); if (e && e.checked){ e.checked = false; e.onchange(); } });
              const left = (S.settings.hideShelves || []).length, cards = document.querySelectorAll('#libList .lcard').length, all1 = !!document.querySelector('#sheetBody #shAll');
              document.querySelector('#sheetBody #shAll').click(); const back = !S.settings.hideShelves && document.querySelectorAll('#libList .lcard').length === ids.length;
              closeSheet(); libPath = lp; renderLibrary(); return [btn, eyes, rows, ids.length, all0, left, cards, all1, back, one]; })()""")
            check(f'{tag}: the Shelves sheet: a switch per shelf, each named in the language chosen at the size of the other settings, hiding hides the card, one always stays, Show all brings them back; no eye on the cards',
                  hid[0] and hid[1] == 0 and hid[2] == hid[3] and not hid[4] and hid[5] == hid[3] - 1 and hid[6] == 1 and hid[7] and hid[8] and hid[9], hid)
            mn = await ev("(() => { mainMenu(); const noDl = !document.querySelector('#sheetBody [data-m=dl]'); closeSheet(); return noDl; })()")
            check(f'{tag}: no Downloads on the website', mn)
            # back goes home
            await ev("show('home')"); await pg.wait_for_timeout(300)
            check(f'{tag}: back to the work home', await ev("document.querySelector('#home').classList.contains('on')"))
            # one number for each verse (work.json → cite): what the player shows for a verse finds that verse in the work's search,
            # the number the reader prints at its end is the citation's own, and the reader's Go to / Back to pills say what the player says
            # (every verse, or a sample of about 4,000 in a work of more than 30,000: each look-up reads the whole work; the build checks every printed number)
            cit = await ev("""(async () => { const bad = [], miss = [], pr = [], step = IT.length > 30000 ? Math.floor(IT.length / 4000) : 1; setScope('text');
                for (let i = 0; i < IT.length; i += step){ const c = CIT(IT[i]); if (!vNum(c)) continue;
                  const wd = W.cite && W.cite.word && W.cite.word[IT[i].y], q = (wd ? TT(wd) : TYPE[IT[i].y]) + ' ' + c, Q = numQuery(q);
                  if (!Q){ bad.push(q); continue; } const hits = []; numHits(Q, hits); if (!hits.some(h => h[1] === i)) miss.push(IT[i].id + ' ← ' + q);
                  const t = IT[i].v.length && (IT[i].v[IT[i].v.length - 1].match(/॥([0-9०-९੦-੯]+)[^॥]*॥(?:[^॥]*॥)*\s*$/) || [])[1];
                  if (t && !['sec', 'none'].includes((W.cite || {}).mark)){ const last = CKEY(c).split('.').pop().replace(/[^0-9]/g, ''); if (CKEY(t) !== last) pr.push(IT[i].id + ': ॥' + t + '॥ but ' + c); } }
                return [bad.slice(0, 3), miss.slice(0, 3), pr.slice(0, 3)]; })()""")
            check(f'{tag}: every verse number the player shows finds that verse; the number at a verse\'s end is its citation\'s', cit == [[], [], []], cit)
            # a verse's place (bookmarks, notes, search results, the verse menu, the to-hear list) ends with the player's label:
            # one number, never one built from the section and the verse's own number beside it ("Doha 106 · Chaupai 3")
            pl = await ev("""(() => { const bad = [], step = Math.max(1, Math.floor(IT.length / 4000));
                for (let i = 0; i < IT.length; i += step) if (!itemLabel(i).endsWith(playLabel(i))) bad.push(itemLabel(i) + ' ≠ ' + playLabel(i));
                return bad.slice(0, 3); })()""")
            check(f'{tag}: a verse\'s place says the number the player shows', pl == [], pl)
            # a verse's place, a section's label and a range never say one name twice ("Pauri 12 · Pauri 12", "Refrain – Refrain")
            rp = await ev("""(() => { const bad = [], dup = l => l.split(/ · | – /).some((x, k, a) => k && x === a[k - 1]), step = Math.max(1, Math.floor(IT.length / 4000));
                for (let i = 0; i < IT.length; i += step) if (dup(itemLabel(i))) bad.push(itemLabel(i));
                PAGES.forEach(p => { if (dup(secLabel(p))) bad.push(secLabel(p)); });
                return [...new Set(bad)].slice(0, 3); })()""")
            check(f'{tag}: no place or section label repeats a name', rp == [], rp)
            # search finds a verse by its bare number too ("10.2", the way a reader types what the player shows)
            bare = await ev("""(() => { setScope('text'); const miss = [], step = Math.max(1, Math.floor(IT.length / 3000));
                for (let i = 0; i < IT.length; i += step){ const c = CIT(IT[i]); if (!vNum(c) || !/\\./.test(c)) continue; const Q = numQuery(c); const hits = []; if (Q) numHits(Q, hits); if (!hits.some(h => h[1] === i)) miss.push(IT[i].id + ' ← ' + c); }
                return miss.slice(0, 3); })()""")
            check(f'{tag}: a dotted number typed bare (10.2) finds its verse', bare == [], bare)
        await pg.goto(url); await pg.wait_for_timeout(2500)
        if SHARD or ONLY is not None:   # a shard (or --works) runs only its share of the per-work checks, from a reader who has seen the tour
            await ev("(() => { S.settings.tour = 1; S.admin = 1; closeTour(); S.settings.layers.h = false; save(); })()"); await pg.reload(); await until("typeof LIB !== 'undefined' && !!LIB && LIB.length > 0 && !!document.querySelector('#libList [data-node]')", 20000)
            for leaf, trail in mine(list(leaves(shelf))): await per_work(leaf, trail)
            dups = await ev(DUP_IDS); check(f'shard {SHARD}/{NSHARD}: every element id is used once in the page', not dups, dups[:5])
            check(f'shard {SHARD}/{NSHARD}: no script errors', not errs, '; '.join(errs[:3]))
            await b.close(); print(f'\n{sum(results)}/{len(results)} checks passed'); sys.exit(0 if all(results) else 'UX TEST FAILED')
        # first run: an interactive tour inside the Sundarakāṇḍa — each step moves on only when the reader has done it
        check('first run: the tour shows', await ev("!document.querySelector('#tour').hidden"))
        check('the page asks browsers never to offer translating it', await ev("document.documentElement.getAttribute('translate') === 'no' && !!document.querySelector('meta[name=google][content=notranslate]')"))
        await (await pg.query_selector('#tourNext')).click(); await pg.wait_for_timeout(2500)
        check('tour: opens the Sundarakāṇḍa and lights the first step', await ev("W && W.id") == 'sundarkand' and await ev("!document.querySelector('#coach').hidden && TOUR && TOUR.k === 0"))
        check('tour: the first step points at the Sundarakāṇḍa itself, not the opening prayers', await ev("IT[+tourSteps()[0].t().dataset.open].id") == 'sundar.0.shloka1', await ev("IT[+tourSteps()[0].t().dataset.open].id"))
        await ev("tourSteps()[0].t().click()"); await pg.wait_for_timeout(1800)
        check('tour: opening the text moves to the word step', await ev("TOUR && TOUR.k") == 1, await ev("TOUR && TOUR.k"))
        check('tour: the text opens at the Sundarakāṇḍa', await ev("IT[R.a].id") == 'sundar.0.shloka1', await ev("IT[R.a].id"))
        await ev("tourSteps()[1].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: tapping a word opens its meaning and moves on', await ev("TOUR && TOUR.k") == 2 and await ev("document.querySelector('#sheet').classList.contains('on')"))
        await ev("document.querySelector('#cbBack').click()"); await pg.wait_for_timeout(1200)
        check('tour: ‹ Back from “close the drawer” closes it and waits on “tap a word”', await ev("TOUR && TOUR.k") == 1 and not await ev("document.querySelector('#sheet').classList.contains('on')"), await ev("TOUR && TOUR.k"))
        await ev("tourSteps()[1].t().click()"); await pg.wait_for_timeout(1200)
        sz0 = await ev("S.settings.size"); await ev("S.settings.size = 34; applyTheme()")   # already at the largest when the A+ step comes
        await ev("closeSheet()"); await pg.wait_for_timeout(1200)
        check('tour: closing the drawer moves on', await ev("TOUR && TOUR.k") == 3)
        await pg.wait_for_timeout(600); stay = await ev("TOUR && TOUR.k")
        await ev("tourSteps()[3].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: A+ at the largest size waits for the tap, then moves on', stay == 3 and await ev("TOUR && TOUR.k") == 4, [stay, await ev("TOUR && TOUR.k")])
        await ev(f"S.settings.size = {sz0}; applyTheme()"); await ev("document.querySelector('#cbBack').click()"); await pg.wait_for_timeout(1200)
        blocked = await ev("(() => { const b = document.querySelector('#rLayers [data-l=w]'); const w0 = S.settings.layers.w; b.click(); return S.settings.layers.w === w0; })()")
        check('tour: taps outside the current step do nothing', blocked)
        check('tour: the first steps have ‹ Back, the first does not', await ev("!document.querySelector('#cbBack').hidden"))
        await ev("tourSteps()[3].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: A+ moves on to A−', await ev("TOUR && TOUR.k") == 4 and await ev("tourSteps()[4].t() === document.querySelector('#reader .szm')"))
        await ev("document.querySelector('#cbBack').click()"); await pg.wait_for_timeout(1200)
        check('tour: ‹ Back returns to the step before (A+)', await ev("TOUR && TOUR.k") == 3, await ev("TOUR && TOUR.k"))
        await ev("tourSteps()[3].t().click()"); await pg.wait_for_timeout(1200)
        await ev("tourSteps()[4].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: A− makes the text smaller and moves on', await ev("TOUR && TOUR.k") == 5)
        await ev("tourSteps()[5].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: switching a meaning moves on', await ev("TOUR && TOUR.k") == 6)
        await ev("tourSteps()[6].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: recitation mode moves on', await ev("TOUR && TOUR.k") == 7 and await ev("S.settings.recite"))
        await ev("document.querySelector('#cbBack').click()"); await pg.wait_for_timeout(1200)
        check('tour: ‹ Back to recitation mode turns it off so it can be tried again', await ev("TOUR && TOUR.k") == 6 and not await ev("S.settings.recite"))
        await ev("tourSteps()[6].t().click()"); await pg.wait_for_timeout(1200)
        await ev("(() => { const b = tourSteps()[7].t(); const i = +b.closest('.verse').dataset.i; ME().bm[KEY(IT[i].id)] = 1; save(); rerenderItem(i); })()"); await pg.wait_for_timeout(300)   # already bookmarked
        await ev("tourSteps()[7].t().click()"); await pg.wait_for_timeout(700)
        k_off = await ev("TOUR && TOUR.k")
        await ev("tourSteps()[7].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: a verse already bookmarked — taken off and put back — still moves the tour on', k_off == 7 and await ev("TOUR && TOUR.k") == 8, [k_off, await ev("TOUR && TOUR.k")])
        await ev("for (const k in ME().bm) delete ME().bm[k]; save()")
        await ev("tourSteps()[8].t().click()"); await pg.wait_for_timeout(1600)
        check('tour: search opens on this part, then the reader comes back for ▶', await ev("TOUR && TOUR.k") == 9 and await ev("CURVIEW") == 'reader', [await ev("TOUR && TOUR.k"), await ev("CURVIEW")])
        await ev("tourSteps()[9].t().click()"); await pg.wait_for_timeout(1200)
        check('tour: while the verse plays, the tour waits in the reader', await ev("TOUR && TOUR.waiting && CURVIEW === 'reader' && document.querySelector('#coach').hidden"))
        await pg.wait_for_timeout(5600)   # the verse plays for 5 seconds
        check('tour: after 5 s the library, with the parting message in the light card, the meanings back', await ev("!TOUR && !PL.on && CURVIEW === 'library' && libPath.length === 0 && !S.settings.recite && /Tour complete|परिचय पूरा/.test(document.querySelector('#toast').textContent) && document.querySelector('#toast').classList.contains('act')"))
        await ev("setSize(-2)")
        check('the tour is remembered', await ev("S.settings.tour === 1"))
        await ev("S.work = null; S.admin = 1; save()")   # the checks below are an admin's phone (the timing tools); a reader's is checked on its own
        await pg.reload(); await pg.wait_for_timeout(2000)
        check('the tour is not shown again', await ev("document.querySelector('#tour').hidden"))
        # the drawer closes when dragged down from its handle
        await ev("openSheet('<p>test</p>')"); await pg.wait_for_timeout(300)
        await ev("""(() => { const sh = document.querySelector('#sheet'), g = sh.querySelector('.grab'), r = g.getBoundingClientRect(), x = r.left + 5, y = r.top + 2;
          const t = (yy) => new Touch({identifier: 1, target: g, clientX: x, clientY: yy});
          g.dispatchEvent(new TouchEvent('touchstart', {bubbles: true, touches: [t(y)]}));
          g.dispatchEvent(new TouchEvent('touchmove', {bubbles: true, touches: [t(y + 150)]}));
          g.dispatchEvent(new TouchEvent('touchend', {bubbles: true, touches: []})); })()"""); await pg.wait_for_timeout(300)
        check('the drawer closes when dragged down', not await ev("document.querySelector('#sheet').classList.contains('on')"))
        # the opening screen greets each work with its own salutation (library/index.json "salute"; default ॐ श्री परमात्मने नमः)
        for wid, want in (('manas', '॥ जय श्रीराम ॥'), ('sukhmani-sahib', 'ੴ'), ('guru-granth-sahib', 'ੴ'), ('ramraksha', '॥ ॐ श्री परमात्मने नमः ॥')):
            got = await ev(f"(async () => {{ const p = openWork({json.dumps(wid)}); await new Promise(r => setTimeout(r, 0)); const t = document.querySelector('#loading').textContent; await p; return [saluteOf({json.dumps(wid)}), t]; }})()")
            check(f'opening {wid} from the library greets it', got == [want, want], got)
        # no greeting when the app starts, on a refresh, or on a quiet open
        pg2 = await ctx.new_page(); await pg2.add_init_script("window.__SALUTE_MS = undefined")
        await pg2.goto(url + '?w=sukhmani-sahib'); await pg2.wait_for_timeout(200)
        t1 = await pg2.evaluate("document.querySelector('#loading').textContent")
        await pg2.wait_for_function("document.querySelector('#loading').hidden", timeout=10000); await pg2.reload(); await pg2.wait_for_timeout(200)
        t2 = await pg2.evaluate("document.querySelector('#loading').textContent")
        check('no greeting when the app starts or is refreshed', t1 == '' and t2 == '', [t1, t2])
        # stepping into a work from the library: a quick open goes straight to the work's page, with no greeting screen
        await pg2.wait_for_function("document.querySelector('#loading').hidden", timeout=10000)
        quick = await pg2.evaluate("(async () => { W = null; let seen = false; const o = new MutationObserver(() => { if (!$('#loading').hidden) seen = true; }); o.observe($('#loading'), {attributes: true}); const t0 = performance.now(); await openWork('ramraksha'); o.disconnect(); return [seen, performance.now() - t0, CURVIEW]; })()")
        check('a quick open shows no greeting screen', not quick[0] and quick[1] < 400 and quick[2] == 'home', quick)
        # a slow open (the work takes 0.8 s to arrive): the greeting shows while it loads, and goes when it is here
        async def late(route): await asyncio.sleep(0.8); await route.continue_()
        await pg2.route('**/hinduism/stotra/shankaracharya/bilvashtakam/work.json*', late)
        slow = await pg2.evaluate("(async () => { const p = openWork('bilvashtakam'); await new Promise(r => setTimeout(r, 500)); const r = [!$('#loading').hidden, $('#loading').textContent]; await p; r.push($('#loading').hidden, CURVIEW); return r; })()")
        await pg2.unroute('**/hinduism/stotra/shankaracharya/bilvashtakam/work.json*')
        check('a slow open greets the work while it loads, then shows its page', slow[0] and slow[1] == await pg2.evaluate("saluteOf('bilvashtakam')") and slow[2] and slow[3] == 'home', slow)
        # opening the work that is already open: no greeting, no wait
        again = await pg2.evaluate("(async () => { const t0 = performance.now(); const p = openWork('bilvashtakam'); const t = document.querySelector('#loading').hidden; await p; return [t, performance.now() - t0]; })()")
        check('no greeting for the work already open', again[0] and again[1] < 200, again)
        # the work's page shows before the meanings and dictionaries arrive (here the Awadhi dictionary takes 1.5 s); the reader, opened
        # in the meantime, waits for them and then shows the verses with their meanings
        async def slowdict(route): await asyncio.sleep(1.5); await route.continue_()
        await pg2.route('**/glossary/awa.json*', slowdict)
        early = await pg2.evaluate("""(async () => { show('library'); const t0 = performance.now(); const p = openWork('sundarkand');
            while (!(CURVIEW === 'home' && W && W.id === 'sundarkand')) await new Promise(r => setTimeout(r, 20)); const t = performance.now() - t0, ready = wReady;
            openReader('k', PARTS[2].a); const before = CURVIEW; await p; await new Promise(r => setTimeout(r, 500));
            return [t, ready, before, CURVIEW, document.querySelectorAll('#rBody .verse').length, !!SRC.hi, !!GL.awa && Object.keys(GL.awa).length > 0]; })()""")
        await pg2.unroute('**/glossary/awa.json*')
        check("the work's page shows before its meanings and dictionaries; the reader waits for them", early[0] < 1200 and not early[1] and early[2] == 'home' and early[3] == 'reader' and early[4] > 0 and early[5] and early[6], early)
        # a refresh on a work's page, with the dictionaries slow: the cover stays (blank, no greeting) until the page is back;
        # the library underneath never shows in between
        await pg2.evaluate("(async () => { await openWork('sundarkand'); })()"); await pg2.wait_for_timeout(500)
        await pg2.route('**/glossary/awa.json*', slowdict)
        await pg2.reload(wait_until='commit'); seen = []
        for _ in range(60):
            try: seen.append(await pg2.evaluate("[typeof CURVIEW === 'string' ? CURVIEW : '', !!document.querySelector('#loading') && document.querySelector('#loading').hidden]"))
            except Exception: pass
            await pg2.wait_for_timeout(50)
        await pg2.unroute('**/glossary/awa.json*')
        flash = [x for x in seen if x[1] and x[0] != 'home']
        check('a refresh on a work page shows no library in between, and ends on the work page', not flash and seen and seen[-1] == ['home', True], [flash[:3], seen[-1:] if seen else None])
        # opened again (not a refresh): always the library, whatever screen was last used (readers asked for it)
        res = []
        for last in ('library', 'home', 'reader'):
            await pg2.evaluate(f"""(async () => {{ await openWork('sundarkand', true); if ('{last}' === 'library') show('library'); else if ('{last}' === 'reader') openReader('k', PARTS[2].a); else show('home'); }})()""")
            await pg2.wait_for_timeout(700); await pg2.goto(url); await pg2.wait_for_timeout(2500)
            res.append(await pg2.evaluate("CURVIEW"))
        check('opening the app again opens the library, whatever screen was last used', res == ['library', 'library', 'library'], res)
        await pg2.close()
        # a store app shows only its shelves (?app=<id>, library/apps.json)
        apps = json.load(open(os.path.join(ROOT, 'library', 'apps.json')))
        for aid, a in apps.items():
            if aid.startswith('_'): continue
            await pg.goto(url + '?app=' + aid); await pg.wait_for_timeout(2000)
            got = await ev("(() => { const r = []; (function w(ns, at){ ns.forEach(n => n.work ? r.push(n.path) : w(n.children || [], at.concat(n.id))); })(LIB, []); return r; })()")
            ok = got and all(any(g == s_ or g.startswith(s_ + '/') for s_ in a['shelves']) for g in got)
            check(f'app {aid}: only its shelves', ok, got)
        await pg.goto(url); await pg.wait_for_timeout(2000)

        # ---- library: one card per genre, no titles and no tradition; Gurbani among them ----
        await ev("libPath=[]; show('library')"); await pg.wait_for_timeout(300); await shot('library')
        heads = await ev("Array.from(document.querySelectorAll('#libList .lhead')).map(x => x.textContent)")
        genres = [g for t in shelf for g in t['children'] if 'shelf' not in g]
        rows = await ev("[...document.querySelectorAll('#libList .lch[data-node]')].map(b => b.dataset.node)")
        check('library: one card per genre, in the tradition\'s order (Vedas, Itihasa, Puranas, Stotras, Namavali, Chalisa, Aarti, Gurbani), no titles, no tradition', not heads and rows == [g['id'] for g in genres] and rows[:2] == ['veda', 'itihasa'], [heads, rows])
        sukh = await ev("(async () => { libPath = ['gurbani']; renderLibrary(); const n = document.querySelectorAll('#libList [data-node=\"guru-arjan-dev\"]').length; libPath = []; renderLibrary(); return [n, !!document.querySelector('#libList .lch[data-node=\"gurbani\"]')]; })()")
        check('library: Gurbani is a shelf of its own, the Sukhmani Sahib’s Guru on it', sukh == [1, True], sukh)
        # a shelf page: a shelf whose shelves all hold shelves gives way to them, each its own title (the owner: Krishna and
        # Shukla Yajurveda as two titles, like Rigveda, not one Yajurveda title over two rows), so every row holds works
        flat = await ev("""(() => { const out = []; (function w(ns, at){ ns.forEach(n => { if (n.work) return;
            if (at.length === 0) { libPath = [n.id]; renderLibrary();
              const bad = [...document.querySelectorAll('#libList .lgh[data-node]')].map(b => b.dataset.node).filter(k => { let m = n; k.split('/').forEach(id => m = (m.children || []).find(x => x.id === id) || m); return !m.work && (m.children || []).some(g => !g.work); });
              if (bad.length) out.push([n.id, bad]); }
            w(n.children || [], at.concat(n.id)); }); })(LIB, []); libPath = []; renderLibrary();
          libPath = ['veda']; renderLibrary(); const h = [...document.querySelectorAll('#libList .lhead')].map(x => x.textContent); libPath = []; renderLibrary();
          return [out, h]; })()""")
        check('library: on a genre’s page every card holds works (Yajurveda shows Krishna and Shukla as titles)', not flat[0] and 'Yajurveda' not in flat[1] and 'Krishna Yajurveda' in flat[1] and 'Shukla Yajurveda' in flat[1], flat)
        # each shelf names its works; tapping one opens it straight away
        chip = await ev("(() => { const b = document.querySelector('#libList [data-open-work]'); return b ? b.dataset.openWork : null; })()")
        check('library: a shelf lists its works by name', bool(chip), chip)
        if chip:
            await (await pg.query_selector('#libList [data-open-work]')).click(); await pg.wait_for_timeout(1500)
            check('library: tapping a work on a shelf opens it', await ev("document.querySelector('#home').classList.contains('on') && W && W.id") == chip)
            await ev("libPath=[]; show('library')"); await pg.wait_for_timeout(300)

        # one header on the library, a work and the reader: back, A−/A+, हिं·En·शब्द, search, menu
        for v in ('library', 'home', 'reader'):
            need = ['.lyr.layers' if v == 'reader' else '.lyr.uilang', '.hsearch', '.hmenu'] + ([] if v == 'library' else ['.szm', '.szp'])   # the library's left side is its breadcrumbs
            parts = await ev(f"(() => {{ const b = document.querySelector('#{v} .bar'); return b ? {need!r}.map(c => !!b.querySelector(c)) : []; }})()")
            check(f'{v}: the same header (हिं·En — with शब्द in the reader —, search, menu; A−/A+ on a work and the reader)', parts and all(parts), parts)
        # bookmarks, More settings and the vidhi: the same header (‹, A−/A+, हिं·En, search, ☰), each in the same place as on a work's page
        await ev("(async () => { await openWork('manas', true); show('home'); })()"); await pg.wait_for_timeout(500)
        place = "(v => { const b = document.querySelector('#' + v + ' .bar'); return ['.hback,[data-back]', '.szm', '.lyr', '.hsearch', '.hmenu'].map(c => { const e = b.querySelector(c); return e && e.offsetParent ? Math.round(e.getBoundingClientRect().left) : null; }); })"
        ref = await ev(place + "('home')")
        for v in ('bookmarks', 'settings', 'vidhi'):
            await ev(f"show('{v}')"); await pg.wait_for_timeout(300)
            got = await ev(place + f"('{v}')")
            check(f'{v}: the same header as a work\'s page, in the same places', got == ref and None not in got, [got, ref])
        await ev("show('search')"); await pg.wait_for_timeout(200)
        check('search: ☰ in its header too', await ev("!!document.querySelector('#search .bar .hmenu')"))
        # Back to the reader after changing a meaning source lands on the same verse (not the browser's remembered height)
        await ev("(async () => { await openWork('manas', true); show('home'); openReader('k', 400); })()"); await pg.wait_for_timeout(1500)
        await pg.mouse.wheel(0, 3000); await pg.wait_for_timeout(1200); v0 = await ev("topVisibleItem()")
        await ev("show('settings')"); await pg.wait_for_timeout(600)
        await ev("(() => { const s = document.querySelector('[data-src=e]') || document.querySelector('[data-src=en]'); if (s){ s.value = [...s.options].map(o => o.value).find(v => v !== s.value); s.dispatchEvent(new Event('change')); } })()"); await pg.wait_for_timeout(1500)
        await pg.go_back(); await pg.wait_for_timeout(1500)
        v1 = await ev("topVisibleItem()")
        check('reader: Back after changing a source keeps the verse', v1 == v0, [v0, v1])
        await ev("delete S.src.manas; save(); libPath=[]; show('library')"); await pg.wait_for_timeout(3000)   # the other source's files are in before the library's checks
        hgt = await ev("document.querySelector('#library .bar').getBoundingClientRect().height")
        check('library: the header is one row, even inside a shelf', hgt < 70, hgt)
        # the library's way back is the breadcrumb row in its header; inside a work, ‹ is Back
        await ev("libPath=[LIB[0].id]; show('library')"); await pg.wait_for_timeout(300)
        crumbs = await ev("document.querySelector('#library .bar #libCrumbs').innerText")
        check('library: breadcrumbs sit in the header', 'Library' in crumbs or 'पुस्तकालय' in crumbs, crumbs)
        hgt = await ev("document.querySelector('#library .bar').getBoundingClientRect().height")
        check('library: inside a shelf the header is still one row', hgt < 70, hgt)
        await ev("libPath=[]; renderLibrary()")
        await ev("libPath=[]; show('library')"); await pg.wait_for_timeout(300)
        lang0 = await ev("LANG()")
        other = 'hi' if lang0 == 'en' else 'en'
        await (await pg.query_selector(f'#library .lyr.uilang [data-u={other}]')).click(); await pg.wait_for_timeout(400)
        check('language can be changed from the library (हिं · En, one choice)', await ev("LANG()") == other and await ev("document.querySelector('#libTitle').textContent") in ('पुस्तकालय', 'Library') and not await ev("!!document.querySelector('#library .lyr [data-l=w]')"), lang0)
        check('हिं · En on the library also chooses the meaning', await ev("[S.settings.layers.h, S.settings.layers.e]") == [other == 'hi', other == 'en'])
        await (await pg.query_selector(f'#library .lyr.uilang [data-u={lang0}]')).click(); await pg.wait_for_timeout(300)
        await ev("S.settings.layers.h = false; save()")
        # library search finds a work by its English or Hindi name
        for leaf, trail in list(leaves(shelf))[:3]:
            await ev("libPath=[]; show('library')"); await pg.wait_for_timeout(200)
            await (await pg.query_selector('#libSearchBtn')).click(); await pg.wait_for_timeout(200)
            q = leaf['title']['en'].split()[-1][:5]
            await pg.fill('#q', q); await pg.wait_for_timeout(500)
            found = await ev("Array.from(document.querySelectorAll('#sRes .snip')).map(x => x.textContent)")
            check(f'library search “{q}” finds {leaf["work"]}', leaf['title']['hi'] in found or leaf['title']['en'] in found, found[:4])
        await shot('library-search')

        if NSHARD == 1 and SAMPLE is None:
            for leaf, trail in mine(list(leaves(shelf))): await per_work(leaf, trail)

        # a place saved before the Sundarakāṇḍa's opening prayers were added (an item position, no id) still opens the same verse
        old = await ev("""(async () => { await openWork('sundarkand', true); const old = W.items.findIndex(x => x.id === 'sundar.12.cau3') - W.prepended;
            S.w.sundarkand.last = {org: 'k', i: old}; S.w.sundarkand.pos = {k: old}; W = null; await openWork('sundarkand', true); return [W.prepended, S.w.sundarkand.last.id, IT[S.w.sundarkand.last.i].id, S.w.sundarkand.pos.k === S.w.sundarkand.last.i]; })()""")
        check('an old saved place moves forward past the opening prayers, once, and keeps its verse id', old[0] == 5 and old[1] == old[2] == 'sundar.12.cau3' and old[3], old)
        again = await ev("(async () => { W = null; await openWork('sundarkand', true); return IT[S.w.sundarkand.last.i].id; })()")
        check('reopening does not move it again', again == 'sundar.12.cau3', again)
        # one reader per device: several readers (from an older phone or file) are joined, nothing dropped
        joined = await ev("""(() => { const a = newProfile('A'), b = newProfile('B'); a.notes['x:1'] = [{t: 'one', ts: 1}]; b.notes['x:1'] = [{t: 'two', ts: 2}]; b.bm['x:2'] = 5;
            const keep = S; S = {profiles: [a, b], active: b.id, show: [a.id], settings: {}, v: 3}; oneReader(); const r = [S.profiles.length, S.profiles[0].notes['x:1'].length, !!S.profiles[0].bm['x:2'], S.show.length]; S = keep; return r; })()""")
        check('several readers are joined into one, keeping every note and bookmark', joined == [1, 2, True, 1], joined)
        await ev("show('home'); show('settings')"); await pg.wait_for_timeout(500)
        st = await ev("document.querySelector('#setBody').innerText")
        bmf = await ev("(async () => { show('bookmarks'); await new Promise(r => setTimeout(r, 300)); return [!!document.querySelector('#bmBody #exp'), !!document.querySelector('#bmBody #imp')]; })()")
        check('Bookmarks & notes: My file’s Save / Open live there', bmf == [True, True], bmf)
        await ev("show('settings')"); await pg.wait_for_timeout(300); st = await ev("document.querySelector('#setBody').innerText")
        check('More settings: only transliteration, sources, audio timing and privacy — no my file, meanings, text size, language, speed or screen switch', ('Sources' in st or 'स्रोत' in st) and ('Audio timing' in st or 'ऑडियोका समय' in st) and not ('My file' in st or 'मेरी फ़ाइल' in st) and not await ev("!!document.querySelector('#setBody #exp')") and ('Transliteration' in st or 'लिप्यन्तरण' in st) and not await ev("!!document.querySelector('#setBody #sh, #setBody #ssz, #setBody #sui, #setBody #sth, #setBody [data-rate], #setBody #swk')") and 'Speed' not in st, st[:80])
        await ev("show('library')"); await pg.wait_for_timeout(500)
        s0 = await ev("S.settings.size"); await ev("document.querySelector('#library .szp').click()"); s1 = await ev("S.settings.size")
        check('library: A+ in its header changes the text size', s1 == s0 + 2, [s0, s1])
        await ev("document.querySelector('#library .szm').click()")
        fits = await ev("(() => { const b = document.querySelector('#library .bar .wrap'); return b.scrollWidth <= b.clientWidth + 1; })()")
        check('library: the header still fits a phone', fits)
        # ▶ after a seek: an old time reported by the player does not light the previous verse
        guard = await ev("(() => { PL.seekT = null; seekGuard(100); ytInfo.t = 40; const a = playTime(); ytInfo.t = 100.2; const b = playTime(); ytInfo.t = 99; const c = playTime(); return [a, b, c]; })()")
        check('a stale time right after a seek is held at the asked-for start', guard == [100, 100.2, 99], guard)
        # a refresh keeps you on the same page
        await ev("show('library'); libPath = [LIB[0].id]; history.pushState(snap('library'), ''); renderLibrary()"); await pg.reload(); await pg.wait_for_timeout(2500)
        r1 = await ev("[CURVIEW, libPath.join('/')]")
        check('refresh on a library shelf stays on that shelf', r1[0] == 'library' and r1[1] != '', r1)
        await ev("show('settings')"); await pg.reload(); await pg.wait_for_timeout(2500)
        r2 = await ev("CURVIEW"); await pg.go_back(); await pg.wait_for_timeout(1200); r2b = await ev("CURVIEW")
        check('refresh on Settings stays on Settings, and Back still works', r2 == 'settings' and r2b == 'library', [r2, r2b])
        await ev("(async () => { await openWork('sundarkand', true); show('home'); openReader('k', ID['sundar.12.cau3']); savePos(ID['sundar.12.cau3']); })()"); await pg.wait_for_timeout(1500); await pg.reload(); await pg.wait_for_timeout(3000)
        r3 = await ev("[CURVIEW, W && W.id, document.getElementById('v' + ID['sundar.12.cau3']) ? 1 : 0]")
        check('refresh in the reader reopens the same work and verse', r3 == ['reader', 'sundarkand', 1], r3)
        # Back retraces exactly: library › shelf › shelf › work, then back to the shelf, not another work
        await ev("libPath = []; show('library')"); await pg.wait_for_timeout(400)
        trail = await ev("""(() => { let out = null; (function walk(ns, t){ ns.forEach(n => { if (n.work === 'shri-rudram') out = t; else if (n.children) walk(n.children, t.concat([n.id])); }); })(LIB, []); return out; })()""")
        for k in range(1, len(trail) + 1):   # the way a reader goes down the shelves: each step is a history entry
            await ev(f"libPath = {json.dumps(trail[:k])}; history.pushState(snap('library'), ''); renderLibrary()")
        await ev("openWork('shri-rudram')"); await pg.wait_for_timeout(2000)
        await pg.go_back(); await pg.wait_for_timeout(1500)
        back1 = await ev("[CURVIEW, libPath.join('/')]")
        check('Back from a work opened on a shelf returns to that shelf', back1 == ['library', '/'.join(trail)], [trail, back1])
        await pg.go_back(); await pg.wait_for_timeout(800)
        back2 = await ev("[CURVIEW, libPath.join('/')]")
        check('Back again goes up one shelf', back2 == ['library', '/'.join(trail[:-1])], back2)
        # ‹ on a work is Back (the owner): to the shelf it was opened from; on the page the app was opened on, to the library
        await ev("(async () => { await openWork('shirdi-sai-dhoop-aarti'); })()"); await pg.wait_for_timeout(1500)
        await ev("document.querySelector('#hLib').click()"); await pg.wait_for_timeout(800)
        lib = await ev("[CURVIEW, libPath.join('/')]")
        check('‹ on a work goes back to the shelf it was opened from', lib == ['library', '/'.join(trail[:-1])], [trail[:-1], lib])
        await ev("(async () => { await openWork('shirdi-sai-dhoop-aarti'); history.replaceState(Object.assign({}, history.state, {d: 0}), ''); })()"); await pg.wait_for_timeout(1500)
        await ev("document.querySelector('#hLib').click()"); await pg.wait_for_timeout(800)
        lib = await ev("[CURVIEW, libPath.length]")
        check('‹ on a work the app was opened on goes to the library', lib == ['library', 0], lib)
        check('‹ on a work is the plain ‹ of every page', await ev("document.querySelector('#hLib').textContent.trim() === '' && document.querySelector('#hLib').className === document.querySelector('#rBack').className"))
        gap = await ev("(async () => { await openWork('manas', true); show('bookmarks'); await new Promise(r => setTimeout(r, 300)); const b = [...document.querySelectorAll('#bmBody .acts .btn')].slice(0, 2).map(x => x.getBoundingClientRect()); return b.length == 2 ? Math.round(b[1].left - b[0].right) : -1; })()")
        check('the file buttons stand apart', gap >= 8, gap)
        foot = await ev("(async () => { await openWork('sundarkand', true); show('home'); openReader('k', ID['kishkindha.29.do29']); await new Promise(r => setTimeout(r, 600)); return document.querySelector('#rMid small').textContent; })()")
        check('the reader footer names only the part, not the topic', foot == await ev("KNAME(R.n)"), foot)
        subs = await ev("""(async () => { const r = {}; for (const id of ['manas', 'sundarkand', 'ramraksha']){ await openWork(id, true); S.settings.ui = 'en'; applyLang(); show('home'); r[id] = document.querySelector('#hSub').textContent; } return r; })()""")
        check('under the title: the author and parent text, no publisher', subs == {'manas': 'Goswami Tulsidas', 'sundarkand': 'Goswami Tulsidas · Shri Ramcharitmanas', 'ramraksha': 'Budha Kaushik Rishi'}, subs)
        pk = await ev("""(async () => { await openWork('manas', true); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const prev = document.querySelector('#rPrev').hidden, next = document.querySelector('#rNext span').textContent;
            document.querySelector('#rNext').click(); await new Promise(r => setTimeout(r, 500)); const n1 = R.n, back = document.querySelector('#rPrev span').textContent;
            sectionSheet(); const first = +document.querySelector('#sheetBody .secs [data-to]').dataset.to; closeSheet(); return [prev, next === KNAME(1), n1 === 1, back === KNAME(0), first === PARTS[1].a]; })()""")
        check('footer: the previous and next part beside where you are (none before the first); a tap opens it; the list shows what is open', pk == [True, True, True, True, True], pk)
        # The timing tests practise on the Śrī Rudram's recording as if nothing had been confirmed yet (every verse estimated,
        # none the owner's), so they do not depend on how far the owner has marked it: each first clears, in memory only, the
        # published marks, ends and checks, and rebuilds the times (inlined: the page reloads between tests).
        # timing: "Ends now" on a verse whose estimated start lies after now takes the previous verse's set end as its start
        te = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); }
            const a = AUT[0]; let j = a.findIndex((x, n) => n > 0 && toHear(x[0]) && !toHear(a[n - 1][0]) && x[1] - a[n - 1][1] > 3); if (j < 0) j = 5;
            const i = a[j][0], p = a[j - 1][0], ps = a[j - 1][1], keep = JSON.stringify(S.timing.fix[tkey()] || {});
            openReader('k', i); await new Promise(r => setTimeout(r, 500));
            setTime(p, 2, ps + 1); const end = ps + 2; setTime(i, 2, end);
            const got = SRC.au.at[IT[i].id]; S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources();
            return [Math.round(got[1] * 10) / 10 === Math.round((ps + 1) * 10) / 10, Math.round(got[2] * 10) / 10 === Math.round(end * 10) / 10]; })()""")
        check('timing: Ends now on a late estimate starts it at the previous verse\'s end', te == [True, True], te)
        # …but a start confirmed and already sent (published "confirmed") is never moved by that rule: the end is refused instead
        so = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shirdi-sai-dhoop-aarti', true); await loadSources(); show('home');
            const A = SRC.au, ids = [...A.confirmedSet]; let i = -1, p = -1;
            for (const id of ids){ const q = ID[id], a = AUT[A.at[id][0]], j = a.findIndex(x => x[0] === q); if (j > 0 && a[j - 1][2] != null && a[j][1] - a[j - 1][2] > 1){ i = q; p = a[j - 1][0]; break; } }
            if (i < 0){ const id = ids[5], q = ID[id], a = AUT[A.at[id][0]], j = a.findIndex(x => x[0] === q); i = q; p = a[j - 1][0]; const keep0 = JSON.stringify(S.timing.fix[tkey()] || {}); setTime(p, 2, A.at[IT[p].id][1] + 0.5); }
            openReader('k', i); await new Promise(r => setTimeout(r, 500));
            const s0 = A.at[IT[i].id][1], pe = A.at[IT[p].id][2], r = setTime(i, 2, Math.min(s0 - 0.2, (pe != null ? pe : s0 - 1) + 0.3)), s1 = A.at[IT[i].id][1];
            S.timing.fix[tkey()] = {}; S.timing.on = false; save(); applyTiming(); await loadSources(); return [r === false, s1 === s0]; })()""")
        check('timing: a sent start is never moved by a late "Ends now"', so == [True, True], so)
        # a fixed sample to check (to_hear_only): a verse the order rule moves around a set time is not added to the list
        co = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home');
            const A = SRC.au, a = AUT[0], j = a.findIndex((x, n) => n > 2 && !A.confirmedSet.has(IT[x[0]].id) && !A.confirmedSet.has(IT[a[n + 1][0]].id)), i = a[j][0], nx = a[j + 1][0], keep = JSON.stringify(S.timing.fix[tkey()] || {});
            setTime(i, 1, a[j + 1][1] + 2); const mv = A.ordered.has(IT[nx].id), was = toHear(nx); A.to_hear_only = true; const now = toHear(nx);
            delete A.to_hear_only; S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return [mv, was, !now]; })()""")
        check('timing: a fixed sample to check (to_hear_only) does not grow when neighbours are moved', co == [True, True, True], co)
        # what you hear now wins: "Starts now" after a later verse's start set (and not sent) on this phone removes that start
        lw = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home');
            const A = SRC.au, a = AUT[0].slice().sort((x, y) => x[0] - y[0]), j = a.findIndex((x, n) => n > 2 && n + 2 < a.length && ![0, 1, 2].some(d => A.confirmedSet.has(IT[a[n + d][0]].id)));
            const i = a[j][0], nx = a[j + 1][0], keep = JSON.stringify(S.timing.fix[tkey()] || {});
            setTime(nx, 1, a[j][1] + 1); const r = setTime(i, 1, a[j][1] + 3), gone = !myStarts()[IT[nx].id], set = myStarts()[IT[i].id] && myStarts()[IT[i].id][1] === Math.round((a[j][1] + 3) * 10) / 10;
            S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return [r !== false, gone, !!set]; })()""")
        check('timing: Starts now after a later verse\'s unsent start removes that start (what you hear wins)', lw == [True, True, True], lw)
        # a timing mark never scrolls the page while the lit verse is on screen
        ns = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); }
            const a = AUT[0], i = a[8][0]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); PL.on = true; PL.t = 0; setCur(i); await new Promise(r => setTimeout(r, 900));
            const y0 = scrollY; ytInfo.t = a[8][1] + 1; setTime(i, 2, a[8][1] + 1); await new Promise(r => setTimeout(r, 900)); const y1 = scrollY;
            PL.on = false; S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return [y0, y1]; })()""")
        check('timing: marking a verse does not move the page', abs(ns[0] - ns[1]) < 2, ns)
        # while the first verse of a section is recited, the section's blue title stays above it, below the bar
        sh = await ev("""(async () => { await openWork('sundarkand', true); await loadSources(); show('home');
            const a = AUT[0], t = TOPICS.find(t => t.i > 20 && a.some(x => x[0] === t.i)), i = t.i; openReader('k', i - 6); await new Promise(r => setTimeout(r, 600));
            PL.on = true; PL.t = 0; PL.cur = null; $('#player').hidden = false; document.body.classList.add('playing'); setCur(i); await new Promise(r => setTimeout(r, 1200));
            const bar = $('#reader .bar').getBoundingClientRect().bottom, pl = $('#player').getBoundingClientRect().top, hd = document.getElementById('t' + i).getBoundingClientRect(), v = document.getElementById('v' + i).getBoundingClientRect();
            PL.on = false; stopAudio(); return [Math.round(hd.top - bar), Math.round(pl - v.top), i]; })()""")
        check('playing: a section’s blue title stays in view above its first verse', 0 <= sh[0] <= 30 and sh[1] > 0, sh)
        nu = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); }
            const a = AUT[0], i = a[10][0], o = a[12][0]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); setTime(i, 1, a[10][1]); const s0 = SRC.au.at[IT[i].id][1]; setTime(i, 2, s0 + 3); rerenderItem(i);
            const v = document.getElementById('v' + i), has = !!v.querySelector('.tgrp .tn'), two = v.querySelectorAll('.tgrp .tn').length, other = !!document.getElementById('v' + o)?.querySelector('.tgrp .tn'), dup = !!document.querySelector('#rBody [data-a=tplay]');
            S.timing.step = 0.5; v.querySelector('.tgrp [data-k="1"][data-d="1"]').click(); const s1 = SRC.au.at[IT[i].id][1];
            document.getElementById('v' + i).querySelector('.tgrp [data-k="2"][data-d="-1"]').click(); const e1 = SRC.au.at[IT[i].id][2];
            const snipSet = PL.on && PL.snip != null && Math.abs(PL.snip - SRC.au.at[IT[i].id][2]) < 0.01;   // the end's preview plays up to the new end
            stopAudio(); S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources();
            if (!snipSet) return 'no preview';
            return [has, two, other, dup, Math.round((s1 - s0) * 10) / 10, Math.round((e1 - s0) * 10) / 10]; })()""")
        check('timing: a marked verse has ±0.5 s for its start and end; others do not; no second ▶', nu == [True, 4, False, False, 0.5, 2.5], nu)
        row = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); }
            const a = AUT[0], i = a[10][0]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); setTime(i, 1, a[10][1]); setTime(i, 2, SRC.au.at[IT[i].id][1] + 3); rerenderItem(i);
            const bs = [...document.getElementById('v' + i).querySelectorAll('.tmark .tgrp button')].map(b => Math.round(b.getBoundingClientRect().top));
            S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return bs; })()""")
        check('timing: − Starts now + and − Ends now + sit on one line at phone width', len(row) == 6 and max(row) - min(row) < 4, row)
        link = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); }
            const a = AUT[0], i = a[10][0], n = a[11][0]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); setTime(i, 1, a[10][1]); const s0 = SRC.au.at[IT[i].id][1]; setTime(n, 1, s0 + 4); setTime(n, 2, s0 + 7); setTime(i, 2, s0 + 4);
            setTime(i, 2, s0 + 4.5); const ns = SRC.au.at[IT[n].id][1] - s0, ie = SRC.au.at[IT[i].id][2] - s0;
            setTime(n, 1, s0 + 4.2); const ie2 = SRC.au.at[IT[i].id][2] - s0;
            S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return [ie, ns, ie2].map(x => Math.round(x * 10) / 10); })()""")
        check('timing: an end pushed past the next start moves that start along; a start pulled back moves the previous end', link == [4.5, 4.5, 4.2], link)
        # a send bigger than one GitHub issue: the button names its parts, and "publish" goes with the last part only
        sp = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home');
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}), keepSent = JSON.stringify(S.timing.sent[tkey()] || {}), keepPub = JSON.stringify(S.timing.publish || {});
            const a = AUT[0].concat(AUT[1] || []), fx = {}; a.slice(0, SEND_MAX + 10).forEach(([i, s0], k) => { fx[IT[i].id] = [SRC.au.at[IT[i].id][0], Math.round((s0 + 0.3) * 10) / 10, null]; });
            S.timing.fix[tkey()] = fx; S.timing.sent[tkey()] = {}; (S.timing.publish = S.timing.publish || {})[tkey()] = true; save(); buildAudio();
            const urls = [], open0 = window.open; window.open = u => { urls.push(u); return null; };
            const label1 = (timingHTML().match(/id="tSend"[^>]*>(.*?)<\/button>/) || [])[1] || '';
            sendStarts(); const label2 = (timingHTML().match(/id="tSend"[^>]*>(.*?)<\/button>/) || [])[1] || ''; sendStarts();
            window.open = open0; const pub = urls.map(u => decodeURIComponent(u).includes('"publish":true'));
            const left = Object.keys(pendingStarts()).length, still = !!(S.timing.publish || {})[tkey()];
            S.timing.fix[tkey()] = JSON.parse(keep); S.timing.sent[tkey()] = JSON.parse(keepSent); S.timing.publish = JSON.parse(keepPub); S.timing.on = false; save(); applyTiming(); await loadSources();
            return [urls.length, pub, /part 1 of 2|भाग १, कुल २/.test(label1), /part/.test(label2), left, still]; })()""")
        check('timing: a send of two parts names them on the button; "publish" goes with the last part only', sp == [2, [False, True], True, False, 0, False], sp)
        # ---- audio timing: the order rule in the app and in the
        # generator give the same figures for the same marks; every write path keeps the order of the text ----
        T0 = "S.timing.on = true; applyTiming(); await openWork('shri-rudram', true); await loadSources(); show('home'); { const A = SRC.au; A.at0 = Object.fromEntries(Object.entries(A.at0).map(([k, v]) => [k, v.slice(0, 2)])); A.confirmed = []; A.confirmedSet = new Set(); A.toHearSet = new Set(Object.keys(A.at0)); A.filled = []; A.filledSet = new Set(); A.before_ordering = {}; buildAudio(); } const keep = JSON.stringify(S.timing.fix[tkey()] || {}); PL.on = false; stopAudio();"
        T1 = "S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources();"
        # the same marks give the same times in the app (buildAudio) and in the library (tools/audio/ordering_forward_only.py, used by make_timings.py)
        random.seed(20261020); bad = []
        for leaf, trail in leaves(shelf):
            wid = leaf['work']
            await ev(f"(async () => {{ S.timing.on = true; applyTiming(); await openWork({json.dumps(wid)}, true); await loadSources(); }})()")
            for sid in await ev("srcList('au').map(s => s.id)"):
                await ev(f"(async () => {{ (S.src[W.id] = S.src[W.id] || {{}}).au = {json.dumps(sid)}; await loadSources(); }})()")
                A = await ev("({at: SRC.au.at0, tracks: SRC.au.tracks, filled: SRC.au.filled || [], confirmed: SRC.au.confirmed || [], before_ordering: SRC.au.before_ordering || {}})")
                items = await ev("IT.map(x => [x.id, x.v.join('').length])"); IDX = {x[0]: i for i, x in enumerate(items)}; guess = set(A['filled'])
                pub = await ev("(() => { delete S.timing.fix[tkey()]; buildAudio(); return SRC.au.at; })()")
                if pub != A['at']: bad.append((wid, sid, 'published', [(k, A['at'][k], pub.get(k)) for k in A['at'] if A['at'][k] != pub.get(k)][:3]))
                for trial in range(8):   # marks near and far from the published times, with and without ends, out of order too
                    fix = {}
                    for ti, tr in enumerate(A['tracks']):
                        ids = [k for k, v in A['at'].items() if v[0] == ti and k in IDX]
                        for k in random.sample(ids, min(len(ids), random.choice([1, 3, 6]))):
                            st = max(0, round(A['at'][k][1] + random.uniform(-25, 25), 1)); fix[k] = [ti, st, round(st + random.uniform(0.5, 30), 1) if random.random() < 0.5 else None]
                    got = await ev(f"(() => {{ S.timing.fix[tkey()] = {json.dumps(fix)}; buildAudio(); return {{at: SRC.au.at, ordered: [...SRC.au.ordered]}}; }})()")
                    base = {k: ([v[0], A['before_ordering'][k]] + v[2:]) if k in A['before_ordering'] else v for k, v in A['at'].items()}; base.update(fix); exp = {}; moved = []; ownset = set(A['confirmed']) | set(fix)
                    for ti, tr in enumerate(A['tracks']):
                        rows, mv = ORDER.keep_order(sorted([[IDX[k], v[1], v[2] if len(v) > 2 and v[2] is not None else None] for k, v in base.items() if v[0] == ti and k in IDX]), lambda i: items[i][0] in ownset, lambda i: items[i][0] not in guess, lambda i: max(8, items[i][1]), tr.get('end', tr['dur']))
                        for i, st, en in rows: exp[items[i][0]] = [ti, st, en] if en is not None else [ti, st]
                        moved += [items[i][0] for i in mv]
                    diff = [(k, got['at'].get(k), exp.get(k)) for k in set(exp) | set(got['at']) if got['at'].get(k) != exp.get(k)]
                    if diff or set(moved) != set(got['ordered']): bad.append((wid, sid, trial, diff[:3], sorted(set(moved) ^ set(got['ordered']))[:3]))
                await ev("delete S.timing.fix[tkey()]; delete S.src[W.id].au; buildAudio()")
        await ev("(async () => { S.timing.on = false; applyTiming(); await loadSources(); })()")
        check('timing: the app and the library place the same times for the same marks (every recording, 8 random sets each)', not bad, bad[:2])
        # Undo (↶, the verse's bottom-left corner) redraws the verse (no more − / +, not "yours") and the neighbours it had moved
        un = await ev("""(async () => { """ + T0 + """
            const a = AUT[0], i = a[10][0], n = a[11][0]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            setTime(i, 1, a[10][1]); setTime(i, 2, a[11][1] + 2); clearStart(n); const nMoved = SRC.au.at[IT[n].id][1];   // the end gave n a start; Undo on n leaves it an estimate placed after the end
            const b = document.getElementById('v' + i).querySelector('.vundo [data-a=tundo]'); if (!b) return 'no undo';   // ↶, the verse's bottom-left corner
            b.click(); await new Promise(r => setTimeout(r, 200));
            const v = document.getElementById('v' + i), r = [!!myStarts()[IT[i].id], v.querySelectorAll('.tgrp .tn').length, /yours|आपका/.test(v.querySelector('.tinfo').textContent), document.getElementById('v' + n).querySelector('.tinfo').textContent.includes(fmtT(SRC.au.at[IT[n].id][1])), nMoved !== SRC.au.at[IT[n].id][1]];
            """ + T1 + """ return r; })()""")
        check('timing: ↶ under the verse redraws it and the neighbour it had moved', un == [False, 0, False, True, True], un)
        # "Until next" on a verse that has no end does nothing (the estimated start does not become "yours")
        unx = await ev("""(async () => { """ + T0 + """ const i = AUT[0][10][0]; const r = [setTime(i, 2, null), !!myStarts()[IT[i].id]]; """ + T1 + """ return r; })()""")
        check('timing: Until next on a verse without an end changes nothing', unx == [False, False], unx)
        # order between verses confirmed: a start at or past the next set start (unsent) removes that start, one at or before
        # the previous set start removes that one (what you hear now wins); between them it simply moves
        ordr = await ev("""(async () => { """ + T0 + """ const a = AUT[0], p = a[10][0], i = a[11][0], n = a[12][0], s0 = Math.round(a[10][1] * 10) / 10, has = q => !!myStarts()[IT[q].id];
            setTime(p, 1, s0); setTime(n, 1, s0 + 20); setTime(i, 1, s0 + 10); const r0 = [setTime(i, 1, s0 + 19), has(p), has(n)];
            setTime(i, 1, s0 + 20.5); const r1 = [has(p), has(n), Math.abs(SRC.au.at[IT[i].id][1] - (s0 + 20.5)) < 0.05];
            setTime(i, 1, s0 - 1); const r2 = [has(p), Math.abs(SRC.au.at[IT[i].id][1] - (s0 - 1)) < 0.05];
            """ + T1 + """ return [r0, r1, r2]; })()""")
        check('timing: a start out of order with an unsent set start removes that start; between them it moves', ordr == [[None, True, True], [True, False, True], [False, True]], ordr)
        # an end carried into the next verse is refused when it would squeeze that verse against the verse after it
        chain = await ev("""(async () => { """ + T0 + """ const a = AUT[0], i = a[10][0], n = a[11][0], nn = a[12][0], s = Math.round(a[10][1] * 10) / 10;
            setTime(i, 1, s); setTime(n, 1, s + 10); setTime(nn, 1, s + 14);
            const r = [setTime(i, 2, s + 15), Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10, setTime(i, 2, s + 12), Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10];
            """ + T1 + """ return r; })()""")
        check('timing: an end pushed past the next start carries it, but not into the verse after next', chain == [False, 10, None, 12], chain)
        # the link skips estimates in between: a start pulled back pulls the previous *set* end back, even with a guess between them
        skip = await ev("""(async () => { """ + T0 + """ const a = AUT[0], p = a[10][0], x = a[12][0], s = Math.round(a[10][1] * 10) / 10;
            setTime(p, 1, s); setTime(p, 2, s + 10); clearStart(a[11][0]); setTime(x, 1, s + 12); setTime(x, 1, s + 8);   // the end gave a[11] a start; Undo makes it an estimate again
            const r = [Math.round((SRC.au.at[IT[p].id][2] - s) * 10) / 10, SRC.au.at[IT[a[11][0]].id][1] >= s + 8 - 0.01 && SRC.au.at[IT[a[11][0]].id][1] <= s + 8.01];
            """ + T1 + """ return r; })()""")
        check('timing: a start pulled back pulls the previous set end back across an estimate, which sits between them', skip == [8, True], skip)
        # a verse of another recording: marking it while this one plays is refused (the time would belong to the wrong recording)
        trk = await ev("""(async () => { """ + T0 + """ if (AUT.length < 2) return 'one track'; const i = AUT[0][5][0]; PL.on = true; PL.t = 1; ytOK = true;
            const r = [setTime(i, 1, 50), !!myStarts()[IT[i].id]]; PL.on = false; ytOK = false; """ + T1 + """ return r; })()""")
        check('timing: a verse of another recording cannot be marked while this one plays', trk == [False, False], trk)
        # after a short seek back (− on an end), the player's first report is still the old time: it is not taken as arrived
        stale = await ev("(() => { PL.seekT = null; ytInfo.t = 100; seekGuard(97.5); ytInfo.t = 100; const a = playTime(); ytInfo.t = 97.6; const b = playTime(); return [a, b]; })()")
        check('timing: the old time reported after a short seek back is held until the player really moves', stale == [97.5, 97.6], stale)
        # the moment of a tap right after a seek is taken from the asked-for time, not the player's stale report
        tap = await ev("(() => { PL.seekT = null; ytInfo.t = 40; ytInfo.at = performance.now() - 2000; ytInfo.st = 1; seekGuard(300); ytInfo.t = 40; const t = nowAt(); ytInfo.st = -1; PL.seekT = null; return t; })()")
        check('timing: Starts now right after ▶ uses the asked-for time, not the stale one', 299.6 <= tap <= 300.0, tap)
        # a time already in the library counts as confirmed: it shows − / +, and a neighbour's end pushed past it carries it along
        pubown = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('shirdi-sai-dhoop-aarti', true); (S.src[W.id] = S.src[W.id] || {}).au = 'pramod-medhi-times'; await loadSources(); show('home');
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); delete S.timing.fix[tkey()]; buildAudio(); const own = SRC.au.confirmed || []; if (own.length < 3) return 'no own';
            const i = ID[own[1]], n = ID[own[2]]; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            const bar = markBar(i), ns = SRC.au.at[own[2]][1]; setTime(i, 2, ns + 1);
            const r = [bar.includes('data-a="tn"'), /sent|भेजा/.test(bar), Math.round(SRC.au.at[own[2]][1] * 10) / 10 === Math.round((ns + 1) * 10) / 10, !!myStarts()[own[2]]];
            S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return r; })()""")
        check('timing: a time already in the library shows − / + and is carried along like one set here', pubown == [True, True, True, True], pubown)
        # the light follows a start placed again by the order rule, as with Audio timing off, and then the next heard one
        mv = await ev("""(async () => { S.timing.on = true; applyTiming(); await openWork('manas', true); await loadSources(); show('home');
            const keep = JSON.stringify(S.timing.fix[tkey()] || {}); delete S.timing.fix[tkey()]; buildAudio(); const a = AUT[0]; let k = a.findIndex((x, q) => q > 5 && [0, 1, 2].every(d => !toHear(a[q + d][0]) && !ownAt(IT[a[q + d][0]].id)) && a[q + 2][1] - a[q][1] > 8);   // three heard verses, none confirmed (the owner's sent times would be kept, not placed again) if (k < 0) return 'no run';
            const x = a[k][0], y = a[k + 1][0], z = a[k + 2][0], ys = a[k + 1][1], zs = a[k + 2][1]; setTime(x, 1, ys + 1);   // x starts after y's heard start: y is placed again
            const moved = toHear(y) && SRC.au.at[IT[y].id][1] > ys; PL.on = true; PL.t = 0; PL.end = null; ytOK = true; PL.seekT = null; PL.cur = x; ytInfo.t = SRC.au.at[IT[y].id][1] + 0.3; tick(); const lit = PL.cur;
            ytInfo.t = zs + 0.3; tick(); const lit2 = PL.cur; PL.on = false; ytOK = false; S.timing.fix[tkey()] = JSON.parse(keep); S.timing.on = false; save(); applyTiming(); await loadSources(); return [moved, lit === y, lit2 === z]; })()""")
        check('timing: the light moves to a start that was placed again, as with Audio timing off, and follows the next heard one', mv == [True, True, True], mv)
        # the library's workflow (tools/audio/apply_confirmed_times.py): a second send that gives a moved verse its own start back is applied
        # (on a recording timed only from its transcript: the fixture tools/site/fixtures/shirdi-transcribed, placed in a temporary library)
        tmp = tempfile.mkdtemp(); wp = 'hinduism/aarti/shirdi-sai/dhoop-aarti'; sp = 'tools/works/shirdi-sai-dhoop-aarti/audio/pramod-medhi'
        os.makedirs(os.path.join(tmp, 'library', wp, 'audio')); shutil.copy(os.path.join(ROOT, 'library', wp, 'work.json'), os.path.join(tmp, 'library', wp)); shutil.copytree(os.path.join(ROOT, 'tools/site/fixtures/shirdi-transcribed'), os.path.join(tmp, sp))
        env = dict(os.environ, SCRIPTURES_REPO=tmp); out = []
        r0 = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/audio/make_timings.py'), os.path.join(tmp, sp)], env=env, capture_output=True, text=True)
        raw = json.load(open(os.path.join(tmp, 'library', wp, 'audio', 'pramod-medhi.json')))['at']
        for end in (100, 60):   # the first send pushes the heard verses after pad1 to 100; the second lets pad3 (heard at 65.6) return to its own start
            body = os.path.join(tmp, 'body.txt'); open(body, 'w').write('```json\n' + json.dumps({'path': wp, 'source': 'pramod-medhi', 'starts': {'QKf_JPbN6Lw': {'aarti.pad1': [30.6, end]}}}) + '\n```\n')
            r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/audio/apply_confirmed_times.py'), body], env=env, capture_output=True, text=True); out.append((r.returncode, r.stdout.strip().split('\n')[-1]))
        after = json.load(open(os.path.join(tmp, 'library', wp, 'audio', 'pramod-medhi.json')))['at']; shutil.rmtree(tmp)
        check('timing: a second send that lets a moved verse go back to its own start is applied by the workflow', r0.returncode == 0 and out[0][0] == 0 and out[1][0] == 0 and after['aarti.pad3'] == raw['aarti.pad3'] and 60 < raw['aarti.pad3'][1] < 100, (r0.stderr[-200:], out, raw.get('aarti.pad3'), after.get('aarti.pad3')))
        # the Japji Sahib offers the Granth's recordings of Ang 1–8 (docs/PLAYBOOK.md §8, "A bani taken from the Granth"), the
        # Granth's default, Sehaj Path Kirtan, its default too; every time is the Granth's (the owner's confirmed starts included), and
        # a start sent from the Japji's page goes to the Granth's recording and comes back to the Japji
        GP, JP = 'sikhism/gurbani/guru-granth-sahib', 'sikhism/gurbani/guru-nanak-dev/japji-sahib'
        jw = json.load(open(os.path.join(ROOT, 'library', JP, 'work.json'))); jids = [x['id'] for x in jw['items']]
        same = {}
        for s in sorted(os.listdir(os.path.join(ROOT, 'tools/works/guru-granth-sahib/audio'))):
            ga = os.path.join(ROOT, 'library', GP, 'audio', s + '.json')
            if not os.path.isdir(os.path.join(ROOT, 'tools/works/guru-granth-sahib/audio', s)) or not os.path.exists(ga): continue
            G_, J_ = json.load(open(ga)), json.load(open(os.path.join(ROOT, 'library', JP, 'audio', s + '.json'))) if os.path.exists(os.path.join(ROOT, 'library', JP, 'audio', s + '.json')) else None
            if not any(i in G_['at'] for i in jids): continue
            at = lambda A, i: (A['tracks'][A['at'][i][0]]['yt'], A['at'][i][1:]) if i in A['at'] else None
            same[s] = bool(J_) and all(at(G_, i) == at(J_, i) for i in jids) and set(G_.get('confirmed', [])) & set(jids) <= set(J_.get('confirmed', []))
        dflt = await ev("""(async () => { delete S.src['japji-sahib']; await openWork('japji-sahib', true); await loadSources(); return [(W.sources.au || []).map(s => s.id), SRC.au && SRC.au.meta.id]; })()""")
        check('Japji Sahib: the Granth\'s recordings of Ang 1–8 with the Granth\'s times, Sehaj Path Kirtan its default', same and all(same.values()) and dflt[0][0] == 'sehaj-path-kirtan' and dflt[1] == 'sehaj-path-kirtan', (same, dflt))
        tmp = tempfile.mkdtemp(); ga = os.path.join(ROOT, 'library', GP, 'audio', 'sehaj-path-kirtan.json')
        for p in (GP, JP): os.makedirs(os.path.join(tmp, 'library', p, 'audio')); shutil.copy(os.path.join(ROOT, 'library', p, 'work.json'), os.path.join(tmp, 'library', p))
        shutil.copy(ga, os.path.join(tmp, 'library', GP, 'audio'))
        for w in ('guru-granth-sahib', 'japji-sahib'):
            os.makedirs(os.path.join(tmp, 'tools/works', w, 'audio')); shutil.copy(os.path.join(ROOT, 'tools/works', w, 'work.json'), os.path.join(tmp, 'tools/works', w))
            shutil.copytree(os.path.join(ROOT, 'tools/works', w, 'audio/sehaj-path-kirtan'), os.path.join(tmp, 'tools/works', w, 'audio/sehaj-path-kirtan'), ignore=shutil.ignore_patterns('alignment'))   # the times alone, not MMS's merge (minutes)
        env = dict(os.environ, SCRIPTURES_REPO=tmp)
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools/audio/make_timings.py'), os.path.join(tmp, 'tools/works/japji-sahib/audio/sehaj-path-kirtan')], env=env, capture_output=True)
        J0 = json.load(open(os.path.join(tmp, 'library', JP, 'audio', 'sehaj-path-kirtan.json'))); k, t0 = J0['at']['p5'][0], J0['at']['p5'][1]
        body = os.path.join(tmp, 'body.txt'); open(body, 'w').write('```json\n' + json.dumps({'path': JP, 'source': 'sehaj-path-kirtan', 'starts': {J0['tracks'][k]['yt']: {'p5': round(t0 + 0.5, 2)}}}) + '\n```\n')
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/audio/apply_confirmed_times.py'), body], env=env, capture_output=True, text=True)
        got = [json.load(open(os.path.join(tmp, 'library', p, 'audio', 'sehaj-path-kirtan.json')))['at']['p5'][1] for p in (GP, JP)]
        own = json.load(open(os.path.join(tmp, 'tools/works/guru-granth-sahib/audio/sehaj-path-kirtan/confirmed.json'))).get(J0['tracks'][k]['yt'], {}).get('p5'); shutil.rmtree(tmp)
        # a bani is found by its name in the Granth's search (docs/PLAYBOOK.md §6, Bani): offered above the results, it opens that bani's verses
        bq = await ev("""(async () => { await openWork('guru-granth-sahib', true); const r = ['asa di vaar', 'anand', 'sukhmani', 'ਅਨੰਦ', 'japji'].map(q => nameHits(q, /[a-z]/i.test(q)).map(h => h.key));
            const G = GROUP['bani.asa-di-vaar']; return r.concat([[IT[G.list[0]].id, IT[G.list[G.list.length - 1]].id]]); })()""")
        check('Sri Guru Granth Sahib: a bani is found by its name (Asa Di Vaar, Anand, Sukhmani, ਅਨੰਦ, Japji) and holds its verses',
              'bani.asa-di-vaar' in bq[0] and 'bani.anand-sahib' in bq[1] and 'bani.sukhmani-sahib' in bq[2] and 'bani.anand-sahib' in bq[3] and 'bani.japji-sahib' in bq[4] and bq[5] == ['462.1', '475.5'], bq)
        check('timing: a start sent from the Japji Sahib\'s Sehaj Path Kirtan is set on the Granth\'s recording and comes back to the Japji', r.returncode == 0 and got == [round(t0 + 0.5, 2)] * 2 and own == round(t0 + 0.5, 2), (r.stdout[-300:], got, own))
        # ---- flow and navigation ----
        # a saved place at a verse no longer in the text: the reader is not broken after a refresh; the place is dropped
        await ev("(async () => { await openWork('ramraksha', true); show('home'); openReader('k', 0); })()"); await pg.wait_for_timeout(600)
        await ev("WS().last = {org: 'k', i: 999, id: 'gone.1'}; WS().pos = {k: 999}; save(); history.replaceState(Object.assign({}, history.state, {r: {org: 'k', id: 'gone.1'}}), '')")   # the place on this phone and in the page's history entry
        n_err = len(errs); await pg.reload(); await pg.wait_for_timeout(3000)
        st = await ev("[CURVIEW, document.querySelector('#loading').hidden, S.w.ramraksha.last, Object.keys(S.w.ramraksha.pos).length]")
        check('a saved place at a removed verse is dropped; the work page opens instead of an empty reader', st == ['home', True, None, 0] and len(errs) == n_err, (st, errs[n_err:]))
        # "Play all" across two recordings keeps "the whole work" and the finishing message
        wh = await ev("""(async () => { await openWork('manas', true); show('home'); playRange('k', 0, IT.length - 1); const w0 = PL.whole; PL.on = true; ytOK = true; onEnded(); const r = [w0, PL.whole, PL.t];
            const P = PLANS[0]; let d = 1; for (; d <= P.n; d++){ const [a, b] = dayRange(P.id, d); const t = SRC.au.at[IT[firstAu(a, b)].id][0]; if (SRC.au.tracks[t].li < b) break; } if (d > P.n) return r.concat(['no day spans two recordings']);
            const [a, b] = dayRange(P.id, d); playRange(P.id, a, b); const m0 = PL.endMsg; onEnded(); r.push(m0 !== '' && PL.endMsg === m0 && PL.end === b); stopAudio(); ytOK = false; return r; })()""")
        check('a reading that goes on in the next recording keeps what was asked for (whole work, the day and its message)', wh == [True, True, 1, True], wh)
        # the search page: clearing the box adds no history entry; Back to a library search keeps its kind and query
        await ev("libPath = []; show('library'); window.__pushes = 0; if (!history.__wrapped){ const o = history.pushState.bind(history); history.pushState = (...a) => { window.__pushes++; o(...a); }; history.__wrapped = 1; }")   # the browser caps history.length, so the pushes are counted
        await ev("openSearch('lib')"); await pg.fill('#q', 'ram'); await pg.wait_for_timeout(400); await pg.fill('#q', ''); await pg.wait_for_timeout(400); await pg.fill('#q', 'rudram'); await pg.wait_for_timeout(400); await pg.fill('#q', ''); await pg.wait_for_timeout(400)
        check('clearing the search box adds no history entry', await ev("window.__pushes") == 1, await ev("window.__pushes"))
        await pg.fill('#q', 'rudram'); await pg.wait_for_timeout(500)
        await (await pg.query_selector('#sRes [data-hit]')).click(); await pg.wait_for_timeout(1800)
        await pg.go_back(); await pg.wait_for_timeout(900)
        bs = await ev("[CURVIEW, SCOPE, document.querySelector('#q').value, document.querySelector('#scope').hidden, document.querySelectorAll('#sRes [data-hit]').length > 0]")
        check('Back from a work found by a library search returns to that search, its query and results kept', bs == ['search', 'lib', 'rudram', True, True], bs)
        # transliteration is a switch on the More settings page, seen in the reader afterwards; a source is offered only where
        # there is a choice
        hide = await ev("(async () => { await openWork('ramraksha', true); show('home'); S.settings.tr = false; save(); show('settings'); await new Promise(r => setTimeout(r, 200)); return [!!document.querySelector('#setBody #str'), [...document.querySelectorAll('#setBody select[data-src]')].every(x => x.options.length > 1)]; })()")
        check('More settings: the Transliteration switch; every source offered has a choice', hide == [True, True], hide)
        await ev("document.querySelector('#str').click()"); await pg.wait_for_timeout(200)
        on1 = await ev("S.settings.tr === true")
        await ev("openReader('k', 0)"); await pg.wait_for_timeout(500)
        cap = await ev("[S.settings.tr, document.querySelectorAll('#reader .tr').length > 0, document.querySelectorAll('#rLayers button').length]")
        await ev("S.settings.tr = false; save(); refreshReader()")
        check('More settings › Transliteration turns the Roman text on under the verses; the capsule keeps its four buttons', on1 and cap == [True, True, 4], cap)
        pin = await ev("""(async () => { S.timing.on = false; applyTiming(); await openWork('manas', true); show('home'); openReader('k', 30); await new Promise(r => setTimeout(r, 700));
            stopAudio(); ytOK = false; PL.seekT = null; PL.on = true; PL.cur = -1; let err = ''; try { setCur(34); } catch (e) { err = String(e); } await new Promise(r => setTimeout(r, 1200));   // a quiet player: the tick must not move the light meanwhile (it did on CI)
            const bar = document.querySelector('#reader .bar').getBoundingClientRect().bottom, v = document.getElementById('v34'); if (!v){ PL.on = false; return ['no v34', err, CURVIEW, R.a, R.b, document.querySelectorAll('#rBody .verse').length, PL.cur, !!SRC.au, W && W.id]; } const pv = v.previousElementSibling;
            const t = (pv && pv.classList.contains('vtype') ? pv : v).getBoundingClientRect().top, nx = document.getElementById('v35').getBoundingClientRect().top;
            PL.on = false; return [Math.round(t - bar), nx < innerHeight]; })()""")
        check('playing: the verse being recited is kept at the top, the next verse in view below it', pin[0] != 'no v34' and 0 <= pin[0] <= 12 and pin[1], pin)
        # one caupāī per item: Gita Press's joint caupāīs are split; old ids, places and notes follow
        sp = await ev("""(async () => { W = null; await openWork('manas', true); const g = srcList('hi').find(s => /gitapress/.test(s.file)), hi = g && await getJSON(W.path + '/' + g.file), m = id => ((hi && hi.m[id]) || [''])[0];
            return [ID['bal.6.cau3-5'] == null, ['bal.6.cau3', 'bal.6.cau4', 'bal.6.cau5'].every(id => ID[id] != null), /चौपाई ५/.test(m('bal.6.cau3')), /३-५/.test(m('bal.6.cau5')), IT[ID['bal.6.cau5']].v.length]; })()""")
        check('Mānas: joint caupāīs are separate verses; Gita Press\'s joint meaning sits under the last', sp == [True, True, True, True, 1], sp)
        mv = await ev("""(async () => { const me = ME(); me.notes['manas:bal.6.cau3-5'] = [{t: 'n', ts: 1}]; me.bm['manas:bal.6.cau3-5'] = 2; me.fix['manas:hi-gitapress:bal.6.cau3-5'] = {m: 'x'};
            const old = ID['bal.6.do6'] - 3; S.w.manas.last = {org: 'k', i: old}; S.w.manas.pos = {k: old}; save(); W = null; await openWork('manas', true);
            const r = [!!me.notes['manas:bal.6.cau3'], !!me.bm['manas:bal.6.cau3'], !!me.fix['manas:hi-gitapress:bal.6.cau5'], !me.notes['manas:bal.6.cau3-5'], S.w.manas.last.id];
            delete me.notes['manas:bal.6.cau3']; delete me.bm['manas:bal.6.cau3']; delete me.fix['manas:hi-gitapress:bal.6.cau5']; save(); return r; })()""")
        check('Mānas: notes, bookmarks, corrections and an old place follow the split', mv == [True, True, True, True, 'bal.6.do6'], mv)
        for v in ('vidhi', 'bookmarks', 'settings'):
            hz = await ev(f"""(async () => {{ await openWork('manas', true); show('{v}'); await new Promise(r => setTimeout(r, 300));
                const sec = document.getElementById('{v}'), b = sec.querySelector('.bar .wrap'), s0 = S.settings.size; sec.querySelector('.szp').click(); const s1 = S.settings.size; sec.querySelector('.szm').click();
                return [!!sec.querySelector('.bar .lyr'), s1 === s0 + 2, b.scrollWidth <= b.clientWidth + 1]; }})()""")
            check(f'{v}: text size and हिं · En in the header, and it fits', hz == [True, True, True], hz)
        tm = await ev("""(async () => { show('library'); document.querySelector('#libMenu').click(); await new Promise(r => setTimeout(r, 300));
            const b = document.querySelector('#sheetBody [data-tour]'); if (!b) return 'no button'; b.click(); await new Promise(r => setTimeout(r, 300));
            const on = !document.querySelector('#tour').hidden; closeTour(); const inSet = (show('settings'), /Show the tour|परिचय फिरसे/.test(document.querySelector('#setBody').innerText)); return [on, inSet]; })()""")
        check('☰ › Take the tour starts the tour; More settings does not have it', tm == [True, False], tm)
        # ☰ › Share the app (on every page): the phone's share sheet gets a short description, the store app and the website
        await ev("show('library'); window.__shared = null; Object.defineProperty(navigator, 'share', {configurable: true, value: async d => { window.__shared = d; }})")
        await (await pg.query_selector('#libMenu')).click(); await pg.wait_for_timeout(300)
        await (await pg.query_selector('#sheetBody [data-m=share]')).click(); await pg.wait_for_timeout(600)
        sh = await ev("(() => { const t = (window.__shared || {}).text || ''; return [t.trim().endsWith(location.origin + '/get'), (t.match(/https?:\\/\\//g) || []).length, /Free, no ads|निःशुल्क, बिना विज्ञापन/.test(t)]; })()")
        await ev("delete navigator.share")
        check('☰ › Share the app shares a description and one link, <site>/get', sh == [True, 1, True], sh)
        # <site>/get: a chat app's card (title, description, icon); an Android phone goes on to the Play Store, anything else to the site
        card = await ev("Promise.all([fetch('get/').then(r => r.text()), fetch('app/share-card.png').then(r => r.ok)]).then(([h, img]) => img && ['og:title', 'og:description', 'og:image'].every(k => h.includes('property=\"' + k + '\"')) && h.includes('share-card.png') && h.includes('property=\"og:description\" content=\"Shri Ramcharitmanas, Vedas, Puranas, Upanishads, Gurbani\"'))")
        dest = {}
        AND = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 Chrome/130 Mobile Safari/537.36'
        for ua, tag in ((AND, 'android'), ('Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148', 'iphone'), (AND, 'in-app')):
            cx = await b.new_context(user_agent=ua); gp = await cx.new_page(); seen = []
            if tag == 'in-app': await gp.add_init_script("window.matchMedia = q => ({matches: /standalone/.test(q), addEventListener(){}, removeEventListener(){}})")   # opened inside the Android app
            async def to_store(r): seen.append(r.request.url); await r.abort()   # the store itself is never opened
            await gp.route('https://play.google.com/**', to_store)
            try: await gp.goto(url + 'get/', wait_until='domcontentloaded'); await gp.wait_for_timeout(800)
            except Exception: pass
            dest[tag] = 'play' if seen and 'org.craadle.scriptures.hinduism' in seen[0] else 'site' if gp.url == url else gp.url
            await cx.close()
        check('<site>/get: a link card for chat apps (picture app/share-card.png, the shelves in English under it); Android goes to the Play Store, an iPhone to the website, and inside the app to the library, never the store', [card, dest.get('android'), dest.get('iphone'), dest.get('in-app')] == [True, 'play', 'site', 'site'], [card, dest])
        ft = await ev("""(async () => { await openWork('manas', true); show('home'); openReader('k', 30); await new Promise(r => setTimeout(r, 500));
            document.querySelector('#rMid').click(); await new Promise(r => setTimeout(r, 300)); const ok = document.querySelector('#sheet').classList.contains('on') && !!document.querySelector('#sheetBody .secs [data-to]'); closeSheet(); return ok; })()""")
        check('reader: tapping the footer opens the section picker', ft)
        # the footer has broken before (a tap passed the click event on as the part): tap it the way a finger does
        # (Playwright refuses to tap what is hidden or covered), in every work, and pick the last section listed: the
        # reader must move there. (While reciting, the player bar takes the footer's place, by design.)
        for leaf, trail in leaves(shelf):
            wid = leaf['work']
            for with_player in (False,):
                await ev(f"""(async () => {{ closeSheet(); await openWork({json.dumps(wid)}, true); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 400));
                    if ({'true' if with_player else 'false'}) {{ $('#player').hidden = false; document.body.classList.add('playing'); }} }})()""")
                try:
                    await pg.click('#rMid', timeout=3000); await pg.wait_for_timeout(400)
                    opened = await ev("document.querySelector('#sheet').classList.contains('on') && document.querySelectorAll('#sheetBody .secs [data-to]').length")
                    to = await ev("(() => { const b = [...document.querySelectorAll('#sheetBody .secs [data-to]')]; return b.length ? +b[b.length - 1].dataset.to : null; })()")
                    if to is not None: await pg.click('#sheetBody .secs [data-to="%d"]' % to, timeout=3000); await pg.wait_for_timeout(700)
                    got = await ev(f"[!document.querySelector('#sheet').classList.contains('on'), (() => {{ const el = document.getElementById('v{to}'); if (!el) return false; const r = el.getBoundingClientRect(); return r.top >= 0 && r.top < innerHeight - 80; }})()]")
                    res = [bool(opened), got]
                except Exception as e:
                    res = repr(e)[:120]
                await ev("(() => { closeSheet(); $('#player').hidden = true; document.body.classList.remove('playing'); })()")
                check(f'{wid}: a tap on the reader footer opens the sections and a tap on the last one goes there' + (' (player open)' if with_player else ''), res == [True, [True, True]], res)
        bd = await ev("""(async () => { const me = ME(); me.bm[KEY(IT[40].id)] = 1; me.bm[KEY(IT[41].id)] = 2; save(); show('bookmarks'); await new Promise(r => setTimeout(r, 300));
            const n0 = document.querySelectorAll('#bmBody [data-del]').length; document.querySelector('#bmBody [data-del="40"]').click(); await new Promise(r => setTimeout(r, 300));
            const r = [n0, document.querySelectorAll('#bmBody [data-del]').length, !me.bm[KEY(IT[40].id)], !!me.bm[KEY(IT[41].id)]]; delete me.bm[KEY(IT[41].id)]; save(); return r; })()""")
        check('bookmarks: each bookmark can be removed on its own', bd == [2, 1, True, True], bd)
        # "Read the bookmarked verses": only they, as the reader shows a verse (meanings, ▶), in the work's order; ‹ comes back
        last = await ev("(() => { const me = ME(), l = IT.length - 1; [40, 43, l].forEach((i, n) => me.bm[KEY(IT[i].id)] = n + 1); save(); show('bookmarks'); return l; })()"); await pg.wait_for_timeout(400)
        await pg.click('#bmRead', timeout=3000); await pg.wait_for_timeout(900)
        br = await ev("""[R.org, [...document.querySelectorAll('#pages .verse')].map(e => +e.dataset.i), !!document.querySelector('#v40 .vbm.bm-on'), !!document.querySelector('#v41'), document.querySelector('#rMid small').textContent]""")
        await pg.click('#rBack', timeout=3000); await pg.wait_for_timeout(500)
        br.append(await ev("CURVIEW")); await ev("(() => { const me = ME(); [40, 43, IT.length - 1].forEach(i => delete me.bm[KEY(IT[i].id)]); save(); })()")
        check('bookmarks: "Read the bookmarked verses" opens a reading of only them, in order, and ‹ returns to Bookmarks',
              br[0] == 'bm' and br[1][:2] == [40, 43] and set(br[1]) <= {40, 43, last} and br[2] and not br[3] and br[4] == 'Bookmarks' and br[5] == 'bookmarks', br)
        # 25 bookmarks or more in a work with parts: one row per part, closed at first; a part opens to its own bookmarks (its
        # name left out of each place), and its Read › reads only them; fewer stay one plain list
        gb = await ev("""(async () => { await openWork('manas', true); const me = ME(), A = PARTS[0], B = PARTS[1], ids = [];
            for (let k = 0; k < 20; k++) ids.push(A.a + k); for (let k = 0; k < 10; k++) ids.push(B.a + k); ids.forEach(i => me.bm[KEY(IT[i].id)] = 1); save();
            show('bookmarks'); await new Promise(r => setTimeout(r, 300));
            const r = [document.querySelectorAll('#bmBody .bmpart').length, document.querySelectorAll('#bmBody .bmpl').length];
            document.querySelector('#bmBody [data-bmp="bm:1"]').click(); await new Promise(r => setTimeout(r, 300));
            const rows = [...document.querySelectorAll('#bmBody .bmpl [data-del]')].map(b => +b.dataset.del), w = document.querySelector('#bmBody .bmpl .where').textContent;
            r.push(rows.length, rows.every(i => IT[i].p === 1), !w.includes(KNAME(1)));
            document.querySelector('#bmBody [data-bmr="1"]').click(); await new Promise(r => setTimeout(r, 600));
            r.push(R.org, GROUP.bm.list.length, GROUP.bm.list.every(i => IT[i].p === 1));
            ids.slice(6).forEach(i => delete me.bm[KEY(IT[i].id)]); save(); show('bookmarks'); await new Promise(r => setTimeout(r, 300));
            r.push(document.querySelectorAll('#bmBody .bmpart').length, document.querySelectorAll('#bmBody [data-del]').length);
            ids.forEach(i => delete me.bm[KEY(IT[i].id)]); save(); return r; })()""")
        check('bookmarks: 25 or more are grouped by part, closed at first; a part lists its own and reads only them; fewer stay one list', gb == [2, 0, 10, True, True, 'bm', 10, True, 0, 6], gb)
        th = await ev("""(async () => { await openWork('manas', true); show('home'); openReader('k', 30); await new Promise(r => setTimeout(r, 400)); const t0 = S.settings.theme;
            document.querySelector('#rMore').click(); await new Promise(r => setTimeout(r, 300)); S.settings.theme = 'light'; applyTheme(); document.querySelector('#mth').checked = false; document.querySelector('#mth').click();
            const r = [S.settings.theme, document.documentElement.getAttribute('data-theme'), document.querySelector('#sheet').classList.contains('on'), document.querySelector('#mth').checked];
            document.querySelector('#mth').click(); r.push(S.settings.theme); S.settings.theme = t0; applyTheme(); save(); closeSheet(); return r; })()""")
        check('☰ › Dark theme is one switch: on = dark, off = light, at once, the sheet stays open', th == ['dark', 'dark', True, True, 'light'], th)
        # ---- "Ends now" also starts the next verse; the preview only when nothing plays live ----
        en = await ev("""(async () => { """ + T0 + """ const a = AUT[0], i = a[10][0], n = a[11][0], m = a[12][0], s = Math.round(a[10][1] * 10) / 10;
            setTime(i, 1, s); setTime(i, 2, s + 6); const r = [Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10, !!myStarts()[IT[n].id], !!myStarts()[IT[m].id]];   // the next verse starts at the end and is yours; the one after is untouched
            setTime(i, 2, s + 5.5); r.push(Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10);   // − on the end: the start follows it back
            setTime(i, 2, s + 7); r.push(Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10);     // + on the end: carried along
            setTime(n, 1, s + 8); setTime(i, 2, s + 6.5); r.push(Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10);   // a start you set yourself no longer follows the end back
            setTime(m, 1, s + 9); clearStart(n); r.push(setTime(i, 2, s + 9.5), Math.round((SRC.au.at[IT[n].id][1] - s) * 10) / 10);   // the next verse unset again, a set verse after it: an end reaching that start is refused
            """ + T1 + """ return r; })()""")
        check('timing: Ends now gives the next unmarked verse that end as its start; the start follows the end while they are equal; refused past a set verse', en == [6, True, False, 5.5, 7, 8, False, 6.5], en)
        pv = await ev("""(async () => { """ + T0 + """ const a = AUT[0], i = a[10][0], s = Math.round(a[10][1] * 10) / 10; openReader('k', i); await new Promise(r => setTimeout(r, 600));
            setTime(i, 1, s); setTime(i, 2, s + 4); rerenderItem(i); S.timing.step = 0.5;
            PL.on = true; PL.t = 0; PL.end = null; PL.snip = null; ytOK = true; ytInfo.st = 1; ytInfo.t = s + 20; ytInfo.at = performance.now(); PL.seekT = null;   // playing live, further on
            document.getElementById('v' + i).querySelector('.tgrp [data-k="2"][data-d="-1"]').click();
            const live = [PL.snip == null, Math.round((SRC.au.at[IT[i].id][2] - s) * 10) / 10, PL.seekT == null];   // the end moved, no preview, no seek
            ytInfo.st = 2;   // paused
            document.getElementById('v' + i).querySelector('.tgrp [data-k="2"][data-d="-1"]').click();
            const paused = [PL.snip != null && Math.abs(PL.snip - SRC.au.at[IT[i].id][2]) < 0.01, Math.round((SRC.au.at[IT[i].id][2] - s) * 10) / 10];   // now the preview plays up to the new end
            stopAudio(); ytOK = false; ytInfo.st = -1; """ + T1 + """ return live.concat(paused); })()""")
        check('timing: − / + while the recitation plays on only move the time; the 2-second preview plays when nothing is playing', pv == [True, 3.5, True, True, 3], pv)
        # the player's timing wins: a touch (a bookmark, say) or a scroll does not pause the following; the page
        # moves to the next verse the moment it starts
        fl = await ev("""(async () => { await openWork('ramraksha', true); show('home'); S.timing.on = false; openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const a = AUT[0], v1 = a[3][0], v2 = a[4][0]; PL.on = true; PL.t = 0; PL.end = null; PL.cur = -1; ytOK = true; PL.seekT = null; ytInfo.t = a[3][1] + 0.2; tick(); await new Promise(r => setTimeout(r, 900));
            const el = document.getElementById('v' + v1); el.dispatchEvent(new TouchEvent('touchstart', {bubbles: true}));   // a finger on the page
            el.querySelector('.vbm').click();   // bookmark the lit verse
            window.scrollBy(0, 600); await new Promise(r => setTimeout(r, 300));   // and scroll away
            ytInfo.t = a[4][1] + 0.2; tick(); await new Promise(r => setTimeout(r, 1200));   // the next verse starts
            const r = document.getElementById('v' + v2).getBoundingClientRect(), top = document.querySelector('#reader .bar').getBoundingClientRect().bottom;
            const ok = PL.cur === v2 && r.top >= top - 2 && r.bottom <= innerHeight;
            stopAudio(); ytOK = false; Object.keys(ME().bm).filter(k => k.startsWith(W.id + ':')).forEach(k => delete ME().bm[k]); save(); return [ok, PL.cur === v2, Math.round(r.top), Math.round(top)]; })()""")
        check('playing: after a touch, a bookmark and a scroll, the page still follows the next verse the moment it starts', fl[0], fl)
        # “↓ now playing” pill: only while the lit verse is off the screen; a tap brings it back; gone at the next verse
        jp = await ev("""(async () => { await openWork('ramraksha', true); show('home'); S.timing.on = false; openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const a = AUT[0], v1 = a[3][0], v2 = a[4][0], pill = document.querySelector('#pJump'); PL.on = true; document.querySelector('#player').hidden = false; document.body.classList.add('playing'); PL.t = 0; PL.end = null; PL.cur = -1; ytOK = true; PL.seekT = null; ytInfo.t = a[3][1] + 0.2; tick(); await new Promise(r => setTimeout(r, 900));
            const r = []; jumpPill(); r.push(pill.hidden);                                   // on screen: no pill
            window.scrollBy(0, 1200); await new Promise(r => setTimeout(r, 400)); jumpPill(); r.push(!pill.hidden, pill.textContent.startsWith('↑') && (pill.textContent.includes('Go to') || pill.textContent.includes('पर जाएँ')) && pill.textContent.includes(playLabel(v1)));   // scrolled past it: the pill, pointing up
            pill.click(); await new Promise(r => setTimeout(r, 900)); jumpPill(); r.push(pill.hidden, inView(document.getElementById('v' + v1)));   // a tap: back to the verse, pill gone
            window.scrollTo(0, 0); await new Promise(r => setTimeout(r, 400)); jumpPill(); r.push(!pill.hidden && pill.textContent.startsWith('↓'));   // scrolled before it: pointing down
            ytInfo.t = a[4][1] + 0.2; tick(); await new Promise(r => setTimeout(r, 1200)); jumpPill(); r.push(pill.hidden, PL.cur === v2);   // the next verse starts: the page follows, no pill
            stopAudio(); ytOK = false; r.push(pill.hidden); return r; })()""")
        check('playing: the “now playing” pill shows only while the lit verse is off screen, points the way, and brings it back on a tap', jp == [True, True, True, True, True, True, True, True, True], jp)
        # a verse timed line by line (kirtan, the audio file's "lines") plays like any other verse: lit as a whole, no line marked
        ln = await ev("""(async () => { await openWork('ramraksha', true); show('home'); S.timing.on = false; openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const a = AUT[0], v1 = a[3][0], s = a[3][1], d = a[4][1] - a[3][1], id = IT[v1].id;
            SRC.au.lines = {[id]: [[0, s, 0, s + 0.2 * d], [0, s + 0.4 * d, 1, null], [0, s + 0.7 * d, 0, null]]}; buildAudio();
            document.querySelector('#player').hidden = false; document.body.classList.add('playing');
            PL.on = true; PL.t = 0; PL.end = null; PL.cur = -1; ytOK = true; PL.seekT = null; const r = [];
            for (const f of [0.1, 0.5, 0.8]){ ytInfo.t = s + f * d; tick(); await new Promise(r => setTimeout(r, 300));
              const el = document.getElementById('v' + v1); r.push(PL.cur === v1 && el.classList.contains('now') && !el.querySelector('.vtext p.sung')); }
            r.push(JSON.stringify([0.1, 0.5, 0.8].map(f => lineAt(v1, s + f * d))) === '[0,1,1]');   // the page follows the line times, forward only
            stopAudio(); ytOK = false; delete SRC.au.lines; buildAudio(); return r; })()""")
        check('playing a verse timed line by line: lit as a whole like any verse, no line marked; the page follows its line times forward only', ln == [True] * 4, ln)
        # confirmed line starts (docs/PLAYBOOK.md §8): in timing mode a verse of more than 5 lines has ⏱ / ⏹ on each line, a shorter
        # one none; ⏱ tapped while it plays sets that line (the page follows it, the button filled), ⏹ ends it and starts the
        # next line, ↶ takes the last back, and the send carries the verse's lines
        await ev("""(async () => { await openWork('sukhmani-sahib', true); await loadSources(); show('home'); S.timing.on = true; delete S.timing.lines[tkey()]; delete S.timing.lundo[tkey()]; delete S.timing.lsent[tkey()]; save(); applyTiming(); buildAudio();
            const i = IT.findIndex(x => x.v.length > 5 && SRC.au.at[x.id]); window.__lt = i; openReader('k', i); await new Promise(r => setTimeout(r, 800)); scrollToItem(i); await new Promise(r => setTimeout(r, 500));
            const [t, s] = SRC.au.at[IT[i].id], a = AUT[t], m = a.findIndex(x => x[0] === i), e = a[m + 1][1];
            stopAudio(); PL.on = true; ytOK = true; PL.t = t; PL.seekT = null; ytInfo.st = 2; ytInfo.at = performance.now(); ytInfo.t = s + 0.6 * (e - s) + 0.3; window.__lts = s + 0.6 * (e - s); })()""")
        await pg.click('#v' + str(await ev('window.__lt')) + ' [data-a=lstart][data-k="3"]', timeout=3000)
        lt1 = await ev("""(() => { const i = window.__lt, el = document.getElementById('v' + i), id = IT[i].id;
            const short = [...document.querySelectorAll('#rBody .verse')].filter(e => IT[+e.dataset.i].v.length <= 5).every(e => !e.querySelector('[data-a=lstart],[data-a=lend]'));
            return [el.querySelectorAll('[data-a=lstart]').length === IT[i].v.length && el.querySelectorAll('[data-a=lend]').length === IT[i].v.length, short,
              Math.abs(lineStarts(i, PL.t)[3] - window.__lts) < 0.05, el.querySelector('[data-a=lstart][data-k="3"]').classList.contains('mine'), Object.keys(pendingLines()).includes(id)]; })()""")
        await ev("ytInfo.t = window.__lts + 1.3")
        await pg.click('#v' + str(await ev('window.__lt')) + ' [data-a=lend][data-k="3"]', timeout=3000)
        lt2 = await ev("""(() => { const id = IT[window.__lt].id, L = myLines()[id]; return [JSON.stringify(L.map(o => [o[2], o[3] != null])), L[1] && L[1][1] === L[0][3]]; })()""")
        # ⏹ tapped again, later: the end moves, and the next line's start (given by the first ⏹) moves with it (the owner, Shabad 13.1)
        await ev("window.__e1 = myLines()[IT[window.__lt].id][0][3]; ytInfo.t = window.__lts + 2.6; ytInfo.at = performance.now()")
        await pg.click('#v' + str(await ev('window.__lt')) + ' [data-a=lend][data-k="3"]', timeout=3000)
        lt2b = await ev("""(() => { const i = window.__lt, L = myLines()[IT[i].id]; return [L.length, L[0][3] === L[1][1], L[0][3] > window.__e1 + 0.5, Math.abs(lineStarts(i, PL.t)[4] - L[1][1]) < 0.05]; })()""")
        check('⏹ tapped again moves the line\'s end and the next line\'s start with it', lt2b == [2, True, True, True], lt2b)
        await pg.click('#v' + str(await ev('window.__lt')) + ' [data-a=tundo]', timeout=3000)
        await pg.click('#v' + str(await ev('window.__lt')) + ' [data-a=tundo]', timeout=3000)
        lt3 = await ev("""(() => { const i = window.__lt, id = IT[i].id, r = [JSON.stringify(myLines()[id].map(o => [o[2], o[3]]))];
            const wo = window.open; let u = ''; window.open = x => { u = x; }; sendStarts(); window.open = wo; const body = decodeURIComponent(u.split('&body=')[1] || '');
            const doc = JSON.parse(body.slice(body.indexOf('{'), body.lastIndexOf('}') + 1)), yt = SRC.au.tracks[PL.t].yt;
            r.push(JSON.stringify(doc.lines[yt][id].map(o => [o[0], o[2]])), !Object.keys(pendingLines()).length);
            delete S.timing.lines[tkey()]; delete S.timing.lundo[tkey()]; delete S.timing.lsent[tkey()]; S.timing.on = false; save(); stopAudio(); ytOK = false; buildAudio(); return r; })()""")
        check('confirmed line starts: ⏱ / ⏹ on each line of a verse of more than 5 lines only; ⏱ sets the line, ⏹ ends it and starts the next, ↶ takes the last back, the send carries them',
              lt1 == [True] * 5 and lt2 == ['[[3,true],[4,false]]', True] and lt3 == ['[[3,null]]', '[[3,null]]', True], (lt1, lt2, lt3))
        # offline reading: a work opened once is readable with no network at all; a work never opened says so
        srv2 = serve(); url2 = f'http://127.0.0.1:{srv2.server_address[1]}/'
        ctx2 = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg3 = await ctx2.new_page(); errs3 = []
        pg3.on('pageerror', lambda e: errs3.append(str(e))); await pg3.add_init_script('window.__SALUTE_MS = 0; window.__SW_TEST = 1')
        await pg3.goto(url2); await pg3.wait_for_timeout(2500)
        sw = await pg3.evaluate("navigator.serviceWorker.getRegistration().then(r => r ? (r.active ? 'active' : 'installing') : 'none')")
        check('offline: the service worker installs (every file in its list once — a duplicate makes it fail silently)', sw == 'active', sw)
        await pg3.reload(); await pg3.wait_for_timeout(2000)   # now every file goes through the worker
        await pg3.evaluate("(async () => { S.settings.tour = 1; closeTour(); await openWork('ramraksha'); S.settings.layers.h = true; S.settings.layers.e = true; save(); })()"); await pg3.wait_for_timeout(1500)
        kept = await pg3.evaluate("caches.keys().then(async ks => { const c = await caches.open('lib-v1'); const es = await c.keys(); return [ks.includes('lib-v1'), es.filter(r => r.url.includes('/library/')).length]; })")
        srv2.shutdown(); srv2.server_close()   # the network is gone
        await pg3.reload(); await pg3.wait_for_timeout(3000)
        off = await pg3.evaluate("(async () => { if (!W || W.id !== 'ramraksha') await openWork('ramraksha', true); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 600)); return [W && W.id, document.querySelectorAll('#reader .verse').length, document.querySelectorAll('#reader .layer.h').length, document.querySelectorAll('#reader .layer.e').length, document.querySelector('#loading').hidden]; })()")
        never = await pg3.evaluate("(async () => { await openWork('manas'); return [W && W.id, document.querySelector('#toast').textContent]; })()")
        check('offline: a work opened once is readable without any network, with its meanings', kept[0] and kept[1] >= 4 and off[0] == 'ramraksha' and off[1] > 0 and off[2] > 0 and off[3] > 0 and off[4], (kept, off, errs3[:2]))
        check('offline: a work never opened on this phone says so', never[0] == 'ramraksha' and ('No internet' in never[1] or 'इंटरनेट' in never[1]), never)
        await ctx2.close()
        # the speed button in the player bar opens the speed sheet (one tap never changes the speed); ☰ has no speed and no reading timer
        sp = await ev("""(async () => { await openWork('ramraksha', true); show('home'); openReader('k', 0); setRate(1); playFrom(0, null); await new Promise(r => setTimeout(r, 300));
            const b = document.querySelector('#pRate'), r = [b.textContent, !!b.offsetParent]; b.click(); await new Promise(r => setTimeout(r, 150)); r.push(b.textContent, RATE(), document.querySelectorAll('#sheetBody [data-rate]').length); closeSheet();
            document.querySelector('#rMore').click(); await new Promise(r => setTimeout(r, 200)); r.push(!document.querySelector('#sheetBody [data-rate]'), !!document.querySelector('#sheetBody [data-m=timer]'), !!document.querySelector('#timerPill'));   // the speed is only in the bar
            closeSheet(); setRate(1); stopAudio(); return r; })()""")
        check('player: a speed button in the bar opens the speed sheet without changing the speed; speed is nowhere else; no reading timer', sp == ['1×', True, '1×', 1, 4, True, False, False], sp)
        # Bookmarks & notes: each list folds under its title, and a fold is remembered
        fd = await ev("""(async () => { await openWork('manas', true); show('home'); const me = ME(); me.bm[KEY(IT[3].id)] = 1; save(); show('bookmarks'); await new Promise(r => setTimeout(r, 300));
            const d = document.querySelector('#bmBody .bmsec[data-fold=bm]'), r = [d.open, d.querySelectorAll('.res').length]; d.querySelector('summary').click(); await new Promise(r => setTimeout(r, 200)); r.push(d.open, !!(S.settings.bmFold || {}).bm);
            show('home'); show('bookmarks'); await new Promise(r => setTimeout(r, 300)); r.push(document.querySelector('#bmBody .bmsec[data-fold=bm]').open, document.querySelector('#bmBody .bmsec[data-fold=notes]').open);
            document.querySelector('#bmBody .bmsec[data-fold=bm] summary').click(); await new Promise(r => setTimeout(r, 200)); delete me.bm[KEY(IT[3].id)]; delete S.settings.bmFold; save(); return r; })()""")
        check('bookmarks & notes: the lists fold under their titles and a fold is remembered', fd == [True, 1, False, True, False, True], fd)
        # the timing controls sit under the verse and in the player bar: ↶ is the verse's fourth corner, the saffron
        # ±step chip beside ✕ cycles (timing mode only), Until next removes the end, ⋮ holds nothing about timing
        tc = await ev("""(async () => { """ + T0 + """ const a = AUT[0], i = a[10][0], s0 = Math.round(a[10][1] * 10) / 10; openReader('k', i); await new Promise(r => setTimeout(r, 500));
            setTime(i, 1, s0); setTime(i, 2, s0 + 6); rerenderItem(i); const v = () => document.getElementById('v' + i); S.timing.step = 0.5; syncStep(); const st = document.querySelector('#pStep');
            const r = [!st.hidden, st.textContent, getComputedStyle(st).color === getComputedStyle(v().querySelector('.tmark button')).color]; st.click(); r.push(S.timing.step, st.textContent);
            v().querySelector('[data-a=tnone]').click(); r.push(SRC.au.at[IT[i].id][2] == null, !v().querySelector('[data-a=tnone]'), !!v().querySelector('.vundo'), !!v().querySelector('.vplay'));
            itemMenu(i); await new Promise(r => setTimeout(r, 200)); r.push(!document.querySelector('#sheetBody .tbox')); closeSheet(); S.timing.step = 0.5; """ + T1 + """ syncStep(); r.push(document.querySelector('#pStep').hidden); return r; })()""")
        check('timing: the ±step chip in the player bar (saffron, timing mode only) cycles; Until next removes the end; ↶ is the fourth corner; ⋮ holds nothing about timing', tc == [True, '±0.5 s', True, 1, '±1 s', True, True, True, True, True, True], tc)
        # Next ▸ (saffron, player bar, timing mode only): a finger's tap goes to the next verse still to hear after the one
        # playing and plays it, round to the first; the count drops when one is confirmed; hidden when none is left
        await ev("(async () => { " + T0 + """ window.__keep = keep; const a = AUT[0], ids = [a[20][0], a[40][0], a[5][0]]; SRC.au.toHearSet = new Set(ids.map(i => IT[i].id)); window.__nx = ids; window.__got = []; openReader('k', a[10][0]); await new Promise(r => setTimeout(r, 400)); PL.on = true; PL.cur = a[10][0]; $('#player').hidden = false; syncStep();
            // on a runner with YouTube, the real player moves the lit verse between taps: each tap starts from the verse the last
            // one reached (pinned as the tap begins, capture phase) and records where it went (right after the app's handler)
            window.__at = a[10][0]; window.__h = [['#pToHear', () => { PL.cur = window.__at; }, true], ['#pToHear', () => { window.__got.push(PL.cur); window.__at = PL.cur; }, false],
              ['#pNext', () => { PL.t = SRC.au.at[IT[window.__nx[2]].id][0]; PL.cur = window.__nx[2]; window.__t0 = SRC.au.at[IT[PL.cur].id][1]; }, true], ['#pNext', () => { window.__t1 = ytInfo.t; }, false]];
            window.__h.forEach(([s, f, c]) => $(s).addEventListener('click', f, c)); })()""")
        nx = [await ev("[!$('#pToHear').hidden, $('#pToHear').textContent === ST('timing_next_to_hear_count') + DEV(3), getComputedStyle($('#pToHear')).backgroundColor === getComputedStyle($('#pStep')).color]")]
        for _ in range(3): await pg.click('#pToHear'); await pg.wait_for_timeout(250)
        nx.append(await ev("window.__got.map(i => window.__nx.indexOf(i))"))
        nx.append(await ev("(() => { const i = window.__nx[0]; setTime(i, 1, SRC.au.at[IT[i].id][1]); refreshMarks({}, i); return $('#pToHear').textContent === ST('timing_next_to_hear_count') + DEV(2); })()"))
        # ✓ Confirm under a verse the library lists to check keeps its start as it is, as one confirmed: it leaves the list
        nx.append(await ev("(() => { const i = window.__nx[1], id = IT[i].id, t = SRC.au.at[id][1]; if (!document.getElementById('v' + i)) renderAround(i); rerenderItem(i); const b = document.querySelector('#v' + i + ' .vundo [data-a=tok]'); if (!b) return 'no ✓ Confirm in the corner'; b.click(); return [myStarts()[id] && myStarts()[id][1] === Math.round(t * 10) / 10, $('#pToHear').textContent === ST('timing_next_to_hear_count') + DEV(1)]; })()"))
        lay = await ev("(() => { const r = s => document.querySelector(s).getBoundingClientRect(), v = r('.ytw'), c = r('#pToHear'), t = r('#pStep'), x = r('#pClose'); return [c.left >= v.right, t.left >= v.right, x.bottom <= Math.min(c.top, t.top) + 1, Math.abs(c.top - t.top) < 2]; })()")
        check('timing: in the player bar ✕ sits on its own line above Next ▸ and ±step, which stay clear of the video', lay == [True, True, True, True], lay)
        RT = "(() => { const r = s => document.querySelector(s).getBoundingClientRect(), t = r('#pRate'), l = r('#pLoop'), x = r('#pClose'), p = r('#pPlay'); return [t.right <= x.left + 1 && l.left >= 0, Math.abs(l.top - t.top) < 3 && l.right <= t.left + 1 && t.left - l.right < 12, Math.abs(l.height - t.height) < 4, Math.abs((t.top + t.bottom) / 2 - (x.top + x.bottom) / 2) < 4 && t.bottom <= p.top]; })()"
        rw = [await ev(RT)]; await pg.set_viewport_size({'width': 360, 'height': 844}); await pg.wait_for_timeout(300); rw.append(await ev(RT)); await pg.set_viewport_size({'width': 390, 'height': 844}); await pg.wait_for_timeout(300)
        check('player bar: 🔁 and 1×, two chips of one height, beside ✕ on every phone (390 and 360 px), never cut off', all(x == [True, True, True, True] for x in rw), rw)
        await pg.click('#pNext'); await pg.wait_for_timeout(300); nx.append(await ev("window.__t1 > window.__t0"))   # ⏭ still goes on to the next verse
        nx.append(await ev("(() => { const ids = [...document.querySelectorAll('[id]')].map(e => e.id); return ids.length === new Set(ids).size; })()"))   # an id used twice took ⏭'s tap away once
        nx.append(await ev("(async () => { window.__h.forEach(([s, f, c]) => $(s).removeEventListener('click', f, c)); stopAudio(); ytOK = false; $('#player').hidden = true; const keep = window.__keep; " + T1 + " syncStep(); return $('#pToHear').hidden; })()"))
        check('timing: Next ▸ in the player bar (saffron) goes to the next verse to check and plays it, round to the first; the count drops when one is set or ✓ Confirm; hidden when timing is off; no id is used twice; ⏭ still works', nx == [[True, True, True], [0, 1, 2], True, [True, True], True, True, True], nx)
        # Audio timing and Clear adjustments are in More settings only, never in ☰, timing on or off (the owner)
        tm2 = await ev("""(async () => { """ + T0 + """ openReader('k', AUT[0][10][0]); await new Promise(r => setTimeout(r, 400));
            document.querySelector('#rMore').click(); await new Promise(r => setTimeout(r, 300)); const r = [!!document.querySelector('#sheetBody #mtm'), !!document.querySelector('#sheetBody [data-m=tclear]')]; closeSheet(); """ + T1 + """ return r; })()""")
        check('☰ while timing is on: no Audio timing switch and no Clear adjustments (they are in More settings)', tm2 == [False, False], tm2)
        # titles follow the text size; the ⋮ menu's ▶ is blue
        hs = await ev("""(async () => { await openWork('manas', true); show('home'); S.settings.tr = true; S.settings.size = 21; applyTheme(); openReader('k', 0); await new Promise(r => setTimeout(r, 400));
            const px = q => parseFloat(getComputedStyle(document.querySelector('#rBody ' + q)).fontSize); const a = ['.part-h b', '.topic-h b', '.vtype', '.tr'].map(px);
            S.settings.size = 34; applyTheme(); await new Promise(r => setTimeout(r, 100)); const b = ['.part-h b', '.topic-h b', '.vtype', '.tr'].map(px);
            itemMenu(0); await new Promise(r => setTimeout(r, 200)); const play = getComputedStyle(document.querySelector('#sheetBody [data-x=play] svg')).color, copy = getComputedStyle(document.querySelector('#sheetBody [data-x=copy] svg')).stroke; closeSheet();
            S.settings.size = 21; S.settings.tr = false; applyTheme(); save(); return [a.every((v, k) => b[k] > v * 1.4), play === copy, a.map(Math.round)]; })()""")
        check('reader: the part and topic titles and the transliteration grow with the text size; the ⋮ menu’s ▶ is blue like its other icons', hs[0] and hs[1], hs)
        # a genre's card: its first three works, the one used most recently first, each one row in the language chosen with the
        # book that opens About, and "All N ›" by its name
        sh2 = await ev("""(async () => { const keep = JSON.stringify(Object.fromEntries(Object.entries(S.w).map(([k, v]) => [k, v.at]))); Object.values(S.w).forEach(v => delete v.at);
            await openWork('isha-upanishad', true); libPath = []; show('library'); await new Promise(r => setTimeout(r, 200));
            const card = id => document.querySelector('#libList .lch[data-node="' + id + '"]').closest('.lcard');
            const v = card('veda'), rows = [...v.querySelectorAll('[data-open-work]')].map(b => b.dataset.openWork), books = v.querySelectorAll('.lbk[data-about]').length;
            const a = card('aarti'), all = a.querySelector('.lall').textContent, one = [...a.querySelectorAll('.lw1')].every(b => b.textContent === TT(workNode(b.dataset.openWork).title));
            JSON.parse(keep); Object.entries(JSON.parse(keep)).forEach(([k, v]) => { if (S.w[k]) { if (v) S.w[k].at = v; else delete S.w[k].at; } }); save(); return [rows[0], rows.length, books, a.querySelectorAll('[data-open-work]').length, all, one]; })()""")
        check('library: a genre’s card shows three works, the one used most recently first, each with the book for About, and “All N ›”', sh2[0] == 'isha-upanishad' and sh2[1] == 3 and sh2[2] == 3 and sh2[3] == 3 and '99' in sh2[4] and sh2[5], sh2)
        # one word for one thing: no "text" for a verse, no "listen/hear" for play, no "translation", no "Adjust audio timing"
        words = await ev("""Object.values(STR).map(v => v.en).join(' | ')""")
        bad = [w for w in ('Listen', 'translation', 'Adjust audio timing', 'the text') if w in words]
        check('labels: the app\'s texts (strings.json) use the app\'s vocabulary', not bad, bad)
        # docs/PLAYBOOK.md §7: every fixed text comes from strings.json (STR). In English no Devanagari or Gurmukhi is left in
        # the app's own words (data and the language capsule left out) on the header, ☰, More settings, About, the reader's
        # header, a word's sheet, the verse menu and the player; in Hindi each template text is its STR Hindi
        eng = await ev("""(async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), DEVA = /[ऀ-ॿ਀-੿]/;
  // the words of the app's own on a screen: text and labels, leaving out data (a work's verses, words and names) and the
  // language capsule (हिं · En · शब्द name the languages in their own script)
  const SKIP = '.lyr, .vtext, .w, .wlang, .gur, [lang]:not(html), .snip, .vtype, .verse, dd, .ti, .ds, .lw1, option, h1, .hero';
  const fixed = root => { const out = []; if (!root) return out;
    const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); while (tw.nextNode()){ const n = tw.currentNode; if (n.data.trim() && !n.parentElement.closest(SKIP)) out.push(n.data.trim()); }
    root.querySelectorAll('[aria-label],[placeholder],[title]').forEach(e => { if (e.closest(SKIP)) return; ['aria-label', 'placeholder', 'title'].forEach(a => { const v = e.getAttribute(a); if (v) out.push(v); }); });
    return out; };
  const seen = {}, put = (k, root) => { seen[k] = fixed(typeof root === 'string' ? document.querySelector(root) : root).filter(t => DEVA.test(t)); };
  window.__st0 = JSON.stringify({ui: S.settings.ui, layers: S.settings.layers});
  S.settings.ui = 'en'; S.settings.layers.e = true; S.settings.layers.h = false; save(); applyLang();
  show('library'); renderLibrary(); await wait(200); put('header', '#library .bar');
  mainMenu(); await wait(300); put('menu', '#sheetBody'); closeSheet(); await wait(300);
  show('settings'); await wait(300); put('library settings', '#settings');
  await openWork('sundarkand', true); show('home'); await wait(300); put('work page header', '#home .bar');
  aboutWork('sundarkand'); await wait(300); put('about', '#sheetBody'); closeSheet(); await wait(300);
  show('settings'); await wait(300); put('settings', '#settings');
  openReader('k', 3); await wait(500); put('reader header', '#reader .bar');
  document.querySelector('#rBody .vtext .w').click(); await wait(400); put('word sheet', '#sheetBody .kv dt') ; seen['word sheet'] = [...document.querySelectorAll('#sheetBody dt, #sheetBody h2 + p, #sheetBody .acts')].map(e => e.textContent).filter(t => DEVA.test(t)); closeSheet(); await wait(300);
  itemMenu(3); await wait(300); put('verse menu', '#sheetBody .menu'); closeSheet(); await wait(300);
  $('#player').hidden = false; pSub(); put('player', '#player'); $('#player').hidden = !PL.on;
  return seen;
})()""")
        left = {k: v for k, v in eng.items() if v}
        check('strings: in English no Hindi is left in the header, ☰, More settings, About, the reader, a word\'s sheet, the verse menu or the player', not left and len(eng) >= 9, left)
        hi = await ev("""(() => { S.settings.ui = 'hi'; S.settings.layers.e = false; S.settings.layers.h = true; save(); show('library'); applyLang();
          const bad = [...document.querySelectorAll('[data-s]')].filter(e => e.textContent !== STR[e.dataset.s].hi).map(e => e.dataset.s)
            .concat([...document.querySelectorAll('[data-s-aria]')].filter(e => e.getAttribute('aria-label') !== STR[e.dataset.sAria].hi).map(e => e.dataset.sAria));
          const st = JSON.parse(window.__st0); S.settings.ui = st.ui; S.settings.layers = st.layers; save(); applyLang();
          return [bad, document.querySelectorAll('[data-s], [data-s-aria]').length]; })()""")
        check('strings: in Hindi every text and screen-reader label of the template is its Hindi from strings.json', not hi[0] and hi[1] > 50, hi)
        # every weight the app uses exists in each script's font (the owner: Hindi looked bold): a 600 Devanagari title
        # resolves to a 600 face of NSDev, never falling back to its 700
        w6 = await ev("""(async () => { await document.fonts.load('600 20px NSDev', 'पुस्तकालय'); await document.fonts.load('600 20px NSDev', 'ਗੁਰ');
          const f = [...document.fonts].filter(x => x.family.replace(/["']/g, '') === 'NSDev' && x.weight === '600' && x.status === 'loaded');
          return [f.some(x => /U\\+0*900-/i.test(x.unicodeRange)), f.some(x => /U\\+0*A00-/i.test(x.unicodeRange))]; })()""")
        check('fonts: a 600-weight Devanagari or Gurmukhi title uses a 600 face of its script, as heavy as English', w6 == [True, True], w6)
        # More settings: a line only between switches, never under the last switch of a group (the owner)
        rule = await ev("""(async () => { await openWork('sundarkand', true); show('home'); show('settings'); await new Promise(r => setTimeout(r, 300));
          const sws = [...document.querySelectorAll('#setBody .sw')], line = e => getComputedStyle(e).borderBottomStyle !== 'none' && parseFloat(getComputedStyle(e).borderBottomWidth) > 0;
          const last = sws.filter(e => !(e.nextElementSibling && e.nextElementSibling.matches('.sw'))), mid = sws.filter(e => !last.includes(e));
          return [last.length, last.filter(line).length, mid.length, mid.filter(e => !line(e)).length]; })()""")
        check('More settings: a line between two switches, none under the last switch of a group', rule[0] >= 1 and rule[1] == 0 and rule[2] >= 1 and rule[3] == 0, rule)
        # every switch in Reading says what it does on a line under it, never its own name again (the owner)
        sub = await ev("""(() => { const r = [...document.querySelectorAll('#setBody .sw')].filter(e => ['str', 'ssv', 'slines', 'sfn'].includes((e.querySelector('input') || {}).id));
          return r.map(e => { const s = e.querySelector('small'), name = e.querySelector('span').firstChild.textContent; return [e.querySelector('input').id, !!s && !!s.textContent && !s.textContent.includes(name)]; }); })()""")
        check('More settings › Reading: every switch has a line under it that is not its own name', sub and all(x[1] for x in sub) and any(x[0] == 'slines' for x in sub), sub)
        # ⋮ order: Play from here · Write a note · Copy verse and meaning · Correct …
        order = await ev("(async () => { await openWork('manas', true); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 300)); itemMenu(0); await new Promise(r => setTimeout(r, 200)); const r = [...document.querySelectorAll('#sheetBody [data-x]')].map(b => b.dataset.x); closeSheet(); return r; })()")
        check('⋮: Play from here · Write a note · Copy verse and meaning, nothing about timing (the ⚑ does it), and no Improve (no editing in the app)', order[:3] == ['play', 'note', 'copy'] and 'flag' not in order and 'edit' not in order, order)
        check('⋮: then Share verse, and no other share (a part is shared from its row)', order[3:] == ['sv'], order)
        # a part's row (docs/PLAYBOOK.md §6): ⋮ where › was, and a long press, open its name, Share, ▶ Play and Add to queue;
        # a plain tap still opens the part
        ps = await ev("""(async () => { await openWork('manas', true); show('home'); await new Promise(r => setTimeout(r, 300)); const b = document.querySelector('#orgList [data-part]'), li = b.closest('li');
          const xsOf = () => [...document.querySelectorAll('#sheetBody [data-x]')].map(x => x.dataset.x);
          b.dispatchEvent(new MouseEvent('contextmenu', {bubbles: true, cancelable: true})); await new Promise(r => setTimeout(r, 200)); const held = xsOf(); closeSheet();
          li.querySelector('.lmore').click(); await new Promise(r => setTimeout(r, 200));
          const xs = xsOf(), h = document.querySelector('#sheetBody h2').textContent, u = await linkOf('p', +b.dataset.open);
          closeSheet(); return [xs, h === KNAME(+b.dataset.part), /(l=|\/)p[0-9]+$/.test(u), JSON.stringify(held) === JSON.stringify(xs), !li.querySelector('.chev'), [...document.querySelectorAll('#orgList [data-part]')].every(x => x.closest('li').querySelector('.lmore')), [...document.querySelectorAll('#orgList li.rm')].every(l => { const p = l.querySelector('.lplay'), m = l.querySelector('.lmore svg'), d = l.querySelector('.ldur'); if (!p) return true; const a = p.getBoundingClientRect(), b = m.getBoundingClientRect(), c = d.getBoundingClientRect(); const r = l.getBoundingClientRect(); return Math.abs((a.top + a.bottom) / 2 - (b.top + b.bottom) / 2) < 1.5 && Math.abs((a.top + a.bottom) / 2 - (r.top + r.bottom) / 2) < 1.5 && c.right <= b.left - 4 && c.top >= a.bottom - 1 && c.bottom <= r.bottom + 1; })]; })()""")
        check('a part\'s ⋮ (and a long press): ▶ Play, Add to queue, Share, its name on top, the part\'s link number; ⋮ on every part, no ›; ▶ and ⋮ at the row\'s middle, the time under ▶, inside the row and clear of ⋮', ps[0] == ['rplay', 'rqueue', 'rshare'] and all(ps[1:]), ps)
        # a tap near a part row's ▶ plays (the owner: a thumb beside it opened the part): above and below it, on its time and just left of it
        # all reach ▶, the circle the same size; ⋮ and the title keep their own taps
        hz = await ev("""(async () => { await openWork('nasadiya-suktam', true); show('home'); await new Promise(r => setTimeout(r, 400)); const li = document.querySelector('#orgList li.rm'), p = li.querySelector('.lplay').getBoundingClientRect(), m = li.querySelector('.lmore').getBoundingClientRect(), L = li.getBoundingClientRect(), cx = (p.left + p.right) / 2, cy = (p.top + p.bottom) / 2;
            const at = (x, y) => { const e = document.elementFromPoint(x, y); return e ? (e.closest('.lplay') ? 'play' : e.closest('.lmore') ? 'more' : 'row') : null; };
            return [at(cx, L.top + 3), at(cx, L.bottom - 3), at(cx, p.bottom + 12), at(p.left - 8, cy), at((m.left + m.right) / 2, cy), at(L.left + 120, cy), Math.round(p.width)]; })()""")
        check('a tap near a part row\'s ▶ (above, below, on its time, just left) plays; ⋮ and the title keep theirs; ▶ stays 36 px', hz == ['play', 'play', 'play', 'play', 'more', 'row', 36], hz)
        # the queue (docs/PLAYBOOK.md §6): added while playing it waits, named in the player's line; any ▶ tapped, or ✕, empties it
        qu = await ev("""(async () => { await openWork('manas', true); const P = PARTS.filter(p => firstAu(p.a, p.b) != null); if (P.length < 3) return ['few parts', P.length];
          const r = []; PL.on = true; PL.q = []; queueAdd(P[1].a, P[1].b, KNAME(P[1].k)); queueAdd(P[2].a, P[2].b, KNAME(P[2].k));
          r.push(PL.q.length === 2, $('#pTrack').textContent.includes(KNAME(P[1].k)) && $('#pTrack').textContent.includes('+'));
          playRange('k', P[0].a, P[0].b); r.push(PL.q.length === 0);
          queueAdd(P[1].a, P[1].b, KNAME(P[1].k)); r.push(PL.q.length === 1); stopAudio(); r.push(PL.q.length === 0);
          PL.on = true; queueAdd(P[1].a, P[1].b, KNAME(P[1].k)); r.push(qNext() && PL.q.length === 0 && PL.from >= P[1].a && PL.from <= P[1].b); stopAudio(); return r; })()""")
        check('the queue: what is added waits and is named in the player; a ▶ tapped or ✕ empties it; it plays next when what plays ends', qu == [True] * 6, qu)
        # a shared link (docs/PLAYBOOK.md §6): the link number, not the id; opening it lights the verse; a part's link offers ▶ Play
        sl = await ev("""(async () => { await openWork('manas', true); const i = IT.findIndex((x, k) => k > 40 && IT[k - 1].p === x.p); const u = await linkOf('v', i, true), up = await linkOf('p', i), us = await linkOf('v', i);
          const n = /l=v([0-9]+)/.exec(u)[1], L = await linkIndex(), C = await linkChunk(L, Math.floor((n - 1) / L.chunk));
          return [u, !u.includes(encodeURIComponent(IT[i].id)) && C[n][0] === IT[i].id && !us.includes(IT[i].id) && (/\/[0-9]+$/.test(us) || us.endsWith('v' + n)), /(l=|\/)p[0-9]+$/.test(up), IT[i].id]; })()""")
        check('a shared link names the verse by its link number (never its id), and the register maps it back', sl[1] and sl[2], sl)
        lp = await b.new_page(); await lp.add_init_script('window.__SALUTE_MS = 0'); await lp.goto(sl[0]); await lp.wait_for_function("typeof CURVIEW !== 'undefined' && CURVIEW === 'reader' && !!W", timeout=20000); await lp.wait_for_timeout(800)
        lo = await lp.evaluate("[W.id, IT[R.at ? ID[R.at.id] : -1] && R.at.id, !!document.querySelector('#rBody .verse.flash'), !/[?&]l=/.test(location.search)]")
        check('opening a shared verse link: the work, the verse lit in the reader, and the link leaves the address', lo[0] == 'manas' and lo[1] == sl[3] and lo[2] and lo[3], lo)
        await lp.close()
        # a tapped word's sheet: its language in brackets beside it; parts, Hindi, English, then root and grammar; no Edit or Add meaning
        ws = await ev("""(async () => { await openWork('valmiki-ramayana', true); await loadSources(); show('home'); openReader('k', ID['bala.1.1']); await new Promise(r => setTimeout(r, 1200));
            wordSheet('वाग्विदां', null, 'sa'); await new Promise(r => setTimeout(r, 300)); const b = $('#sheetBody');
            const r = [b.querySelector('h2 .wlang') && b.querySelector('h2 .wlang').textContent, $$('#sheetBody .kv dt').map(d => d.textContent), !b.querySelector('#gEdit'), !b.querySelector('p.small.muted:not(:has(b))')];
            closeSheet(); return r; })()""")
        check("a word's sheet: (Sanskrit) beside the word; Word parts, Hindi, English, Root, no Grammar; no Edit meaning", ws[0] in ('(Sanskrit)', '(संस्कृत)') and ws[1] in (['Word parts', 'Hindi', 'English', 'Root'], ['शब्द-खण्ड', 'हिंदी', 'English', 'मूल']) and ws[2] and ws[3], ws)
        # a word of several meanings shows only the one it has there (docs/LIBRARY.md §5 marks); no example line of the Gurbani dictionary
        mk = await ev("""(async () => { await openWork('hanuman-chalisa'); const i = ID['chalisa.cau38']; openReader('k', i); await new Promise(r => setTimeout(r, 900));
            const tap = async (j, w, n) => { const a = [...document.querySelectorAll('#v' + j + ' .vtext .w')].filter(x => cleanWord(x.textContent) === w)[n || 0]; if (!a) return null; a.click(); await new Promise(r => setTimeout(r, 300)); const t = [...document.querySelectorAll('#sheetBody dl.kv dd')].map(d => d.textContent); closeSheet(); await new Promise(r => setTimeout(r, 200)); return t; };
            const D = GL.awa['सत'].senses, one = await tap(i, 'सत'), list = wbHTML(['सत'], 'awa', i), un = lookup('सत', 'awa').hi;
            MARKS['chalisa.cau9'] = {'धरि': 1, 'धरि@2': 2}; const k = ID['chalisa.cau9'], DH = GL.awa['धरि'].senses; openReader('k', k); await new Promise(r => setTimeout(r, 900));
            const two = [await tap(k, 'धरि', 0), await tap(k, 'धरि', 1)], both = lookup('धरि', 'awa', k).hi;
            return [one[0] === D[1].hi && one[1] === D[1].en, list.includes(D[1].hi) && !list.includes(D[2].hi), un === D.map(s => s.hi).join(' / '), two[0][0] === DH[0].hi && two[1][0] === DH[1].hi, both === DH[0].hi + ' / ' + DH[1].hi, one, two]; })()""")
        check("a word shows only the meaning it has in its verse: सत 'hundred' in the Chālīsā, in its sheet and the word list; a word said twice, each its own; one not marked, all", all(mk[:5]), mk)
        # line by line: a source with a piece per verse line shows each piece under its line; a source
        # without pieces, and a verse with no pieces at all, show the meaning whole after the verse
        lbl = await ev("""(async () => { await openWork('narayana-upanishad', true); S.settings.fn = false; S.settings.layers = {h: true, e: true, w: false}; S.settings.recite = false; S.settings.lines = true; await loadSources();
            const i = IT.findIndex(x => x.id === 'k1'), it = IT[i], n = it.v.length;
            const keep = {h: SRC.hi.p, e: SRC.en.p}; SRC.hi.p = {}; SRC.en.p = {};
            SRC.en.p[it.id] = it.v.map((_, k) => k === 1 ? '' : 'EN' + k); SRC.hi.p[it.id] = it.v.map((_, k) => 'HI' + k);
            const d = document.createElement('div'); d.innerHTML = verseHTML(i); const v = d.firstElementChild;
            const kids = [...v.children].map(c => c.classList.contains('vline') ? 'V' : c.classList.contains('h') ? 'h' : c.classList.contains('e') ? 'e' : '');
            const r1 = [v.querySelectorAll('.vline').length === n, v.querySelectorAll('.layer.h').length === n, v.querySelectorAll('.layer.e').length === n - 1, kids.slice(0, 6).join('') === 'VheVhV'];
            delete SRC.en.p[it.id]; d.innerHTML = verseHTML(i); const w = d.firstElementChild;
            const r2 = [w.querySelectorAll('.layer.e').length === 1, w.lastElementChild.classList.contains('e'), w.querySelectorAll('.layer.h').length === n];
            SRC.hi.p = {}; d.innerHTML = verseHTML(i); const u = d.firstElementChild;
            const r3 = [u.querySelectorAll('.vline').length === 0, u.querySelectorAll('.vtext').length === 1];
            SRC.hi.p = {[it.id]: it.v.map((_, k) => 'HI' + k)}; S.settings.lines = false; d.innerHTML = verseHTML(i); const o = d.firstElementChild;
            const r4 = [o.querySelectorAll('.vline').length === 0, o.querySelectorAll('.layer.h').length === 1]; S.settings.lines = true;
            SRC.hi.p = keep.h; SRC.en.p = keep.e; delete S.settings.fn; return [...r1, ...r2, ...r3, ...r4]; })()""")
        check('meanings line by line (when chosen): each piece under its line; a source without pieces shows whole after the verse; none at all keeps the verse whole; not chosen, the meaning is whole', all(lbl), lbl)
        # line by line looks like pairs: no ॰ between a line and its meaning, a short dash between pairs, the full rule only at the end
        look = await ev("""(async () => { await openWork('sukhmani-sahib', true); S.settings.layers = {h: false, e: true, w: false}; S.settings.recite = false; S.settings.lines = true; delete S.settings.pair; await loadSources(); syncLayers();
            show('home'); openReader('k', IT.findIndex(x => x.id === 'a01.p3')); await new Promise(r => setTimeout(r, 500));
            const v = [...document.querySelectorAll('.verse')].find(e => e.querySelector('.vline')), ls = v.querySelectorAll('.vline'), m = v.querySelector('.vline + .layer');
            const dot = getComputedStyle(m, '::before').content, d1 = getComputedStyle(ls[0], '::before'), d2 = getComputedStyle(ls[1], '::before');
            return [dot === 'none', d1.content === 'none', d2.content === '""' && parseFloat(d2.width) < 80 && d2.borderTopStyle === 'solid', getComputedStyle(v).borderBottomStyle === 'solid']; })()""")
        check('line by line: each line sits on its meaning, a short dash parts the pairs, the verse ends with the full rule', all(look), look)
        # a verse taller than the screen: while it plays, the page turns inside it — the line being recited, with its meaning, comes up below the bar
        tall = await ev("""(async () => { stopAudio(); ytOK = false; await openWork('sukhmani-sahib', true); S.settings.layers = {h: false, e: true, w: false}; S.settings.recite = false; S.settings.lines = true; delete S.settings.pair; await loadSources(); syncLayers();
            const i = IT.findIndex(x => x.id === 'a01.p3'); show('home'); openReader('k', i); await new Promise(r => setTimeout(r, 500));
            PL.t = AUT.findIndex(a => a.some(x => x[0] === i)); const a = AUT[PL.t], m = a.findIndex(x => x[0] === i), s = a[m][1], e = endOf(i) ?? a[m + 1][1];
            PL.on = true; PL.cur = -1; $('#player').hidden = false; document.body.classList.add('playing'); setCur(i); await new Promise(r => setTimeout(r, 900));
            const y0 = scrollY; followLines(i, s + 0.02 * (e - s)); await new Promise(r => setTimeout(r, 700)); const y1 = scrollY;
            for (let n = 0; n < 5; n++){ followLines(i, e - 0.3); await new Promise(r => setTimeout(r, 300)); }   // as each tick does
            await new Promise(r => setTimeout(r, 500)); const y2 = scrollY, ls = document.getElementById('v' + i).querySelectorAll('.vline'), last = ls[ls.length - 1].getBoundingClientRect();
            const ok = [document.getElementById('v' + i).offsetHeight > innerHeight, y1 === y0, y2 > y0 + 100, last.top > $('#reader .bar').getBoundingClientRect().bottom && last.bottom < $('#player').getBoundingClientRect().top];
            window.scrollBy(0, -300); await new Promise(r => setTimeout(r, 300)); const y3 = scrollY; for (let n = 0; n < 3; n++){ followLines(i, e - 0.2); await new Promise(r => setTimeout(r, 300)); } ok.push(Math.abs(scrollY - y3) < 2);   // scrolled back by hand: left there
            stopAudio(); return ok; })()""")
        check('playing a verse taller than the screen: the page follows its lines, from the first to the last, once each', all(tall), tall)
        tallT = await ev("""(async () => { const i = IT.findIndex(x => x.id === 'a01.p3'); S.timing.on = true; openReader('k', i); await new Promise(r => setTimeout(r, 500));
            PL.t = AUT.findIndex(a => a.some(x => x[0] === i)); const a = AUT[PL.t], m = a.findIndex(x => x[0] === i), s = a[m][1], e = endOf(i) ?? a[m + 1][1];
            PL.on = true; PL.cur = -1; $('#player').hidden = false; document.body.classList.add('playing'); setCur(i); await new Promise(r => setTimeout(r, 900));
            const y0 = scrollY; for (let n = 0; n < 5; n++){ followLines(i, e - 0.3); await new Promise(r => setTimeout(r, 300)); }
            await new Promise(r => setTimeout(r, 500)); const y2 = scrollY; S.timing.on = false; stopAudio(); return [y0, y2]; })()""")
        check('with Audio timing on too, the page follows the lines of a verse taller than the screen', tallT[1] > tallT[0] + 100, tallT)
        # a third meaning language: with a Punjabi source the capsule shows ਪੰ · En (English app) or ਪੰ · हिं
        # (Hindi app), always four places; Punjabi pieces sit under their lines; Sources lists it and "Meanings in the bar";
        # search finds it; recitation mode turns it off too
        pa = await ev("""(async () => { await openWork('narayana-upanishad', true); show('home'); const S0 = JSON.stringify(S.settings);
            S.settings.ui = 'en'; S.settings.layers = {h: false, e: true, w: false, pa: true}; S.settings.recite = false; S.settings.lines = true; delete S.settings.pair;
            const i = IT.findIndex(x => x.id === 'k1'), it = IT[i], n = it.v.length;
            W.sources.pa = [{id: 'pa-test', file: 'meanings/pa-test', title: {hi: 'परीक्षा', en: 'Test'}}];
            SRC.pa = {meta: W.sources.pa[0], id: 'pa-test', m: {[it.id]: ['ਪਰਖ ਅਰਥ ਸਾਰਾ']}, p: {[it.id]: it.v.map((_, k) => 'ਪਰਖ' + k)}}; IDX = null;
            syncLayers(); openReader('k', i); await new Promise(r => setTimeout(r, 400));
            const cap = () => [...document.querySelectorAll('#rLayers button')].map(b => b.textContent.trim() || b.dataset.l).join('·');
            const c1 = cap();
            const d = document.createElement('div'); d.innerHTML = verseHTML(i); const v = d.firstElementChild;
            const lay = [v.querySelectorAll('.layer.pa').length === n, v.querySelector('.vline + .layer.pa') != null, v.querySelectorAll('.layer.e').length > 0];
            S.settings.ui = 'hi'; syncLayers(); const c2 = cap();
            S.settings.pair = 'hi,en'; syncLayers(); const c3 = cap(); delete S.settings.pair; S.settings.ui = 'en'; syncLayers();
            show('settings'); await new Promise(r => setTimeout(r, 200));
            const srcs = [!!document.querySelector('#setBody [data-src="pa"]') === (srcList('pa').length > 1), [...document.querySelectorAll('#sPair option')].map(o => o.textContent).join('|')];
            openSearch('text'); document.querySelector('#q').value = 'ਪਰਖ ਅਰਥ'; runSearch(); const found = document.querySelectorAll('#sRes .res').length > 0 && !document.querySelector('#scope [data-scope="pa"]').hidden;
            toggleRecite(); const off = !S.settings.layers.pa; toggleRecite(); const back = !!S.settings.layers.pa;
            delete W.sources.pa; SRC.pa = null; IDX = null; S.settings = JSON.parse(S0); syncLayers(); save(); show('home');
            return {c1, c2, c3, lay, srcs, found, off, back}; })()""")
        check('a third meaning language: ਪੰ · En in an English app, ਪੰ · हिं in a Hindi one, हिं · En when chosen; four places', pa['c1'].split('·')[:2] == ['ਪੰ', 'En'] and pa['c2'].split('·')[:2] == ['ਪੰ', 'हिं'] and pa['c3'].split('·')[:2] == ['हिं', 'En'] and len(pa['c1'].split('·')) == 4, pa)
        check('a third meaning language: its pieces under their lines, in Sources with "Meanings in the bar" (its own menu only when it has two), searchable, off in recitation mode',
              all(pa['lay']) and pa['srcs'][0] and pa['srcs'][1].split('|') == ['ਪੰ · En', 'ਪੰ · हिं', 'हिं · En'] and pa['found'] and pa['off'] and pa['back'], pa)
        # footnotes and commentary: the book's footnotes show under their meaning, and ☰ › More settings › Footnotes (shown only for
        # a work with footnotes) hides them; a commentary is off until chosen in Sources (its picker shown only for a work that has
        # one), then sits after the meanings under its name, with its own footnotes
        cm = await ev("""(async () => { await openWork('shiv-aarti', true); show('settings'); await new Promise(r => setTimeout(r, 200));
            const none = [!document.querySelector('#setBody #scm0'), !document.querySelector('#setBody #sfn')];
            await openWork('bhagavata-purana', true); show('home'); const S0 = JSON.stringify(S.settings), C0 = JSON.stringify(S.src[W.id] || {});
            S.settings.layers = {h: true, e: false, w: false}; S.settings.recite = false; delete S.settings.fn;
            const i = IT.findIndex(x => x.id === '10.9.14'); openReader('k', i); for (let n = 0; n < 40 && !(SRC.hi && SRC.hi.m['10.9.14']); n++) await new Promise(r => setTimeout(r, 150));
            const at = () => { const d = document.createElement('div'); d.innerHTML = verseHTML(i); return d.firstElementChild; };
            const fn1 = !!at().querySelector('.layer.h ~ .layer.fns .fn.h'); S.settings.fn = false; const fn0 = !at().querySelector('.fn'); delete S.settings.fn;
            show('settings'); await new Promise(r => setTimeout(r, 200)); const sw = !!document.querySelector('#setBody #sfn') && !document.querySelector('#setBody #scm0');
            W.sources.cm = [{id: 'sa-test', file: 'commentary/sa-test', title: {hi: 'परीक्षा टीका', en: 'Test commentary'}, lang: 'sa'}];
            show('settings'); await new Promise(r => setTimeout(r, 200)); const sel = document.querySelector('#setBody #scm0');
            const pick = [!!sel, sel && !sel.checked, cmOn().length === 0, !at().querySelector('.layer.cm')];
            S.src[W.id] = {cm: ['sa-test']}; SRC.cm = [{meta: W.sources.cm[0], id: 'sa-test', m: {'10.9.14': ['परीक्षा व्याख्या', ['टीकाकी टिप्पणी']]}, got: new Set(PARTS.map(P => P.k))}];
            const v = at(), c = v.querySelector('.layer.cm'), last = [...v.children].filter(x => x.classList.contains('layer')).pop();
            const shown = [!!c, c && c.querySelector('.lbl').textContent === TT(W.sources.cm[0].title), c && c.textContent.includes('परीक्षा व्याख्या'), c && !!c.querySelector('.fn'), last === c];
            delete W.sources.cm; SRC.cm = null; S.settings = JSON.parse(S0); S.src[W.id] = JSON.parse(C0); save(); show('home');
            return {none, fn1, fn0, sw, pick, shown}; })()""")
        check('footnotes: under their meaning, hidden by ☰ › More settings › Footnotes, which only a work with footnotes shows', all(cm['none']) and cm['fn1'] and cm['fn0'] and cm['sw'], cm)
        check('commentary: its switch only for a work with one, off until turned on; then after the meanings under its name, with its footnotes', all(cm['pick']) and all(cm['shown']), cm)
        # one commentary in two languages: one line in Sources, shown in the languages lit in the capsule, its name once; an
        # older choice of either language is that commentary
        cl = await ev("""(async () => { await openWork('narayana-upanishad', true); show('home'); const S0 = JSON.stringify(S.settings), C0 = JSON.stringify(S.src[W.id] || {});
            S.settings.recite = false; S.settings.layers = {h: false, e: true, w: false}; S.src[W.id] = {cm: 'hi-scriptures'}; await loadSources('meanings');
            show('settings'); await new Promise(r => setTimeout(r, 200)); const menu = [...document.querySelectorAll('#setBody .cmsw .sw')].map(o => o.textContent), old = [];
            for (const v of ['en-scriptures', 'hi-scriptures', 'off']){ S.src[W.id] = {cm: v}; renderSettings(); old.push(document.querySelector('#setBody #scm0').checked); } S.src[W.id] = {cm: 'hi-scriptures'};
            const at = (h, e) => { S.settings.layers = {h, e, w: false}; const d = document.createElement('div'); d.innerHTML = verseHTML(0); return [...d.querySelectorAll('.layer.cm')].map(c => c.lang + (c.querySelector('.lbl') ? '*' : '')).join(' '); };
            const r = {menu, old, en: at(false, true), hi: at(true, false), both: at(true, true), none: at(false, false)};
            S.settings = JSON.parse(S0); S.src[W.id] = JSON.parse(C0); save(); await loadSources('meanings'); show('home'); return r; })()""")
        check('commentary in two languages: one line in Sources; shown in the languages lit in the capsule, its name once', len(cl['menu']) == 1 and cl['old'] == [True, True, False] and [cl['en'], cl['hi'], cl['both'], cl['none']] == ['en*', 'hi*', 'hi* en', ''], cl)
        # the app in Punjabi (docs/PLAYBOOK.md §7): the pill shows the languages the page has; ਪੰ in the library turns every page Punjabi; a work
        # without Punjabi takes the next language chosen, whole; each kind of work keeps the meanings last on in it
        pj = await ev("""(async () => { const S0 = JSON.stringify(S.settings), w0 = W && W.id, wait = n => new Promise(r => setTimeout(r, n)), pill = v => [...document.querySelectorAll('#' + v + ' .lyr.uilang button')].filter(b => !b.hidden).map(b => b.dataset.u + (b.classList.contains('on') ? '*' : '')).join(' ');
            const has = (sel, re) => [...document.querySelectorAll(sel)].filter(e => e.offsetParent && !e.closest('.lyr') && re.test(e.innerText)).map(e => e.innerText.slice(0, 40)), O = {}, DEVA = /[\u0900-\u0963]/, LAT = /[A-Za-z]{3}/, GURM = /[\u0A00-\u0A7F]/;
            Object.assign(S.settings, {ui: 'en', langs: [], recite: false, fn: true, lines: false}); delete S.settings.lay; delete S.settings.layOf; delete S.settings.pair; libPath = []; show('library'); await wait(100);
            S.settings.layers = {h: false, e: true, w: false, pa: true}; const tap = async (v, l) => { document.querySelector('#' + v + ' .lyr.uilang [data-u=' + l + ']').click(); await wait(300); };
            await tap('library', 'hi'); await tap('library', 'pa'); O.library = [pill('library'), document.documentElement.lang, has('#libTitle, #libSub, #libCrumbs, #libList > *, #library .views', DEVA).length, has('#libTitle, #libSub, #libCrumbs, #libList > *, #library .views', LAT).length];
            libPath = ['gurbani']; renderLibrary(); O.shelf = [has('#libTitle, #libSub, #libCrumbs, #libList > *, #library .views', DEVA).length, has('#libTitle, #libSub, #libCrumbs, #libList > *, #library .views', LAT).length]; libPath = [];
            await openWork('japji-sahib', true); show('home'); await wait(300); O.gurbani = [pill('home'), has('#home', DEVA).length, has('#home', LAT).length];
            const n = IT.findIndex(x => x.id === 'p34'); openReader('k', n); await wait(400); O.reader = [S.settings.layers.pa, S.settings.layers.e, document.querySelector('#v' + n + ' .fns .fnt, #v' + n + ' .fns').innerText.split('\\n')[0]];
            show('settings'); await wait(300); O.settings = [has('#setBody', DEVA).length, has('#setBody', LAT)]; mainMenu(); await wait(200); O.menu = has('#sheetBody', DEVA).concat(has('#sheetBody', LAT)); closeSheet();
            show('home'); openSearch('text', true); O.chips = [...document.querySelectorAll('#scope .chip')].filter(c => !c.hidden).map(c => c.dataset.scope).join(' ');
            await openWork('hanuman-chalisa', true); show('home'); await wait(300); O.hindu = [pill('home'), document.documentElement.lang, has('#home', GURM).length, S.settings.layers.h, S.settings.layers.e];
            S.settings.layers.e = true; save(); await openWork('japji-sahib', true); show('home'); O.kept = [S.settings.layers.pa, S.settings.layers.e]; await openWork('hanuman-chalisa', true); show('home'); O.kept2 = [S.settings.layers.h, S.settings.layers.e];
            show('library'); await wait(100); O.back = document.documentElement.lang; openSearch('lib'); const q = $('#q'); q.value = 'ਜਪੁਜੀ'; q.dispatchEvent(new Event('input', {bubbles: true})); await wait(600); O.found = ($('#sRes .snip') || {}).innerText;
            S.settings = JSON.parse(S0); save(); if (w0) await openWork(w0, true); applyLang(); syncLayers(); show('library'); return O; })()""")
        check('Punjabi: ਪੰ · हिं · En in the library, ਪੰ · En in Gurbani, हिं · En elsewhere, the chosen one lit', [pj['library'][0], pj['gurbani'][0], pj['hindu'][0]] == ['pa* hi en', 'pa* en', 'hi* en'], pj)
        check('Punjabi chosen in the library: the library, a Gurbani work, its settings and the menu are whole in Punjabi', pj['library'][1:] == ['pa', 0, 0] and pj['shelf'] == [0, 0] and pj['gurbani'][1:] == [0, 0] and pj['settings'][0] == 0 and not pj['menu'] and pj['reader'] == [True, False, 'ਪਦ-ਟਿੱਪਣੀਆਂ'] and pj['back'] == 'pa', pj)
        check('a work without Punjabi opens whole in the next language chosen, with its meaning; each kind of work keeps its own meanings', pj['hindu'][1:] == ['hi', 0, True, False] and pj['kept'] == [True, False] and pj['kept2'] == [True, True], pj)
        check('search: a Punjabi name is found, and a meaning\'s chip only where the work has that meaning', pj['found'] == 'ਜਪੁਜੀ ਸਾਹਿਬ' and pj['chips'] == 'v e pa n', pj)
        # two commentaries: a switch each; one on is simply shown; with both on each is a row under its name, the first turned on open,
        # opened and closed for the whole work at once, the row tapped staying where it is
        ct = await ev("""(async () => { await openWork('japji-sahib', true); show('home'); const S0 = JSON.stringify(S.settings), C0 = JSON.stringify(S.src[W.id] || {}), wait = n => new Promise(r => setTimeout(r, n));
            S.settings.ui = 'en'; S.settings.recite = false; S.settings.layers = {h: false, e: false, w: false, pa: true}; delete S.src[W.id]; await loadSources('meanings');
            const tap = async n => { show('settings'); await wait(200); const b = document.querySelector('#setBody #scm' + n); b.click(); await wait(600); };
            const names = async () => { show('settings'); await wait(200); return [...document.querySelectorAll('#setBody .cmsw .sw')].map(o => o.textContent); }, menu = await names();
            const at = () => [...document.querySelectorAll('#v12 .cmh, #v12 .layer.cm')].map(e => e.classList.contains('cmh') ? 'row' + (e.getAttribute('aria-expanded') === 'true' ? '+' : '-') : e.hidden ? '' : e.querySelector('.lbl') ? 'text*' : 'text').filter(Boolean).join(' ');
            const open = async () => { show('home'); openReader('k', 12); await wait(500); return at(); };
            const off = await open(); await tap(1); const one = await open(); await tap(0); const two = await open();
            const btn = () => [...document.querySelectorAll('#v12 .cmh')].find(b => b.getAttribute('aria-expanded') === 'false'); btn().scrollIntoView({block: 'center'}); await wait(200);
            const b = btn(), y = b.getBoundingClientRect().top; b.click(); await wait(100); const both = at(), still = Math.abs(b.getBoundingClientRect().top - y) < 3, all = [...document.querySelectorAll('#reader .cmh')].every(x => x.getAttribute('aria-expanded') === 'true'); const again = await open();
            S.settings = JSON.parse(S0); S.src[W.id] = JSON.parse(C0); save(); await loadSources('meanings'); syncLayers(); show('home'); return {menu, off, one, two, both, still, all, again}; })()""")
        check('two commentaries: a switch each; one shown as it is; both as rows under their names, the first turned on open; opened for the whole work, the row staying in place',
              len(ct['menu']) == 2 and ct['off'] == '' and ct['one'] == 'text*' and sorted(ct['two'].split(' ')) == ['row+', 'row-', 'text'] and ct['both'] == 'row+ text row+ text' and ct['still'] and ct['all'] and ct['again'] == ct['both'], ct)
        # A+ / A− and a meaning switched on or off, pressed inside a long commentary, keep the words being read where they are (the owner)
        kp = await ev("""(async () => { await openWork('japji-sahib', true); show('home'); const S0 = JSON.stringify(S.settings), C0 = JSON.stringify(S.src[W.id] || {}), wait = n => new Promise(r => setTimeout(r, n));
            S.settings.ui = 'en'; S.settings.size = 22; applyTheme(); S.settings.recite = false; S.settings.layers = {h: false, e: false, w: false, pa: true}; S.src[W.id] = {cm: ['pa-scriptures']}; await loadSources('meanings'); openReader('k', IT.findIndex(x => x.id === 'p34')); await wait(500);
            const c = () => document.querySelector('#v' + IT.findIndex(x => x.id === 'p34') + ' .layer.cm'), bar = document.querySelector('#reader .bar').getBoundingClientRect().bottom; window.scrollBy(0, c().getBoundingClientRect().top - bar + 120); await wait(300);
            const out = []; for (const b of ['#rBigger', '#rBigger', '#rSmaller', '#rSmaller']){ const t = topWords(), y = t(); document.querySelector(b).click(); await wait(300); out.push(Math.round(Math.abs(t() - y))); }
            const y = c().getBoundingClientRect().top; S.settings.layers.e = true; refreshReader(); await wait(200); out.push(Math.round(Math.abs(c().getBoundingClientRect().top - y)));
            S.settings = JSON.parse(S0); applyTheme(); S.src[W.id] = JSON.parse(C0); save(); await loadSources('meanings'); syncLayers(); show('home'); return out; })()""")
        check('A+ / A− and a meaning switched on keep the words being read where they are, inside a long commentary too', max(kp) <= 2, kp)
        # the verse's own words in a footnote (the owner): dark in its grey, not bold; a tap opens the word's meaning as in the verse; small words
        # the verse merely has too are left alone; an English note's Roman spelling is matched
        qw = await ev("""(async () => { await openWork('japji-sahib', true); show('home'); const S0 = JSON.stringify(S.settings), wait = n => new Promise(r => setTimeout(r, n)), n = IT.findIndex(x => x.id === 'p34');
            S.settings.ui = 'en'; S.settings.fn = true; S.settings.recite = false; S.settings.layers = {h: false, e: true, w: false, pa: true}; await loadSources('meanings'); openReader('k', n); await wait(400);
            const el = document.querySelector('#v' + n), t = l => [...el.querySelectorAll('.fn[lang="' + l + '"] .qw')].map(q => q.textContent), q = [...el.querySelectorAll('.fn[lang="pa"] .qw')].find(q => q.textContent === 'ਨੀਸਾਣੁ'), c = getComputedStyle(q);
            const look = [c.color === getComputedStyle(el.querySelector('.vtext')).color, c.color !== getComputedStyle(q.parentElement).color, c.fontWeight === getComputedStyle(q.parentElement).fontWeight];
            q.click(); await wait(250); const a = $('#sheetBody').innerText; closeSheet(); await wait(250); const w = [...el.querySelectorAll('.vtext .w')].find(x => x.textContent.startsWith('ਨੀਸਾਣੁ')); w.click(); await wait(250); const b = $('#sheetBody').innerText; closeSheet();
            const plain = quoteHTML('ਪ੍ਰਭੂ ਦੇ ਦਰ ਉੱਤੇ ਧਰਮ ਕਮਾਉਣਾ ਹੈ।', 'pa', n).includes('qw');
            S.settings = JSON.parse(S0); save(); await loadSources('meanings'); syncLayers(); show('home'); return {pa: t('pa'), en: t('en'), look, same: a === b && a.length > 20, plain}; })()""")
        check('the verse\'s own words in a footnote are dark, not bold, and open the same meaning as in the verse; other words are plain',
              {'ਪੰਚ', 'ਪਰਵਾਣੁ', 'ਨਦਰੀ', 'ਕਰਮਿ', 'ਨੀਸਾਣੁ'} <= set(qw['pa']) and {'Panch', 'Paravanu', 'Nadari', 'karami', 'Nisanu'} <= set(qw['en']) and all(qw['look']) and qw['same'] and not qw['plain'], qw)
        # a book named in a footnote or a commentary (the Darpan, the Faridkot Teeka …): a small book before its name; a tap says what it is, in
        # the note's language; every name our Gurbani notes use is one the list knows (docs/PLAYBOOK.md §4)
        bk = await ev("""(async () => { await openWork('japji-sahib', true); show('home'); const S0 = JSON.stringify(S.settings), C0 = JSON.stringify(S.src[W.id] || {}), wait = n => new Promise(r => setTimeout(r, n));
            S.settings.fn = true; S.settings.recite = false; S.settings.layers = {h: false, e: true, w: false, pa: true}; S.src[W.id] = {cm: ['pa-scriptures']}; await loadSources('meanings'); openReader('k', IT.findIndex(x => x.id === 'p34')); await wait(400);
            const el = document.querySelector('#v' + IT.findIndex(x => x.id === 'p34')), out = {names: [...el.querySelectorAll('.bk')].map(b => b.dataset.bk + ' ' + b.dataset.ml).sort().join(', '), pic: !!el.querySelector('.bk svg use[href="#i-book"]'), sheet: []};
            for (const l of ['pa', 'en']){ el.querySelector('.bk[data-bk="darpan"][data-ml="' + l + '"]').click(); await wait(250); out.sheet.push($('#sheetBody').innerText); closeSheet(); await wait(250); }
            S.settings = JSON.parse(S0); S.src[W.id] = JSON.parse(C0); save(); await loadSources('meanings'); syncLayers(); show('home'); return out; })()""")
        check('a book named in a note: a small book before its name, and a tap says what it is, who wrote it and when, in the note\'s language',
              all(x in bk['names'] for x in ('darpan pa', 'darpan en', 'faridkot pa', 'faridkot en', 'shabdarth pa')) and bk['pic'] and 'ਸਾਹਿਬ ਸਿੰਘ' in bk['sheet'][0] and 'Sahib Singh' in bk['sheet'][1] and all('1962' in x for x in bk['sheet']), bk)
        # old works clear by themselves (docs/PLAYBOOK.md §10): over the limit, the one unopened the longest first, and no more than
        # needed; never the open one, one opened lately, one downloaded, or one with no date yet; never offline; nothing else goes
        cw = await ev("""(async () => { await openWork('shiv-aarti', true); const S0 = JSON.stringify(S.w), D0 = JSON.stringify(DEVS), day = 864e5, now = Date.now();
            await caches.delete('lib-v1'); const c = await caches.open('lib-v1'), ids = ['shiv-aarti', 'hanuman-chalisa', 'ramayan-aarti', 'katha-upanishad', 'lavan', 'japji-sahib', 'anand-sahib'];
            const fill = async () => { for (const id of ids) await c.put('library/' + findWork(id).path + '/work.json', new Response('x'.repeat(10000))); await c.put('library/glossary/sa.json', new Response('x'.repeat(10000))); };
            const left = async () => { const k = (await c.keys()).map(q => q.url); return ids.filter(id => k.some(u => u.includes(findWork(id).path + '/'))).concat(k.some(u => u.includes('glossary/sa')) ? ['sa'] : []).join(' '); };
            const days = {'shiv-aarti': 90, 'hanuman-chalisa': 60, 'ramayan-aarti': 50, 'katha-upanishad': 10, 'lavan': 80, 'japji-sahib': 40}; ids.forEach(id => { delete S.w[id]; if (days[id]) S.w[id] = {at: now - days[id] * day, keep: 1}; }); DEVS.dl = {lavan: {b: 1, at: 1}}; DEVS.seen = {};
            await fill(); const under = [await clearOldWorks(1e12), await left()];
            const one = [await clearOldWorks(60000), await left()]; await fill(); const all = [await clearOldWorks(5000), await left()], kept = S.w['hanuman-chalisa'].keep, seen = !!DEVS.seen['anand-sahib'];
            await fill(); Object.defineProperty(navigator, 'onLine', {value: false, configurable: true}); const off = await clearOldWorks(5000); delete navigator.onLine;
            S.w = JSON.parse(S0); for (const k in DEVS) delete DEVS[k]; Object.assign(DEVS, JSON.parse(D0)); devSave(); save(); await caches.delete('lib-v1'); show('home'); return {under, one, all, kept, seen, off}; })()""")
        every = 'shiv-aarti hanuman-chalisa ramayan-aarti katha-upanishad lavan japji-sahib anand-sahib sa'
        check('old works clear by themselves: only over the limit, the longest unopened first and no more than needed, never the open, recent, downloaded or undated one, never offline; notes and places stay',
              cw['under'] == [[], every] and cw['one'][0] == ['hanuman-chalisa'] and cw['all'] == [['hanuman-chalisa', 'ramayan-aarti', 'japji-sahib'], 'shiv-aarti katha-upanishad lavan anand-sahib sa'] and cw['kept'] and cw['seen'] and cw['off'] == [], cw)
        # footnotes come after every meaning, their name once, a paragraph each, left-aligned (the owner); and a Punjabi and English work
        # (Gurbani: no Hindi, the owner) keeps ਪੰ · En and the English app when English is turned off, whatever Hindi was left on elsewhere
        fo = await ev("""(async () => { await openWork('japji-sahib', true); const S0 = JSON.stringify(S.settings); S.settings.ui = 'en'; S.settings.recite = false; delete S.settings.fn; S.settings.lines = false;
            S.settings.layers = {h: true, e: true, w: false, pa: true}; await loadSources('meanings'); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const v = document.querySelector('#v0'), order = [...v.querySelectorAll('.layer')].map(l => l.className.replace('layer ', '')).slice(0, 3), f = v.querySelector('.fns'), ps = f.querySelectorAll('.fn.pa p').length;
            const shape = [f.querySelectorAll('.lbl').length, ps === SRC.pa.m.mool[1].length && ps > 1, getComputedStyle(f).textAlign, [...f.querySelectorAll('.fn')].map(x => x.lang).join(' ')];
            const cap = () => [...document.querySelectorAll('#rLayers button')].slice(0, 2).map(b => b.textContent.trim()).join('·'), kinds = workKinds().join(' '), c1 = cap();
            [...document.querySelectorAll('#rLayers button')][1].click(); await new Promise(r => setTimeout(r, 200)); const off = [cap(), LANG(), S.settings.ui, layerOn('e')];
            [...document.querySelectorAll('#rLayers button')][1].click(); const on = layerOn('e'); S.settings = JSON.parse(S0); save(); syncLayers(); applyLang(); show('home'); return {order, shape, kinds, c1, off, on}; })()""")
        check('footnotes: after every meaning, named once, a paragraph each, left-aligned, in the order of the meanings', fo['order'] == ['x pa', 'e', 'fns'] and fo['shape'] == [1, True, 'left', 'pa en'], fo)
        check('Gurbani: Punjabi and English only; English turned off and on again from the bar, the words following the meaning that is on', sorted(fo['kinds'].split()) == ['en', 'pa'] and fo['c1'] == 'ਪੰ·En' and fo['off'] == ['ਪੰ·En', 'pa', 'pa', False] and fo['on'], fo)
        # a footnote grows and shrinks with A−/A+, a step below its meaning, never larger
        fz = await ev("""(async () => { await openWork('bhagavata-purana', true); show('home'); const S0 = JSON.stringify(S.settings);
            S.settings.layers = {h: true, e: false, w: false}; S.settings.recite = false; delete S.settings.fn; syncLayers();
            const i = IT.findIndex(x => x.id === '10.9.14'); openReader('k', i); for (let n = 0; n < 40 && !document.querySelector('#v' + i + ' .fn'); n++) await new Promise(r => setTimeout(r, 150));
            const out = []; for (const sz of [16, 21, 34]){ S.settings.size = sz; applyTheme(); const f = document.querySelector('#v' + i + ' .fn'); out.push(f ? [parseFloat(getComputedStyle(f).fontSize), parseFloat(getComputedStyle(f.closest('.layer')).fontSize)] : null); }
            S.settings = JSON.parse(S0); applyTheme(); syncLayers(); save(); show('home'); return out; })()""")
        check("footnotes: the commentary's size, sized with A−/A+, a little below their meaning at every size", all(fz) and all(0 < m - f <= 2 for f, m in fz) and fz[0][0] < fz[1][0] < fz[2][0], fz)
        # a Roman-letter search shows the verse itself; Play from here ends with the open section
        rs = await ev("(async () => { await openWork('manas', true); show('home'); openSearch('text'); document.querySelector('#q').value = 'asur chal chonip'; runSearch(); await new Promise(r => setTimeout(r, 300)); const r = document.querySelector('#sRes .res'); return r ? [r.querySelector('.where').textContent, r.querySelector('.snip').textContent.slice(0, 12)] : 'none'; })()")
        check('search: a verse found by Roman letters is shown as the verse, its place alone above it (no “· Verses”)', rs != 'none' and 'Verses' not in rs[0] and ' · पद' not in rs[0] and 'रहे' in rs[1], rs)
        # search forgives spelling: Tulsīdās's forms, sound-alike letters, a missing word, spaces, Roman letters, Hindi letters for Gurmukhi
        fz = await ev("""(async () => { const top = async (w, q) => { await openWork(w, true); show('home'); await loadSources(); openSearch('text'); document.querySelector('#q').value = q; runSearch(); const r = document.querySelector('#sRes .res'); return r ? IT[+r.dataset.i].id : null; };
            const out = {};
            for (const [w, q] of [['manas', 'aise bachan'], ['manas', 'मंगल भवन अमंगल हारी'], ['manas', 'सियाराम मय सब जग जानी'], ['manas', 'राम काज कीन्हे बिनु मोहि कहाँ बिश्राम'], ['manas', 'बिनु पग चलै सुनै बिनु काना'],
                ['manas', 'जय राम रमा रमनं समनं'], ['manas', 'होई है वही जो राम रचि राखा'], ['manas', 'mangal bhavan amangal hari'], ['manas', 'Jahan lagi nath'], ['manas', 'tan dhan dham'], ['sukhmani-sahib', 'प्रभ कै सिमरनि गरभि न बसै']]) out[q] = await top(w, q);
            out.none = await top('manas', 'श्री रामचंद्र कृपालु भजु मन'); return out; })()""")
        want = {'aise bachan': 'ayodhya.67.do67', 'सियाराम मय सब जग जानी': 'bal.8.cau1', 'राम काज कीन्हे बिनु मोहि कहाँ बिश्राम': 'sundar.1.do1', 'बिनु पग चलै सुनै बिनु काना': 'bal.118.cau3',
                'जय राम रमा रमनं समनं': 'uttar.14.cha1', 'होई है वही जो राम रचि राखा': 'bal.52.cau4', 'Jahan lagi nath': 'ayodhya.65.cau2', 'tan dhan dham': 'ayodhya.65.cau2', 'प्रभ कै सिमरनि गरभि न बसै': 'a01.p2'}
        bad = {q: fz.get(q) for q in want if fz.get(q) != want[q]}
        check('search forgives spelling: the verse meant comes first', not bad and fz['मंगल भवन अमंगल हारी'] and fz['mangal bhavan amangal hari'] == fz['मंगल भवन अमंगल हारी'] and fz['none'] is None, bad or fz)
        # Sri Guru Granth Sahib: first letters, Gurbani's silent word endings, an Ang by its number, names that open what they name
        gg = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home');
            const run = async q => { openSearch('text'); document.querySelector('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 50)); const r = document.querySelector('#sRes .res'); return r ? IT[+r.dataset.i].id : null; };
            const jump = async q => { await run(q); return [...document.querySelectorAll('#sRes [data-jump]')].map(b => b.dataset.jump); };
            const s = await run('ਹਰ ਹਰ ਨਾਮ ਧਿਆਇ');
            return {fl: await run('ਸਨਕਪ'), flr: await run('snkp'), fls: await run('ਸ ਨ ਕ ਪ'), sihari: s && IT[ID[s]].v.join(' ').includes('ਹਰਿ ਹਰਿ ਨਾਮੁ ਧਿਆ'), ang: await run('ਅੰਗ ੧੪'), ang608: await run('608'),
              raag: await jump('ਆਸਾ'), kabir: await jump('kabir')}; })()""")
        check('Gurbani search: first letters (ਸਨਕਪ, snkp), a final sihari or aunkar left off, an Ang by its number, a raag or writer by name', gg['fl'] == gg['flr'] == gg['fls'] == 'mool' and gg['sihari'] and gg['ang'] == '14.1' and gg['ang608'] == '607.3' and 'part.7' in gg['raag'] and 'writer.bhagat-kabir' in gg['kabir'], gg)
        # Gurbani typed in Roman with its vowels spelt any way (rho for ਰਹੁ, mere for ਮੇਰਿਆ) finds the line by its consonants; a
        # result opens at the line found, not at the shabad's start (the owner: a long shabad is hard to search by eye)
        gs = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home');
            const run = async q => { openSearch('text'); document.querySelector('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 50)); const r = document.querySelector('#sRes .res'); return r ? [IT[+r.dataset.i].id, +r.dataset.ln] : null; };
            const rho = await run('Ae Man mere tu sada rho'), mid = await run('ਹਰਿ ਨਾਲਿ ਰਹੁ ਤੂ ਮੰਨ ਮੇਰੇ');
            document.querySelector('#sRes .res').click(); await new Promise(r => setTimeout(r, 400));
            const p = lineEl(ID['917.2'], 1), top = p ? Math.round(p.getBoundingClientRect().top - $('#reader .bar').getBoundingClientRect().bottom) : null;
            return {rho, mid, top}; })()""")
        check('Gurbani search: Roman with its vowels spelt any way finds the line (rho for ਰਹੁ); a result opens at the line found', gs['rho'] == ['917.2', 0] and gs['mid'] == ['917.2', 1] and gs['top'] is not None and 0 <= gs['top'] <= 30, gs)
        # what was typed comes first; near spellings fold into one row at the end (the owner: “waheguru” found 148 verses, chance
        # ones first); ੴ by ik onkar; जय as जै; a compound's inner a; English by the words that carry it; previews from the line found
        ws = await ev("""(async () => { const run = async (w, q) => { await openWork(w, true); show('home'); await loadSources(); openSearch('text'); $('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 80));
              const rs = [...document.querySelectorAll('#sRes .res')]; return {top: rs[0] ? IT[+rs[0].dataset.i].id : null, snip: rs[0] ? rs[0].querySelector('.snip').textContent : '', n: rs.length, ids: rs.map(b => IT[+b.dataset.i].id), more: !!$('#nearMore'), mk: rs[0] ? [...rs[0].querySelectorAll('mark')].map(m => m.textContent) : []}; };
            const o = {wahe: await run('guru-granth-sahib', 'waheguru'), ik: await run('guru-granth-sahib', 'ik onkar'), ek: await run('guru-granth-sahib', 'ੴ'), mm: await run('guru-granth-sahib', 'ਮਨ ਮੇਰੇ'),
              jai: await run('hanuman-chalisa', 'jai hanuman'), hanu: await run('hanuman-chalisa', 'hanu'), ghosts: await run('hanuman-chalisa', 'ghosts'), snkp: await run('guru-granth-sahib', 'snkp'), krk: await run('guru-granth-sahib', 'kr kirpa'), manm: await run('guru-granth-sahib', 'man mere'), pavan: await run('sundarkand', 'pavan tanay'), soul: await run('bhagavad-gita', 'soul is eternal')};
            await run('hanuman-chalisa', 'hanu'); const before = $$('#sRes .res').length; if ($('#nearMore')) $('#nearMore').click(); o.opened = $$('#sRes .res').length > before && !$('#nearMore'); return o; })()""")
        check('work search: what was typed first, near spellings folded into one row that opens below (waheguru finds the Swayye, ਵਾਹਗੁਰੂ and ਵਾਹਿਗੁਰੂ alike; hanu not kahan te)', ws['wahe']['top'] == '1402.4' and 4 <= ws['wahe']['n'] <= 12 and ws['hanu']['more'] and ws['opened'] and all('जहाँ' not in s for s in [ws['hanu']['snip']]), {k: ws[k] for k in ('wahe', 'hanu', 'opened')})
        check('work search: ੴ, ik onkar find the Mool Mantar first; जय हनुमान first for “jai hanuman”; pavan tanay finds पवनतनय; English by its words and plurals', ws['ik']['top'] == ws['ek']['top'] == 'mool' and 'जय हनुमान ज्ञान' in ws['jai']['snip'] and sum('पवनतनय' in s for s in [ws['pavan']['snip']]) + (ws['pavan']['n'] >= 3) >= 1 and ws['ghosts']['n'] >= 1 and ws['soul']['n'] >= 1, ws)
        check('work search lights in saffron the words typed, and only those: जय हनुमान; ਵਾਹਿਗੁਰੂ (typed waheguru); ੴ (ik onkar); पवन तनय; the four words of snkp; Ghosts in the meaning; man mere not ਮਨਮੁਖ', ws['jai']['mk'][:2] == ['जय', 'हनुमान'] and 'ਵਾਹਿਗੁਰੂ' in ws['wahe']['mk'] and ws['ik']['mk'][:1] == ['ੴ'] and ws['snkp']['mk'] == ['ਸਤਿ', 'ਨਾਮੁ', 'ਕਰਤਾ', 'ਪੁਰਖੁ'] and ws['ghosts']['mk'] == ['Ghosts'] and ws['manm']['mk'][:2] == ['ਮਨ', 'ਮੇਰੇ'] and not any('ਮਨਮੁਖ' in m for m in ws['manm']['mk']) and set(ws['pavan']['mk']) & {'पवन', 'पवनतनय'}, {k: ws[k]['mk'] for k in ('jai', 'wahe', 'ik', 'snkp', 'ghosts', 'manm', 'pavan')})
        check('work search: a Roman word written without its vowels is the word (the owner: “kr kirpa” finds ਕਰਿ ਕਿਰਪਾ first, not ਕੂੜੇ … ਕਾਰ)', ws['krk']['mk'][:2] == ['ਕਰਿ', 'ਕਿਰਪਾ'], ws['krk'])
        check('a lit word sits on a soft saffron wash, in the text\'s own colour', await ev("(() => { const m = document.querySelector('#sRes .res mark'), s = document.querySelector('#sRes .res .snip'); if (!m) return false; const c = getComputedStyle(m), hex = getComputedStyle(document.documentElement).getPropertyValue('--saffron-soft').trim().replace(/^#(..)(..)(..)$/, (_, r, g, b) => 'rgb(' + [r, g, b].map(h => parseInt(h, 16)).join(', ') + ')'); return c.backgroundColor === hex && c.color === getComputedStyle(s).color; })()"))
        check('work search: a verse is shown from the line found, whatever the script (ਮਨ ਮੇਰੇ starts its preview at that line)', ws['mm']['snip'].startswith('ਮਨ ਮੇਰੇ') or ws['mm']['snip'].startswith('ਸੁਣਿ ਮਨ'), ws['mm'])
        vw = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); WS().org = 'writer'; renderHome();
            const seg = [...document.querySelectorAll('#orgSeg button')].map(b => b.dataset.org), rows = document.querySelectorAll('#orgList [data-group]').length;
            document.querySelector('[data-group="writer.guru-tegh-bahadur"]').click(); await new Promise(r => setTimeout(r, 400));
            const G = RG(), only = () => [...document.querySelectorAll('#rBody .verse')].every(v => G.set.has(+v.dataset.i)), o1 = only();
            for (let n = 0; n < 6; n++){ window.scrollTo(0, document.body.scrollHeight); ensure(); await new Promise(r => setTimeout(r, 100)); }
            const o2 = only(), shown = document.querySelectorAll('#rBody .verse').length;
            openSearch('text', false, true); const chip = document.querySelector('#sIn .chip.on').textContent;
            show('home'); WS().org = 'ang'; S.settings.atOpen = {}; renderHome(); document.querySelector('[data-hund="601"]').click();
            [...document.querySelectorAll('#orgList [data-at]')][7].click(); await new Promise(r => setTimeout(r, 400));
            const ang = [R.org, !!document.getElementById('v' + ID['607.3'])]; WS().org = 'k'; S.settings.atOpen = {}; save();
            return {seg, rows, n: G.list.length, o1, o2, shown, chip, own: chip === GNAME('writer.guru-tegh-bahadur'), ang}; })()""")
        check('Sri Guru Granth Sahib: Part · Writer · Bani · Ang; a writer opens a reading of only their verses, search from it narrowed to them; Ang 608 opens its part at the verse it begins in', vw['seg'] == ['k', 'writer', 'bani', 'ang'] and vw['rows'] == 34 and vw['o1'] and vw['o2'] and vw['shown'] > 20 and vw['own'] and vw['ang'] == ['k', True], vw)
        # a writer's verses play as their own reading (the owner: the player went on with the verses the recording sings next,
        # which are not the writer's, and the light stopped): when the recording reaches a verse not the writer's, the player goes on
        # to the writer's next verse, in whatever recording holds it; at a recording's end too
        gp = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); const G = GROUP['writer.guru-tegh-bahadur']; openReader(G.key, G.list[0]);
            for (let n = 0; n < 40 && !SRC.au; n++) await new Promise(r => setTimeout(r, 100));
            const nextOf = i => { const x = SRC.au.at[IT[i].id], L = AUT[x[0]], k = L.findIndex(y => y[0] === i); return k >= 0 && k + 1 < L.length ? L[k + 1] : null; };
            const a0 = G.list.find(i => hasAu(i) && nextOf(i) && !G.set.has(nextOf(i)[0])); if (a0 == null) return {none: true};
            playFrom(a0, null); ytOK = true; PL.seekT = null; const nx = nextOf(a0), want = nextAu(nx[0] + 1, IT.length - 1, G.key);
            ytInfo.t = nx[1] + 0.5; ytInfo.at = performance.now(); tick(); const step = [PL.on, PL.cur === want, G.set.has(PL.cur)];
            PL.seekT = null; const c = PL.cur, tr = SRC.au.tracks[PL.t], want2 = nextAu(tr.li + 1, IT.length - 1, G.key); onEnded(); const end = [PL.cur === want2, G.set.has(PL.cur), PL.cur > c];
            stopAudio(); ytOK = false; return {step, end}; })()""")
        check("Sri Guru Granth Sahib: a writer's verses play on as their own reading — past a verse not the writer's, and at a recording's end, the player goes to the writer's next verse", not gp.get('none') and gp['step'] == [True, True, True] and gp['end'] == [True, True, True], gp)
        # ⏮ ⏭ in a writer's reading go to the writer's verse before or after, in whatever recording holds it, past the verses
        # between that are not the writer's; after a single verse (▶ beside it), each press plays one verse alone
        gs = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); const G = GROUP['writer.guru-nanak-dev']; openReader(G.key, G.list[0]);
            for (let n = 0; n < 40 && !SRC.au; n++) await new Promise(r => setTimeout(r, 100));
            const au = G.list.filter(hasAu), tr = i => SRC.au.at[IT[i].id][0];
            const n = au.findIndex((i, k) => k > 0 && k + 2 < au.length && tr(i) !== tr(au[k + 1]) && au[k + 1] - i > 1); if (n < 0) return {none: true};
            const [x, y, z] = [au[n], au[n + 1], au[n + 2]], at = () => [PL.cur, PL.t, !!PL.one];
            playFrom(x, null); const next = (stepVerse(1), at()), next2 = (stepVerse(1), at()), prev = (stepVerse(-1), at()), prev2 = (stepVerse(-1), at());
            playFrom(y, y); const one = (stepVerse(1), at()); playFrom(y, y); const oneBack = (stepVerse(-1), at());
            playFrom(au[au.length - 1], null); stepVerse(1); const last = PL.cur === au[au.length - 1];
            stopAudio(); ytOK = false;
            return {next: next[0] === y && next[1] === tr(y), next2: next2[0] === z, prev: prev[0] === y, prev2: prev2[0] === x && prev2[1] === tr(x),
                    one: one[0] === z && one[2], oneBack: oneBack[0] === x && oneBack[2], last}; })()""")
        check("Sri Guru Granth Sahib, a writer's reading: ⏭ ⏮ go to the writer's next and previous verse, into another recording and back; after a single verse each plays one verse; at the last verse ⏭ stays",
              not gs.get('none') and all(gs.values()), gs)
        # Resume and Play all are as low in every language on a narrow phone, the place whole to its number, the sign after the words
        await pg.set_viewport_size({'width': 360, 'height': 780})
        rp = await ev("""(async () => { const o = [], z = ms => new Promise(r => setTimeout(r, ms)); for (const [w, id] of [['guru-granth-sahib', '1260.1'], ['guru-granth-sahib', '1352.4'], ['manas', 'kishkindha.10.cha1'], ['valmiki-ramayana', null]]){
              await openWork(w, true); show('home'); openReader('k', id && ID[id] != null ? ID[id] : 900); await z(200); setAnchor('k', id && ID[id] != null ? ID[id] : 900); for (const l of (workLangs().includes('pa') ? ['pa', 'en'] : ['hi', 'en'])){ chooseLang(l); applyLang(); show('home'); await z(150);
                const s = document.querySelector('#cGo small'), r = s.getBoundingClientRect(), b = [...document.querySelectorAll('.heroacts .btn')].map(x => Math.round(x.getBoundingClientRect().height)), k = document.querySelector('#hPlayAll > span');
                o.push([w, l, s.textContent, b, s.classList.contains('two') ? r.height > 24 : r.height < 24, [...s.children].every(x => x.scrollWidth <= x.clientWidth + 1 || !x.offsetWidth), k.lastElementChild.tagName.toLowerCase() === 'svg' && !!document.querySelector('#cGo > span > svg:last-child use[href="#i-resume"]')]); } } return o; })()""")
        await pg.set_viewport_size({'width': 390, 'height': 844})
        check('Resume and Play all keep one height in every language at 360 px, the place on one line, or the part and the verse on two, never cut; the play sign after the words', all(x[3][0] == x[3][1] and x[4] and x[5] and x[6] for x in rp) and len({x[3][0] for x in rp[:2]}) == 1, rp)
        # the footer keeps one height on a narrow phone (360 px), however long the name of where you are; in a work of one part it has the whole width
        await pg.set_viewport_size({'width': 360, 'height': 780})
        fh = await ev("""(async () => { const o = []; for (const [w, id] of [['narayana-suktam', 'shanti.1'], ['narayana-suktam', 'shanti.end'], ['shri-rudram', null], ['katha-upanishad', null], ['manas', 'ayodhya.222.do222'], ['bhagavad-gita', null]]){
              await openWork(w, true); show('home'); openReader('k', id ? ID[id] : IT.length - 1); await new Promise(r => setTimeout(r, 300)); updateHeader(); const e = $('#rMid .ml > span');
              o.push([w, e.textContent, Math.round(document.querySelector('#reader .navbar').getBoundingClientRect().height), e.scrollWidth <= e.clientWidth + 1]); } return o; })()""")
        await pg.set_viewport_size({'width': 390, 'height': 844})
        check('the reader footer keeps one height at 360 px, its name whole on one line', len({x[2] for x in fh}) == 1 and all(x[3] for x in fh), fh)
        # the footer's list in the Granth: the raag's shabads, plainly; the box finds an Ang and a line in it, a line opening there
        go = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); openReader('k', ID['917.2']); await new Promise(r => setTimeout(r, 500));
            const names = [document.querySelector('#rPrev span').textContent, document.querySelector('#rNext span').textContent];
            sectionSheet(); await new Promise(r => setTimeout(r, 200)); const rows = document.querySelectorAll('#sheetBody .secs [data-to]').length, grouped = !!document.querySelector('#sheetBody .gobani, #sheetBody .gopart');
            const q = document.querySelector('#goQ'); q.value = '938'; q.oninput(); const ang = IT[+document.querySelector('#goList [data-to]').dataset.to].id;
            q.value = 'ਸੁਣਿ ਮਾਛਿੰਦ੍ਰਾ'; q.oninput(); const b = document.querySelector('#goList [data-ln]'), line = b ? [IT[+b.dataset.to].id, +b.dataset.ln] : null; closeSheet();
            return {names, rows, grouped, ang, line}; })()""")
        check("footer in the Granth: the raags beside Ramkali; the list is the raag's shabads, ungrouped; the box finds an Ang and a line", go['names'] == [await ev("KNAME(20)"), await ev("KNAME(22)")] and go['rows'] > 100 and not go['grouped'] and 917 <= int(go['ang'].split('.')[0]) <= 938 and go['line'] == ['877.3', 1], go)
        # an Ang that begins inside a verse begun on the page before (Ang 110 at ਸੇਵਾ ਸੁਰਤਿ, the third line of 109.3): it opens at that
        # line, and the footer names the page of the line at the top of the screen (110 there, 109 above it)
        ap = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); WS().org = 'ang'; S.settings.atOpen = {}; renderHome();
            document.querySelector('[data-hund="101"]').click(); [...document.querySelectorAll('#orgList [data-at]')][9].click(); await new Promise(r => setTimeout(r, 500));
            const bar = $('#reader .bar').getBoundingClientRect().bottom, p = lineEl(ID['109.3'], 2), top = p ? Math.round(p.getBoundingClientRect().top - bar) : null;
            updateHeader(); const f110 = $('#rMid .ml').textContent;
            window.scrollBy(0, -(lineEl(ID['109.3'], 2).getBoundingClientRect().top - lineEl(ID['109.3'], 0).getBoundingClientRect().top)); await new Promise(r => setTimeout(r, 300));
            updateHeader(); const f109 = $('#rMid .ml').textContent; WS().org = 'k'; S.settings.atOpen = {}; save();
            return {txt: p && p.textContent, top, f110, f109}; })()""")
        check('Sri Guru Granth Sahib: an Ang that begins inside a verse opens at its first line, and the footer names the page of the line at the top', ap['txt'] and ap['txt'].startswith('ਸੇਵਾ ਸੁਰਤਿ') and ap['top'] is not None and 0 <= ap['top'] <= 30 and ap['f110'].startswith('Ang 110') and ap['f109'].startswith('Ang 109'), ap)
        # an Ang found by its number opens at its own first line (the footer names it), and the search from there looks in that Ang only, its
        # lines of a shabad that begins or ends on another Ang too; the raag and the whole work are a chip away; a raag opened is searched as a raag
        an = await ev("""(async () => { const z = ms => new Promise(r => setTimeout(r, ms)), chips = () => $$('#sIn .chip').map(c => c.textContent + (c.classList.contains('on') ? '*' : ''));
            const go = async q => { $('#q').value = q; runSearch(); await z(80); const nm = $('#nearMore'); if (nm) nm.click(); return $$('#sRes .res').map(b => [+b.dataset.i, +b.dataset.ln]); };
            await openWork('guru-granth-sahib', true); await Promise.all([1349, 1350].map(n => loadPart(IT[ID[n + '.1']].p))); const foot = [];
            for (const n of [1350, 110, 14]){ show('home'); $('#hSearch').click(); await go('Ang ' + n); $('#sRes .res').click(); await z(300); foot.push($('#rMid .ml').textContent.replace(' ▾', '')); }
            show('home'); $('#hSearch').click(); await go('1350'); $('#sRes .res').click(); await z(300); $('#rSearch').click(); const c1 = chips();
            const s = pageSpan(1350), inside = h => h.length > 0 && h.every(([i, l]) => (i > s.a || i === s.a && l >= s.x) && (i < s.b || i === s.b && l < s.y));
            const own = await go(IT[s.a].v[s.x]), other = await go(IT[s.a].v[1]), many = inside(await go('ਹਰਿ')), mean = inside(await go('Lord')), fl = await go(flLine(IT[s.b].v[s.y]).slice(0, 5));
            $$('#sIn .chip')[1].click(); await z(80); const raag = (await go(IT[s.a].v[1])).some(([i]) => i === s.a), c2 = chips();
            $$('#sIn .chip')[0].click(); await z(80); await go('ਬੇਦ'); $('#sRes .res').click(); await z(300); $('#rSearch').click(); const c3 = chips();
            history.back(); await z(500); $('#rSearch').click(); const c4 = chips();
            show('home'); openReader('k', PARTS[IT[s.a].p].a); await z(300); $('#rSearch').click(); const c5 = chips();
            show('home'); openReader('k', PARTS[IT[s.a].p].a); await z(300); sectionSheet(); $('#goQ').value = '1350'; $('#goQ').oninput(); $('#goList [data-to]').click(); await z(300); $('#rSearch').click(); const c6 = chips();
            return {foot, c1, own: own.some(([i, l]) => i === s.a && l === s.x), other: other.every(([i, l]) => i !== s.a || l >= s.x), many, mean, fl: !fl.length || inside(fl), raag, c2, c3, c4, c5, c6}; })()""")
        angc = ['Ang 1350*', 'Raag Prabhati', 'Whole work']
        check('an Ang found by its number opens at its own line; search from an Ang looks in that Ang, a chip widens it to the raag; a raag opened is searched as the raag',
              an['foot'] == ['Ang 1350', 'Ang 110', 'Ang 14'] and all(an[k] for k in ('own', 'other', 'many', 'mean', 'fl', 'raag')) and an['c1'] == an['c3'] == an['c4'] == an['c6'] == angc and an['c2'] == ['Ang 1350', 'Raag Prabhati*', 'Whole work'] and an['c5'][1:] == ['Raag Prabhati*', 'Whole work'], an)
        # a meaning found shows the words typed in its preview; one holding them only inside another word (art in earth) is a near spelling, after the rest
        mpv = await ev("""(async () => { const z = ms => new Promise(r => setTimeout(r, ms)), o = {};
            await openWork('bhagavad-gita', true); show('home');
            for (const q of ['art', 'मन', 'desire', 'कर्म', 'lord of the senses']){ $('#hSearch').click(); $('#q').value = q; runSearch(); await z(80);
              const M = $$('#sRes .res').filter(b => /meaning/.test(b.querySelector('.where').textContent)); o[q] = {n: M.length, unlit: M.filter(b => !b.querySelector('mark')).length, inside: M.some(b => /^(Pārtha|earth|heart|कामना)/.test((b.querySelector('mark') || {}).textContent || '')), near: !!$('#nearMore')}; show('home'); }
            return o; })()""")
        check('a meaning found shows the words typed, lit; words holding them only inside (earth for art) fold into the near spellings',
              all(v['unlit'] == 0 and not v['inside'] for v in mpv.values()) and mpv['desire']['n'] > 20 and mpv['मन']['near'], mpv)
        # a verse said from another text (the Purusha Suktam's mantra 17, sung before the Narayana Suktam) is named by that text in the
        # footer, the list and its place; Sources does not name the work; a drawer's header and handle stay while its text scrolls
        nks = await ev("""(async () => { const z = ms => new Promise(r => setTimeout(r, ms)); await openWork('narayana-suktam', true); show('home'); openReader('k', ID.m17); await z(300);
            const f = $('#rMid .ml').textContent, p = itemLabel(ID.m17), m = document.getElementById('v' + ID.m17).textContent + SRC.hi.m.m17[0].replace(/[०-९]/g, c => '०१२३४५६७८९'.indexOf(c)); sectionSheet(); await z(300); const rows = $$('#goList .sr').map(x => x.textContent); closeSheet(); await z(300);
            await openWork('japji-sahib', true); show('home'); show('settings'); const src = !!document.querySelector('#setBody .srcof'); show('home'); aboutWork('guru-granth-sahib'); await z(400);
            const at = () => ['.grab', '.shead', '#abShare'].map(s => Math.round(document.querySelector('#sheet ' + s).getBoundingClientRect().top)), a = at(), b = [4, 13, 120].map(y => { $('#sheet').scrollTop = y; return at(); }), sc = $('#sheet').scrollTop; closeSheet(); await z(300);
            return {f, p, m, rows, src, sc, still: b.every(x => JSON.stringify(x) === JSON.stringify(a)), a, b}; })()""")
        check("the Narayana Suktam's opening is named Purusha Suktam, never Mantra 17 before Mantra 1; Sources does not name the work; a drawer's header stays as it scrolls",
              nks['f'].startswith('Purusha Suktam') and nks['p'].endswith('Purusha Suktam · Mantra') and '17' not in nks['m'] and nks['rows'][1:3] == ['Purusha Suktam', 'Mantra 1–6'] and not nks['src'] and nks['sc'] > 100 and nks['still'], nks)
        # no text shows in the hairline between a drawer's handle and its header, on a phone whose pixels are not whole to a point (2.8125, where it showed)
        c3 = await b.new_context(viewport={'width': 360, 'height': 780}, device_scale_factor=2.8125, is_mobile=True, has_touch=True); p3 = await c3.new_page(); await p3.add_init_script('window.__SALUTE_MS = 0')
        await p3.goto(url); await p3.wait_for_function("typeof aboutWork === 'function' && LIB.length > 0"); await p3.evaluate("(async () => { closeTour(); aboutWork('guru-granth-sahib'); await new Promise(r => setTimeout(r, 600)); })()")
        y0 = await p3.evaluate("document.querySelector('#sheet .grab').getBoundingClientRect().bottom"); strip = set()
        for k in range(45):
            await p3.evaluate(f"$('#sheet').scrollTop = {k * 4.7}"); strip.add(await p3.screenshot(clip={'x': 16, 'y': y0 - 4, 'width': 200, 'height': 8}))
        await c3.close(); check("a drawer's text never shows between its handle and its header as it scrolls", len(strip) == 1, len(strip))
        # the progress bar runs over the reading being heard (the owner), however the recording is cut: Salok Mahala 9, a video of
        # its own, once over its 57 saloks (not per salok); the Gita's one video starts again at 0% at each chapter; the Manas's
        # Bal Kand, six videos, once over all six; a day of a parayan (Navah day 7: four kandas; Masa day 1: inside Bal Kand) once
        # over the day; a following phone in a group paath shows the same bar (partBar)
        pb = await ev("""(async () => {
            const at = (id, dt) => { const i = ID[id], a = SRC.au.at[id]; PL.t = a[0]; partBar(i, a[1] + (dt || 0), null); return parseFloat($('#pProg').style.width); };
            const r = {}, P0 = PL.org;
            await openWork('guru-granth-sahib', true); await loadSources(); show('home'); PL.org = 'k';
            const m9 = IT.filter(x => x.p === 48).map(x => x.id);
            r.m9first = at(m9[0]); r.m9mid = at(m9[11]); r.m9last = at(m9[m9.length - 1]); r.m9a = at(m9[10], 5); r.m9b = at(m9[11], 5);
            await openWork('bhagavad-gita', true); await loadSources(); show('home'); PL.org = 'k';
            const g2 = IT.find(x => x.p === 2).id, g1 = IT.filter(x => x.p === 1).map(x => x.id);
            r.gitaCh = at(g2); r.gitaPrevEnd = at(g1[g1.length - 1]); r.gitaOne = SRC.au.tracks.length;
            await openWork('manas', true); await loadSources(); show('home'); PL.org = 'k';
            const bal = IT.filter(x => (x.p || 0) === 0 && SRC.au.at[x.id]), t1 = bal.find(x => SRC.au.at[x.id][0] === 1);
            r.balVideos = new Set(bal.map(x => SRC.au.at[x.id][0])).size; r.balT1 = at(t1.id); r.balFirst = at(bal[0].id);
            PL.org = 'N'; const [na, nb] = dayRange('N', 7), d7 = IT.slice(na, nb + 1).filter(x => SRC.au.at[x.id]);
            r.n7parts = new Set(d7.map(x => x.p || 0)).size; r.n7first = at(d7[0].id); r.n7last = at(d7[d7.length - 1].id);
            const k3 = d7.find(x => x.p === 3); r.n7k3 = at(k3.id);
            PL.org = 'M'; const [ma, mb] = dayRange('M', 1), m1 = IT.slice(ma, mb + 1).filter(x => SRC.au.at[x.id]);
            r.m1last = at(m1[m1.length - 1].id); r.m1first = at(m1[0].id);
            PL.org = P0; show('home'); return r; })()""")
        check('progress bar: Salok Mahala 9 runs once over the part (0% at its first salok, rising salok by salok, near 100% at its last), not per salok',
              pb and pb['m9first'] < 5 and 10 < pb['m9mid'] < 40 and pb['m9last'] > 90 and pb['m9b'] > pb['m9a'], pb)
        check('progress bar: a video holding several parts (the Gita) starts again at 0% at each chapter', pb and pb['gitaOne'] == 1 and pb['gitaCh'] < 1 and pb['gitaPrevEnd'] > 90, pb)
        check('progress bar: a part over several videos (the Manas\'s Bal Kand) runs once over all of them', pb and pb['balVideos'] > 1 and pb['balFirst'] < 1 and 5 < pb['balT1'] < 40, pb)
        check('progress bar: a parayan day runs once over the day, across kandas (Navah day 7) and ending inside one (Masa day 1)',
              pb and pb['n7parts'] > 1 and pb['n7first'] < 3 and 5 < pb['n7k3'] < 95 and pb['n7last'] > 90 and pb['m1first'] < 3 and pb['m1last'] > 90, pb)
        # the playing speed (the owner, for elders): a tap on 1× only opens the speed sheet, Normal first; a speed chosen fills the
        # button; it is never saved, so the next opening of the app starts at 1×
        sp = await ev("""(async () => { $('#pRate').click(); await new Promise(r => setTimeout(r, 200));
            const opts = [...document.querySelectorAll('#sheetBody [data-rate]')].map(b => +b.dataset.rate), still = RATE();
            document.querySelector('#sheetBody [data-rate="1.25"]').click(); await new Promise(r => setTimeout(r, 100));
            const now = RATE(), filled = $('#pRate').classList.contains('on'), open = $('#sheet').classList.contains('on'); save();
            const kept = JSON.parse(localStorage.getItem(LS)).settings.rate;
            S.settings.rate = 2; migrate(); const old = S.settings.rate;
            setRate(1); return {opts, still, now, filled, open, kept: kept === undefined ? null : kept, old: old === undefined ? null : old, back: RATE(), plain: !$('#pRate').classList.contains('on')}; })()""")
        check('playing speed: a tap only opens the sheet (Normal first: 1, 0.75, 1.25, 1.5); a choice sets it, fills the button and closes the sheet',
              sp and sp['still'] == 1 and sp['opts'] == [1, 0.75, 1.25, 1.5] and sp['now'] == 1.25 and sp['filled'] and not sp['open'], sp)
        check('playing speed: never saved, and a speed an older version saved is dropped, so every opening starts at 1×', sp and sp['kept'] is None and sp['old'] is None and sp['back'] == 1 and sp['plain'], sp)
        # the Sukhmani's verses inside the Granth keep their own sections (a19.salok): the footer names the Ang they are on, not "Ang 0"
        fa = await ev("""(async () => { await openWork('guru-granth-sahib', true); show('home'); openReader('k', ID['a19.salok']); await new Promise(r => setTimeout(r, 500));
            document.getElementById('v' + ID['a19.salok']).scrollIntoView(); await new Promise(r => setTimeout(r, 300)); updateHeader();
            const t = $('#rMid .ml').textContent; show('home'); return [atPage(ID['a19.salok']), t]; })()""")
        check('Sri Guru Granth Sahib: a Sukhmani verse shows the Ang it is on in the footer (288), not Ang 0', fa[0] == 288 and '288' in fa[1].replace('२', '2').replace('८', '8'), fa)
        # Gurbani's titles in Gurmukhi with ਪੰ (the owner): the part, the named bani and the verse type over the Salok Sahaskriti read in Punjabi;
        # with En, in English; the setting is put back
        ph = await ev("""(async () => { const L0 = JSON.stringify(S.settings.layers); await openWork('guru-granth-sahib', true); show('home');
            const look = async (pa, en) => { S.settings.layers.pa = pa; S.settings.layers.e = en; openReader('k', ID['1353.1']); await new Promise(r => setTimeout(r, 500));
              const v = document.getElementById('v' + ID['1353.1']); let h = v.previousElementSibling, got = [];
              while (h && h.matches('.part-h, .topic-h, .vtype')){ got.unshift(h.textContent.trim()); h = h.previousElementSibling; } return got; };
            const pa = await look(true, false), en = await look(false, true); S.settings.layers = JSON.parse(L0); save(); show('home');
            return {pa, en}; })()""")
        check('Gurbani titles: with ਪੰ the part, the named bani and the verse type are in Gurmukhi (ਸਲੋਕ ਸਹਸਕ੍ਰਿਤੀ · ਸਲੋਕ ਸਹਸਕ੍ਰਿਤੀ (ਮਹਲਾ 1) · ॥ ਸਲੋਕ ॥); with En in English', ph['pa'] == ['ਸਲੋਕ ਸਹਸਕ੍ਰਿਤੀ', 'ਸਲੋਕ ਸਹਸਕ੍ਰਿਤੀ (ਮਹਲਾ 1)', '॥ ਸਲੋਕ ॥'] and ph['en'][:2] == ['Salok Sahaskriti', 'Salok Sahaskriti (Mahala 1)'] and len(ph['en']) == 3, ph)
        # a timing flag (set with ⚑; ⋮ has nothing about timing): only that verse joins the to-hear list (seen in timing mode); the
        # blue dot on ▶ shows it is marked; it leaves the list once its start is set
        fg = await ev("""(async () => { const k0 = JSON.stringify(S.timing.flags); await openWork('manas', true); await loadSources(); show('home');
            const i = IT.findIndex(x => x.id === 'bal.1.cau2'); openReader('k', i); await new Promise(r => setTimeout(r, 500));
            S.timing.on = true; const before = new Set(toHearIds()); S.timing.on = false;
            itemMenu(i); await new Promise(r => setTimeout(r, 150)); const menu = [...document.querySelectorAll('#sheetBody [data-x]')].map(b => b.dataset.x);
            closeSheet(); toggleFlag(i); await new Promise(r => setTimeout(r, 200));
            S.timing.on = true; const added = toHearIds().filter(j => !before.has(j)); S.timing.on = false;
            const off = !!document.querySelector('#v' + i + ' .vplay .revd');
            flagDone(IT[i].id); S.timing.on = true; const gone = !toHearIds().includes(i) || before.has(i); S.timing.on = false;
            S.timing.flags = JSON.parse(k0); syncFlags(); save();
            return [menu.slice(0, 3).join() === 'play,note,copy' && !menu.includes('flag') && !menu.includes('edit'), added.length === 1 && added[0] === i, off, gone]; })()""")
        check('timing flag: not in ⋮; a flag puts only that verse on the check list; the blue dot on ▶ shows it; it leaves once set', all(fg), fg)
        # the ⚑ on an admin's device, with no switch for it (the owner): while playing, a blue ⚑ bottom left of the verse recited and
        # its neighbours, outside timing mode; a tap fills it, marks the verse (on the settings' to-hear list too, and ▶ needs no dot); timing mode hides it
        # no player is left to report a time while this test waits: a real player loaded by an earlier check would set the app playing
        # again in the middle of it and move the light off the verse under test
        vf = await ev("""(async () => { document.querySelector('#ytBox').innerHTML = ''; ytVid = ''; ytOK = false; const k0 = JSON.stringify(S.timing.flags), f0 = S.timing.flagsOn; await openWork('manas', true); await loadSources(); show('home');
            const i = IT.findIndex(x => x.id === 'bal.1.cau2'); show('settings'); renderSettings(); const none = !document.querySelector('#stf'); show('home'); openReader('k', i); await new Promise(r => setTimeout(r, 400)); const d = j => getComputedStyle(document.querySelector('#v' + j + ' .vflag')).display, idle = d(i) === 'none';
            stopAudio(); ytOK = false; PL.on = true; PL.t = AUT.findIndex(a => a.some(x => x[0] === i)); PL.cur = -1; $('#player').hidden = false; document.body.classList.add('playing'); setCur(i); await new Promise(r => setTimeout(r, 400));
            const shown = [d(i - 1), d(i), d(i + 1), d(i + 2)].join() === 'flex,flex,flex,none' && !document.querySelector('#v' + i + ' .vflag .on');
            document.querySelector('#v' + (i + 1) + ' [data-a=tflag]').click(); await new Promise(r => setTimeout(r, 200)); stopAudio(); await new Promise(r => setTimeout(r, 100));
            const kept = d(i + 1) === 'flex' && d(i) === 'none'; document.querySelector('#v' + (i + 1) + ' [data-a=tflag]').click(); await new Promise(r => setTimeout(r, 100));
            document.querySelector('#v' + i + ' [data-a=tflag]').click(); await new Promise(r => setTimeout(r, 200));
            const filled = !!document.querySelector('#v' + i + ' .vflag .on') && !!document.querySelector('#v' + i + ' .vplay .revd') && FLAGGED.has(IT[i].id);
            const listed = toHearList().includes('data-go-i="' + i + '"');
            S.timing.on = true; refreshReader(); await new Promise(r => setTimeout(r, 300)); const hidden = !document.querySelector('#v' + i + ' .vflag'); S.timing.on = false;
            S.timing.flags = JSON.parse(k0); S.timing.flagsOn = f0; syncFlags(); save(); refreshReader();
            return [none, idle, shown, kept, filled, listed, hidden]; })()""")
        check('the ⚑ on an admin’s device, no Review timing switch: while playing, a blue ⚑ on the verse recited and its neighbours; a tap fills it (shown after playing too, with the blue dot on ▶) and lists the verse; hidden in timing mode', all(vf), vf)
        # every number is shown as 1 2 3, in Hindi too; a digit inside a word (ओ३म्) and what a textarea holds stay as written
        nm = await ev("""(async () => { const ui = S.settings.ui, ly = JSON.stringify(S.settings.layers); S.settings.ui = 'hi'; applyLang(); await openWork('manas', true); await loadSources(); S.settings.layers = {h: true, e: false, w: false}; syncLayers();
            show('home'); renderHome(); await new Promise(r => setTimeout(r, 300)); const home = document.querySelector('#home').innerText;
            openReader('k', IT.findIndex(x => x.id === 'bal.1.cau1')); await new Promise(r => setTimeout(r, 600)); const rd = document.querySelector('#rBody').innerText + document.querySelector('#reader .navbar').innerText;
            const ta = document.createElement('textarea'); ta.textContent = 'ओ३म् ॥१॥'; document.body.appendChild(ta); const d = document.createElement('div'); d.textContent = 'ओ३म् ॥१॥ १०८ ੧੨ आ३३'; document.body.appendChild(d);
            await new Promise(r => setTimeout(r, 50)); const r = [!/[०-९]/.test(home), !/[०-९]/.test(rd), rd.includes('॥1॥'), ta.value === 'ओ३म् ॥१॥', d.textContent === 'ओ३म् ॥1॥ 108 12 आ३३'];
            ta.remove(); d.remove(); S.settings.ui = ui; S.settings.layers = JSON.parse(ly); syncLayers(); applyLang(); return r; })()""")
        check('numbers are shown as 1 2 3 in Hindi too; ओ३म् and आ३३ (a run after a letter, whole) and a textarea keep their digits', all(nm), nm)
        # a work whose digits are marks to be sung (work.json "marks"): in its verses only the verse number turns (Chāndogya 2.24.4: हु ३ म्)
        mk = await ev("""(async () => { await openWork('chandogya-upanishad', true); show('home'); const i = IT.findIndex(x => x.id === '2.24.4'); openReader('k', i); await new Promise(r => setTimeout(r, 400));
            const t = document.querySelector('#v' + i + ' .vtext').textContent; return [W.marks === true, t.includes('हु ३ म्'), t.includes('३२१११'), /॥\\s*4\\s*॥/.test(t)]; })()""")
        check('Chāndogya: the sāman marks stay as printed (हु ३ म्), the verse number shows as 4', mk == [True, True, True, True], mk)
        # each plan day's ▶ says how long it plays; the days add up to the recordings; the speed shortens it; the next-day button says it too
        du = await ev("""(async () => { await openWork('manas', true); await loadSources(); const o = PLANS[0].id; WS().org = o; show('home'); renderHome(); await new Promise(r => setTimeout(r, 300));
            const rows = document.querySelectorAll('#orgList .lplay.timed[data-pa] + .ldur').length;   /* the days (a page's ▶, the āratī's, is not a day) */ let sum = 0; for (let n = 1; n <= PLAN[o].n; n++){ const [a, b] = dayRange(o, n); sum += spanSecs(a, b); }
            const tr = AUT.reduce((s, L, t) => s + trEnd(SRC.au.tracks[t]) - L[0][1], 0), [a1, b1] = dayRange(o, 1), one = spanSecs(a1, b1);
            const r0 = RATE(); RATE_NOW = 2; const two = spanSecs(a1, b1); RATE_NOW = r0;   /* a speed the sheet does not offer, to halve the time exactly */
            openReader(o, b1); await new Promise(r => setTimeout(r, 600)); const nx = document.querySelector('.endb [data-next] + .ndur'); WS().org = 'k';
            return [rows === PLAN[o].n, Math.abs(sum - tr) < 60, Math.abs(two * 2 - one) < 1, !!nx && nx.textContent.startsWith('▶')]; })()""")
        check('a plan day\'s ▶ shows how long it plays, at the speed set; so does the next day at a day\'s end', all(du), du)
        # the timing panel can draw while a recording's lists are still being made: it must not throw
        tc = await ev("""(async () => { await openWork('manas', true); await loadSources(); const A = SRC.au, on = S.timing.on, c = A.toHearSet; S.timing.on = true; A.toHearSet = undefined;
            let ok = true; try { timingHTML(); } catch (e) { ok = String(e); } A.toHearSet = c; S.timing.on = on; return ok; })()""")
        check('the audio-timing panel draws before the recording\'s lists are ready', tc is True, tc)
        pf = await ev("(async () => { const P = PLANS[0]; const [a, b] = dayRange(P.id, 2); openReader(P.id, a + 3); await new Promise(r => setTimeout(r, 300)); itemMenu(a + 3); await new Promise(r => setTimeout(r, 200)); document.querySelector('#sheetBody [data-x=play]').click(); const r = [PL.end === b, PL.endMsg]; stopAudio(); return r; })()")
        check('Play from here ends with the open vishram, with its message', pf[0] and 'complete' in pf[1], pf)
        # ---- fixes found by an audit: each is driven the way a reader does it ----
        keep = await ev("JSON.stringify(S)")
        # a search result opened during a plan opens on that plan's day; Back returns to the day and verse that were open, and Continue too
        await ev("""(async () => { await openWork('manas', true); await loadSources(); WS().org = PLANS[PLANS.length - 1].id; show('home'); const o = WS().org, [a] = dayRange(o, 4); openReader(o, a + 2); await new Promise(r => setTimeout(r, 600)); window.__at = [o, IT[a + 2].id]; })()""")
        await ev("openSearch('text')"); await pg.fill('#q', 'सिया राम मय'); await pg.wait_for_timeout(800)
        await (await pg.query_selector('#sRes .res')).click(); await pg.wait_for_timeout(800)
        in_plan = await ev("R.org === window.__at[0]")
        await pg.go_back(); await pg.wait_for_timeout(600); await pg.go_back(); await pg.wait_for_timeout(1200)
        back_to = await ev("[CURVIEW, R.org === window.__at[0], R.n, IT[topVisibleItem()].id === window.__at[1] || Math.abs(topVisibleItem() - ID[window.__at[1]]) <= 1]")
        await pg.go_back(); await pg.wait_for_timeout(800)
        cont = await ev("[CURVIEW, WS().last.org === window.__at[0], WS().last.id]")
        check('a search result opens in the plan being read; Back returns to that day and verse, and so does Continue', in_plan and back_to[0] == 'reader' and back_to[1] and back_to[2] == 4 and back_to[3] and cont[0] == 'home' and cont[1], [in_plan, back_to, cont])
        # the titles above the first verse of a part (the part, the topic, ॥ चौपाई ॥) are below the top bar, not under it
        hd = await ev("""(async () => { await openWork('manas', true); openReader('k', PARTS[1].a); await new Promise(r => setTimeout(r, 600)); const bar = $('#reader .bar').getBoundingClientRect().bottom;
            return [...document.querySelectorAll('#rBody .part-h, #rBody .topic-h, #rBody .vtype')].filter(e => e.getBoundingClientRect().bottom > 0).slice(0, 3).map(e => Math.round(e.getBoundingClientRect().top - bar)); })()""")
        check('opening a part: its titles are in view below the top bar', bool(hd) and all(y >= 0 for y in hd), hd)
        # Back with a word's drawer open closes the drawer and stays in the reader
        await (await pg.query_selector('#rBody .verse .w')).click(); await pg.wait_for_timeout(400)
        opened = await ev("$('#sheet').classList.contains('on')")
        await pg.go_back(); await pg.wait_for_timeout(600)
        st = await ev("[$('#sheet').classList.contains('on'), CURVIEW]")
        await pg.go_back(); await pg.wait_for_timeout(800)
        check('Back with a drawer open closes it and stays on the page; Back again leaves', opened and st == [False, 'reader'] and await ev("CURVIEW") == 'home', [opened, st])
        # recitation mode: tapping हिं ends it and shows only the Hindi meaning (the interface follows: only Hindi → Hindi)
        rc = await ev("""(async () => { S.settings.ui = 'en'; S.settings.layers = {h: false, e: true, w: false}; S.settings.recite = false; save(); applyLang(); openReader('k', 5); await new Promise(r => setTimeout(r, 400));
            toggleRecite(); document.querySelector('#rLayers [data-l=h]').click(); await new Promise(r => setTimeout(r, 300)); const r = [S.settings.recite, S.settings.layers.h, S.settings.layers.e, S.settings.ui];
            S.settings.ui = 'en'; S.settings.layers = {h: true, e: true, w: false}; save(); applyLang(); syncLayers(); return r; })()""")
        check('recitation mode: tapping हिं ends it and shows only the meaning tapped', rc == [False, True, False, 'hi'], rc)
        # the Sukhmani Sahib: no number or space can be tapped as a word
        sk = await ev("""(async () => { await openWork('sukhmani-sahib', true); openReader('k', 0); await new Promise(r => setTimeout(r, 800));
            return [...document.querySelectorAll('#rBody .w')].filter(w => !cleanWord(w.dataset.w || w.textContent)).map(w => w.textContent); })()""")
        check('Sukhmani Sahib: “ਮਃ ੫ ॥” — the number is not a word', sk == [], sk)
        # library search forgives spelling, as verse search does
        await ev("libPath = []; show('library'); openSearch('lib')"); await pg.fill('#q', 'सुंदरकांड'); await pg.wait_for_timeout(600)
        ls = await ev("[...document.querySelectorAll('#sRes .snip')].map(x => x.textContent)")
        await pg.fill('#q', 'Sunderkand'); await pg.wait_for_timeout(600)
        ls2 = await ev("[...document.querySelectorAll('#sRes .snip')].map(x => x.textContent)")
        check('library search: “सुंदरकांड” and “Sunderkand” find the Sundarkand', any(t in x for x in ls for t in ('सुन्दरकाण्ड', 'Sundarkand')) and any(t in x for x in ls2 for t in ('सुन्दरकाण्ड', 'Sundarkand')), [ls[:3], ls2[:3]])
        # a shelf of many deity shelves is an index: every deity a tile with its count, named with its salutation and sorted by the
        # name itself, no title over it; a tap opens its shelf, a card of its works
        sv = await ev("""(async () => { libPath = ['aarti']; S.settings.ui = 'en'; applyLang(); show('library'); await new Promise(r => setTimeout(r, 300));
            const chip = document.querySelector('#libList .lindex [data-node="rama"]'), n = document.querySelectorAll('#libList .lindex [data-node]').length, label = chip ? chip.textContent : '';
            const nm = id => (document.querySelector('#libList .lindex [data-node="' + id + '"] span') || {}).textContent, heads = [...document.querySelectorAll('#libList .lhead')].filter(h => h.textContent !== TT({hi: 'हालमें खोले', en: 'Recently opened'})).length;   // only the recently opened have one
            const names = [...document.querySelectorAll('#libList .lindex [data-node] span:first-child')].map(x => x.textContent.replace(/^(Shri |Bhagwan |Baba |Guru )/, '')), sorted = names.join() === [...names].sort((a, b) => a.localeCompare(b, 'en')).join();
            const said = [nm('ganesha'), nm('durga'), nm('bhairava'), nm('shani')];
            chip.click(); await new Promise(r => setTimeout(r, 300)); const works = document.querySelectorAll('#libList [data-open-work]').length, path = libPath.join('/');
            libPath = []; show('library'); return [n, /\\d/.test(label), said, path, works, sorted, heads]; })()""")
        check('Aarti is an index of deities with their counts, each with its salutation (Shri Ganesh, Durga Mata, Bhairav Baba, Shani Dev), A to Z by name, no title; a tap opens that deity’s works', sv[0] > 12 and sv[1] and sv[2] == ['Shri Ganesh', 'Durga Mata', 'Bhairav Baba', 'Shani Dev'] and sv[3] == 'aarti/rama' and sv[4] >= 2 and sv[5] and sv[6] == 0, sv)
        # searched from a shelf, the library looks on that shelf only and finds works, never lines of verses; a chip widens it
        ls3 = await ev("""(async () => { libPath = ['aarti']; show('library'); openSearch('lib'); const chips = [...document.querySelectorAll('#sIn .chip')].map(c => c.textContent);
            $('#q').value = 'jai ambe gauri'; libSearch('jai ambe gauri'); const lines = document.querySelectorAll('#sRes [data-line]').length;
            $('#q').value = 'Lakshmi'; libSearch('Lakshmi'); const lk = [...document.querySelectorAll('#sRes .res')].map(b => [b.querySelector('.where').textContent, b.querySelector('.snip').textContent]);
            document.querySelector('#sIn [data-in="all"]').click(); await new Promise(r => setTimeout(r, 300)); const top = q => { $('#q').value = q; libSearch(q); const b = document.querySelector('#sRes .res .snip'); return b ? b.textContent : ''; };
            const sai = [top('Sai chalisa'), top('Shri Sai chalisa'), top('shiv chalisa')]; document.querySelector('#sIn [data-in="part"]').click(); await new Promise(r => setTimeout(r, 300)); top('Sai aarti'); const saiA = [...document.querySelectorAll('#sRes .res .snip')].map(b => b.textContent); document.querySelector('#sIn [data-in="all"]').click(); await new Promise(r => setTimeout(r, 300)); document.querySelector('#sIn [data-in="part"]').click(); await new Promise(r => setTimeout(r, 300));
            $('#q').value = 'hanuman'; libSearch('hanuman'); const onShelf = [...document.querySelectorAll('#sRes [data-hit]')].every(b => !/Chalisa|चालीसा/.test(b.textContent));
            document.querySelector('#sIn [data-in="all"]').click(); await new Promise(r => setTimeout(r, 400)); libSearch('hanuman'); const wide = [...document.querySelectorAll('#sRes [data-hit]')].some(b => /Chalisa|चालीसा/.test(b.textContent));
            history.back(); await new Promise(r => setTimeout(r, 300)); libPath = []; show('library'); return [chips, lines, onShelf, wide, lk, sai, saiA]; })()""")
        check('library search from Aarti: only āratīs, works only (no lines of verses), “Whole library” widens it', len(ls3[0]) == 2 and ls3[1] == 0 and ls3[2] and ls3[3], ls3)
        lk = ls3[4]
        check('library search finds the words typed in any order and then drops near spellings: “Sai aarti” in Aarti finds Aarti Shri Sai Guruvar Ki first, then only Sai Baba\'s shelf and his Dhoop Aarti, no other aarti a letter or two away', bool(ls3[6]) and ls3[6][0] == 'Aarti Shri Sai Guruvar Ki' and set(ls3[6][1:]) <= {'Sai Baba', 'Dhoop Aarti'}, ls3[6])
        check('library search puts what is typed first: “Sai chalisa” and “Shri Sai chalisa” find Shri Sai Chalisa on top, “shiv chalisa” Shri Shiv Chalisa', ls3[5] == ['Shri Sai Chalisa', 'Shri Sai Chalisa', 'Shri Shiv Chalisa'], ls3[5])
        check('library search ranks and places: “Lakshmi” in Aarti finds Lakshmi Mata first (her place on its row), each work once', bool(lk) and lk[0] == ['Aarti', 'Lakshmi Mata'] and len(lk) == len(set(map(tuple, lk))) and all(r[0] for r in lk), lk)
        # the timing tools are the admins' only: on another phone no Audio timing, no ⚑, no Review audio timing in ⋮
        ad = await ev("""(async () => { const a0 = S.admin, f0 = S.timing.flagsOn; S.admin = 0; await openWork('sundarkand', true); await loadSources(); show('home');
            show('settings'); renderSettings(); const set = !!document.querySelector('#stm');
            openReader('k', ID['sundar.1.cau1'] || 5); await new Promise(r => setTimeout(r, 400)); const flag = !!document.querySelector('#rBody .vflag');
            itemMenu(ID['sundar.1.cau1'] || 5); await new Promise(r => setTimeout(r, 200)); const menu = !!document.querySelector('#sheetBody [data-x="flag"]'); closeSheet();
            S.admin = 1; show('settings'); renderSettings(); const set1 = !!document.querySelector('#stm');
            S.admin = a0; S.timing.flagsOn = f0; save(); libPath = []; show('library'); return [set, flag, menu, set1]; })()""")
        check('timing tools: hidden on a phone that is not an admin’s, shown on one that is', ad == [False, False, False, True], ad)
        # Audio timing on or off: the recording playing goes on (the owner); a verse's ⋮ is top right beside ▶, its bookmark bottom right
        tg = await ev("""(async () => { const on0 = S.timing.on; await openWork('sundarkand', true); await loadSources(); S.timing.on = false; save(); show('home');
            const i = ID['sundar.1.cau1'] || 5; openReader('k', i); await new Promise(r => setTimeout(r, 500));
            const v = document.getElementById('v' + i), ps = v.querySelectorAll('.vtext p'), corners = !!ps[0].querySelector('.vmore[data-a=menu]') && !ps[0].querySelector('.vbm') && !!ps[ps.length - 1].querySelector('.vend .vbm[data-a=bm]') && !ps[ps.length - 1].querySelector('[data-a=menu]');
            const so = stopAudio; let stops = 0; stopAudio = () => { stops++; so(); };
            try { show('settings'); renderSettings(); const sw = document.querySelector('#stm'); sw.checked = true; sw.dispatchEvent(new Event('change')); await new Promise(r => setTimeout(r, 400));
              sw.checked = false; sw.dispatchEvent(new Event('change')); await new Promise(r => setTimeout(r, 400)); } finally { stopAudio = so; }
            S.timing.on = on0; save(); show('home'); return [corners, stops === 0, !!SRC.au]; })()""")
        check('Audio timing on or off does not stop the recording; ⋮ top right of a verse, its bookmark bottom right', tg == [True, True, True], tg)
        pg4 = await ctx.new_page()
        await pg4.goto(url); await pg4.wait_for_timeout(2500); await pg4.evaluate("S.admin = 0; save()")
        await pg4.goto(url + '?admin=not-the-phrase'); await pg4.wait_for_timeout(2500)
        wrong = await pg4.evaluate("[!!S.admin, location.search.includes('admin')]")
        await pg4.evaluate("(async () => { await openWork('sundarkand', true); show('home'); openReader('k', 3); savePos(3); })()"); await pg4.wait_for_timeout(1500)
        await pg4.goto(url); await pg4.wait_for_timeout(3000)
        fresh = await pg4.evaluate("CURVIEW")
        await pg4.evaluate("S.admin = 1; save()"); await pg4.close()
        check('a wrong admin phrase does nothing and leaves the address bar; a fresh start opens the library, not the reader', wrong == [False, False] and fresh == 'library', [wrong, fresh])
        # offline, playing says it needs the internet (not that YouTube is not allowed)
        await ctx.set_offline(True)
        off = await ev("(() => { ytBlocked(); return $('#ytBox').innerText; })()")
        await ctx.set_offline(False)
        check('offline: playing says it needs the internet', 'internet' in off.lower() or 'इंटरनेट' in off, off)
        # YouTube slow to answer: a note with "Play on YouTube" lies over the player, which is kept (it may still start)
        slow = await ev("(() => { ytLoad('QjSpUgnEPLU', 0); ytBlocked(); const r = [!!$('#ytf'), $$('#ytBox .ytno').length, $('#ytBox').innerText]; ytNoteOff(); r.push($$('#ytBox .ytno').length); return r; })()")
        check('a slow YouTube start keeps the player under a note that can go', slow[0] and slow[1] == 1 and 'allowed' not in slow[2] and slow[3] == 0, slow)
        # a work that is a slice of a longer video (the Hanumān āratī at the end of the Sundarakāṇḍa's) plays from its own first verse, not the video's start
        ha = await ev("(async () => { await openWork('hanuman-aarti', true); show('home'); playRange('k', 0, IT.length - 1); const r = [Math.floor(PL.seekT), Math.floor(SRC.au.at[IT[0].id][1])]; stopAudio(); return r; })()")   # the time the app seeks to, whether it loads a player or reuses one (a live player reports 0 for a moment)
        check('the Hanumān āratī plays from the āratī, not from the start of the Sundarakāṇḍa', ha[0] == ha[1] and ha[0] > 6000, ha)
        # a track that is one song of a jukebox (recordings.json "start" / "end"): it plays from its first verse, stops at its own
        # end (never runs on into the next song) and its ▶ counts only its own length, not the rest of the video
        jb = await ev("""(async () => { await openWork('lakshmi-aarti', true); await loadSources(); show('home'); const tr = SRC.au.tracks[0], had = [tr.start, tr.end], s0 = SRC.au.at[IT[0].id][1];
            tr.start = Math.max(0, s0 - 5); tr.end = s0 + 600; const sp = Math.round(spanSecs(0, IT.length - 1) * RATE());
            playRange('k', 0, IT.length - 1); const seek = Math.floor(PL.seekT), ok0 = ytOK; ytOK = true; PL.seekT = null; ytInfo.t = tr.end + 0.5; ytInfo.at = performance.now(); tick(); const on = PL.on;
            ytOK = ok0; stopAudio(); ['start', 'end'].forEach((k, n) => { if (had[n] == null) delete tr[k]; else tr[k] = had[n]; }); return [seek, Math.floor(s0), sp, on]; })()""")
        check('a jukebox track plays from its first verse, stops at its own end and counts only its own length', jb[0] == jb[1] and 0 < jb[2] <= 601 and jb[3] is False, jb)
        # while playing, the work's page scrolls its last row clear of the player
        clr = await ev("""(async () => { await openWork('sundarkand', true); show('home'); playRange('k', 0, IT.length - 1); await new Promise(r => setTimeout(r, 400)); show('home'); await new Promise(r => setTimeout(r, 300));
            window.scrollTo(0, 1e6); await new Promise(r => setTimeout(r, 200)); const rows = $$('#orgList li').filter(x => x.offsetHeight); const r = [rows[rows.length - 1].getBoundingClientRect().bottom, $('#player').getBoundingClientRect().top]; stopAudio(); return r; })()""")
        check('while playing, the last section scrolls clear of the player', clr[0] <= clr[1], clr)
        # ⓘ About this work: under the title, with the work's language and length
        ab = await ev("(async () => { await openWork('ramraksha', true); show('home'); $('#hAbout').click(); await new Promise(r => setTimeout(r, 300)); const t = $('#sheetBody').innerText; closeSheet(); return t; })()")
        check('About this work shows the language and length', ('Sanskrit' in ab or 'संस्कृत' in ab) and ('verses' in ab or 'पद' in ab), ab[:120])
        # a word's meaning only in the languages the work has meanings in (the owner): Kirtan Sohila (Punjabi and English) shows no Hindi row; the Hanuman Chalisa does
        wl = await ev("""(async () => { const r = []; for (const id of ['kirtan-sohila', 'hanuman-chalisa']){ await openWork(id, true); await loadSources(); openReader('k', 1); await new Promise(r => setTimeout(r, 500));
            const w = [...IT[1].v.join(' ').split(/\\s+/)].find(x => { const g = lookup(x, W.lang); return g && !g.none && g.hi; }); if (!w){ r.push(null); continue; } wordSheet(w, null, W.lang); await new Promise(r => setTimeout(r, 200));
            r.push([...document.querySelectorAll('#sheetBody dl.kv dt')].map(d => d.textContent).some(t => t === 'Hindi' || t === 'हिंदी')); closeSheet(); } return r; })()""")
        check('a word\'s meaning shows only the languages the work has meanings in: no Hindi in Kirtan Sohila, Hindi in the Hanuman Chalisa', wl == [False, True], wl)
        # Hindi and Punjabi look as large as English, and as each other, on every page alike (the owner): the Devanagari is drawn 10%
        # larger, the wider Gurmukhi 5%, in one family (NSDev); the verses use NSDevV, unscaled
        hs2 = await ev("""(async () => { await openWork('sannyasa-suktam', true); openReader('k', 0); await new Promise(r => setTimeout(r, 500));
            const adj = u => [...new Set([...document.fonts].filter(x => ['NSDev', 'Literata'].includes(x.family.replace(/['"]/g, '')) && x.unicodeRange.includes(u)).map(x => x.sizeAdjust))], fam = q => { const e = document.querySelector(q); return e ? getComputedStyle(e).fontFamily.replace(/['"]/g, '').split(',')[0].trim() : ''; };
            const sheets = fam('#sheet'); wordSheet(document.querySelector('#rBody .vtext .w').textContent); const ws = fam('#sheetBody'); closeSheet(); return [adj('U+900'), adj('U+A00'), fam('#rBody .vtext'), [...new Set([fam('#pages'), sheets, fam('body'), ws])], [...document.fonts].filter(x => x.family.replace(/['"]/g, '') === 'NSDev' && /^U\\+0+-/i.test(x.unicodeRange)).map(x => x.weight).sort()]; })()""")
        check('Hindi is drawn 10% larger and Punjabi 5%, the same on every page and sheet (NSDev, whose English has each weight used, never a font of the phone); the verse keeps its size (Vedic or NSDevV first)', hs2[0] == ['110%'] and hs2[1] == ['105%'] and hs2[2] in ('Vedic', 'NSDevV') and hs2[3] == ['NSDev'] and hs2[4] == ['400', '600', '700'], hs2)
        # a shelf is named in the language chosen only, in one colour (the owner): no Hindi beside the English
        sn = await ev("""(async () => { const r = []; libPath = []; show('library'); for (const l of ['en', 'hi', 'pa']){ chooseLang(l); applyLang(); libPath = []; renderLibrary(); const b = [...document.querySelectorAll('#libList .lch')], c = new Set(b.flatMap(x => [...x.children].map(y => getComputedStyle(y).color)));
            const t = b.map(x => x.textContent).join(' '); libPath = ['itihasa']; renderLibrary(); r.push([t, c.size, document.querySelector('#libSub').textContent]); } libPath = []; chooseLang('en'); applyLang(); renderLibrary(); return r; })()""")
        check('a shelf is named in the language chosen only, in one colour', not re.search('[\u0900-\u0A7F]', sn[0][0] + sn[0][2]) and 'Vedas' in sn[0][0] and not re.search('[A-Za-z\u0A00-\u0A7F]', sn[1][0]) and not re.search('[A-Za-z\u0900-\u0963]', sn[2][0]) and all(x[1] == 1 for x in sn), sn)
        # a screen reader's labels follow the interface language (the owner: one interface language at a time): none in
        # Devanagari with the interface in English (the headers, the player, the reader and its verse buttons), the header's in Hindi in Hindi
        al = await ev("""(async () => { const ui = S.settings.ui, L = Object.assign({}, S.settings.layers), dev = s => /[ऀ-ॿ]/.test(s || '');
            const labels = sel => [...document.querySelectorAll(sel + ' [aria-label]')].map(e => e.getAttribute('aria-label'));
            S.settings.ui = 'en'; await openWork('sundarkand', true); show('library'); applyLang(); const en = labels('#library .bar').concat(labels('#player'));
            show('home'); const enH = labels('#home .bar').concat(labels('#orgList'));
            S.settings.layers.e = true; S.settings.layers.h = false; openReader('k', 5); await new Promise(r => setTimeout(r, 500)); applyLang(); const enR = labels('#reader .bar').concat(labels('#rBody .verse'));
            S.settings.ui = 'hi'; Object.assign(S.settings.layers, L); show('library'); applyLang(); const hi = labels('#library .bar');
            S.settings.ui = ui; applyLang(); const all = en.concat(enH, enR); return [all.filter(dev), all.length, hi.filter(x => !dev(x)), hi.length]; })()""")
        check('aria labels follow the interface language: in English none in Devanagari (headers, player, reader, verse buttons); in Hindi the header\'s are Hindi', al[0] == [] and al[1] > 20 and al[2] == [] and al[3] >= 4, al)
        # one icon for one meaning (the owner): the bin removes (a bookmark, a download), ✕ (i-x) only closes, stops or cancels
        src = open(os.path.join(ROOT, 'tools', 'site', 'app.js'), encoding='utf-8').read() + open(os.path.join(ROOT, 'tools', 'site', 'index_template.html'), encoding='utf-8').read()
        STRS = json.load(open(os.path.join(ROOT, 'tools', 'site', 'strings.json'), encoding='utf-8'))['strings']   # a key read as its words (strings.json)
        src = re.sub(r"\b(?:ST|STN)\('([a-z0-9_]+)'|data-s(?:-aria|-ph)?=\"([a-z0-9_]+)\"", lambda m: (lambda v: v['hi'] + ' ' + v['en'])(STRS[m.group(1) or m.group(2)]), src)
        near = lambda ic: [src[src.rfind('<button', 0, m.start()):m.start()] for m in re.finditer(re.escape('#' + ic + '"'), src)]
        xs, bins = near('i-x'), near('i-bin')
        check('one icon per meaning: no ✕ removes anything, every bin removes (bookmarks and downloads alike)', xs and not any(re.search(r'Remove|Delete|हटा', x) for x in xs) and len(bins) >= 2 and all(re.search(r'Remove|हटा', b) for b in bins) and 'data-del' in ''.join(bins), [x[-90:] for x in xs + bins])
        # one word for one thing in Hindi too (docs/PLAYBOOK.md §7): ग्रन्थ, पद, दबाएँ, पुस्तकालय; and no emoji for the timing signs
        bad = sorted({w for w in ('रचना', 'पद्य', 'छुएँ', 'छूकर', 'लाइब्रेरी', 'मूल पाठ', '⏱', '⏹') if w in src})
        check('one word for one thing: the app says ग्रन्थ, पद, दबाएँ and पुस्तकालय (never रचना, पद्य, छुएँ, लाइब्रेरी), and its timing signs are icons, not emoji', not bad, bad)
        # the search's words say what it finds (the owner): the library's finds works, authors and shelves, never a line; a work's
        # hint names no verse type of one work (chaupai, doha)
        sh = await ev("""(async () => { const ui = S.settings.ui; S.settings.ui = 'en'; show('library'); openSearch('lib', true); const a = [$('#q').placeholder, $('#sRes').innerText.trim()];
            await openWork('sundarkand', true); show('home'); openSearch('text', true); const b = $('#sRes').innerText.trim(); S.settings.ui = 'hi'; openSearch('text', true); const c = $('#sRes').innerText.trim();
            S.settings.ui = ui; applyLang(); return [a, b, c]; })()""")
        check('search: the library\'s box says works, authors or shelves (no line); a work\'s hint is "Type a word or a line." / "कोई शब्द या पंक्ति लिखें।"',
              sh[0][0] == 'Search works, authors or shelves' and 'line' not in sh[0][1] and sh[1] == 'Type a word or a line.' and sh[2] == 'कोई शब्द या पंक्ति लिखें।', sh)
        # About this work (option F, the owner): the name, its line and the icons in a header that stays while the text scrolls;
        # the share icon in the soft circle shares its name and link; from the library the name and › open the work; on its page, no ›
        sw_ = await ev("""(async () => { await openWork('ramraksha', true); show('home'); $('#hAbout').click(); await new Promise(r => setTimeout(r, 300));
            const b = $('#abShare'), h = document.querySelector('#sheetBody .shead'), ic = !!(b && b.querySelector('use[href="#i-share"]')), circ = b ? getComputedStyle(b).borderRadius : '', here = [!!$('#abOpen'), !!$('#abName')], st = h ? getComputedStyle(h).position : '';
            let sent = null; const ns = navigator.share; navigator.share = o => { sent = o.text; return Promise.resolve(); };
            if (b) b.click(); await new Promise(r => setTimeout(r, 400)); navigator.share = ns; closeSheet();
            show('library'); aboutWork('ramraksha'); await new Promise(r => setTimeout(r, 300)); const lib = [!!$('#abOpen') && !!$('#abOpen').querySelector('use[href="#i-fwd"]'), !!$('#abName')];
            $('#abName').click(); await new Promise(r => setTimeout(r, 1200)); const went = [CURVIEW, W && W.id]; const G = await getJSON('links'); return [ic, circ, here, st, sent, (G.w || []).indexOf('ramraksha') + 1, lib, went]; })()""")
        check('About this work: a sticky header with the name, its line and the share icon in a circle, sharing the name and link; from the library the name and › open the work; on its page no ›',
              sw_[0] and sw_[1] == '50%' and sw_[2] == [False, False] and sw_[3] == 'sticky' and sw_[4] is not None and (sw_[4].endswith('/w' + str(sw_[5])) or sw_[4].endswith('?w=ramraksha')) and sw_[5] > 0 and sw_[6] == [True, True] and sw_[7] == ['home', 'ramraksha'], sw_)
        # the work's page: two lines of its introduction, then About this work; a plan shows its progress as a bar; a vishram's number marks it done and back
        wp = await ev("""(async () => { await openWork('manas', true); WS().org = 'M'; show('home'); await new Promise(r => setTimeout(r, 300));
            const d = DONE(ME(), 'M'), had = Object.assign({}, d); for (const k in d) delete d[k]; d[1] = 1; save(); renderHome();
            const inRow = !!$('#hIntro + #hAbout') && !!$('#hIntro').textContent, bar = $('.pdn') && $('.pdn').textContent, w0 = $('.pdbar span').style.width;
            const m = $('#orgList [data-mark="2"]'); m.click(); const on = !!DONE(ME(), 'M')[2], bar2 = $('.pdn').textContent, view = CURVIEW;
            $('#orgList [data-mark="2"]').click(); const off = !DONE(ME(), 'M')[2];
            for (const k in d) delete d[k]; Object.assign(d, had); save(); renderHome(); return [inRow, bar, w0, on, bar2, view, off]; })()""")
        check("work page: About beside the author, a progress bar, and a vishram's number marks it done and not done", wp[0] and wp[1] == '1 / 30' and wp[2] == '3%' and wp[3] and wp[4] == '2 / 30' and wp[5] == 'home' and wp[6], wp)
        # the reading anchor (Resume, Back to): calm reading moves it; a fling or a jump does not; reading the new place for a while
        # does (the old place is kept as "before that"); a recording playing 10 s makes the recited verse the anchor
        an = await ev("""(async () => { AN.manual = true; await openWork('sundarkand', true); const ws = WS(); delete ws.anchor; delete ws.prev; AN.cand = null; AN.calm = 0;
            const k = PARTS[2]; openReader('k', k.a); await new Promise(r => setTimeout(r, 300)); const tick = n => { for (let x = 0; x < n; x++) anchorTick(true); };
            const step = async dy => { window.scrollBy(0, dy); await new Promise(r => setTimeout(r, 30)); };
            tick(1); for (let x = 0; x < 6; x++){ await step(80); tick(1); }
            const read = anchorOf().i, readTop = topVisibleItem();
            await step(4 * innerHeight); tick(1); const afterFling = anchorOf().i, cand = !!AN.cand; await new Promise(r => setTimeout(r, 50)); backPill();
            const pill = !$('#rAnchor').hidden && $('#rAnchor').textContent.includes(playLabel(read)) && $('#rAnchor').getBoundingClientRect().bottom <= $('#reader .navbar').getBoundingClientRect().top;   // above the bottom bar, not over it
            $('#rAnchor').click(); await new Promise(r => setTimeout(r, 400)); const el = document.getElementById('v' + read).getBoundingClientRect(); const back = el.top < innerHeight && el.bottom > 0, pillGone = $('#rAnchor').hidden;
            openReader('k', PARTS[3].a); await new Promise(r => setTimeout(r, 300)); tick(5); const notYet = anchorOf().i === read;
            for (let x = 0; x < 22; x++){ await step(60); tick(1); } const moved = anchorOf().i >= PARTS[3].a, before = (WS().prev || [])[0] && ID[WS().prev[0].id] === read;
            show('home'); const resume = $('#cGo') && $('#cGo').textContent.includes('Resume'), named = $('#cGo').textContent.includes(playLabel(anchorOf().i)), earlier = !$('#cPrev') && $('#contAt').hidden;
            PL.on = true; PL.cur = -1; setCur(PARTS[4].a + 1); const byAudio = anchorOf().i === PARTS[4].a + 1; PL.on = false;   // pressing play is reading: at once
            openReader('k', PARTS[2].a); await new Promise(r => setTimeout(r, 200)); backPill(); const pillAgain = !$('#rAnchor').hidden;
            S.timing.on = true; backPill(); const noPillTiming = $('#rAnchor').hidden; S.timing.on = false;
            WS().anchor.t = Date.now() - 16 * 60e3; backPill(); const noPillStale = $('#rAnchor').hidden; WS().anchor.t = Date.now();
            AN.manual = false; return [read >= k.a, afterFling === read, cand, pill, back, pillGone, notYet, moved, before, resume, named, earlier, byAudio, pillAgain, noPillTiming, noPillStale]; })()""")
        check('the reading anchor: reading moves it, a fling does not; Back to returns; a new place takes over once read; Resume names it; playing moves it at once; no Back to in timing mode or after 15 minutes', all(an), an)
        # a number in a work's search finds by doha: "45" the doha 45 of each kand, "45.3" chaupai 3 under it, "दोहा ४५" too;
        # in a work without dohas, the verse of that number
        nums = await ev("""(async () => { const find = async (w, q) => { await openWork(w, true); setScope('text'); $('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 400)); return $$('#sRes .res').map(b => +b.dataset.i); };
            const m = await find('manas', '45'), mOk = m.length > 3 && m.every(i => ['do', 'so'].includes(IT[i].y) && IT[i].s === '45');
            const kands = new Set(m.map(i => IT[i].p)).size === m.length;
            const c = await find('manas', '45.3'), cOk = c.length > 3 && c.every(i => IT[i].y === 'cau' && IT[i].s === '45' && parseInt(IT[i].n) === 3);
            const h = await find('manas', 'दोहा ४५'), hOk = h.join() === m.join();
            const s = await find('sundarkand', '2'), sOk = s.length === 1 && IT[s[0]].id === 'sundar.2.do2';
            const r = await find('ramraksha', '5'), rOk = r.length >= 1 && r.every(i => parseInt(IT[i].n) === 5);
            return [mOk, kands, cOk, hOk, sOk, rOk, m.length, c.length]; })()""")
        check('a number in a work search finds that doha in each kand, N.M a chaupai under it; elsewhere the verse of that number', all(nums[:6]), nums)
        # the citation (tools/text/cite.py) is the one number: the Katha's 2.1.1 (its verse prints ॥१॥) in the player and search,
        # the Rudram's 11.17, a Manas chhand apart from the chaupai of the same number, a lettered doha, Bhaja Govindam's 13a, and the
        # Manas's śloka of a dohā's lettered group (Uttar ॥१२२ (ग)॥, after dohās 122क and 122ख)
        cn = await ev("""(async () => { const find = async (w, q) => { await openWork(w, true); setScope('text'); $('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 50)); return $$('#sRes .res').map(b => IT[+b.dataset.i].id); };
            const k = await find('katha-upanishad', '2.1.1'), kl = playLabel(ID['2.1.1']), kv = IT[ID['2.1.1']].v.slice(-1)[0].includes('॥१॥');
            const k2 = await find('katha-upanishad', '1.2'), r = await find('shri-rudram', '11.17'), rl = playLabel(ID['chamakam.a11.m17']);
            const s = await find('sukhmani-sahib', '3.5'), sl = playLabel(ID['a03.p5']);
            const c = await find('manas', 'chhand 10.1'), cl = playLabel(ID['bal.10.cha1']), ul = playLabel(ID['bal.10.cau1']), d = await find('manas', '3'), b = await find('bhaja-govindam', '13a');
            const g = await find('manas', '122ग'), gl = playLabel(ID['uttar.123.shloka122ग']), gs = IT[ID['uttar.123.shloka122ग']].s;
            return [k, kl, kv, k2, r, rl, s, sl, c, cl, ul, d.includes('bal.3.do3क') && d.includes('bal.3.do3ख'), b, g, gl, gs]; })()""")
        check('one number per verse: Katha 2.1.1, Rudram 11.17 and Sukhmani 3.5 in the player and search; a Manas chhand is not the chaupai of its number; 3 finds 3क, 3ख; the śloka ॥१२२ (ग)॥ is in Doha 122, cited 122ग, and 122ग finds it',
              cn == [['2.1.1'], 'Mantra 2.1.1', True, ['1.2.1'], ['chamakam.a11.m17'], 'Mantra 11.17', ['a03.p5'], 'Pauri 3.5', ['bal.10.cha1', 'kishkindha.10.cha1'], 'Chhand 10.1', 'Verse 10.1', True, ['sh13a'], ['uttar.123.shloka122ग'], 'Shloka 122ग', '122'], cn)
        # searched from the reader, a work's search stays in the part (or day, or the section of a one-part work) on screen; a chip widens it
        sin = await ev("""(async () => { const go = async q => { $('#q').value = q; runSearch(); await new Promise(r => setTimeout(r, 80)); return $$('#sRes .res').map(b => +b.dataset.i); };
            await openWork('manas', true); await loadSources(); show('home'); openReader('k', PARTS[1].a + 40); await new Promise(r => setTimeout(r, 400));
            $('#rSearch').click(); const chips = $$('#sIn .chip').map(c => c.textContent + (c.classList.contains('on') ? '*' : ''));
            const inPart = await go('राम'), inP = [inPart.length, inPart.every(i => IT[i].p === 1)], d45 = (await go('45')).map(i => IT[i].id); $$('#sIn .chip')[1].click(); await new Promise(r => setTimeout(r, 80)); const whole = $$('#sRes .res').map(b => +b.dataset.i).some(i => IT[i].p !== 1);
            show('home'); $('#hSearch').click(); const homeHidden = $('#sIn').hidden;
            await openWork('shirdi-sai-dhoop-aarti', true); await loadSources(); show('home'); openReader('k', ID['namaskarashtak.pad3']); await new Promise(r => setTimeout(r, 400));
            $('#rSearch').click(); const sh = $$('#sIn .chip')[0].textContent, shHits = await go('साई'), sec = TOPICS.find(t => t.id.startsWith('namaskarashtak'));
            return [chips, inP[0] > 0 && inP[1], d45, whole, homeHidden, sh, shHits.length > 0 && shHits.every(i => i >= sec.i && i <= sec.end)]; })()""")
        check('searched from the reader, the search stays in its part or section; Whole work widens it; from the home it searches everything',
              sin == [['Ayodhya Kand*', 'Whole work'], True, ['ayodhya.45.do45'], True, True, sin[5], True] and sin[5] != 'Whole work', sin)
        # a work loaded by part (the Valmiki): as each part's meanings arrive the search runs again; when its results are the same
        # the list stays put (the same buttons, so a result being tapped does not vanish) and only the "Searching…" note goes;
        # a new query draws a new list
        sp = await ev("""(async () => { await openWork('valmiki-ramayana', true); show('home'); openSearch('text'); $('#q').value = 'राम'; runSearch();
            for (let k = 0; k < 150 && (SLOADING || $('#sRes .sload')); k++) await new Promise(r => setTimeout(r, 200));   // every part's meanings in
            const box = $('#sRes'), first = box.querySelector('.res'), n0 = !!first;
            box.insertAdjacentHTML('afterbegin', '<p class="small muted sload">x</p>'); runSearch(); const kept = !!first && box.contains(first) && box.querySelector('.res') === first;
            const noteGone = !box.querySelector('.sload');
            $('#q').value = 'सीता'; runSearch(); const redrawn = !box.contains(first);
            let tapped = null; const f2 = box.querySelector('.res'); const oo = openReader; openReader = (o, i) => { tapped = i; }; runSearch(); f2.click(); openReader = oo;
            return [n0, kept, noteGone, redrawn, tapped === +f2.dataset.i]; })()""")
        check('a work loaded by part: the same search results stay in place as parts load (a tap still opens its verse); a new query redraws them', sp == [True, True, True, True, True], sp)
        # at the end of a part, the button to the next part shows how long it plays, as the button to the next day of a plan does
        nd = await ev("""(async () => { const out = []; for (const w of ['katha-upanishad', 'manas']){ await openWork(w, true); await loadSources(); show('home');
              openReader('k', PARTS[0].b); await new Promise(r => setTimeout(r, 300)); const e = document.querySelector('#reader .endb');
              out.push([!!(e && e.querySelector('[data-next]')), !!(e && e.querySelector('.ndur') && /▶ \\d/.test(e.querySelector('.ndur').textContent))]); } return out; })()""")
        check('the next part\'s button shows its listening time in every work, as a plan\'s next day does', nd == [[True, True], [True, True]], nd)
        # the two capsules: the dark one answers a tap and has no button; an ending (Recitation complete) is in the white one, as "Finished · Play on ▶" is
        cap = await ev("""(() => { toast('x'); const dark = !$('#toast').classList.contains('act') && !$('#toast').querySelector('button'); $('#toast').classList.remove('on');
              toastLight('y'); const white = $('#toast').classList.contains('act'); $('#toast').classList.remove('on', 'act');
              const src = onEnded.toString() + tick.toString(); return [dark, white, /toastLight\\(msg\\)/.test(src)]; })()""")
        check('capsules: a toast is dark with no button; an ending is in the white capsule', cap == [True, True, True], cap)
        # a reading timer set just before leaving (scrolling, then Back and another work opened within its 200 ms) does nothing:
        # it once read the new work's verses with the old reading's range (smoke test: "reading 's'" in updateHeader)
        n0 = len(errs)
        race = await ev("""(async () => { await openWork('bhagavata-purana', true); openReader('k', IT.length - 40); await new Promise(r => setTimeout(r, 300));
              window.scrollBy(0, 400); window.dispatchEvent(new Event('scroll')); show('home'); await openWork('ganga-aarti', true); await new Promise(r => setTimeout(r, 450)); return W.id; })()""")
        check('a reading timer from the work just left does nothing in the next one', race == 'ganga-aarti' and len(errs) == n0, errs[n0:n0 + 2])
        # the white capsule looks the same wherever it shows: the message after an ending and the reader's ↑ Go to / ↓ Back to pills
        # share the page's surface, its rule, its shadow, the ink for words and the round ends; the dark one is ink on the page colour
        look = await ev("""(() => { const st = e => { const c = getComputedStyle(e); return [c.backgroundColor, c.color, c.boxShadow, c.borderTopColor, c.borderTopLeftRadius]; };
              toastLight('y'); const w = st($('#toast')); $('#toast').classList.remove('on', 'act'); toast('x'); const d = st($('#toast')); $('#toast').classList.remove('on');
              const pj = $('#pJump'), was = pj.hidden; pj.hidden = false; const p = st(pj); pj.hidden = was; return [JSON.stringify(w) === JSON.stringify(p), w[0] !== d[0] && d[2] === 'none']; })()""")
        check('capsules: the white capsule and the Go to / Back to pills look alike; the dark one does not', look == [True, True], look)
        # a long message in the white capsule wraps inside the screen (nothing wider than the screen)
        fit = await ev("""(() => { toastLight(ST('player_part_skipped')); const t = $('#toast'), r = t.getBoundingClientRect(), ok = r.left >= 0 && r.right <= innerWidth && t.scrollWidth <= t.clientWidth + 1; t.classList.remove('on', 'act'); return ok; })()""")
        check('capsules: a long message in the white capsule stays inside the screen', fit)
        # A−/A+ scale the sheets and search results too, with nothing spilling sideways at the largest size
        zs = await ev("""(async () => { const was = S.settings.size, out = []; for (const sz of [21, 34]){ S.settings.size = sz; applyTheme(); await openWork('manas', true); openReader('M', dayRange('M', 27)[0]); await new Promise(r => setTimeout(r, 300)); $('#rMid').click(); await new Promise(r => setTimeout(r, 400));
            const sb = $('#sheetBody'); out.push([+getComputedStyle(sb).zoom, sb.scrollWidth <= sb.clientWidth + 1, +getComputedStyle($('#sRes')).zoom]); closeSheet(); }
            S.settings.size = was; applyTheme(); return out; })()""")
        check('A−/A+ scale the sheets and search results; nothing spills sideways at the largest size', zs[0][0] == 1 and zs[1][0] > 1.3 and zs[1][1] and zs[1][2] > 1.3, zs)
        # the player: only the place, short ("Verse 1.3": the third verse under Doha 1); outside the reader "Go to verse ›" under it, and a tap opens the verse playing; in the reader nothing under it
        pg_ = await ev("""(async () => { await openWork('sundarkand', true); show('home'); playRange('k', PARTS[2].a, PARTS[2].b); await new Promise(r => setTimeout(r, 300));
            const yf = ytFrame(); if (yf) yf.src = 'about:blank'; ytOK = false;   // a quiet player: on the CI runner YouTube plays for real and would move the lit verse
            PL.cur = -1; setCur(PARTS[2].a + 5);
            const inR = $('#pTrack').textContent; show('home'); await new Promise(r => setTimeout(r, 200)); const lab = $('#pVerse').textContent, sub = $('#pTrack').textContent;
            $('#pInfo').click(); await new Promise(r => setTimeout(r, 400)); const r = [lab, sub, inR, CURVIEW, !!document.querySelector('#v' + (PARTS[2].a + 5) + '.now')]; stopAudio(); return r; })()""")
        check('the player outside the reader shows only the place and "Go to verse", which opens the verse playing', pg_[0] == 'Verse 1.3' and pg_[1] == 'Go to verse ›' and pg_[2] == '' and pg_[3] == 'reader' and pg_[4], pg_)
        # ⏭ after a single verse was played: the next verse alone plays and stops (it stopped at once before); within a section, playing goes on
        stp = await ev("""(async () => { await openWork('sundarkand', true); show('home'); const i = PARTS[2].a + 4; openReader('k', i); await new Promise(r => setTimeout(r, 200));
            playFrom(i, i); PL.cur = -1; setCur(i); stepVerse(1); const one = [PL.on, PL.end === i + 1, PL.one];
            stepVerse(1); one.push(PL.end === i + 2);
            playFrom(i, i + 6); PL.cur = -1; setCur(i); stepVerse(1); const range = [PL.on, PL.end === i + 6, !PL.one]; stopAudio(); return one.concat(range); })()""")
        check('after a single verse, ⏭ plays the next verse alone (and again); within a section it keeps playing to the end', all(stp), stp)
        # a recording's last verse (the owner: the Vālmīki Rāmāyaṇa, a recording a sarga): ⏭ goes on to the next recording's first verse, ⏮ back
        acr = await ev("""(async () => { await openWork('chandogya-upanishad', true); show('home'); await new Promise(r => setTimeout(r, 200));
            const yf = ytFrame(); if (yf) yf.src = 'about:blank'; ytOK = false; const L = AUT[0][AUT[0].length - 1][0], F = AUT[1][0][0]; openReader('k', L);
            playFrom(L, L); stepVerse(1); const one = [PL.cur === F, PL.one];
            playFrom(F, null); stepVerse(-1); const back = PL.cur === L; stopAudio(); return [L, F].concat(one, [back]); })()""")
        check('⏭ at a recording\'s last verse plays the next recording\'s first (alone after a single verse); ⏮ at a first verse goes back', acr[2] and acr[3] and acr[4], acr)
        # a message from a player no longer on the page (the last recording's, replaced) moves nothing (the owner, Bhāgavata: the page
        # scrolled to the end of the part, and ▶ stayed ▶ while the new recording played)
        old = await ev("""(async () => { ytInfo.t = 12; const was = ytOK; ytOK = false;
            window.dispatchEvent(new MessageEvent('message', {origin: 'https://www.youtube.com', source: window, data: JSON.stringify({event: 'infoDelivery', info: {currentTime: 4838, playerState: 1}})}));
            const r = [ytInfo.t, ytOK]; ytOK = was; return r; })()""")
        check('a message from a player no longer on the page moves nothing', old == [12, False], old)
        # ⏮ ⏭ pressed quickly in a tall verse timed line by line (the owner, Gurbani): for 2 s the lines do not move the page
        stl = await ev("""(async () => { await openWork('japji-sahib', true); show('home'); const i = IT.findIndex(x => x.v.length >= 8 && hasAu(IT.indexOf(x))); openReader('k', i); await new Promise(r => setTimeout(r, 300));
            document.documentElement.style.fontSize = '250%'; PL.t = SRC.au.at[IT[i].id][0]; PL.line = null; let n = 0; const sc = window.scrollTo; window.scrollTo = (...a) => { n++; return sc.apply(window, a); };
            const a = AUT[PL.t], m = a.findIndex(x => x[0] === i), s0 = a[m][1], s1 = m + 1 < a.length ? a[m + 1][1] : s0 + 60;
            PL.stepAt = performance.now(); followLines(i, s0 + 0.8 * (s1 - s0), IT[i].v.length - 1); const during = n;
            PL.stepAt = null; followLines(i, s0 + 0.8 * (s1 - s0), IT[i].v.length - 1); const after = n;
            window.scrollTo = sc; document.documentElement.style.fontSize = ''; return [i, during, after]; })()""")
        check('for 2 s after ⏮ ⏭ the lines of a tall verse do not move the page; after that they do', stl[0] >= 0 and stl[1] == 0 and stl[2] >= 1, stl)
        # a player at rest a little before the asked-for start (a frame to start from, still buffering) is held at that start,
        # so the verse before is not lit and the page does not turn to it (the owner, Next ▸ in the Vālmīki Rāmāyaṇa); far before,
        # or after 15 s, its own time is taken
        hold = await ev("""(async () => { const r = [];
            for (const [t, ago] of [[99.6, 5000], [97, 5000], [99.6, 16000], [100.4, 500]]){ PL.seekT = 100; PL.seekFrom = 20; PL.seekAt = performance.now() - ago; ytInfo.t = t; r.push(playTime()); }
            PL.seekT = null; return r; })()""")
        check('a player at rest just before the asked-for start is held there; far before, or after 15 s, its own time', hold == [100, 97, 99.6, 100.4], hold)
        # a long topic above a verse: the verse's words stay whole on the screen, under as much of the titles as fits (the owner)
        ttl = await ev("""(async () => { await openWork('valmiki-ramayana', true); show('home'); const i = ID['bala.6.1']; openReader('k', i); await new Promise(r => setTimeout(r, 300));
            document.documentElement.style.fontSize = '200%'; jumpTo(i); await new Promise(r => setTimeout(r, 400));
            const v = document.getElementById('v' + i), w = v.querySelector('.vtext').getBoundingClientRect(), bar = $('#reader .bar').getBoundingClientRect().bottom;
            const r = [Math.round(w.top - bar), Math.round(innerHeight - w.bottom)]; document.documentElement.style.fontSize = ''; return r; })()""")
        check('a verse under a long topic shows its words whole', ttl[0] >= 0 and ttl[1] >= 0, ttl)
        # the first verse of a recording (the owner, Katha Upanishad 1.1.1 at 0:40): ▶ beside it plays it from its own start; a
        # reading from it (a part's ▶ in the list, Play from here) begins at the recording's start, its opening music heard
        fst = await ev("""(async () => { await openWork('katha-upanishad', true); show('home'); openReader('k', 0); await new Promise(r => setTimeout(r, 200));
            const yf = ytFrame(); if (yf) yf.src = 'about:blank'; ytOK = false; const tr = SRC.au.tracks[SRC.au.at[IT[0].id][0]], own = SRC.au.at[IT[0].id][1];
            playFrom(0, 0); const one = PL.seekT; playFrom(0, PARTS[0].b); const range = PL.seekT; stopAudio(); return [one, range, own, trStart(tr)]; })()""")
        check('the first verse played alone starts at its own start; a reading from it starts at the recording\'s start', fst[0] == fst[2] and fst[1] == fst[3] and fst[2] > fst[3], fst)
        # "Back to …" never outlives its reader: leaving the reader hides it, and another work never shows the last one's place
        xw = await ev("""(async () => { AN.manual = true; await openWork('katha-upanishad', true); const ws = WS(); delete ws.anchor; openReader('k', PARTS[1].a); await new Promise(r => setTimeout(r, 200)); anchorTick(true);
            openReader('k', 0); await new Promise(r => setTimeout(r, 200)); backPill(); const up = !$('#rAnchor').hidden;
            show('home'); const goneHome = $('#rAnchor').hidden; libPath = []; show('library'); await openWork('manas'); await new Promise(r => setTimeout(r, 200));
            const goneOther = $('#rAnchor').hidden && !$('#rAnchor').textContent.includes('Mantra'); AN.manual = false; return [up, goneHome, goneOther]; })()""")
        check('"Back to" hides on leaving the reader, and another work never shows the last one\'s place', all(xw), xw)
        # the library lists works by name, each with the open book that opens About this work (never ⓘ)
        nolib = await ev("(async () => { libPath = []; show('library'); await new Promise(r => setTimeout(r, 300)); const b = $('#libList .lbk[data-about]'); b.click(); await new Promise(r => setTimeout(r, 300)); const t = $('#sheet').classList.contains('on') && $('#sheetBody h2').textContent === TT(workNode(b.dataset.about).title); closeSheet(); return [$$('#libList [data-open-work]').length, $$('#libList .lbk[data-about]').length, $$('#libList .winfo, #libList [data-info-work]').length, t]; })()")
        check('the library shows works by name, each with the book that opens About (no ⓘ)', nolib[0] > 0 and nolib[0] == nolib[1] and nolib[2] == 0 and nolib[3], nolib)
        # a long press on a work opens About this work (and not the work); a tap still opens the work
        hold = await ev("""(async () => { libPath = []; show('library'); await new Promise(r => setTimeout(r, 300));
            const b = $('#libList [data-open-work]'), id = b.dataset.openWork, ev = (k) => b.dispatchEvent(new PointerEvent(k, {bubbles: true, button: 0, clientX: 5, clientY: 5}));
            ev('pointerdown'); await new Promise(r => setTimeout(r, 650)); ev('pointerup'); b.click(); await new Promise(r => setTimeout(r, 300));
            const r = [id, $('#sheet').classList.contains('on'), CURVIEW, $('#sheetBody h2') ? $('#sheetBody h2').textContent === TT(workNode(id).title) : false];
            closeSheet(); ev('pointerdown'); ev('pointerup'); b.click(); await new Promise(r => setTimeout(r, 1500)); r.push(CURVIEW, W && W.id === id); return r; })()""")
        check('a long press on a work in the library opens About this work; a tap opens the work', hold[1] and hold[2] == 'library' and hold[3] and hold[4] == 'home' and hold[5], hold)
        # a saved file: “Add them to this phone” shows them at once; “Replace everything” with an older file (no timing) keeps the app working
        f = {'kind': 'manas-personal', 'v': 3, 'settings': {'ui': 'en', 'layers': {'h': False, 'e': True, 'w': False}, 'tr': False, 'size': 21, 'theme': 'light', 'tour': 1}, 'src': {}, 'w': {},
             'profiles': [{'id': 'px', 'name': 'Me', 'notes': {'manas:bal.1.cau1': [{'t': 'a note', 'ts': 1}]}, 'bm': {'manas:bal.1.cau2': 1}, 'done': {}, 'gloss': {}, 'fix': {}}], 'active': 'px', 'show': ['px']}
        await ev("""(async () => { S.profiles[0].bm = {}; S.profiles[0].notes = {}; save(); await openWork('manas', true); show('bookmarks'); })()"""); await pg.wait_for_timeout(400)
        payload = {'name': 'my-file.json', 'mimeType': 'application/json', 'buffer': json.dumps(f).encode()}
        await pg.set_input_files('#fileIn', payload); await pg.wait_for_timeout(500)
        one = await ev("$('#sheetBody').innerText")
        await (await pg.query_selector('#imAdd')).click(); await pg.wait_for_timeout(500)
        added = await ev("$('#bmBody').innerText")
        n_err = len(errs)
        await pg.set_input_files('#fileIn', payload); await pg.wait_for_timeout(500)
        await (await pg.query_selector('#imRep')).click(); await pg.wait_for_timeout(300); await (await pg.query_selector('#askOk')).click(); await pg.wait_for_timeout(600)
        await ev("openReader('k', 0)"); await pg.wait_for_timeout(800)
        rep = await ev("[document.querySelectorAll('#rBody .verse').length, !!(S.timing && S.timing.fix)]")
        check('a saved file: “1 note” (not “1 notes”); added bookmarks show at once; Replace with an older file keeps the reader working', '1 note' in one and '1 notes' not in one and 'Bookmarks 1' in added and rep[0] > 0 and rep[1] and len(errs) == n_err, [one[:80], added[:40], rep, errs[n_err:]])
        # a personal source (a meaning file kept on this phone only): Open a file adds it as the work's first meaning in its
        # language, shown at once; it stays after a reload; Sources removes it
        ps = {'kind': 'scriptures-source', 'work': 'isha-upanishad', 'source': {'id': 'pa-test', 'lang': 'pa', 'title': {'hi': 'परख', 'en': 'Test', 'pa': 'ਪਰਖ'}},
              'm': {'m01': ['ਪਰਖ ਦਾ ਅਰਥ ।੧।\nਦੂਜੀ ਸਤਰ', ['ਪਦ ਅਰਥ: ਪਰਖ']]}}
        await ev("(async () => { await openWork('isha-upanishad', true); S.settings.recite = false; save(); })()"); await pg.wait_for_timeout(400)
        await pg.set_input_files('#fileIn', {'name': 'pa-test.json', 'mimeType': 'application/json', 'buffer': json.dumps(ps).encode()}); await pg.wait_for_timeout(800)
        await ev("openReader('k', IT.findIndex(x => x.id === 'm01'))"); await pg.wait_for_timeout(600)
        pa1 = await ev("""[W.sources.pa[0].id, !!S.settings.layers.pa, (() => { const v = document.querySelector('#v' + IT.findIndex(x => x.id === 'm01')), l = v && v.querySelector('.layer.pa'); return l ? l.innerHTML : ''; })()]""")
        await pg.reload(); await pg.wait_for_timeout(2500)
        await ev("(async () => { await openWork('isha-upanishad', true); })()"); await pg.wait_for_timeout(600)
        pa2 = await ev("[(W.sources.pa || []).map(x => x.id), !!(SRC.pa && SRC.pa.m.m01)]")
        await ev("(async () => { await persRemove('pa-test'); })()"); await pg.wait_for_timeout(400)
        pa3 = await ev("(async () => [(W.sources.pa || []).map(x => x.id), (SRC.pa && SRC.pa.id) || null, (await persOf('isha-upanishad')).length])()")
        check('a personal source: Open a file adds it first in its language and shows it (a line per break); it stays after a reload; Remove takes it off this phone',
              pa1[0] == 'pa-test' and pa1[1] and 'ਪਰਖ ਦਾ ਅਰਥ' in pa1[2] and '<br>' in pa1[2] and pa2 == [['pa-test'], True] and 'pa-test' not in pa3[0] and pa3[1] != 'pa-test' and pa3[2] == 0, [pa1, pa2, pa3])
        await ev("(() => { S.settings.layers.pa = false; save(); })()")
        # the hard words of our meanings: underlined, a tap opens its meaning; the work's own sense first (विद्या in the Īśāvāsya)
        hw = await ev("""(async () => { await openWork('isha-upanishad', true); S.settings.layers = {h: true, e: true, w: false}; S.settings.recite = false; await loadSources(); syncLayers(); openReader('k', IT.findIndex(x => x.id === 'm09')); await new Promise(r => setTimeout(r, 600));
            const v = document.querySelector('#v' + IT.findIndex(x => x.id === 'm09')), ws = [...v.querySelectorAll('.layer .mw')].map(w => w.dataset.mw), plain = !v.querySelector('.layer .mw[data-mw="जो"]');
            return [ws, plain]; })()""")
        await (await pg.query_selector('#rBody .layer .mw[data-mw="avidyā"]')).click(); await pg.wait_for_timeout(400)
        sheet = await ev("$('#sheet').classList.contains('on') ? $('#sheetBody').innerText : ''")
        await ev("closeSheet()")
        check('hard words of a meaning are underlined and open their meaning (the work’s own sense first); other words are plain', 'अविद्या' in hw[0] and 'avidyā' in hw[0] and 'उपासना' in hw[0] and hw[1] and 'ritual works' in sheet, [hw, sheet[:120]])
        # a word with an entry of its own is that word: परे ("beyond", a plain entry) is never underlined as परा ("supreme"), a plural
        # is looked through only when the word has no entry (देवियों → देवी, a plain word, before देवि, the hard vocative), and
        # a postposition still is (अपकीर्तियोंको → अपकीर्ति)
        hk = await ev("(() => [hardKey('परे', 'hi'), hardKey('देवियों', 'hi'), hardKey('रसोंके', 'hi'), hardKey('सिद्धिके', 'hi'), hardKey('अपकीर्तियोंको', 'hi'), hardKey('विभीषणजीने', 'hi')])()")
        check('a meaning word with an entry of its own is never taken for another hard word (परे is not परा); joined endings are still looked through', hk[:3] == [None, None, None] and hk[3] == 'सिद्धि' and hk[4] == 'अपकीर्ति' and hk[5] == 'विभीषण', hk)
        # ☰ › More settings › "Meaning per line": shown only for a work with a meaning line by line (as Footnotes, Commentary);
        # off by default; the switch turns it on
        hidden = await ev("(async () => { await openWork('sathya-sai-ashtottara', true); show('settings'); await new Promise(r => setTimeout(r, 200)); return !document.querySelector('#slines') && !hasLines(); })()")   # a nāmāvalī: one line a name, whole meanings only
        await ev("openWork('sundarkand', true)"); await pg.wait_for_timeout(1500)
        await ev("delete S.settings.lines; save(); show('settings')"); await pg.wait_for_timeout(300)
        off0 = await ev("!!document.querySelector('#slines') && !document.querySelector('#slines').checked")
        await (await pg.query_selector('label:has(#slines)')).click(); await pg.wait_for_timeout(200)
        check('“Meaning per line” shows only in a work with line-by-line meanings, is off by default and its switch turns it on', hidden and off0 and await ev("S.settings.lines === true"))
        # ☰ › More settings › "Accent marks": shown only for a work whose verses carry svaras; on by default; off, the reader
        # shows the verse and its transliteration without them, and the text itself keeps them (PLAYBOOK §3)
        nosv = await ev("(async () => { await openWork('katha-upanishad', true); show('settings'); await new Promise(r => setTimeout(r, 200)); return !document.querySelector('#ssv') && !hasSvara(); })()")
        await ev("openWork('taittiriya-upanishad', true)"); await pg.wait_for_timeout(1500)
        await ev("delete S.settings.svara; S.settings.tr = true; save(); show('settings')"); await pg.wait_for_timeout(300)
        on0 = await ev("!!document.querySelector('#ssv') && document.querySelector('#ssv').checked")
        await (await pg.query_selector('label:has(#ssv)')).click(); await pg.wait_for_timeout(200)
        await ev("openReader('k', 0)"); await pg.wait_for_timeout(800)
        bare = await ev("(() => { const v = document.querySelector('#v0 .vtext').textContent, t = (document.querySelector('#v0 .tr') || {}).textContent || ''; return S.settings.svara === false && !/[\\u0951\\u0952\\u1CDA]/.test(v) && !/[\\u030D\\u030E\\u0320]/.test(t) && /[\\u0951\\u0952]/.test(IT[0].v.join('')) && v.includes('शं नो मित्रः'); })()")
        check('“Accent marks” shows only in a work with svaras, is on by default, and off shows the verse and its transliteration without them', nosv and on0 and bare)
        await ev(f"(() => {{ S = JSON.parse({json.dumps(keep)}); save(); applyState(); }})()")
        dups = await ev(DUP_IDS); check('every element id is used once in the page (a second one takes the first one\'s tap)', not dups, dups[:5])
        check('no script errors anywhere', not errs, '; '.join(errs[:3]))
        await split_work(b, SHOTS)
        await group_paath(b, url, SHOTS)
        await work_switch(b, url)
        await new_reader(b, url)
        await iphone_app(b, url)
        if NSHARD > 1 or SAMPLE is not None:   # shard 0's share of the works (or --sample's), as in the CI's order, after every check of the whole app (those change the reader's settings), as a reader who has seen the tour
            await pg.goto(url); await pg.wait_for_timeout(2500)
            await ev("(() => { S.settings.tour = 1; S.admin = 1; closeTour(); S.settings.layers.h = false; save(); })()"); await pg.reload(); await until("typeof LIB !== 'undefined' && !!LIB && LIB.length > 0 && !!document.querySelector('#libList [data-node]')", 20000)
            for leaf, trail in mine(list(leaves(shelf))): await per_work(leaf, trail)
            dups = await ev(DUP_IDS); check(f'shard 0/{NSHARD}: every element id is used once in the page', not dups, dups[:5])
            check(f'shard 0/{NSHARD}: no script errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f'\n{sum(results)}/{len(results)} checks passed')
    sys.exit(0 if all(results) else 'UX TEST FAILED')
async def group_paath(b, url, shots):
    """Group paath (docs/PLAYBOOK.md §7): one device plays, the others follow. Devices, each its own context, joined through a
    stand-in for the relay (tools/group/worker.js: the same messages), so the test needs no network: the leader starts it from ☰
    (its code, "Where is everyone?"), the follower joins by the link and lights the leader's verse; in a room it has no sound and
    can get none; elsewhere it is asked, and with sound plays its own recording at the leader's place. End for today keeps the
    code; End the code lets it go; ✕ and an ended sitting offer "Join again"; a device away for 30 minutes is not put back.
    Without a relay address it is not offered."""
    # one word for one thing (docs/PLAYBOOK.md §6): a reader may be on a laptop, a tablet or a phone, so every text says device
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(os.path.dirname(here))
    src = open(os.path.join(here, 'app.js'), encoding='utf-8').read()
    said = [v[l] for v in json.load(open(os.path.join(here, 'strings.json'), encoding='utf-8'))['strings'].values() for l in ('hi', 'en', 'pa')]   # every fixed text (strings.json)
    said += re.findall(r"toast(?:Light|Act)?\(\s*'((?:[^'\\]|\\.)*)'", src)
    priv = re.sub(r'<style>.*?</style>', '', open(os.path.join(here, 'privacy.html'), encoding='utf-8').read(), flags=re.S)
    bad = [x for x in said if re.search(r'(?<!i)[Pp]hone|फ़ोन|फोन|ਫ਼ੋਨ|ਫੋਨ', x)] + (['privacy.html'] if re.search(r'(?<!i)[Pp]hone|फ़ोन|फोन', priv) else [])   # iPhone is a name (the iPhone app), not a phone
    check('words: every text says device / डिवाइस, never phone / फ़ोन', len(said) > 500 and not bad, bad[:5])
    NEVER = r'छुएँ|छूकर|लाइब्रेरी|पद्य|मूल पाठ|रचना|अंश(?![\u0900-\u097f])|अनुवाद|मोबाइल|ਛੂਹ|ਛੋਹ|ਅਨੁਵਾਦ|ਮੂਲ ਪਾਠ|ਮੋਬਾਈਲ|\\b(?:translation|composition|listen|touch|click|stanza of)'   # the words the table replaces (docs/playbook/7-app.md): work, meaning, play, tap, part, library, edition
    bad = [x for x in said if re.search(NEVER, x, re.I)]; check('words: every text uses the one word the playbook gives a thing, never its other names', not bad, bad[:5])
    emo = [x for x in said if re.search('[\U0001F300-\U0001FAFF]', x)]
    check('words: no emoji in any text (docs/PLAYBOOK.md §6)', not emo, emo[:5])
    sess = {'lead': None, 'follow': [], 'state': None, 'live': False, 'm': 'room', 'key': None, 'code': None}; held = {}   # held: codes other leaders hold
    def count():
        if sess['lead']: sess['lead'].send(json.dumps({'type': 'count', 'n': len(sess['follow'])}))
    def to_f(d):
        for f in list(sess['follow']): f.send(json.dumps(d))
    def end(why):
        to_f({'type': 'end', 'why': why}); sess['live'] = False; sess['state'] = None
        if why == 'code': sess['key'] = None; sess['code'] = None
    def relay(ws):   # the Worker's protocol, in memory
        q = dict(x.split('=', 1) for x in ws.url.split('?', 1)[1].split('&') if '=' in x)
        c = re.search(r'/s/(\d{6})', ws.url).group(1)
        if q.get('role') == 'lead':
            if c in held or (sess['key'] and sess['code'] == c and q.get('key') != sess['key']):
                ws.send(json.dumps({'type': 'taken'})); return
            if sess['code'] != c: sess.update(live=False, state=None)
            sess['key'] = q.get('key'); sess['code'] = c; sess['lead'] = ws; was = (sess['live'], sess['m'])
            sess['live'] = True; sess['m'] = 'apart' if q.get('m') == 'apart' else 'room'; count()
            if was != (True, sess['m']): to_f({'type': 'mode', 'm': sess['m']})
            def msg(m):
                if m == 'ping': ws.send('pong'); return
                d = json.loads(m)
                if d.get('type') == 'state':
                    sess['state'] = d['s']; to_f({'type': 'state', 's': d['s']})
            def closed(code, reason):
                if sess['lead'] is not ws: return   # replaced, or dropped by the test (it says "away" itself)
                sess['lead'] = None
                if code == 4100: end('end')
                elif code == 4101: end('code')
                else: to_f({'type': 'away'})
            ws.on_message(msg); ws.on_close(closed)
        else:
            if c != sess['code'] or not sess['key']:   # a code no leader holds here (another code, or a probe of one)
                ws.send(json.dumps({'type': 'wait', 'none': c not in held})); ws.on_message(lambda m: ws.send('pong') if m == 'ping' else None); return
            sess['follow'].append(ws)
            if sess['live']:
                ws.send(json.dumps({'type': 'mode', 'm': sess['m']}))
                ws.send(json.dumps({'type': 'state', 's': sess['state'], 'age': 0}) if sess['state'] else json.dumps({'type': 'wait', 'none': False}))
            else: ws.send(json.dumps({'type': 'wait', 'none': not sess['key']}))
            count()
            ws.on_message(lambda m: ws.send('pong') if m == 'ping' else None)
            def gone(code, reason):
                if ws in sess['follow']: sess['follow'].remove(ws)
                count()
            ws.on_close(gone)
    mk = lambda: b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
    cl, cf = await mk(), await mk(); errs = []
    for c in (cl, cf): await c.route_web_socket('**/s/*', relay)
    L, F = await cl.new_page(), await cf.new_page()
    # a YouTube player stand-in that reports its time as the real one does (the leader's, and a follower's that plays the sound)
    FAKE_YT = """window.ytLoad = (vid, st) => { ytVid = vid; ytOK = true; ytInfo.t = st || 0; ytInfo.st = 1; ytInfo.at = performance.now(); document.querySelector('#ytBox').innerHTML = '<div id="ytf"></div>'; };
      window.ytPost = (f, a) => { if (f === 'seekTo'){ ytInfo.t = a[0]; ytInfo.at = performance.now(); window.__seeks = (window.__seeks || 0) + 1; } if (f === 'playVideo') ytInfo.st = 1; if (f === 'pauseVideo') ytInfo.st = 2; };
      setInterval(() => { if (ytInfo.st === 1){ ytInfo.t += 0.25 * wantRate(); ytInfo.at = performance.now(); } }, 250);"""
    for pg in (L, F):
        await pg.add_init_script("window.__SALUTE_MS = 0; window.__GROUP_URL = 'ws://group.test'")
        pg.on('pageerror', lambda e: None if YT_ERR(e) else errs.append(str(e)))
    async def shot(pg, tag):
        if shots: os.makedirs(shots, exist_ok=True); await pg.screenshot(path=os.path.join(shots, f'group-{tag}.png'))
    async def lead_menu():
        await (await L.query_selector('#rMore')).click(); await L.wait_for_timeout(200)
        await (await L.query_selector('#sheetBody [data-m="group"]')).click(); await L.wait_for_timeout(200)
    await L.goto(url); await L.wait_for_function("typeof LIB !== 'undefined' && !!LIB")
    # the leader plays Bhaja Govindam
    await L.evaluate("(async () => { S.settings.tour = 1; S.settings.ui = 'en'; save(); closeTour(); await openWork('bhaja-govindam'); openReader('k', 0); " + FAKE_YT + " playFrom(0); })()")
    await L.wait_for_function("PL.on && PL.cur >= 0")
    await (await L.query_selector('#rMore')).click(); await L.wait_for_timeout(200)
    item = await L.query_selector('#sheetBody [data-m="group"]'); check('group paath: ☰ offers it where a relay is set', bool(item))
    await item.click(); await L.wait_for_timeout(200)
    check('group paath: it opens on Join (the code box and Join), with Lead a group paath from this device under it', bool(await L.query_selector('#gpIn')) and bool(await L.query_selector('#gpJoin')) and bool(await L.query_selector('#gpGoStart')) and 'Join the paath someone is leading' in await L.inner_text('#gpBody') and 'Lead a group paath from this device' in await L.inner_text('#gpGoStart'))
    await shot(L, 'start')
    # Start: at once, a new code, in a room (followers get no audio unless the leader's toggle allows it)
    await (await L.query_selector('#gpGoStart')).click(); await L.wait_for_function("GP.live", timeout=8000)
    first = await L.evaluate('GP.code')
    check('group paath: Start starts at once with a new code, in a room, shown with its QR code', len(first) == 6 and first.isdigit() and await L.evaluate("GP.m") == 'room' and await L.is_visible('#gpBody svg.qr'), first)
    # a Start tapped by mistake undoes (the owner): ‹ Back while no one has joined ends it quietly and goes back to Join;
    # ☰ says while this device leads
    await (await L.query_selector('#gpLeadBack')).click(); await L.wait_for_timeout(200)
    check('group paath: ‹ Back while no one has joined ends leading and goes back to Join', await L.evaluate("GP.role === null") and bool(await L.query_selector('#gpBody #gpIn')))
    await (await L.query_selector('#gpGoStart')).click(); await L.wait_for_function("GP.live", timeout=8000)
    check('group paath: leading again keeps the same code', await L.evaluate("GP.code") == first)
    chip = await L.evaluate("(() => { closeSheet(); document.querySelector('#rMore').click(); const c = document.querySelector('#sheetBody [data-m=group] .gplive'); const t = c ? c.textContent : ''; closeSheet(); return t; })()")
    check('group paath: ☰ says “Leading · <code>” while this device leads', chip == 'Leading · ' + first[:3] + ' ' + first[3:], chip)
    await lead_menu()
    check('group paath: with no one joined, the button says End group paath, and a new code has a pencil', 'End group paath' in await L.inner_text('#gpEnd') and bool(await L.query_selector('#gpOwnCode')))
    # the leader edits the code in place
    await (await L.query_selector('#gpOwnCode')).click(); await L.fill('#gpOwn', '10810899')
    v = await L.evaluate("document.querySelector('#gpOwn').value")
    check('group paath: a code box takes digits only, at most 6, as 123 456', v == '108 108', v)
    await L.fill('#gpOwn', '10'); await L.dispatch_event('#gpOwn', 'input')
    check('group paath: ✓ waits for all 6 digits', await L.evaluate("document.querySelector('#gpUse').disabled"))
    await L.fill('#gpOwn', '108108'); await L.dispatch_event('#gpOwn', 'input'); await (await L.query_selector('#gpUse')).click()
    await L.wait_for_function("GP.live && GP.code === '108108'", timeout=8000)
    code = await L.evaluate('GP.code')
    check('group paath: the leader may change a new code in place (the old one is let go)', code == '108108' and '108' in await L.inner_text('.gpcode'), code)
    await shot(L, 'leader')
    keys = await L.wait_for_function("GP.sent && Object.keys(GP.sent).sort().join(',')"); keys = await keys.json_value()
    check('group paath: the leader sends only where the recording is and the mode (no reader\'s data)', keys == 'au,i,k,l,m,on,org,p,r,t,w', keys)
    check('group paath: the leader\'s sheet has the End button, Delete code and the audio toggle', bool(await L.query_selector('#gpEnd')) and bool(await L.query_selector('#gpEndCode')) and bool(await L.query_selector('#gpMode')))
    await L.evaluate('closeSheet()')
    # the follower: a fresh device opens the join link; in a room it is not asked and has no sound
    await F.goto(url + '?join=' + code)
    await F.wait_for_function("GP.role === 'follow' && PL.on && PL.cur >= 0 && document.querySelector('#reader').classList.contains('on')", timeout=20000)
    await F.evaluate(FAKE_YT)
    check('group paath: the follower opens the leader\'s work at its verse, with no tour, no player of its own and the link out of the address bar',
          await F.evaluate("W.id === 'bhaja-govindam' && !TOUR && !document.querySelector('#ytf') && !location.search.includes('join')"))
    check('group paath: in a room the follower is not asked how to listen', await F.evaluate("GP.m === 'room' && !document.querySelector('#sheetBody [data-hear]') && !GP.hear"))
    await L.wait_for_function("GP.n === 1", timeout=5000); check('group paath: the leader sees 1 device following', '1 device following' in await L.inner_text('#pTrack'), await L.inner_text('#pTrack'))
    await lead_menu()
    check('group paath: once someone has joined, the code has no pencil and the button says Disconnect followers', not await L.query_selector('#gpOwnCode') and 'Disconnect followers' in await L.inner_text('#gpEnd'))
    await L.evaluate('closeSheet()')
    own = "[S.settings.ui, S.settings.size, S.settings.theme, S.settings.layers.h, S.settings.layers.e, S.settings.layers.w].join()"
    await F.evaluate("S.settings.size = 25; S.settings.theme = 'dark'; S.settings.layers = {h: true, e: true, w: true, pa: true}; save(); applyTheme(); syncLayers(); refreshReader()"); mine0 = await F.evaluate(own)
    await L.evaluate("setRate(1.25)")
    try: await F.wait_for_function("GP.base && GP.base.r === 1.25", timeout=5000)
    except Exception: pass
    check('group paath: the leader leads the speed too', await F.evaluate("GP.base.r") == 1.25, await F.evaluate("GP.base.r")); await L.evaluate("setRate(1)")
    a = await L.evaluate("AUT[PL.t].map(x => [x[0], x[1]])"); i, t = a[len(a) // 2]
    await L.evaluate(f"stepVerse(0); seekGuard({t + 0.5}); ytPost('seekTo', [{t + 0.5}, true])")
    try: await F.wait_for_function(f"PL.cur === {i}", timeout=5000)
    except Exception: pass
    check('group paath: the leader moves on, the follower lights the same verse', await F.evaluate('PL.cur') == i, f"{await F.evaluate('PL.cur')} want {i}")
    check('group paath: the follower\'s bar has only the verse, "Following" and ✕', await F.evaluate("document.querySelector('#player').classList.contains('follow') && !document.querySelector('#pPlay').offsetParent") and 'Following' in await F.inner_text('#pTrack'))
    check("group paath: a follower keeps its own meanings, size, language and theme", await F.evaluate(own) == mine0, [mine0, await F.evaluate(own)])
    await shot(F, 'follower')
    await L.evaluate("ytPost('pauseVideo')"); await F.wait_for_function("ytInfo.st === 2", timeout=5000)
    t1 = await F.evaluate('ytInfo.t'); await F.wait_for_timeout(800); t2 = await F.evaluate('ytInfo.t')
    check('group paath: the leader pauses, the follower stops', t1 == t2 and 'Paused' in await F.inner_text('#pTrack'), f'{t1} {t2}')
    # in a room a follower can get no sound: its ▶ plays nothing, and no way to turn sound on is offered
    await F.evaluate(f"playFrom({i}); gpHear(true)"); await F.wait_for_timeout(300)
    check('group paath: in a room a follower\'s ▶ starts no player of its own, and it cannot turn sound on', await F.evaluate("!document.querySelector('#ytf') && GP.role === 'follow' && !GP.hear && !document.querySelector('#toast .tact')"))
    # a broken state from the relay is ignored, never breaks the page
    for bad in ["{w: '../x', on: 0}", "{w: 'bhaja-govindam', on: 1, k: 'x', t: 1, i: 0, r: 1}", "{w: 'bhaja-govindam', on: 1, k: 0, t: NaN, i: 0, r: 1}", "{w: 'bhaja-govindam', on: 0, m: 'loud'}", "null"]:
        await F.evaluate(f"gpApply({bad}, performance.now())")
    check('group paath: a malformed state is ignored', await F.evaluate("W.id === 'bhaja-govindam' && GP.role === 'follow' && GP.m === 'room'"))
    # the leader's device goes (closed, locked, offline): the follower stops where it was and says so; it goes on when it is back
    await L.evaluate("ytPost('playVideo')"); await F.wait_for_function("ytInfo.st === 1", timeout=5000)
    to_f({'type': 'away'})   # the network drops the leader's device, as the Worker says it
    await sess['lead'].close(code=4002, reason='dropped'); sess['lead'] = None
    await F.wait_for_function("GP.away", timeout=5000)
    await F.wait_for_timeout(350); t1 = await F.evaluate('ytInfo.t'); await F.wait_for_timeout(500); t2 = await F.evaluate('ytInfo.t')   # after a tick (300 ms), before the leader is back (1 s)
    check('group paath: the leader\'s device goes, the follower stops and says so', t1 == t2 and "leader's device" in await F.inner_text('#pTrack'), await F.inner_text('#pTrack'))
    await L.wait_for_function("GP.live && GP.sent", timeout=10000); await F.wait_for_function("!GP.away && ytInfo.st === 1", timeout=10000)   # it reconnects by itself and says where it is
    check('group paath: the leader\'s device is back, the follower goes on', True)
    await F.evaluate("GP.lastAt -= 20000"); await F.wait_for_function("GP.away", timeout=3000)
    check('group paath: 16 s without a word from a playing leader, the follower stops', await F.evaluate("GP.away && GP.base.p === 0"))
    await F.evaluate("(() => { const ws = GP.ws; ws.send = () => {}; window.__dead = ws; gpPing(); })()")
    try: await F.wait_for_function("GP.ws && GP.ws !== window.__dead && GP.live", timeout=15000); ok = True
    except Exception: ok = False
    check('group paath: a silent connection is noticed (8 s without its pong) and made again', ok)
    await F.evaluate("gpApply(Object.assign({}, GP.s, {p: 1}), performance.now() - 3000)"); age = await F.evaluate("[GP.base.t, (performance.now() - GP.base.at) / 1000]")
    check('group paath: a state 3 s old is timed from when the leader sent it', age[1] >= 2.9, age)
    # ✕ leaves at once, with "Join again" (an undo, not a question)
    await F.click('#pClose'); await F.wait_for_timeout(300)
    left = await F.evaluate("[GP.role, (document.querySelector('#toast .tact') || {}).textContent || '']")
    check('group paath: a follower\'s ✕ leaves at once, offering "Join again"', left[0] is None and 'Join again' in left[1], left)
    await F.click('#toast .tact'); await F.wait_for_function("GP.role === 'follow' && GP.live && PL.on", timeout=8000)
    check('group paath: "Join again" puts it back in the sitting', True)
    # Disconnect followers: the follower goes home; the code stays the leader's, and the next sitting uses it again
    await lead_menu(); await (await L.query_selector('#gpEnd')).click(); await F.wait_for_function("GP.role === null", timeout=5000)
    check('group paath: Disconnect followers sends the follower home, its bar gone, saying the same code works next time',
          await F.evaluate("document.querySelector('#player').hidden && !document.body.classList.contains('gpf')") and 'same code' in await F.inner_text('#toast'), await F.inner_text('#toast'))
    check('group paath: the leader\'s device keeps its code, marked as joined', await L.evaluate("(gpMine() || {}).code") == code and await L.evaluate("!!(gpMine() || {}).used"))
    # the next sitting: Start starts the same code at once, with no pencil (people know it)
    await lead_menu(); await (await L.query_selector('#gpGoStart')).click(); await L.wait_for_function("GP.live", timeout=8000)
    check('group paath: the next sitting starts the same code at once, its setting kept, no pencil', await L.evaluate("GP.code") == code and await L.evaluate("GP.m") == 'room' and not await L.query_selector('#gpOwnCode'))
    # the toggle lets followers play audio; the relay tells them; a follower is asked, Follow without audio first
    await L.click('#gpMode + span'); await L.wait_for_function("GP.m === 'apart' && GP.live", timeout=8000)
    check('group paath: the toggle is kept with the code', await L.evaluate("(gpMine() || {}).m") == 'apart')
    await L.evaluate("closeSheet(); ytPost('playVideo')")
    await F.evaluate(f"gpStart('follow', '{code}')"); await F.wait_for_function("!!document.querySelector('#sheetBody [data-hear]') && document.querySelector('#sheet').classList.contains('on')", timeout=8000)
    first_btn = await F.evaluate("document.querySelector('#sheetBody [data-hear]').dataset.hear")
    check('group paath: where followers may play audio, the follower is asked, Follow without audio first and default', first_btn == '0' and 'Follow without audio' in await F.inner_text('#sheetBody') and 'Follow with audio' in await F.inner_text('#sheetBody'), first_btn)
    await F.wait_for_timeout(400); await shot(F, 'ask')
    await F.click('#sheetBody [data-hear="1"]'); await F.wait_for_function("GP.hear && PL.on && !!document.querySelector('#ytf')", timeout=8000)
    await F.wait_for_timeout(2500)
    d = await F.evaluate("(() => { const b = GP.base, lt = b.t + (b.p ? b.r * (performance.now() - b.at) / 1000 : 0); return [ytInfo.t, lt, ytVid === SRC.au.tracks[PL.t].yt, document.querySelector('#player').classList.contains('hear')]; })()")
    check('group paath: a follower that plays the sound plays the leader\'s recording at the leader\'s place (within 1.5 s), its video shown', d[2] and d[3] and abs(d[0] - d[1]) < 1.5, d)
    await F.evaluate("ytInfo.t += 6; ytInfo.at = performance.now(); GP.seekAt = 0"); await F.wait_for_timeout(1500)
    d = await F.evaluate("(() => { const b = GP.base, lt = b.t + (b.p ? b.r * (performance.now() - b.at) / 1000 : 0); return [ytInfo.t, lt]; })()")
    await shot(F, 'hear')
    check('group paath: a follower 6 s off (an advertisement, a slow network) is put back at the leader\'s place', abs(d[0] - d[1]) < 1.5, d)
    # a small drift (0.5 s: too small to move mid-verse, where the move would be heard) is put right as the next verse
    # begins, in its pause (the owner: as ⏭ does); the move aims by this device's own measured lead
    nx = await L.evaluate("(() => { const a = AUT[PL.t], t = gpTime(), k = a.findIndex((x, j) => x[1] > t + 9 && j > 0 && x[1] - a[j - 1][1] > 7); return k > 0 ? a[k][1] : null; })()")
    await L.evaluate(f"seekGuard({nx} - 6.5); ytPost('seekTo', [{nx} - 6.5, true])"); await F.wait_for_timeout(3800)   # the follower moves with the leader, then measures its lead
    await F.wait_for_function("GP.lead != null && !GP.calAt", timeout=8000)   # a slow machine (the CI's) measures later
    lead = await F.evaluate("GP.lead")
    await F.evaluate("ytInfo.t += 0.5; ytInfo.at = performance.now(); window.__seeks = 0"); await F.wait_for_timeout(900)
    mid = await F.evaluate("window.__seeks")
    off = lambda: F.evaluate("(() => { const b = GP.base, lt = b.t + b.r * (performance.now() - b.at) / 1000; return ytInfo.t + (performance.now() - ytInfo.at) / 1000 - lt; })()")
    await F.wait_for_function(f"(() => {{ const b = GP.base; return b.t + b.r * (performance.now() - b.at) / 1000 > {nx} + 1; }})()", timeout=8000)
    after = [await F.evaluate("window.__seeks"), round(await off(), 2)]
    check('group paath: a follower measures its own lead (this stand-in player moves at once: near 0 s)', lead is not None and lead < 0.15, lead)
    check('group paath: a follower 0.5 s off is not moved mid-verse, and is put back in step as the next verse begins',
          mid == 0 and after[0] >= 1 and abs(after[1]) < 0.3, {'lead': lead, 'seeks mid-verse': mid, 'after the verse began': after})
    await L.evaluate("ytPost('pauseVideo')"); await F.wait_for_timeout(1500)
    check('group paath: the leader pauses, a follower that plays the sound pauses too', await F.evaluate("ytInfo.st") == 2)
    await F.evaluate("gpHear(false)")
    check('group paath: a follower can turn its sound off', await F.evaluate("!GP.hear && !document.querySelector('#ytf')"))
    # the relay ends a sitting with nothing playing for an hour: the follower goes home with "Join again"
    end('idle'); await F.wait_for_function("GP.role === null", timeout=5000)
    check('group paath: a sitting the relay ended (an hour with nothing playing) sends the follower home with "Join again"', 'Join again' in await F.inner_text('#toast'), await F.inner_text('#toast'))
    # a device away from its sitting for over 30 minutes is not put back when it opens; "Join again" waits under ☰
    await F.evaluate(f"localStorage.setItem(GPK, JSON.stringify({{role: 'follow', code: '{code}', key: '', m: 'apart', at: Date.now() - 31 * 60000, prev: {{}}}}))")
    await F.reload(); await F.wait_for_function("typeof LIB !== 'undefined' && !!LIB"); await F.wait_for_timeout(500)
    check('group paath: a device away from its sitting for 30 minutes opens as the normal app', await F.evaluate("GP.role === null && !document.body.classList.contains('gpf')"))
    # a sitting this device led that no one joined is not brought back when it opens (the owner: no QR code nobody asked for)
    await F.evaluate("localStorage.setItem(GPK, JSON.stringify({role: 'lead', code: '123456', key: 'k'.repeat(32), m: 'room', at: Date.now(), prev: {}, joined: false}))")
    await F.reload(); await F.wait_for_function("typeof LIB !== 'undefined' && !!LIB"); await F.wait_for_timeout(500)
    check('group paath: a sitting no one joined is not brought back when the app opens', await F.evaluate("GP.role === null"))
    await F.evaluate("S.settings.tour = 1; save(); closeTour(true); gpSheet()"); await F.wait_for_timeout(200)
    check('group paath: Join shows the box (the last code already in it) and Join under it', await F.evaluate("document.querySelector('#gpIn').value") == code[:3] + ' ' + code[3:] and bool(await F.query_selector('#gpJoin')))
    await F.fill('#gpIn', '12'); await F.dispatch_event('#gpIn', 'input')
    check('group paath: Join waits for all 6 digits', await F.evaluate("document.querySelector('#gpJoin').disabled"))
    await F.fill('#gpIn', '000001'); await F.dispatch_event('#gpIn', 'input'); await F.click('#gpJoin')
    await F.wait_for_function("(document.querySelector('#gpErr') || {}).textContent && document.querySelector('#gpErr').textContent.includes('check the number')", timeout=8000)
    check('group paath: a code nobody holds is said in red under the box; the sheet stays open, nothing joined', await F.evaluate("GP.role === null && document.querySelector('#sheet').classList.contains('on') && document.querySelector('#gpIn').classList.contains('bad')"))
    await F.evaluate("closeSheet()")
    # Delete code: asked first; then the code is gone from the leader's device and the relay
    await lead_menu(); await (await L.query_selector('#gpEndCode')).click(); await L.wait_for_timeout(200)
    await (await L.query_selector('#askOk')).click(); await L.wait_for_function("GP.role === null", timeout=5000)
    check('group paath: Delete code (asked first) lets the code go', await L.evaluate("gpMine()") is None and sess['key'] is None)
    # a code another leader holds, chosen with the pencil: said in red, the code before comes back
    sess['follow'] = []   # the follower's sockets from before its reload
    await lead_menu(); await (await L.query_selector('#gpGoStart')).click()
    await L.wait_for_function("GP.live && GP.n === 0", timeout=8000)
    before = await L.evaluate("GP.code")
    await (await L.query_selector('#gpOwnCode')).click(); await L.fill('#gpOwn', '777777'); await L.dispatch_event('#gpOwn', 'input')
    held['777777'] = True; await (await L.query_selector('#gpUse')).click()
    await L.wait_for_function("GP.live && (document.querySelector('#gpErr') || {}).textContent", timeout=8000)
    check('group paath: a code someone else holds is said in red, and the code before comes back', await L.evaluate("GP.code") == before and 'in use' in await L.inner_text('#gpErr'), [await L.evaluate("GP.code"), before])
    held.pop('777777', None); await L.evaluate("gpStop('', 'code'); closeSheet()")
    # a code nobody holds: not joined at all (nothing stuck), and it says to check the number
    await F.evaluate("gpStart('follow', '000001')"); await F.wait_for_function("GP.role === null", timeout=5000)
    check('group paath: a code nobody holds is not joined, and says to check the number', 'check the number' in await F.inner_text('#toast') and await F.evaluate("document.querySelector('#player').hidden && !document.body.classList.contains('gpf')"), await F.inner_text('#toast'))
    # a leader never follows its own code (on its own device)
    await L.evaluate("gpPut(GPM, {code: '108108', key: 'k'.repeat(32)}); gpStart('follow', '108108')"); await L.wait_for_timeout(300)
    check('group paath: a device cannot join its own code', await L.evaluate("GP.role") is None and 'own code' in await L.inner_text('#toast'), await L.inner_text('#toast'))
    await L.evaluate("gpPut(GPM, null)")
    # a code held but not started: the follower waits; its ▶ leaves and plays here (nothing is playing to follow)
    sess['key'] = 'held-key-123456789'; sess['code'] = '108108'; sess['live'] = False
    await F.evaluate("gpStart('follow', '108108')"); await F.wait_for_function("GP.role === 'follow' && GP.live", timeout=5000); await F.wait_for_timeout(300)
    check('group paath: a code held but not started waits for the leader', 'Waiting for the leader to start' in await F.inner_text('#pTrack'), await F.inner_text('#pTrack'))
    await F.evaluate("(async () => { await openWork('bhaja-govindam', true); openReader('k', 0); playFrom(0); })()"); await F.wait_for_timeout(600)
    check('group paath: waiting, a follower\'s ▶ leaves the group paath and plays here', await F.evaluate("GP.role === null && PL.on"))
    await F.evaluate("stopAudio()"); sess['key'] = None; sess['code'] = None
    check('group paath: no script errors', not errs, '; '.join(errs[:3]))
    await cl.close(); await cf.close()
    # no relay address (apps/app.json → "group" empty): not offered
    c = await mk(); pg = await c.new_page(); await pg.add_init_script('window.__SALUTE_MS = 0'); await pg.goto(url); await pg.wait_for_function("typeof LIB !== 'undefined' && !!LIB")
    if not await pg.evaluate("!!GROUP_URL"):
        await pg.evaluate("S.settings.tour = 1; save(); closeTour(); mainMenu()"); await pg.wait_for_timeout(200)
        check('group paath: not offered without a relay address', not await pg.query_selector('#sheetBody [data-m="group"]'))
    await c.close()

async def work_switch(b, url):
    """Opening another work while a recording plays stops it: a recording belongs to its work, and its clock never lights
    another work's verses (it did, with a script error each tick while the new work's recording loaded)."""
    c = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg = await c.new_page(); errs = []
    pg.on('pageerror', lambda e: None if YT_ERR(e) else errs.append(str(e))); await pg.add_init_script('window.__SALUTE_MS = 0')
    await pg.goto(url); await pg.wait_for_function("typeof LIB !== 'undefined' && !!LIB")
    await pg.evaluate("""(async () => { S.settings.tour = 1; save(); closeTour(); window.ytLoad = () => { ytOK = true; ytInfo.st = 1; ytInfo.at = performance.now(); };
      window.ytPost = () => {}; await openWork('bhaja-govindam'); await whenReady(); openReader('k', firstAu(0, IT.length - 1)); playFrom(firstAu(0, IT.length - 1)); })()""")
    await pg.wait_for_function("PL.on"); await pg.evaluate("openWork('shiv-aarti')"); await pg.wait_for_function("W && W.id === 'shiv-aarti' && !!SRC.au", timeout=15000); await pg.wait_for_timeout(700)
    check('opening another work while a recording plays stops it, with no script error', await pg.evaluate("!PL.on && !document.querySelector('#rBody .verse.now')") and not errs, '; '.join(errs[:2]))
    await c.close()

async def new_reader(b, url):
    """A device that has never opened the app, set to a dark theme and to Hindi: it opens light, in English with the English
    meaning (docs/PLAYBOOK.md §6–7); speed and Repeat are named on the player's small line, in every language; and a note
    and a bookmark stay on the device: every request made while they are saved is recorded, and none carries them."""
    c = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, color_scheme='dark', locale='hi-IN'); pg = await c.new_page(); errs = []; asked = []
    pg.on('pageerror', lambda e: None if YT_ERR(e) else errs.append(str(e))); await pg.add_init_script('window.__SALUTE_MS = 0')
    await pg.goto(url); await pg.wait_for_function("typeof LIB !== 'undefined' && !!LIB && LIB.length > 0")
    n = await pg.evaluate("[S.settings.theme, document.documentElement.getAttribute('data-theme'), S.settings.ui, S.settings.layers.h, S.settings.layers.e, S.settings.layers.w, S.settings.tr]")
    check('a new reader: the light theme (even on a device set to dark), English, the English meaning alone', n[0] == 'light' and n[1] != 'dark' and n[2:] == ['en', False, True, False, False], n)
    line = await pg.evaluate("""(async () => { S.settings.tour = 1; save(); closeTour(); window.ytLoad = () => { ytOK = true; ytInfo.st = 1; ytInfo.at = performance.now(); }; window.ytPost = () => {};
      await openWork('ramraksha'); await whenReady(); openReader('k', 0); playFrom(firstAu(0, IT.length - 1)); show('library'); const r = [];
      for (const l of ['en', 'hi', 'pa']){ S.settings.ui = l; applyLang(); setRate(1); PL.loop = false; pSub(); const plain = $('#pTrack').textContent; setRate(0.75); PL.loop = true; pSub(); const t = $('#pTrack').textContent;
        r.push([l, !plain.includes('×'), t.includes(ST('player_speed_button') + ' 0.75×'), t.includes(ST('player_repeat')), t]); }
      S.settings.ui = 'en'; applyLang(); setRate(1); PL.loop = false; stopAudio(); show('home'); openReader('k', 0); return r; })()""")
    check('player: a speed other than 1× and Repeat are named on the small line, in every language', all(x[1] and x[2] and x[3] for x in line) and len({x[4] for x in line}) == 3, line)
    await pg.wait_for_timeout(800); secret = 'zqxnote 4417'
    c.on('request', lambda r: asked.append((r.method, r.url, r.post_data or '')))
    kept = await pg.evaluate("""async t => { const i = R.a + 1; noteSheet(i, null); await new Promise(r => setTimeout(r, 400)); $('#nt').value = t; $('#nSave').click();
      const v = document.getElementById('v' + i).querySelector('[data-a=bm]'); v.click(); await new Promise(r => setTimeout(r, 300)); show('bookmarks'); await new Promise(r => setTimeout(r, 2500));
      const me = ME(), k = KEY(IT[i].id); return [(me.notes[k] || []).some(n => n.t === t), !!me.bm[k]]; }""", secret)
    from urllib.parse import unquote_plus, urlparse
    here = urlparse(url).netloc; out = [r for r in asked if urlparse(r[1]).netloc != here and not re.search(r'(^|\.)(youtube|youtube-nocookie|ytimg|google|gstatic|googlevideo|doubleclick)\.', urlparse(r[1]).netloc)]
    told = [r for r in asked if secret in unquote_plus(r[1]) or secret in r[2] or r[0] != 'GET' and urlparse(r[1]).netloc == here]
    check('what leaves the device: a note and a bookmark are kept on it, and no request made while they are saved carries them', kept == [True, True] and not out and not told, [kept, out[:3], told[:3]])
    check('a new reader: no script error', not errs, '; '.join(errs[:2]))
    await c.close()

async def iphone_app(b, url):
    """The iPhone app (apps/ios) shows this website with a bridge (window.webkit.messageHandlers.scriptures, NATIVE in app.js):
    ☰ › Downloads (marked iPhone app) keeps a whole work; More settings › Daily reading, after Shelves, sends the reminder to
    the app; ?today=1 opens today's verse (app/verses-<app>.json, day d mod its length, the widget's own count)."""
    c = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg = await c.new_page(); errs = []
    pg.on('pageerror', lambda e: None if YT_ERR(e) else errs.append(str(e)))
    await pg.add_init_script("window.__SALUTE_MS = 0; window.__sent = []; window.webkit = {messageHandlers: {scriptures: {postMessage: m => window.__sent.push(JSON.parse(JSON.stringify(m)))}}};")
    app = url + ('&' if '?' in url else '?') + 'app=hinduism'
    await pg.goto(app); await pg.wait_for_function("typeof LIB !== 'undefined' && !!LIB && LIB.length > 0")
    r = await pg.evaluate("""(async () => { S.settings.tour = 1; save(); closeTour(); mainMenu(); const dl = document.querySelector('#sheetBody [data-m=dl]'); const menu = [...document.querySelectorAll('#sheetBody .menu > button, #sheetBody .menu > .menusw')].map(b => b.dataset.m || (b.dataset.tour != null ? 'tour' : 'sw'));
      closeSheet(); show('settings'); const order = [...document.querySelectorAll('#setBody .foldh')].map(b => b.dataset.fold).join(','), openOnArrival = !!document.getElementById('srem');
      const sw = document.getElementById('srem'); sw.checked = true; sw.onchange({target: sw});
      const sent = window.__sent.filter(m => m.type === 'reminder').pop() || {};
      return [!!dl && /iPhone/.test(dl.textContent), menu.indexOf('dl') === menu.indexOf('share') + 1, order, sent.on === true && sent.hour === 6 && sent.days.length === 7 && /resume=1/.test(sent.path), openOnArrival]; })()""")
    check('iPhone app: ☰ › Downloads after Share the app; More settings: Daily reading (open on arrival), which sends the reminder', r[0] and r[1] and r[2] == 'dr' and r[3] and r[4], r)
    d = await pg.evaluate("""(async () => { await openWork('ramraksha'); show('downloads'); await new Promise(r => setTimeout(r, 300));
      await downloadWork('ramraksha'); const m = await dlMap(); const c = await caches.open('lib-v1');
      const kept = (await Promise.all(m.works.ramraksha[1].map(f => c.match('library/' + f + '.json')))).every(Boolean);
      const shown = /Ram Raksha|रामरक्षा/.test(document.querySelector('#dlBody .lcard').textContent);
      await removeDownload('ramraksha'); const gone = !(await c.match('library/' + m.works.ramraksha[1][0] + '.json')) && !DEVS.dl.ramraksha;
      return [kept, shown, gone]; })()""")
    check('iPhone app: Download keeps every file of a work for reading offline, lists it, and Remove takes it away', all(d), d)
    await pg.goto(app + '&today=1'); await pg.wait_for_function("typeof CURVIEW !== 'undefined' && CURVIEW === 'reader' && !!W", timeout=20000)
    t = await pg.evaluate("""(async () => { const v = await todayVerse(); return [!!v && W.id === v.w && !!document.querySelector('#rBody .verse'), !/today=1/.test(location.search)]; })()""")
    check("iPhone app: ?today=1 opens today's verse in the reader, and leaves the address", all(t), t)
    check('iPhone app: no script error', not errs, '; '.join(errs[:2]))
    await c.close()

async def split_work(b, shots):
    """A work loaded by part ("load": "parts", docs/LIBRARY.md §3): it opens without fetching any other part, shows the
    meanings and word meanings of a second part once the reader goes there (the footer's section picker, tapped), finds
    meanings across every part in search (the verses at once, the meanings as each part comes), shows its own section
    labels ("sections"), and keeps a part opened once for reading offline."""
    tmp = tempfile.mkdtemp(); lib, path = split_fixture.make(tmp); srv = split_fixture.serve(lib, path); url = f'http://127.0.0.1:{srv.server_address[1]}/'
    W = split_fixture.WORK; base = f'library/{path}/'
    G1 = json.load(open(os.path.join(lib, path, 'glossary', '1.json'), encoding='utf-8'))
    ctx = await b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1, is_mobile=True, has_touch=True)
    pg = await ctx.new_page(); errs = []; got = []; slow = {'on': False}
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('request', lambda r: got.append(r.url.split(base, 1)[1].split('?')[0]) if base in r.url else None)
    async def late(route):   # while "slow" is on, a part file takes 1.5 s, as on a phone
        if slow['on'] and ('/meanings/' in route.request.url and route.request.url.split('?')[0].rsplit('/', 2)[-2] != 'meanings' or '/glossary/' in route.request.url): await asyncio.sleep(1.5)
        await route.continue_()
    await pg.route('**/library/**', late)
    await pg.add_init_script('window.__SALUTE_MS = 0')
    n = [0]
    async def shot(tag):
        if shots: n[0] += 1; os.makedirs(shots, exist_ok=True); await pg.screenshot(path=os.path.join(shots, f'split-{n[0]:02d}-{tag}.png'))
    ev = pg.evaluate
    await pg.goto(url); await pg.wait_for_timeout(1500)
    await ev(f"""(async () => {{ S.settings.tour = 1; closeTour(); S.settings.ui = 'en'; S.settings.layers = {{h: true, e: true, w: false}}; S.settings.recite = false; save(); applyLang(); syncLayers();
        await openWork({json.dumps(W)}); }})()"""); await pg.wait_for_timeout(1200)
    await shot('home')
    home = await ev("[W.load, [...document.querySelectorAll('#orgList .ds')].map(x => x.textContent)]")
    first = sorted(set(got))
    check('split work: it opens with the verses only and the first part’s meanings and word senses, never a whole source or another part',
          home[0] == 'parts' and 'work.json' in first and any(f.startswith('meanings/hi-scriptures/0') for f in first) and 'glossary/0.json' in first
          and not any(f.endswith('/1.json') for f in first) and 'glossary.json' not in first, first)
    await (await pg.query_selector('#orgList [data-open]')).click(); await pg.wait_for_timeout(1200)
    r0 = await ev("[R.n, document.querySelectorAll('#rBody .layer').length, document.querySelector('#rMid .ml').textContent]")
    await shot('part1')
    check('split work: the first part shows its meanings; the footer shows the work’s own section label', r0[0] == 0 and r0[1] > 4 and r0[2].startswith('Shanti Paath'), r0)
    # to the second part the way a finger does: the footer, the second part, its first section
    slow['on'] = True; got.clear()
    await pg.click('#rMid'); await pg.wait_for_timeout(400)
    await pg.keyboard.press('Escape'); await ev("closeSheet()"); await pg.click('#rNext'); await pg.wait_for_timeout(300)
    await pg.click('#rMid'); await pg.wait_for_timeout(300)
    rows = await ev("[...document.querySelectorAll('#sheetBody .secs .sr')].map(x => x.textContent)")
    await shot('picker')
    await pg.click('#sheetBody .secs [data-to]'); await pg.wait_for_timeout(300)
    early = await ev("[R.n, document.querySelectorAll('#rBody .verse').length, document.querySelectorAll('#rBody .layer').length, Math.round(document.getElementById('v' + R.a).getBoundingClientRect().top)]")
    await pg.wait_for_timeout(2500)
    r1 = await ev("""(() => { const i = R.a, v = document.getElementById('v' + i); return [R.n, document.querySelectorAll('#rBody .layer').length, IT[i].p, !!(v && v.querySelector('.layer')), document.querySelector('#rMid .ml').textContent, Math.round(v.getBoundingClientRect().top)]; })()""")
    await shot('part2')
    check('split work: the section picker lists the second part’s sections by their labels (Valli 2.1 …)', rows[:3] == ['Valli 2.1', 'Valli 2.2', 'Valli 2.3'], rows)
    check('split work: the second part shows its verses at once and its meanings when its files come, the page kept in place',
          early[0] == 1 and early[1] > 0 and early[2] == 0 and r1[0] == 1 and r1[1] > 4 and r1[2] == 1 and r1[3] and r1[4].startswith('Valli 2.1') and abs(r1[5] - early[3]) <= 2 and
          any(f.startswith('meanings/en-scriptures/1') for f in got) and 'glossary/1.json' in got, (early, r1, sorted(set(got))))
    slow['on'] = False
    # a word of the second part: the work's own sense, which only glossary/1.json has
    # (any word of a second-part verse that only that part's file holds: the entries move into the one dictionary, so none is named)
    wid, word = next((x['id'], w) for x in json.load(open(os.path.join(lib, path, 'work.json'), encoding='utf-8'))['items'] if x.get('p') == 1
                     for w in re.findall(r'[\u0900-\u097F\u200c\u200d]+', ' '.join(x['v'])) if w in G1['sa'])
    await ev(f"(() => {{ const i = ID[{json.dumps(wid)}]; jumpTo(i); }})()"); await pg.wait_for_timeout(600)
    loc = pg.locator(f'#v{await ev(f"ID[{json.dumps(wid)}]")} .w', has_text=word).first
    await loc.click(); await pg.wait_for_timeout(500)
    sheet = await ev("$('#sheet').classList.contains('on') ? $('#sheetBody').innerText : ''")
    await shot('word'); await ev("closeSheet()")
    check('split work: a word of the second part opens the work’s own sense from that part', (lambda e: e['en'][:30] in sheet or e['hi'][:30] in sheet)(G1['sa'][word].get('senses', [G1['sa'][word]])[0]), sheet[:160])
    hard = await ev("(() => { const v = document.getElementById('v' + ID['2.1.15']); return v ? [...v.querySelectorAll('.layer .mw')].map(x => x.dataset.mw) : null; })()")
    if hard is None: await ev("jumpTo(ID['2.1.15'])"); await pg.wait_for_timeout(600); hard = await ev("[...document.getElementById('v' + ID['2.1.15']).querySelectorAll('.layer .mw')].map(x => x.dataset.mw)")
    check('split work: a hard word of a second-part meaning is underlined from that part’s senses', 'गौतम' in hard, hard)
    # labels in Hindi, numbers in Latin digits; a verse's place names its section
    await ev("S.settings.ui = 'hi'; S.settings.layers.e = false; save(); applyLang(); syncLayers(); refreshReader()"); await pg.wait_for_timeout(500)
    hi = await ev("[document.querySelector('#rMid .ml').textContent, itemLabel(ID['2.2.3'])]")
    await shot('hindi')
    await ev("S.settings.ui = 'en'; S.settings.layers.e = true; save(); applyLang(); syncLayers(); refreshReader()")
    check('split work: the section labels in Hindi, with 1 2 3; a verse’s place names its section', hi[0].startswith('वल्ली 2.') and 'वल्ली ' in hi[1] and '२' not in hi[0], hi)
    # search on a fresh start: the verses at once, then a meaning only the second part has, as that part comes
    await ev("(() => { const ws = S.w[W.id]; ws.last = null; ws.pos = {}; save(); })()")   # no place in the second part: “Continue” does not fetch it
    await pg.close(); pg = await ctx.new_page(); ev = pg.evaluate; pg.on('pageerror', lambda e: errs.append(str(e))); await pg.route('**/library/**', late)   # a fresh start, not back in the reader
    await pg.goto(url); await pg.wait_for_timeout(1500); slow['on'] = True
    await ev(f"(async () => {{ await openWork({json.dumps(W)}, true); show('home'); }})()"); await pg.wait_for_timeout(1500)
    await pg.click('#hSearch'); await pg.wait_for_timeout(300)
    await pg.fill('#q', 'devourer'); await pg.wait_for_timeout(700)
    s0 = await ev("[!!document.querySelector('#sRes .sload'), [...document.querySelectorAll('#sRes .res .where')].map(w => w.textContent)]")
    await pg.wait_for_timeout(4500)
    s1 = await ev("[!!document.querySelector('#sRes .sload'), [...document.querySelectorAll('#sRes .res')].map(b => [IT[+b.dataset.i].id, IT[+b.dataset.i].p, b.querySelector('.where').textContent])]")
    await shot('search')
    check('split work: search shows “searching every part” at first, then finds a meaning only the second part has, with its section label',
          s0[0] and not any('English meaning' in w for w in s0[1]) and not s1[0] and any(r[0] == '2.1.7' and r[1] == 1 and 'English meaning' in r[2] and 'Valli 2.1' in r[2] for r in s1[1]), (s0, s1))
    await pg.fill('#q', 'विश्वे देवा'); await pg.wait_for_timeout(600)
    s2 = await ev("[...document.querySelectorAll('#sRes .res')].map(b => IT[+b.dataset.i].id)")
    check('split work: the verse text is found at once', wid in s2, s2)
    check('split work: no script errors', not errs, '; '.join(errs[:3]))
    await ctx.close()
    # offline: a part opened once is kept by the service worker
    ctx2 = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); pg2 = await ctx2.new_page(); errs2 = []
    pg2.on('pageerror', lambda e: errs2.append(str(e))); await pg2.add_init_script('window.__SALUTE_MS = 0; window.__SW_TEST = 1')
    await pg2.goto(url); await pg2.wait_for_timeout(2500); await pg2.reload(); await pg2.wait_for_timeout(2000)
    await pg2.evaluate(f"(async () => {{ S.settings.tour = 1; closeTour(); S.settings.layers = {{h: true, e: true, w: false}}; save(); await openWork({json.dumps(W)}, true); show('home'); openReader('k', PARTS[1].a + 3); }})()"); await pg2.wait_for_timeout(2500)
    srv.shutdown(); srv.server_close()
    await pg2.reload(); await pg2.wait_for_timeout(3000)
    off = await pg2.evaluate(f"(async () => {{ if (!W || W.id !== {json.dumps(W)}) await openWork({json.dumps(W)}, true); show('home'); openReader('k', PARTS[1].a + 3); await new Promise(r => setTimeout(r, 1500)); return [W && W.id, document.querySelectorAll('#rBody .verse').length, document.querySelectorAll('#rBody .layer').length]; }})()")
    check('split work offline: a part opened once is readable with its meanings', off[0] == W and off[1] > 0 and off[2] > 4 and not errs2, (off, errs2[:2]))
    await ctx2.close(); shutil.rmtree(tmp, ignore_errors=True)

asyncio.run(main())
