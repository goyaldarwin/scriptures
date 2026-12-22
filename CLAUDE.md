# Scriptures library — notes for Claude sessions

Live site: https://scriptures.craadle.org/ (published from `main`). Owner: Darwin Goyal (`goyaldarwin`).

**Read first:** `docs/START-HERE.md` (the documents, the repositories, which document owns each detail, what waits for the owner), `docs/GLOSSARY.md` (one word for one thing), `docs/PLAYBOOK.md` (the principles, and the table "What to read for a task"). Then read what that table names for the task, in full, and nothing else is needed: the rules are in `docs/playbook/`, a file a section.

Non-negotiables:
- Accuracy above all, then unambiguity, clarity, consistency, structure; never traded for distance from a copyrighted translation. Never write a scripture text from memory; texts come from the owner's sources (or web sources the owner allows), with every choice in the work's `reconciliation.md`.
- Never route around a blocked site or a copyright limit. `goyaldarwin/scriptures-data` is private, always; never copy its raw files here.
- Before writing, reviewing or applying any meaning: `python3 tools/meanings/sanskrit_dict.py fetch && python3 tools/meanings/sanskrit_dict.py check` (Monier-Williams and Apte live outside the repo; a new session never has them), then read `tools/meanings/style.md` §1; for the Mānas, follow `docs/HOW-TO.md`, "Write our own meanings for a kāṇḍa of the Mānas"; for another work, `tools/meanings/style.md` §10, checking with `overlap.py` against that work's copied sources.
- Before every commit: `python3 tools/site/check.py` (`--fast` for a data-only change, `--quick` while working on the app; what each runs and how long it takes: `tools/site/README.md`); the full run in CI passes before merging. Diff regenerated data before committing it.
- Audio timings follow `tools/audio/METHOD.md`, always, stage by stage (the stages are named in `docs/GLOSSARY.md`), never by a shortcut. The owner's times, set in Audio timing mode, always win. Long Actions runs cap their parallel jobs (`max-parallel: 14`).
- `git pull` before pushing: the `confirmed-times` workflow pushes to `main` when the owner sends audio times from the app.
- **Each detail has one owner** (`docs/START-HERE.md`, "The documents"): write it there, and only point to it elsewhere.
- **Consistency is a rule, and every decision has its reason written down** (the owner: inconsistencies cost the app its reputation; the logic behind a choice matters more than the choice). Before adding or changing anything the reader sees, follow `docs/PLAYBOOK.md` §6–7: the genres in the tradition's order, a deity named with its salutation, one card per genre, a work as one row in the language chosen with the open book for About, each part's line counting its verses in the work's own word, one header on every page, counts after the name. A new decision of the owner's goes into its section of the playbook with its reason, and into a check where one can hold it (`tools/site/library.py` `check_classes`, `tools/site/ux_test.py`). New screens and big changes are shown first as a design on the canvas "Library page — reimagined" (Now / Proposed) before they are built.
- Files state the current state only: no dates, change logs, "was / used to / superseded" notes or stories. Git is the history. A new owner preference or lesson changes the rule in its section of `docs/playbook/` in the same commit as the change.
- No `pkill -f` (it kills the session's own shell); GitHub GraphQL is unavailable — use `gh api` (REST).
- Reply to the owner in plain words: what changed, what to check, one next step.
