# The shared links' preview service

A reader shares a verse from its ⋮ menu, or a part by a long press on its row (`docs/PLAYBOOK.md` §6, "A shared link"). The link
names it by its **link number**, never by its verse id: ids are ours to change, and a link sent on a phone lives for ever
(`tools/works/links.py`; `docs/LIBRARY.md` §6).

- `worker.js`: a Cloudflare Worker at `https://<its address>/<number>` or `/p<number>` (the library-wide numbers, `library/links.json`), `/w<number>` (a work: Share <work> in About this work), and `/<work>/<v|s|p><number>` (a work's own, as links first went out). A chat app that fetches the link for
  its preview gets a small page whose card shows the verse's place and our English meaning (the message itself carries the verse) (`Sri Guru Granth Sahib · Raag
  Bilaval · Shabad 795.1`), or the section or the part. A person who taps it is sent on to
  `<site>/?w=<work>&l=<v|s|p><number>&utm_source=share`, where the app opens the verse lit, the section at its first
  verse, or the part with "▶ Play <part>". It reads only the library's public files (`library/index.json`,
  `<work>/links/index.json`, `<work>/links/<k>.json`), cached for an hour. A path it does not know goes to the library.
- `wrangler.toml`: its name (`scriptures-share`) and the site it serves (`SITE`).
- `.github/workflows/share.yml` deploys it with the owner's Cloudflare secrets (`CLOUDFLARE_API_TOKEN`,
  `CLOUDFLARE_ACCOUNT_ID`, the same as the group paath relay's), by hand and whenever this folder changes on main.

**Turning it on.** After the first deploy, in the Cloudflare dashboard: Workers › `scriptures-share` › Settings ›
Domains & Routes › Add › Custom domain › `s.craadle.org`. Then set `apps/app.json` → `share` to `https://s.craadle.org`;
the next build writes it into the app. While `share` is empty, a shared link is the site's own `?w=&l=` link (it opens
the same place; its preview is the site's own card).

It runs on Cloudflare's Workers Free plan: one request per link opened or previewed (100,000 a day free).

Opening a link straight in the Android app (not the browser) needs the domain in the app's Digital Asset Links and an app
update; until then a link opens in the browser, with "Get the app" on Android.
