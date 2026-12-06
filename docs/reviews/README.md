# Readings still to settle

Each file lists readings our meanings or word meanings take where a question is still open: the verse or word, the issue, our reading, and the alternatives. A session settles each (`docs/PLAYBOOK.md` §2: decide, never leave doubts for the owner) with the dictionaries, the grammar and the commentaries; a settled reading is applied to the data and removed from its file (git keeps the record). A reading a reviewer has agreed with is settled.

| File | What |
|---|---|
| `dictionary-doubts.jsonl` (none open now) | word meanings whose sense is not settled (`library/glossary/<lang>.json`): `{k, lang, why}` |
| `gurbani-words-mk.jsonl` | Gurbani word meanings to check in the Mahan Kosh on srigranth.org (`docs/HOW-TO.md`, "Write the Gurbani word meanings", step 3): `{k, batch, en, pa}` |
| `sweep/` | the sweep of every work, the app and both repositories (`docs/SWEEP.md`): where it stands, its inventory, the lessons and each work's audit |
| `chalisa-aarti-namavali-audit.md` | the audit of every work and recording of the Chālīsā, Āratī and Nāmāvalī shelves: per work, what was read, each finding and what became of it, and each recording's checks (not doubts: everything in it is settled) |

A new doubts file is named `<work or topic>-doubts.jsonl`, one JSON object per line.
