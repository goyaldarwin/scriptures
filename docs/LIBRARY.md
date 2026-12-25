# The library: format reference

Step-by-step procedures are in `docs/HOW-TO.md`. This page defines the files the website reads. A work's files are made from its folder, `tools/works/<work id>/`, whose format is in `tools/works/README.md`; only the shelf (`index.json`), `removed.json`, `apps.json` and the dictionaries (`glossary/`) are edited here.

All scriptures live under `library/` as JSON. The website reads only these files, so a new work needs no change to the app code if it follows this format. Every visible label carries both languages: `{"hi": "…", "en": "…"}`.

## 1. The shelf: `library/index.json` — a REST-like hierarchy

Every work has an address, read from the general to the specific like a REST path:

```
<tradition> / <genre> / <group> [/ <group> …] / <work>
```

| Level | What it is | Ids in use or planned |
|---|---|---|
| tradition | the faith; in the paths and folders only, never shown in the app | `hinduism` (हिन्दू धर्म), `sikhism` (सिख धर्म); later `jain`, `bauddh` … |
| genre | the kind of text, as a reader looks for it | Hindu: `veda`, `itihasa`, `purana`, `stotra`, `namavali` (the names of the gods: sahasranāmas, aṣṭottaras), `chalisa`, `aarti` · Sikh: `gurbani` … |
| group(s) | whatever groups works naturally inside that genre (one or more levels) | `itihasa`: the epic (`ramayan`, `mahabharat`) · `purana`: `mahapurana` · `stotra`: the author (`budha-kaushik`, `shankaracharya`, `valmiki`, `vyasa`) · `namavali`, `aarti`, `chalisa`: the deity or saint (`rama`, `hanuman`, `vishnu`, `shiva`, `ganga`, `shirdi-sai`) · `veda`: the Veda, its śākhā where there are two (`yajurveda/krishna-yajurveda`, `yajurveda/shukla-yajurveda`), then the division `samhita` / `brahmana` / `aranyaka` / `upanishad` · `gurbani`: the Guru (`guru-nanak-dev`, `guru-amar-das`, `guru-arjan-dev`); a bani of several Gurus (`kirtan-sohila`) and the Granth have none (`docs/PLAYBOOK.md` §6) |
| work | the text you open | `ramcharitmanas`, `ramraksha`, `dhoop-aarti`, `katha-upanishad`, `sukhmani-sahib` |

Examples:

```
hinduism/itihasa/ramayan/ramcharitmanas
hinduism/stotra/budha-kaushik/ramraksha
hinduism/aarti/shirdi-sai/dhoop-aarti
hinduism/veda/yajurveda/krishna-yajurveda/samhita/shri-rudram
hinduism/veda/yajurveda/shukla-yajurveda/upanishad/isha-upanishad
hinduism/veda/atharvaveda/upanishad/mandukya-upanishad
sikhism/gurbani/guru-arjan-dev/sukhmani-sahib
hinduism/veda/samaveda/upanishad/kena-upanishad
sikhism/gurbani/guru-nanak-dev/japji-sahib
```

Rules (`tools/site/build.py` checks them):
- **The path is the chain of ids.** A work's `path` must be exactly the ids of the shelves above it, followed by its own id, and the files live in `library/<path>/`. How the library page and a shelf's page show them: `docs/PLAYBOOK.md` §6.
- **The app shows no tradition.** Its top shelves are the genres of every tradition, and genres (and groups inside them) with the same id are one shelf. A genre may name another tradition's genre in `shelf`: its groups are then shown on that shelf (none does: Gurbani is a shelf of its own, the owner's choice). Only a genre has `shelf`, and it must name a genre without one (`build.py` checks).
- **At least three levels** (tradition / genre / work). Add a group level when the genre will hold works of more than one author or deity, which is almost always.
- **Every name on the shelf is in Hindi, English and Punjabi**: `title`, `by` and `desc` of every shelf and work have `hi`, `en` and `pa` (Gurmukhi, no Devanagari), and in Gurbani `edition` and `intro` too, paragraph by paragraph; the app speaks all three (`docs/PLAYBOOK.md` §7).
- **Ids** are lowercase ASCII with hyphens, in common romanised spelling without diacritics (`ramraksha`, `shirdi-sai`, `hanuman-chalisa`). Hindi titles are in proper Devanagari, English ones in plain spelling without marks (`docs/PLAYBOOK.md` §6).
- **Before adding a level, reuse an existing one.** Look at `index.json` first: a new hymn of Ādi Śaṅkara goes under `hinduism/stotra/shankaracharya/`, its author's shelf, not a new `adi-shankara/`. A new genre or tradition is a deliberate decision; say so in the pull request.
- **Every shelf has a bilingual `title`**, plus an optional `desc` (one line, shown under it).

The work node itself:
```json
{"id": "ramcharitmanas", "work": "manas", "path": "hinduism/itihasa/ramayan/ramcharitmanas",
 "title": {…}, "by": {…}, "edition": {…}, "desc": {…}, "salute": "॥ जय श्रीराम ॥"}
```
- `work` is the work's **permanent id**. Readers' bookmarks, notes, progress and choices are stored under it, so it never changes, even if the work moves on the shelf. It must be unique across the library. For a new work, use the same value as its shelf `id` unless that is already taken. The tools folder is `tools/works/<work id>/`.
- `by`, `edition` (optional, bilingual): shown in the library and searched.
- `intro` (optional): the readers' introduction, `{"hi": [paragraphs], "en": [paragraphs]}`: what the work is, who composed it and when, what it contains, why it is recited. Written from the work's sources (each fact traceable to one named in the work's `README.md`), never from memory. The first two lines of its first paragraph show under the title on the work's page; the whole of it in About this work ("About this work ›" there, the open book at the end of the work's row in the library); without it the sheet shows `desc`. On the work's page the sheet then lists language, length, listening time with reciter, and `edition`.
- `salute` (optional): the salutation on the opening screen while the work loads. Without it the app shows ॥ ॐ श्री परमात्मने नमः ॥.
- Moving a work to another shelf is safe: change `path`, move the folder, and nothing readers saved is lost.

**The private sources** (books, printouts, recordings) of a work are in `goyaldarwin/scriptures-data` at the same `<path>`, under `<kind>/<source-id>/`, with metadata per file.

## 2. A work: `library/<path>/work.json`

| Field | Meaning |
|---|---|
| `id` | same as `work` in the shelf |
| `lang` | the language most of its verses are in (a code from `glossary/languages.json`, e.g. `awa`). In `tools/works/<work>/work.json` a setting its shelf already says is left out (`lang` on the Chalisa, Veda, Stotra, Namavali and Gurbani shelves, `types` on the Aarti shelf: `tools/settings/README.md`); the library's `work.json` has every setting, in the schema's order |
| `title`, `by`, `edition`, `closing` | bilingual labels. `edition` names the edition or source (found by the library search; not shown under the title) |
| `named` | optional, `true`: an āratī known by a name of its own (the Dhūpa Āratī); without it an āratī's Hindi title must be how its first verse begins (`docs/PLAYBOOK.md` §6) |
| `from` | optional, bilingual: the parent text or context, shown under the title after the author (`by · from`), e.g. the Sundarakāṇḍa's “Śrī Rāmacaritamānasa”, the Sukhmani Sahib's “Sri Guru Granth Sahib, Ang 262–296”. Never a publisher. |
| `partitions` | every way the work is cut into parts (`docs/GLOSSARY.md`), a list: each has `id`, `kind` (`book`, `plan` or `grouping`), `covers` (`all` of the verses, or `some`), `order` (`book`: the book's own order, or `regrouped`) and its `name`. The first is the book's own (`id` `k`, `kind` `book`), which every verse points into by its `p`; reading plans and groupings follow it. A partition with a single part is not shown. |
| a `book` partition | `{"id":"k","kind":"book","covers":"all","order":"book","name": {"hi":"काण्ड","en":"Kāṇḍa"}, "list": [{"hi":…,"en":…}, …]}`. A part's optional `no` is the mark beside it in the work's list of parts where its place is not its number (the Śrīmad Bhāgavata: the Māhātmya ॐ, then Skandh 1 … 12 marked 1 … 12); without it a part is marked by its place. |
| `load` | optional: `"parts"` for a big work (the Vālmīki Rāmāyaṇa): its meanings (§3) and its own word senses (§5) are one file per part, and the app fetches a part only when a verse of it is shown or used, keeping it in memory and, through the service worker, on the phone. Search reads the verses at once and fetches every part's meanings, one part at a time. The verses (`work.json`) stay one file. Without it, a work loads whole. |
| `sections` | optional: a label for each section id, `{"bala.1": {"hi": "सर्ग १", "en": "Sarga 1"}}`, shown in the reader's footer, the section picker (which lists the sections when the part has no topics), the work's home and a verse's place (“Sarga 1 · Śloka 5”). A range of sections whose labels differ only in their last number is written once (“Sarga 1–3”); the numbers show as 1 2 3 (`docs/PLAYBOOK.md` §7). Without it, a section is called by a number only where `cite.sec` names a numbered section (“Doha 106”, “Sarga 15”); every other section is labelled by its verses (“Shloka 1–5”). |
| `items` | every verse, in reading order (below) |
| `topics` | the topics, each a blue title that starts at a verse: `[{"id": <first item id>, "hi": …, "en": …, "pa": …}]` ("pa": Gurbani's, the line in Gurmukhi; text.txt `@topic hi \| en \| pa`) |
| a `plan` partition | a reading plan: `{"id":"M","kind":"plan","covers":"all","order":"book","name":…,"long":…,"unit":…,"before":["vidhi"],"after":["aarti"],"n":30,"end":[<last item id of each day>]}`. `before` / `after` (optional; the pūrvāṅga and uttarāṅga) name pages listed before the first day and after the last: `vidhi` (the procedure in `vidhi.hi/en`), `aarti` (`vidhi.aarti`) and `visarjan` (`vidhi.visarjan`: `{title, when, verses: [{v: [lines], hi, en}]}`, recited at the end of a pārāyaṇa). Each page is titled by the work: `vidhi.titles` → `{"vidhi": {hi, en}, "aarti": {hi, en}}` (the visarjana by its own `title`). A page that is also a work of its own, with its meanings and recording, opens that work instead: `vidhi.open` → `{"aarti": "ramayan-aarti"}` (the page's own data stays, for phones on an older release). `build.py` refuses a page the work lacks or a page without a title. |
| a `grouping` partition | another classification of the work beside its own parts, a button on the work's page after the book's parts and the plans (`tools/site/library.py` checks them). `{"id": "writer", "name": {hi, en, pa}, "groups": [{hi, en, pa, "list": [{"id", hi, en, pa, "mahala"?, "items": [verse ids, in reading order]}]}]}`: named groups of verses (Sri Guru Granth Sahib's writers, under the groups Gurus, Bhagats, Bhatts, Others); a group's page lists them, and one opens a reading of only its verses, in the work's order, with search narrowed to them. `{"id": "ang", "name": {hi, en, pa}, "at": [verse ids], "line": [line indexes]}`: numbered pages (its 1,430 Angs), each the verse its first line is in and, in `line`, which line of that verse it is (0: the verse's first; most Angs begin inside a verse begun on the page before); the page lists them by the hundred, and one opens in its part at that line. In the reader, the footer names the page of the line at the top of the screen. A bare number in the work's search finds the page of that number when the view's name is the work's `cite.sec` (Ang 14). An id is lowercase letters, never `k` nor a plan's id; no verse is in two groups. |
| `topicWord` | optional, for a story work only (the owner: the Puranas, the Mānas, the Sundarakāṇḍa, the Vālmīki Rāmāyaṇa, the Mahābhārata): what it calls its topics (`{"hi": "प्रसंग", "en": "Prasang"}`). A part's line on the work's page adds how many it holds where they gather several sections ("361 dohas · 59 prasangs"); where each sarga or adhyay is its own prasang the line says it once ("77 sargas"). |
| `cite` | optional: how the work cites a verse, the one rule for every number the app shows or finds (`tools/text/cite.py`; `docs/PLAYBOOK.md` §3): `by` the levels joined with "." (`part` the part's key, `sec` the number its section id ends with, `n` the verse's own; default `["n"]`), `types` other levels for a type (the Mānas's dohā: `["n"]`), `sec` the name of a numbered section (`{"hi": "दोहा", "en": "Doha"}`; without it a section is never called by its number), `word` a shorter word the player uses for a type (`{"cau": {"hi": "पद", "en": "Verse"}}`), `mark` what the number printed at a verse's end counts (`"n"`, or `"sec"`: the Śrī Rudram prints the anuvāka's; or `"none"`: Sri Guru Granth Sahib, whose ॥੪॥੧॥੩੪॥ counts a shabad's stanzas, its group and its raag, cited instead by Ang), `repeat` verses the book itself numbers again. Copied from the work's manifest. |
| `types` | optional: the work's own verse types, `{"viniyoga": {"name": {hi,en}, "short": {hi,en}}}`. `name` is the full label (headers, search, ranges), `short` the tag at the left of the verse's first line. They add to or replace the built-in Mānas types (`cau`, `do`, `so`, `cha`, `shloka`) while the work is open. |
| `pa` in names | a Gurbani work's names (`title`, `by`, `edition`, `from`, a partition's `name` and `list[]`, `sections`, `types` names and shorts, `cite.sec`, `topics`, its recordings' titles) carry `"pa"` beside `hi` and `en`: its Punjabi name in Gurmukhi, shown when the page is in Punjabi (ਪੰ). The titles of our own sources get theirs from `export.py`. The Granth's parts: the Shabad OS database's section names (the Granth's own spelling) |
| `renamed`, `split` | optional: `renamed` maps an old item id to its new one. In the Mānas, the 16 joint caupāīs Gita Press prints as one (`bal.6.cau3-5`) are one item per caupāī (`bal.6.cau3`, `cau4`, `cau5`), and each old id maps to the first part. The app moves readers' notes, bookmarks, timing marks and place on an old id to the new one (a meaning correction goes to the last part, where the joint Gita Press meaning is); `make_timings.py` reads old ids in its caches the same way. `split`: `[position, items added]` pairs, used to move a place saved as a position only (no id). |
| `removed` | optional: ids of verses taken out on purpose (the Kaṭha's closing śānti `shanti.2`); an id is never used again. `tools/site/history_check.py` fails when a verse id of the previous version is gone and is neither here nor in `renamed`; a work gone from the shelf must be in `library/removed.json` → `works`, and a partition gone from a work (a reading plan, a grouping) in its `partitions`. |
| `prepended` | optional: the number of opening verses that a place saved as a position only (no id) does not count. The app moves such a place forward by this many, once (`fixLast` in `tools/site/app.js`). The Sundarakāṇḍa has `5` (its opening prayers). Places, bookmarks, notes and audio times kept by id never need this. |
| `vidhi`, `vg` | optional: recitation procedure (pārāyaṇa vidhi) and its word meanings |
| `words` | optional, `"partial"`: not every word of the work's verses has a word meaning yet (the owner's choice for a big work published before its word meanings are written); the build skips the every-word check for it, and a tapped word without one says its meaning is not added yet |
| `glossary` | **generated**: `true` when the work has its own `glossary.json` (§5) |
| `senses` | **generated**: `true` when the work has marks of which meaning a word has in a verse, `senses.json` (§5) |
| `sources` | **generated by `tools/site/build.py`**, never edited: the meaning, commentary and audio sources found in the work's `meanings/`, `commentary/` and `audio/` folders, `{"hi":[…], "en":[…], "au":[…]}`, plus a list for any other meaning language the work has (`"pa"`) and `"cm"` when the work has a commentary (each entry with its `lang`). A source with footnotes is marked `"footnotes": true`. |

An item: `{"id": "bal.86.cau4", "p": 0, "s": "86", "y": "cau", "n": "4", "c": "86.4", "v": [verse lines, in the work's script], "t": [transliteration lines]}`
- `l` (only when it differs from the work's `lang`): the verse's language. In the Mānas, `sa` marks the ślokas and the Sanskrit stutis; every other verse is `awa`.
- `p`: index into the book partition's `list` (`partitions[0].list`). `s`: the section (the book's own division, e.g. the dohā number the item belongs to). `y`: type (`shloka`, `cau`, `do`, `so`, `cha`, or one of the work's `types`). A section named in `sections` shows that label; otherwise a numeric `s` is shown by `cite.sec` (“Doha N” in the Mānas) and any other (e.g. `sh4`) is labelled by its verses. `n`: the verse's number at its own level, as the book prints it (where a verse ends with a number, `n` is that number: the Kaṭha's 1.1.1 ends ॥१॥, so its `n` is 1). `c` (**generated** by `tools/works/export.py` from `cite`): its citation, "86.4", "1.1.1", "11.17", "3क", or "" for a verse without a number; the app shows and finds verses only by it. A verse taken from another work keeps that work's `c`.
- `vt` (optional): the verse's title, the name this one verse is known by (a shabad's first line), `{"hi": …, "en": …, "pa": …}`; text.txt `@title hi | en | pa` before the verse. The reader shows it as the same blue title a topic has, and lists it with the topics.
- `tl` (optional): the verse's title lines, as indexes into `v`: the lines that name its raag, writer or form, where the work's source marks them (`tools/works/<work>/title-lines.json`). For the reader they are lines like any other; the aligner reads `tl` so that a title line is never guessed from its words.
- `v` (the verse) and its number are the core of the work. Meanings are never stored here.
- `v` and `t` are written by the standard (`docs/PLAYBOOK.md` §3, `tools/text/standard.py`): `t` is the ISO 15919 transliteration of `v` (Devanagari and Gurmukhi).

## 3. A meaning source: `library/<path>/meanings/<id>.json`

```json
{"id": "hi-gitapress", "lang": "hi", "order": 1,
 "title": {"hi": "गीताप्रेस — हिंदी भावार्थ (हनुमानप्रसाद पोद्दार)", "en": "Gita Press — Hindi meaning (Hanuman Prasad Poddar)"},
 "m": {"bal.0.shloka1": ["meaning text", ["footnote", "…"]]}}
```
- `id` = the file name. Name it `<lang>-<publisher or translator>`, lowercase with hyphens, e.g. `en-gitapress`, `hi-swami-ramsukhdas`.
- `lang` is a meaning language: one with a `meaning` block in `glossary/languages.json` (`hi`, `en` and `pa`; §5). Adding a meaning language is one entry there; the app needs no change. A work with a third meaning language shows two of them in the reader's header (by default ਪੰ · En in an English app, ਪੰ · हिं in a Hindi one; the reader chooses the pair in ☰ › More settings › Sources › "Meanings in the bar").
- `order` (optional): the lowest is the default for new readers. Without it, sources sort by id.
- `p` (optional): the meaning **line by line**, `{item id: [one piece per verse line]}`. The reader shows each piece under its line. A piece is `""` where a line has no meaning of its own (a line such as ਸਲੋਕੁ ॥), and at least one piece is not empty. The list has exactly as many pieces as the verse has lines, and the item also has its whole meaning in `m` (used for search, copy and a reader's own correction). A source without `p` is shown whole after the verse. `tools/site/library.py` checks it.
- `m` maps item ids to `[meaning, footnotes]`. The footnotes list is optional. A source may cover only some verses. A verse the reader's chosen source doesn't cover is filled in from the work's other sources of the same language, in `order`, with a small tag naming that source.

**Footnotes** belong to their source: they come with the meaning (or commentary) they are attached to, and the reader shows them unless ☰ › More settings › Footnotes is off (a switch shown only for a work with a source marked `"footnotes": true`).

**A commentary: `library/<path>/commentary/<id>.json`**, in the same format as a meaning source (`id`, `lang`, `order`, `title`, `m` {item id: [commentary, footnotes]}, by part as below). A commentary explains a verse (a guru's or ācārya's ṭīkā, a bhāṣya) where a meaning translates it; a work may have any number, in any language of `glossary/languages.json` (a Sanskrit ṭīkā is `sa`). The reader sees none until it is turned on in ☰ › More settings › Sources › Commentary (a switch each, in `order`, shown only for a work that has one); any number may be on. Sources with one name in several languages (`hi-scriptures`, `en-scriptures`) are one commentary: they carry the same title, have one switch, and show in the languages lit in the capsule. The commentaries turned on sit after the verse's meanings and footnotes, each under its name (with two or more, as rows that open and close), with its own footnotes (a commentary written line by line, with `p`, shows each line's piece as its own paragraph, and a line break inside a piece as one); it is not filled in from another commentary, and search covers the verses and meanings, not commentaries. Recitation mode hides it with the meanings.

**A work loaded by part** (`work.json` → `"load": "parts"`, §2): each source (a commentary too, under `commentary/`) is a header and one file per part, all written by the exporter.
```
meanings/hi-gitapress.json        {"id", "lang", "order", "title", "load": "parts", "m": {}}
meanings/hi-gitapress/0.json      {"id", "lang", "order", "title", "part": 0, "m": {…the verses of part 0…}, "p": {…}}
meanings/hi-gitapress/1.json      … one per part, every part (an empty "m" where the source has none there)
```
The header's empty `m` keeps a release of the app that does not know parts working (it shows the verses without meanings). `tools/site/library.py` checks that every part file is there, carries the header's fields and holds only its part's verses, and runs the checks above on the parts joined (`tools/jsonio.py` → `read_meanings` reads a source whole).

**Where meanings come from (the owner's rules; `docs/PLAYBOOK.md` §4):**
1. **A publisher's meaning is copied faithfully** from the source the owner gives (a book, a web page, a video's on-screen text). Fix only plain typos and broken text layers, and list the fixes in the work's `reconciliation.md`.
2. **Our own meanings** are written from the verse, never by rewording a translation (`tools/meanings/style.md`). They are separate sources named `<lang>-scriptures` (titled "भावार्थ — शास्त्र" / "Hindi meaning — Scriptures", and the matching English and Punjabi titles), so readers can tell them apart.
3. Name every other source after its publisher, translator or channel, titled "<who> — <language> meaning" / "<who> — <भाषा> अर्थ" with the language's name from `glossary/languages.json` ("Gita Press — English meaning", "गीताप्रेस — अंग्रेज़ी अर्थ"; Gita Press's Hindi may keep its own भावार्थ; a translator in brackets after it), never "translation" (`library.py` checks it), and record its edition and permission status in the work's `README.md`.

A **personal source** has the same `m` (and `p`) in one file the app opens itself (☰ › Bookmarks & notes › My file › Open),
never in the library: `{"kind": "scriptures-source", "work": "<work id>", "source": {"id": "<lang>-<id>", "lang": "pa",
"title": {"hi", "en", "pa"}, "cm": true?}, "m": {"<item id>": ["meaning, a \n for a line break", ["note", …]]}, "p"?: {…}}`.
It is made outside this repository (the owner's own copy of a source not ours to publish, in `scriptures-data`) and kept
on that phone only (`docs/PLAYBOOK.md` §6). A line break (`\n`) in a meaning shows as one.

## 4. An audio source: `library/<path>/audio/<id>.json`

```json
{"id": "kamlesh-upadhyay", "type": "youtube", "title": {"hi": "पं. कमलेश उपाध्याय “हरिपुरी”", "en": "Pt. Kamlesh Upadhyay “Haripuri”"},
 "tracks": [{"yt": "nieT_-RsShc", "dur": 9109.9, "first": "bal.0.shloka1", "last": "bal.55.do55"}],
 "at": {"bal.0.shloka1": [0, 42.12]}}
```
- `id` = the file name: the reciter's name, lowercase with hyphens.
- `title` is what readers see while it plays. The player never shows the YouTube video's own title; it shows the verse's place alone (`docs/PLAYBOOK.md` §6).
- `tracks` are YouTube videos in reading order. `at` maps each item to `[track index, start second]`. `dur` is the video's length; a track that is only a stretch of its video (one song of a jukebox, the āratī at the end of a longer recording) has `start` and `end`, the seconds where that stretch begins and ends (from `recordings.json`): the app plays the work from its first verse, stops at `end` (or goes on to the next track), and counts listening times and the progress bar within it; every verse's time lies inside it (`library.py`).
- `order` (optional): the lowest is the default recording. Without it, sources sort by id.
- This file is generated by `tools/audio/make_timings.py`. Do not edit it by hand. Its inputs live in `tools/works/<work>/audio/<id>/`: `source.json`, `recordings.json`, `transcripts/`, and optionally `confirmed.json`, `repair.json` and `repair.md`.
- `at` maps a verse id to `[track, start]` or `[track, start, end]` (seconds). The end is given only where something not in the text follows the verse (a refrain, kīrtan or music): confirmed, by hand, or MMS's where the next verse starts more than 1.5 s later (`tools/audio/make_timings.py`). The app uses it only to stop (playing one verse, or at the last verse of a reading): the light moves at a verse's start, never at an end (`docs/PLAYBOOK.md` §8).
- `lines` (a source timed line by line, kirtan: `source.json` `"alignment": "repeat-search"`): `{verse id: [[track, start, line, end], …]}`, every singing of every line of the verse that the alignment keeps (line = its index in the verse's `v`), sorted by track and start; a singing the owner confirmed carries a fifth element, `1` (from `confirmed-alignment-lines.json`, below: on that track MMS's singings of that line are left out), and a verse he set in a source not timed line by line has `lines` too, as does a tall verse of a source timed verse by verse once MMS's line times are kept for it (`"once": true` in the file: each line once, in order, inside its verse; `tools/audio/METHOD.md`, step 2); a line may appear many times (the rahao after every pada) and on several tracks (a chhant's stanzas, one recording each). The verse's `at` is its first singing. The app plays such a verse like any other (lit as a whole, no line marked), but the page follows its lines by these times instead of a guess by length, forward only: each line from its first singing after the line before, a line without a time placed by length between timed ones; at the end of a track, a verse sung on a later track too goes on there.
- `"status"` (`docs/GLOSSARY.md`, Status; set in the source's `tools/works/<work>/audio/<id>/source.json`, where `tools/settings/schema.json` → `recording` declares every setting of a recording and its values): `draft`, played only while ☰ › More settings › Audio timing is on; `review`, published for everyone, while every start not yet confirmed stays in `to_hear`; `published`; `confirmed`, the owner has confirmed its starts; `hidden`, kept in the library and offered to no reader (its file is made, the work's Sources do not list it). A recording with none is published.
- (in `source.json` only) `"unsung": [item ids]`: verses the recording does not sing; they get no time even where the transcript seems to match them (a refrain heard as a verse), so the light never sits on words not being sung. The work's `reconciliation.md` → "The recording" says how it was heard.
- (in `source.json` only) `"alignment": "none"` with `"alignment_reason": {"en": "<why>"}`: the owner confirms this recording himself and wants no MMS on it (`tools/audio/METHOD.md`); it is not listed as waiting for MMS (`docs/WORKS.md`, `docs/PENDING.md`).
- (in `source.json` only) `"pending": ["<what is left>", …]`: what the source leaves for the owner to decide, such as videos whose verse is unclear; `docs/PENDING.md` lists each.
- `to_hear` (starts only estimated, listed to hear), `filled` (starts only spread by text length, spread again around the owner's times), `confirmed` (verses with a time the owner confirmed: used exactly as given), `ordered` (verses placed again by the ordering stage around the owner's times; the app lists them to hear, unless `to_hear_only`: the list is a fixed sample, `source.json` → `to_hear_only`) and `before_ordering` (`{verse: start}`: the start each moved verse had before the rule — the app applies the rule from it, so what it shows is what the next send publishes). The rule itself is `tools/audio/ordering_forward_only.py`, the same as the app's `buildAudio`.
- More inputs: `confirmed.json` (`{video: {verse: seconds or [start, end]}}`) holds the times the owner confirmed in the app; they are used exactly as given and win over `repair.json` and the automatic timing. It is written by `tools/audio/apply_confirmed_times.py` from a "Timing:" GitHub issue (`.github/workflows/confirmed-times.yml`), never by hand.
- `confirmed-alignment-lines.json` (`{video: {verse: [[line, start, end or null], …]}}`) holds the lines of long verses the owner confirmed in the app (`docs/PLAYBOOK.md` §8), each a singing; written by `apply_confirmed_times.py` from the issue's `"lines"` (a verse's list replaces the one before, `[]` removes it), never by hand.
- `repair.json` = `{video id: {item id: seconds}}`: hand-checked starts for lines the speech recogniser missed. They win over the automatic match. Put the evidence for each fix (the transcript segment, or what is heard) in `repair.md`.

## 5. Word meanings: `tools/glossary/`, and what the app is given

Each language has one dictionary, because the same spelling can mean different things in different languages. For example, या is "who (fem.)" in Sanskrit but "this" in Awadhi, and परे is "in the other (world)" in Sanskrit but "fell" in Awadhi. A dictionary is the only place a word's meanings are written (`docs/playbook/5-word-meanings.md`).

```
tools/glossary/          the dictionaries: written by hand and by the passes, never published whole
  sa.json                Sanskrit
  awa.json               Awadhi
  mr.json Marathi · hi.json Hindi · bra.json Braj · pa.json Punjabi (Gurmukhi script; Gurbani)
  en.json                English: only the hard words of our English meanings
library/glossary/        what the app is given (made by tools/meanings/dictionary.py deliver, which build.py runs; never edited)
  languages.json         every language used by any verse (written by hand)
  <lang>.json            a meaning language (hi, en, pa) whole; any other, the entries the works not loaded by part reach
library/<path>/glossary/<part>.json   a work loaded by part: the entries its part's verses reach that library/glossary/ does not hold
```

A word reaches the entry the app would find for it: the word, the words that fold alike, and for a language with suffixes the stems they leave, in each language of its fallback chain; so a lookup in what the app is given equals a lookup in the whole dictionary (`dictionary.py`, whose top gives the reasons). A work's own list (`tools/works/<work>/glossary/<lang>.json`) that has not been folded in yet is given first in the work's file (`library/<path>/glossary.json`, or its part files), as the app looks there first.

`languages.json`:
```json
{"awa": {"name": {"hi": "अवधी", "en": "Awadhi"}, "script": "Deva", "fallback": ["sa"],
         "suffixes": ["हिं", "न्ह", "…"], "stems": ["", "ा", "ी", "ु"]},
 "pa":  {"name": {"hi": "पंजाबी (गुरमुखी)", "en": "Punjabi (Gurmukhi)"}, "script": "Guru", "fallback": [],
         "meaning": {"short": "ਪੰ", "name": {"hi": "पंजाबी", "en": "Punjabi", "pa": "ਪੰਜਾਬੀ"}, "order": 3}}}
```
The file lists every language of a verse, and every language a meaning is written in (`en` too, with script `Latn`).
- Codes are ISO 639: `sa`, `awa`, `hi`, `mr`, `pa`, `bra` … Script codes are ISO 15924: `Deva`, `Guru` …
- Scripts the site supports: Devanagari and Gurmukhi (fonts in `tools/fonts`, registered in `tools/site/build.py`; Gurmukhi digits ੦–੯ work like Devanagari ones). The audio matcher reads Gurmukhi by mapping it onto Devanagari (`tools/audio/placement_transcript_match.py` → `gur2dev`). A new script needs a font and a key mapping first.
- `fallback`: where to look next when a word isn't in this language's dictionary. Awadhi borrows Sanskrit words, so `awa` → `sa`. Sanskrit has no fallback, so a Sanskrit verse never shows an Awadhi sense.
- `suffixes` / `stems`: how to find the root of an inflected word (रामहि → राम). These are per language, because each language inflects differently.
- `meaning` (optional): makes it a meaning language, one a meaning source can be written in (§3). `short` is its switch in the reader's header (हिं, En, ਪੰ), `name` its bilingual name (it may add its own, `pa`), `order` its place among the meaning layers.

Dictionary keys are written **without Vedic accent marks** (svara: U+0951–0954, U+1CD0–1CFF, U+A8E0–A8F1); the app removes them from a tapped word before looking it up, so a text keeps its svaras and still finds its meanings. Exporters must strip them the same way when they collect words.

A dictionary (`<lang>.json`): `{"राम": {"hi": "भगवान श्रीराम", "en": "Lord Rama", "g": "grammar", "r": "root", "p": [["part", "meaning"]]}}`. Every entry has `hi` or `en`. **A word with several meanings has them numbered**, with what they share beside them:
```json
{"सत": {"senses": [{"id": 1, "hi": "सत्य, सत्", "en": "truth, being"}, {"id": 2, "hi": "सौ", "en": "hundred"}, {"id": 3, "hi": "सात", "en": "seven"}]}}
```
Each meaning has its own `hi`, `en`, `pa`, and `g` and `r` where they differ; a number (`id`) always names the same meaning, since the marks of the verses name it, and a new meaning takes the next. The tools read and write the meanings joined by " / ", in the same order in each language, and `tools/jsonio.py` (`joined`, `numbered`, `dump_glossary`) turns one form into the other, keeping the numbers; where the languages do not list the same number, the " / " is another wording of one meaning and stays in it. An entry may also carry `"pa"`, its Punjabi meaning: the app shows it in the word sheet, and in the word list while the ਪੰ layer is on. Every entry of `pa.json` (the Gurbani dictionary) has one and an `en` for each of its meanings, and `hi` for each where it has one (the Granth's words are written Punjabi and English first, `docs/PLAYBOOK.md` §5) (`docs/HOW-TO.md`, "Add the Punjabi sense"); `library.py` checks it.

**The hard words of our meanings** (`"hard": true`): a word of one of our Hindi or English meanings that a reader may not know (विषयासक्ति, अमृतत्व; "covet", "Pūṣan") has an entry in that language's dictionary (`hi.json`, `en.json`) marked `"hard": true`, with `hi` and `en` (a simple Hindi meaning and an English one) and, for Hindi, `g`. In the reader it is faintly underlined and opens its meaning like a verse word; other words of a meaning are plain text. The entry's key is the word's plain form: the app looks through a joined Hindi ending, a plural and a name's जी (मनमें, विषयोंसे, आसक्तियोंको, गोपियाँ, गाथाएँ, विभीषणजीने → the word) and an English plural, tense or 's (lowercase keys). A word that has an entry of its own (as written, or without its postposition or जी) is that word: underlined only if that entry is hard, so a plain word is never taken for a hard one it resembles (परे "beyond" is not परा "supreme", धरे is not धरा). Only a word with no entry is looked through as a plural, its guessed singulars in order (देवियों → देवी before देवि), the first one in the dictionary deciding (`tools/site/app.js` hardKey, `tools/meanings/hard_words.py` hard_key). A sense that fits only one work (विद्या in the Īśāvāsya Upaniṣad) goes in that work's `glossary/<lang>.json` with `"hard": true`, and the exporter checks the word is in that work's meanings. `library.py` refuses a hard entry that no word of our meanings reaches and that no verse has either (`tools/meanings/hard_words.py` → `unreached`); one that a verse has is looked up from the verse all the same.

**How a tapped word is looked up:**
1. The verse's language comes from the item's `l`, otherwise the work's `lang`.
2. For that language, then each fallback in turn, the app checks:
   - the reader's own meaning, saved on their device as `<lang>:<word>`;
   - the work's file (`<work>/glossary.json`, or its part's `glossary/<part>.json`), if it has one;
   - `glossary/<lang>.json`.
3. If nothing matches exactly, it tries the suffix rules of each language in the chain.
4. Of an entry with several meanings, only those the verse's mark names; all of them, joined by " / ", where the place is not marked.
The word sheet shows which language's meaning it is showing, in brackets beside the word.

**A work's own list** (`tools/works/<work>/glossary/<lang>.json`), being folded into the one dictionary (`docs/HOW-TO.md`, "Write the one Sanskrit dictionary"): it may only hold senses the work's verses (or, for a hard word, its meanings) use and that the dictionary does not already say (`dictionary.py deliver` refuses any other). What the app is given of it is in the work's file, first.

**Which meaning a word has in a verse** (the marks), `library/<path>/senses.json`: `{"<verse id>": {"सत": 2, "ते": [1, 2], "धरि@2": 1}}`, made from the work's `tools/works/<work>/senses.json`. A number is the meaning shown; a list, all of them (the line carries both). `word@2` is the word's second time in the verse, where it means something else than the first. The word is written as the app reads it from the verse (without punctuation or svaras). A word with one meaning has no mark; a word of several without one is not marked yet. A taken verse brings its marks from the work that writes it, but for a word that work has a sense of its own for: such a word the taking work marks itself, if its entry there has several meanings (the Gītā's verses in the Mahābhārata). A work loaded by part has `senses/<part index>.json`, one per part. `library.py` checks that every mark names a verse, a word that verse has and meanings its entry has. How they are made: `docs/HOW-TO.md`, "Mark which meaning a word has in each verse".

**The Gurbani dictionary's example lines**, `tools/meanings/pa-examples.json`: `{"ਮਤਸਰ": {"1": {"en": "ਕਾਮ … ਮਤਸਰ: …", "pa": "…"}}}`, the lines each meaning was read in, by the meaning's number. They are our evidence, never in an entry and never loaded by the app (`tools/meanings/examples.py`).

**Maintenance:** correct a word in `tools/glossary/<lang>.json` directly. A word that occurs in two languages has an entry in each, so check that each sense fits its language.

## 6. Link numbers: `library/<path>/links/`
A shared link (`?w=<work>&l=v<n>`, `s<n>` or `p<n>`; through the preview service `<share>/<work>/v<n>`, `tools/share/`)
names a verse, a section or a part by its **link number**, never its id. The numbers are kept in
`tools/works/<work>/links.json`, `{"v": [verse ids], "s": ["<part key>/<section id>"], "p": [part keys]}`: a number is
its entry's place in its list, from 1. The lists only grow (`export.py` appends what is new; `history_check.py` refuses
a number that has gone or names another verse); a renamed verse's entry follows `renamed`. The exporter writes:
- `links/index.json`: `{"chunk": 1000, "v": <how many verse numbers>, "s": {n: [part index, section id, part's English name, the section's label, its first verse id]}, "p": {n: [part index, part's English name]}}`;
- `links/<k>.json`: verse numbers `k·1000+1` to `(k+1)·1000`, `{n: [verse id, "Part · Label", first line, English meaning]}` (a removed verse's number is left out: its link opens the work).

A shared link uses the **library-wide number** (`<share>/5170`, `<share>/p49`): `tools/works/links-global.json` keeps runs of
each work's numbers in the order first registered, `{"v": [[work, first, last], …], "p": [[work, first, last], …], "w":
[work, …]}`, and a library-wide number is a place across those runs; a work's own link (`<share>/w12`, Share <work>) is its
place in "w". Runs and works are only added, and only the last run grows (`history_check.py`).
`build.py` copies it to `library/links.json`, which the app and the preview service read.

## Rules that keep it consistent
- Ids: lowercase letters, digits and hyphens. A work's `work` id and an item's `id` are permanent, because readers' bookmarks, notes and progress point at them.
- A source's file name is its `id`. `tools/site/build.py` refuses to build if they differ, if an item id is unknown, if a word of a verse has no meaning in its language or a fallback, if a timing is outside its recording, if a line-by-line meaning does not match the verse's lines, or if a plan's days are out of order.
- The verse text (`work.json`) never contains meanings, and a source never contains verse text.
- Every verse has a language, and every language has an entry in `languages.json`. A new language means a new dictionary file; never mix languages in one dictionary. A verse's language is set where its text is made (`@lang` in `text.txt`, or the work's `lang`; the Mānas's `make.py` marks its Sanskrit), and `library.py` checks that it is in `languages.json`, that the verse is written in that language's `script` (a Gurmukhi line marked Hindi fails), and that every word has a meaning in it or its fallback.
- Every label shown to readers is bilingual: `{"hi", "en"}`.
- Generated files (`index.html`, `app/`, `work.json` → `sources`/`glossary`, `audio/*.json`, and every file `tools/works/export.py` writes, the part files of a work loaded by part included) are rebuilt, never edited. `tools/site/regen_check.py` fails on any hand edit.
- Files that many works add to are written **one entry per line, sorted** (`tools/jsonio.py`): `glossary/<lang>.json` and `index.json`. `build.py` re-writes them in that form, so two branches that add different words usually merge without conflict. If two branches add words that sort next to each other, git asks; keep both lines.
