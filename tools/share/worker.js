// The shared links' preview service (tools/share/README.md): https://<this Worker>/<number> or /p<number> (the library-wide
// numbers, library/links.json), /w<number> (a work, its place in links.json "w"), or /<work>/<v|s|p><number> (a work's own).
// A chat app that fetches the link for its preview gets a small page whose card shows the verse itself (or the section,
// or the part); a person who taps it is sent on to the library, ?w=<work>&l=<v|s|p><number>, where the app opens it.
// It reads only the library's public files (SITE/library/…), and keeps them in Cloudflare's cache for an hour.

const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

async function lib(env, ctx, path){
  const url = env.SITE + '/library/' + path + '.json', cache = caches.default, key = new Request(url);
  let r = await cache.match(key);
  if (!r){
    r = await fetch(url, {cf: {cacheTtl: 3600}});
    if (!r.ok) return null;
    r = new Response(r.body, r); r.headers.set('Cache-Control', 'public, max-age=3600');
    ctx.waitUntil(cache.put(key, r.clone()));
  }
  return r.json();
}

function findWork(nodes, id){
  for (const n of nodes || []){
    if (n.work === id) return n;
    const f = findWork(n.children, id); if (f) return f;
  }
  return null;
}

function page(env, {title, desc, to}){
  const img = env.SITE + '/app/share-card.png';
  return '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
    + '<title>' + esc(title) + '</title>'
    + '<meta property="og:type" content="article"><meta property="og:site_name" content="Scriptures">'
    + '<meta property="og:title" content="' + esc(title) + '"><meta property="og:description" content="' + esc(desc) + '">'
    + '<meta property="og:image" content="' + esc(img) + '"><meta property="og:url" content="' + esc(to) + '">'
    + '<meta name="twitter:card" content="summary"><meta name="description" content="' + esc(desc) + '">'
    // one way on to the library, not two: the script, and the refresh only where scripts do not run (two navigations at once
    // could open the Android app twice from one tap)
    + '<noscript><meta http-equiv="refresh" content="0;url=' + esc(to) + '"></noscript><link rel="canonical" href="' + esc(to) + '">'
    + '</head><body style="font-family:system-ui,sans-serif;padding:24px"><p>' + esc(desc) + '</p><p><a href="' + esc(to) + '">'
    + esc(title) + '</a></p><script>location.replace(' + JSON.stringify(to) + ')</script></body></html>';
}

export default {
  async fetch(req, env, ctx){
    const u = new URL(req.url);
    let m = /^\/([a-z0-9-]+)\/([vsp])([0-9]{1,7})\/?$/.exec(u.pathname), wid, kind, n;
    if (m){ wid = m[1]; kind = m[2]; n = +m[3]; }
    else if ((m = /^\/w([0-9]{1,5})\/?$/.exec(u.pathname))){   // a work (Share <work> in About this work): its place in links.json "w"
      try { wid = (await lib(env, ctx, 'links')).w[+m[1] - 1]; kind = 'w'; } catch (e) {}
    }
    else if ((m = /^\/(p?)([0-9]{1,7})\/?$/.exec(u.pathname))){   // a library-wide number: its place across the works' runs
      kind = m[1] ? 'p' : 'v'; let g = +m[2];
      try { for (const [w, lo, hi] of (await lib(env, ctx, 'links'))[kind]){ if (g <= hi - lo + 1){ wid = w; n = lo + g - 1; break; } g -= hi - lo + 1; } } catch (e) {}
    }
    if (!wid) return Response.redirect(env.SITE + '/', 302);
    const to = env.SITE + '/?w=' + encodeURIComponent(wid) + (kind === 'w' ? '' : '&l=' + kind + n) + '&utm_source=share';
    let title = 'Scriptures', desc = '';
    try {
      const idx = await lib(env, ctx, 'index'), w = findWork(idx, wid);
      if (!w) return Response.redirect(env.SITE + '/', 302);
      const name = (w.title && (w.title.en || w.title.hi)) || wid; title = name;
      const L = await lib(env, ctx, w.path + '/links/index');
      if (kind === 'w'){ const it = w.intro && (w.intro.en || w.intro.hi); desc = (Array.isArray(it) ? it[0] : it) || ''; }   // the work: its introduction's first lines
      else if (L && kind === 'v'){
        const C = await lib(env, ctx, w.path + '/links/' + Math.floor((n - 1) / L.chunk)), e = C && C[n];
        if (e){ title = name + ' · ' + e[1]; desc = e[3] || e[2]; }   // the meaning: the message itself carries the verse
      }
      else if (L && kind === 's' && L.s[n]){ const e = L.s[n]; title = name + ' · ' + e[2] + ' · ' + e[3]; }
      else if (L && kind === 'p' && L.p[n]){ title = name + ' · ' + L.p[n][1]; desc = '▶ Play ' + L.p[n][1]; }
      if (!desc) desc = (w.desc && (w.desc.en || w.desc.hi)) || name;
    } catch (e) {}
    return new Response(page(env, {title, desc, to}), {headers: {'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=300'}});
  }
};
