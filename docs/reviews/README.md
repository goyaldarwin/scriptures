# Readings still to settle

Each file lists readings our meanings or word meanings take where a question is still open: the verse or word, the issue, our reading, and the alternatives. A session settles each (`docs/PLAYBOOK.md` §2: decide, never leave doubts for the owner) with the dictionaries, the grammar and the commentaries; a settled reading is applied to the data and removed from its file (git keeps the record). A reading a reviewer has agreed with is settled.

| File | What |
|---|---|
| `dictionary-doubts.jsonl` (none open now) | word meanings whose sense is not settled (`tools/glossary/<lang>.json`): `{k, lang, why}` |
| `dictionary-notes/<slot>.md` | the dictionary's sessions (`docs/HOW-TO.md`, "Run the dictionary's sessions"): each slot's notes for the others ("For slot NN": a word of that slot to read again, what it should say, why), "For the briefs" (what slot 0 should change in a brief, and why) and "Where the slot stands"; a note is removed once settled |
| `word-marks-lines.md` | lines whose meaning a reader doubted while marking the words: our two languages take a word differently, or the word is left out |
| `accuracy.json` | how many of our meanings a sample found wrong or weak, per work: `blind` (read without seeing ours) `teachers` (beside the human teachers) and `whole` (a whole work beside its teacher, by two readers and a judge); the wrong and weak ones it found are put right (`docs/HOW-TO.md`, "Measure the accuracy of our meanings") |
| `valmiki-ramayana-lines.md`, `mahabharata-lines.md`, `shiva-purana-lines.md`, `bhagavad-gita-lines.md` | lines of the work whose text or meaning a reader doubted, each with what it should say, for the work's own sessions |
| `bhagavata-lines.md` | places of the Bhāgavata's Sanskrit that looked like misprints and stay as printed, with the reason |
| `chandogya-upanishad-lines.md` | lines of the Chāndogya Upaniṣad whose printed text looked wrong while the one dictionary was written |
| `rules-to-hold.md` | the rules of the playbook a check could hold and none does yet, the most harmful breach first |
| `sweep/` | the sweep of every work, the app and both repositories (`docs/SWEEP.md`): where it stands, its inventory, the lessons and each work's audit |
| `chalisa-aarti-namavali-audit.md` | the audit of every work and recording of the Chālīsā, Āratī and Nāmāvalī shelves: per work, what was read, each finding and what became of it, and each recording's checks (not doubts: everything in it is settled) |

A new doubts file is named `<work or topic>-doubts.jsonl`, one JSON object per line.
