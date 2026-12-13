# Samāna Sūkta (समानसूक्तम्)

Shelf: हिन्दू धर्म › वेद › ऋग्वेद › संहिता › समानसूक्तम् (`library/hinduism/veda/rigveda/samhita/samana-suktam/`, work id `samana-suktam`). The last sūkta of the Ṛgveda (10.191), four ṛks of the seer Saṃvanana Āṅgirasa: the first to Agni, the other three to concord (saṃjñāna), संगच्छध्वं संवदध्वम् …; and the closing śānti the recording sings. It is known by its words समानो मन्त्रः … समानी व आकूतिः as the Samāna Sūkta (the owner's name for it, and the recording's), and by its devatā as the Saṃjñāna Sūkta (sanskritdocuments.org's title, संज्ञानसूक्त).

**Why this shelf.** A Vedic text sits by its Veda and division (`docs/LIBRARY.md` §1): the hymn is of the Ṛgveda Saṃhitā (10.191), so it stands on the Ṛgveda's Saṃhitā shelf.

## Sources
- **Text (source of truth).** sanskritdocuments.org's संज्ञानसूक्त (doc_veda/sangyaanasuukta.html, encoded by Sunder Hattangadi): the owner's saved copy in scriptures-data at `hinduism/veda/rigveda/samhita/samana-suktam/printouts/sanskritdocuments/sangyaanasuukta.pdf`, and the page's text as served beside it (`sangyaanasuukta.txt`, its SHA-256 in its `.meta.json`), read by `source/extract.py` into `source/samana-suktam_raw.json` (the ṛks only). The Devanagari, with its svaras, follows the page exactly.
- **Witness.** Sanskrit Wikisource's Ṛgveda 10.191, in scriptures-data at `…/samana-suktam/printouts/wikisource/`; every word and every svara is checked against it (`source/check.py`).
- **Recording.** Sri Sathya Sai Official, YouTube `5sH1sOAqaBY` (92.4 s), "Samana Suktam | समान सूक्तम् | With Lyrics | Vedic Chants for Universal Harmony & Peace". `audio/sri-sathya-sai/`; the private speech-quality copy is in scriptures-data at `…/samana-suktam/audio/sri-sathya-sai/5sH1sOAqaBY.opus`. It sings the four ṛks and ॐ शान्तिः शान्तिः शान्तिः; the śānti is taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`).
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`).
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the ṛk's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. No published English is among the owner's copies, so there was none to check against. The taken śānti keeps the Medhā Sūkta's meaning.

## Files
The folder's format: `tools/works/README.md`.
- `source/extract.py <sangyaanasuukta.txt>` → `source/samana-suktam_raw.json`: the page's ṛks.
- `source/settle.py` → `text.txt`: the settled text, with the sections and our topic titles; `tools/site/regen_check.py` runs it.
- `source/witnesses.py <dir>` → `source/witness/wikisource.txt`; `source/check.py`: compares `text.txt` with the witness, word for word and svara for svara (`tools/works/sukta_witness.py`).
- `audio/sri-sathya-sai/`: the recording.

Rebuild: `python3 tools/works/samana-suktam/source/settle.py && python3 tools/works/export.py samana-suktam && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the sūkta) › two sections (`sukta`: ṛks 1–4; `end`: the taken śānti) › items.
- **Numbering:** each ṛk ends with its own number (॥१॥ … ॥४॥) and is cited by it (Mantra 3); the page prints the Ṛgveda address (॥ १०.१९१.०१), which `by` and this README give.
- **Items:** `m01`–`m04` (type `mantra`; `m03`, the triṣṭubh, four lines as the page prints it, the others two), and the Medhā Sūkta's `shanti.end`, taken (type `shanti`). Ids are permanent.
- **Types** (`work.json` → `types`): mantra (मं॰ / Man.), śānti mantra (शा॰ / Shan.).
- **Topics** (ours): Calling Agni; Walk together, be of one mind (2); Shanti.
- **Reading plans:** none.
