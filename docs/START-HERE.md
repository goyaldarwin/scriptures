# Start here

This repository holds everything about the scriptures library: the website, the data, every script that makes the data, and the rules. A new session can continue from it alone.

## Prompt to paste in a new session

> Clone github.com/goyaldarwin/scriptures and read `CLAUDE.md`, `docs/START-HERE.md`, `docs/GLOSSARY.md` and `docs/PLAYBOOK.md`, then what the playbook's table "What to read for a task" names for this task. The task: **[the task]**. Follow the playbook. Each work's source of truth is the source I gave for it (see its README). Test at phone size (390×844) with screenshots. Commit and push when done, and tell me in plain words what changed.

## The dictionary's sessions
Twenty-five scheduled sessions write the one Sanskrit dictionary and then the marks, each on its own slot (`docs/HOW-TO.md`, "Run the dictionary's sessions"). Each slot's task starts a session every hour, so that a slot whose session ended waits under an hour; one that finds its slot held stops at once. Each runs this prompt, with its slot in place of KK:

> Work in goyaldarwin/scriptures, with goyaldarwin/scriptures-data. Read CLAUDE.md and what it names, then in full: docs/playbook/5-word-meanings.md, docs/MEANINGS.md ("Word meanings"), docs/LIBRARY.md §5, tools/meanings/style.md §4–§6 and §11, and in docs/HOW-TO.md "Write the one Sanskrit dictionary", "Run the dictionary's sessions" and "Mark which meaning a word has in each verse", with the briefs they name. You are the session of slot KK: follow "Run the dictionary's sessions" step by step. Do not wait for the owner: decide open points from the rules, the finished work and the records, write the reason, carry on. The owner has given his permission to merge and publish once all checks pass. Accuracy, depth and consistency come above speed and usage: every word from the verses where it stands, never from memory; checked in Monier-Williams and Apte and the witnesses; in the context and philosophy of the scriptures and of the work. One agent writes and another reads each word blind; up to twenty agents side by side.

## The documents: each detail has one owner

A detail is written in the document that owns it, and everywhere else is a pointer to it. Where two disagree, the owner is right, and the other is corrected to a pointer.

| To know | Owner |
|---|---|
| what must never be broken, in brief | `CLAUDE.md` |
| what a word means in this project | `docs/GLOSSARY.md` |
| which document owns what, the two repositories, what waits for the owner | this page |
| which rules a task needs; the principles; how to work with the owner | `docs/PLAYBOOK.md` |
| a decision of the owner, and its reason | its section in `docs/playbook/` (§1 in `docs/PLAYBOOK.md`) |
| what each text under a verse is for, its rules, how a round is run, which brief does each step | `docs/MEANINGS.md` |
| what a word means, in every work | its language's one dictionary, `tools/glossary/<lang>.json` (the marks of each work's verses say which meaning a verse has) |
| how our meanings are worded, language by language | `tools/meanings/style.md` |
| what one reader or writer does, step by step | its brief in `tools/meanings/briefs/` |
| which commands to run, in what order | `docs/HOW-TO.md` |
| the data format, field by field | `docs/LIBRARY.md` (`library/`), `tools/works/README.md` (a work's folder), `tools/settings/schema.json` (settings) |
| a work's sources, their rights, its files and structure | `tools/works/<work>/README.md` |
| every choice made in a work's text or meaning | `tools/works/<work>/reconciliation.md` |
| how a recording was timed, and how well | its `alignment.md`; the method itself: `tools/audio/METHOD.md`; the commands: `tools/audio/README.md` |
| what every work has, side by side | `docs/WORKS.md`, written by the build, never edited |
| what every work still lacks, with the counts | `docs/PENDING.md`, written by the build, never edited |
| what to build or write next, and in what order | `docs/ROADMAP.md` |
| lines and words still to settle; past audits | `docs/reviews/` |
| every script, and what it does | `tools/README.md`, its list written by the build from the scripts |
| how long the checks take | `tools/site/README.md` |
| the store apps; the group paath relay; the shared links' preview | `docs/APPS.md`; `tools/group/README.md`; `tools/share/README.md` |
| a full audit, run from one prompt | `docs/SWEEP.md` |

## Two repositories, one hierarchy

| Repository | Visibility | What it holds |
|---|---|---|
| `goyaldarwin/scriptures` (this one) | public | the website, the library data made from the sources (text, meanings, word meanings, verse times), every script and intermediate file (except the Sukhmani Sahib's Punjabi meaning records, whose batches quote copyrighted commentaries: they are in `scriptures-data` under `sikhism/gurbani/guru-arjan-dev/sukhmani-sahib/meaning-records/`), the docs |
| `goyaldarwin/scriptures-data` | **private, always** | the raw sources that are not ours to publish: books, printouts, screenshots, recordings, reference dictionaries, each with a `<file>.meta.json` (see its README); `meaning-records/` under a work (our meaning batches that quote copyrighted commentaries); `experiments/` (alignment experiments) |

Both use the same address for a work, the shelf path the reader sees: `hinduism/itihasa/ramayan/ramcharitmanas` is `library/hinduism/itihasa/ramayan/ramcharitmanas/` here and `hinduism/itihasa/ramayan/ramcharitmanas/` there. Under a work, the private repo groups files as `<kind>/<source-id>/<file>` (`books/gitapress/hindi.pdf`, `audio/kamlesh-upadhyay/…`); the source id is the one used here for the meaning or audio source made from it. Reference books shared by all works are under `reference/<lang>/…` there.

## How the pieces fit

```
the owner's sources (scriptures-data) ─ tools/works/<work>/ (source/ scripts → text.txt, meanings/) ─ tools/works/export.py ─► library/<path>/work.json, meanings/, glossary
recordings ─ transcription ─► tools/works/<work>/audio/<source>/transcripts ─ tools/audio/make_timings.py ─► library/<path>/audio/<source>.json
library/ ─ tools/site/build.py (checks everything first) ─► index.html, app/, sw.js, manifest.json  +  dist/ (offline file)
```

- The verse and its number are the core of each work. Meanings (Hindi, English, Punjabi), commentaries (off until the reader turns them on) and recordings are selectable sources, footnotes coming with their meaning; word meanings are one dictionary per language (`tools/glossary/<lang>.json`), each verse looked up in its own language.
- The app is the same for every work: the library, the work's home (parts, plans, ▶), and a continuous reader. Bookmarks, notes, progress and hands-free playing are built in; readers' data stays on their phone.
- The working rules (branches, tests, merging, the environment) are in `docs/PLAYBOOK.md` §10.

## For a session to settle (PLAYBOOK §2: decide, never leave doubts for the owner)
- `docs/reviews/word-marks-lines.md`: lines whose two languages take a word differently, or leave it out, found while marking the words.
- `docs/reviews/shiva-purana-lines.md`: points the readers of the whole Śiva Purāṇa left open.
- A new work's or kāṇḍa's doubts go to `docs/reviews/` and are settled before its pull request is merged.

## Waiting for the owner
- **Twelve lines of Gurbani that teachers read in more than one way** (the doc "Gurbani: twelve lines for you to choose", https://claude.ai/artifact/A9cfC9c7m5eoWGNESHDg2b: each line, both readings, who gives each, and his thoughts under it; read it again before acting). He has answered three, not yet applied: Ang 1350 (ਜੋਤਿ ਸਰੂਪ ਅਨਾਹਤ ਲਾਗੀ) stays; Ang 1091 (ਕਉਣੁ ਰਹਸੀ ਨਾਨਕਾ) becomes "who will remain", its second half reworked and shown to him first; Ang 1332 (ਗੁਰਮੁਖਿ ਵਿਰਲਾ ਕੋਈ ਬੂਝੈ) becomes the other reading. The other nine wait.
- **Where and how the app shows a shabad's summary** (`docs/MEANINGS.md`, "The summary").
- **The second look's records:** the branch `second-look` of `scriptures-data`, to merge on his word.
- **Draft recordings and starts to hear:** `docs/PENDING.md`, each with its reason.
- Private copies that would complete `scriptures-data` (nothing depends on them; only the owner has them, from earlier chats): the Gaṅgā āratī screenshot, the jansatta.com printout of Śrī Rāmacandra Kṛpālu, the Māṇḍūkya's sanskritdocuments.org and freepressjournal.in printouts.
