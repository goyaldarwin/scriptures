# शास्त्र · Scriptures

A personal, ad-free library for studying scriptures. Each work has the same reading experience: verses with their meanings from selectable sources, word-by-word meanings, natural divisions, reading plans, bookmarks and notes, and hands-free recitation with audio from YouTube.

**Website:** https://scriptures.craadle.org/

The shelves: Vedas (Samhitas, Aranyakas and Upanishads under their Veda), Itihasa (Ramayan, Mahabharat), Puranas, Stotras, Namavali, Chalisa, Aarti and Gurbani. Every work, with its structure, verse types, meanings and recordings, is listed in `docs/WORKS.md`, which the build writes from the library.

## What's where

```
index.html, sw.js, manifest.json    the website (GitHub Pages serves the repository root)   [generated]
app/                                 website code, styles, fonts, icons                      [generated]
privacy.html, CNAME, .well-known/    privacy policy, the site's domain, Android app links     [generated]
library/                             the scriptures, as data (docs/LIBRARY.md)
  index.json                           the shelf: tradition / genre / group… / work
  apps.json                            which shelves each store app shows
  glossary/                            word meanings, one dictionary per language (sa, awa, hi, mr, bra, pa) + languages.json
  <tradition>/<genre>/<group…>/<work>/ one folder per work, e.g. hinduism/itihasa/ramayan/ramcharitmanas/:
    work.json                          verses and numbers, parts, topics, plans
    meanings/<source>.json             one file per meaning source (hi-gitapress, en-scriptures, …)
    audio/<source>.json                one file per reciter: YouTube video ids + verse times   [generated]
    glossary.json                      optional: this work's own word senses
apps/                                the Android app (docs/APPS.md)
docs/
  START-HERE.md                      resume the project in a new session: which document owns what, the two repositories
  GLOSSARY.md                        one word for one thing
  PLAYBOOK.md                        the principles, and which rules a task needs
  playbook/                          the owner's preferences and rules, a file a section
  MEANINGS.md                        what we write under a verse: rules, process and briefs
  HOW-TO.md                          add a work, a meaning source or a reciter; fix text; change the app
  LIBRARY.md                         the data format and its rules
  WORKS.md, PENDING.md               every work side by side, and what each still lacks      [generated]
  ROADMAP.md                         what to build next
  APPS.md                            the store apps
  store/                             store listings
  reviews/                           readings a session still has to settle, and the audits
tools/                               everything that makes the data and the website (tools/README.md)
  site/  audio/  meanings/  store/  fonts/  works/<work id>/
dist/                                single-file builds (not committed)                       [generated]
```

## Raw sources

Books, printouts, screenshots and recordings live in the private repository `goyaldarwin/scriptures-data`, at the same path as each work (see `docs/START-HERE.md`).

## Sources and permissions

What we made here is © 16493041 Canada Inc. (Craadle), all rights reserved (`LICENSE`); each source keeps its own terms.

- **Each work's sources, their rights and whether permission was asked** are in its own page, `tools/works/<work>/README.md`.
- **Ours:** meanings marked "Scriptures" (`hi-scriptures`, `en-scriptures`, `pa-scriptures`) and the word meanings are written for this library from the verse and its words (`tools/meanings/style.md`), and checked so that no sentence is copied from a published translation; where a word meaning is a source's own gloss, the work's page says so.
- **Credit the licence asks for:** the text of Sri Guru Granth Sahib and the banis taken from it, and the typing of the Faridkot Teeka, come from the Shabad OS database (https://github.com/shabados/database), © Shabad OS, under Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0); the files made from it here are shared under the same licence (`tools/works/guru-granth-sahib/README.md`).
- **No audio is stored here:** it plays from published YouTube recordings.
