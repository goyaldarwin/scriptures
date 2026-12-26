# Playbook: the owner's preferences and the project's rules

Every rule here is current. When the owner states a new preference, or a lesson changes how we work, change the rule in its section in the same commit as the change. Do not add dates, "was / used to / superseded" notes or stories: git keeps the history. Where a rule has a reason, the reason is given in the present tense.

## What to read for a task

A section is its own file, and its number never changes: "`docs/PLAYBOOK.md` §4" is the file of §4 below. Read this page, then only the rows of your task.

| Your task | Read |
|---|---|
| Write, review or correct a meaning, footnote, summary or commentary | §2, §4; `docs/MEANINGS.md`; `tools/meanings/style.md`; the step's brief |
| Word meanings, or marking which meaning a word has | §5; `docs/LIBRARY.md` §5; the step's brief |
| Add a work, or change a text | §2, §3, §6; `docs/LIBRARY.md`; `docs/HOW-TO.md`, "Add a new work"; `tools/works/README.md` |
| Audio: a recording, its times, the to-hear list | §8; `tools/audio/METHOD.md`; `tools/audio/README.md` |
| The app: a screen, a text, a behaviour | §7, and §6 for the library, shelves and work pages; `docs/GLOSSARY.md`, "The app's places" |
| Group paath | §7 (`7-group-paath.md`); `tools/group/README.md` |
| The store apps | §9; `docs/APPS.md` |
| A check, a tool, the build, a release | §10; `tools/README.md`; `tools/settings/README.md` |
| A full audit | every section; `docs/SWEEP.md` |

| Section | File |
|---|---|
| §1 Working with the owner | below |
| §2 Sources and accuracy | `docs/playbook/2-sources.md` |
| §3 Texts | `docs/playbook/3-texts.md` |
| §4 Meanings | `docs/playbook/4-meanings.md` |
| §5 Word meanings | `docs/playbook/5-word-meanings.md` |
| §6 The library | `docs/playbook/6-library.md` |
| §7 The app | `docs/playbook/7-app.md` and `docs/playbook/7-group-paath.md` |
| §8 Audio | `docs/playbook/8-audio.md` |
| §9 Apps and store | `docs/playbook/9-stores.md` |
| §10 Engineering | `docs/playbook/10-engineering.md` |

**The principles, and what holds each one.** Every rule below follows from these; a rule a check can hold is held by one, so a new work cannot break it unnoticed.

| Principle | Held by |
|---|---|
| One source of truth for each thing: a verse's text (its work's `text.txt` or generator), its number (`work.json` → `cite`), a word's senses (the language's one dictionary, `tools/glossary/<lang>.json`; the marks say which a verse has), a time (the recording's inputs) | `regen_check.py` (generators, exporters and the dictionaries' cuts remake every file), `tools/text/cite.py`, `dictionary.py deliver` (a work's own sense that repeats the dictionary is refused; `dictionary.py status` counts the own entries left to fold in) |
| Every work the same: one folder format, one exporter, the same structure (part › section › verse, written down in its README), the same experience in the app | `library.py` (folders, READMEs' Structure, types named alike, a plan's own word for its days, copied meanings named alike), `export.py`, `ux_test.py` (every check run on every work), `docs/WORKS.md` (made by the build from the library: every work side by side, and what is not yet the same) |
| One word for one thing, a setting only where it does something | `build.py` (the app's English labels), `library.py` (`lines`, `notes`: Meaning per line and Footnotes show only where a work has them) |
| One standard for writing (NFC, ॥, Pāṇini's Sanskrit, ISO 15919) | `tools/text/standard.py`, applied by every export and checked by the build |
| Ids are permanent | `history_check.py` |
| Fix, don't annotate; record every choice | the work's `reconciliation.md` (reviewed by hand) |
| Everything that broke gets a test | `ux_test.py`, `smoke_test.py`, the self-tests of `standard.py` and `cite.py` |

## 1. Working with the owner
- **Accuracy over speed.** Then unambiguity, clarity, consistency and structure. The owner "loves and admires consistency".
- **Plain words.** Say what changed, what to check, and one next step. The owner reads on his phone.
- **Never leave him looking at "processing":** send a short progress line (what is happening, what is done, roughly how long the rest takes).
- **Ask only when a decision is really his.** Otherwise pick the sensible option and say so.
- **Show it working:** test at phone size (390×844) and look at the screenshots before saying it is done.
- **Be honest about limits:** what the session cannot reach (most websites, Hugging Face, YouTube), what runs on the workspace (speech recognition does not use Claude usage; Claude's own reading and writing does), and that background jobs stop after 2 hours.
- **The owner shares files himself** (book PDFs, printouts, screenshots, a recording's audio file with the YouTube id at the end of its name). Nobody else is ever asked to upload anything.
- Only the owner's repositories for this project are read or changed (`goyaldarwin/scriptures`, `goyaldarwin/scriptures-data`).
