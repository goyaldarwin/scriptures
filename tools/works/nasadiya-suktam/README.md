# Nāsadīya Sūkta (नासदीयसूक्तम्)

Shelf: हिन्दू धर्म › वेद › ऋग्वेद › संहिता › नासदीयसूक्तम् (`library/hinduism/veda/rigveda/samhita/nasadiya-suktam/`, work id `nasadiya-suktam`). The hymn of creation, sūkta 129 of the Ṛgveda's tenth maṇḍala, seven ṛks in triṣṭubh, named for its first words नासदासीत्, "there was not non-being"; and the closing śānti the recording sings.

**Why this shelf.** A Vedic text sits by its Veda and division (`docs/LIBRARY.md` §1): the hymn is of the Ṛgveda Saṃhitā (10.129), so it stands on the Ṛgveda's Saṃhitā shelf, beside the Śrī Sūkta. (The Taittirīya Brāhmaṇa repeats it, 2.8.9; the text here is the Ṛgveda's, as the owner's source gives it.)

## Sources
- **Text (source of truth).** sanskritdocuments.org's नासदीयसूक्तम् (ऋग्वेद) (doc_veda/naasadiiya.html, encoded and proofread by Avinash Sathaye): the owner's saved copy in scriptures-data at `hinduism/veda/rigveda/samhita/nasadiya-suktam/printouts/sanskritdocuments/naasadiiya.pdf`, and the page's text as served beside it (`naasadiiya.txt`, its SHA-256 in its `.meta.json`), read by `source/extract.py` into `source/nasadiya-suktam_raw.json` (the ṛks only). The Devanagari, with its svaras, follows the page exactly.
- **Witness.** Sanskrit Wikisource's Ṛgveda 10.129, its plain saṃhitā and the accented ṛks of its Sāyaṇa page, in scriptures-data at `…/nasadiya-suktam/printouts/wikisource/`; every word and every svara is checked against it (`source/check.py`): they agree throughout. The owner's second PDF ("Nāsadīya Sūkta", `printouts/owner-pdf/`) names no site and gives the page's English (Basham's) in the page's order; it is kept, but not counted as an independent witness.
- **Recording.** Sri Sathya Sai Official, YouTube `-75zm2mKmAg` (163.8 s), "Nasadeeya Suktam | With Lyrics & Meaning (Vedic Chants)". `audio/sri-sathya-sai/`; the private speech-quality copy is in scriptures-data at `…/nasadiya-suktam/audio/sri-sathya-sai/-75zm2mKmAg.opus`. It sings the seven ṛks and ॐ शान्तिः शान्तिः शान्तिः; the śānti is taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`).
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`).
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the ṛk's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. A. L. Basham's English on the base page (© its publisher) was read only to check ours, which shares no run of ten words with it (`tools/meanings/overlap.py`). The taken śānti keeps the Medhā Sūkta's meaning.

## Files
The folder's format: `tools/works/README.md`.
- `source/extract.py <naasadiiya.txt>` → `source/nasadiya-suktam_raw.json`: the page's ṛks (its English is never kept).
- `source/settle.py` → `text.txt`: the settled text, with the sections and our topic titles; `tools/site/regen_check.py` runs it.
- `source/witnesses.py <dir>` → `source/witness/wikisource.txt`; `source/check.py`: compares `text.txt` with the witness, word for word and svara for svara (`tools/works/sukta_witness.py`).
- `audio/sri-sathya-sai/`: the recording.

Rebuild: `python3 tools/works/nasadiya-suktam/source/settle.py && python3 tools/works/export.py nasadiya-suktam && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the sūkta) › two sections (`sukta`: ṛks 1–7; `end`: the taken śānti) › items.
- **Numbering:** each ṛk ends with its number as the page prints it (॥१॥ … ॥७॥) and is cited by it (Mantra 5).
- **Items:** `m01`–`m07` (type `mantra`, two lines each), and the Medhā Sūkta's `shanti.end`, taken (type `shanti`). Ids are permanent.
- **Types** (`work.json` → `types`): mantra (मं॰ / Man.), śānti mantra (शा॰ / Shan.).
- **Topics** (ours): Before creation; Desire, the first seed (4); Who truly knows? (6); Shanti.
- **Reading plans:** none.
