# Śrī Sūkta (श्रीसूक्तम्)

Shelf: हिन्दू धर्म › वेद › ऋग्वेद › संहिता › श्रीसूक्तम् (`library/hinduism/veda/rigveda/samhita/shri-suktam/`, work id `shri-suktam`). The fifteen ṛks of the Śrī Sūkta, its phalaśruti, the verses in praise of Lakṣmī recited after it, and the closing, 37 verses numbered as the page prints them.

**Why this shelf.** A Vedic text sits by its Veda and division (`docs/LIBRARY.md` §1), as the Śrī Rudram does. The Śrī Sūkta is a khila (an appendix hymn) of the Ṛgveda: the page's own introduction says it is found in the Ṛgveda's khilas, and GRETIL's Ṛgveda-khilāni (Scheftelowitz) has it after khila 2.5 (`hiraṇya.varṇām`). A khila belongs to the saṃhitā it supplements, so it goes on the Ṛgveda › Saṃhitā shelf, with no new level for khilas (reuse before adding, §1); `by` says "Rigveda, khila 2.6". The id is `shri-suktam`, spelt as `shri-rudram`. The Ṛgveda shelf is new on `main` (the Aitareya Upaniṣad's branch adds the same `rigveda` shelf, titled alike).

## Sources
- **Text (source of truth).** shlokam.org's page [Sri Suktam](https://shlokam.org/shloka/sri-suktam.htm), saved as HTML. The private copy is in scriptures-data at `hinduism/veda/rigveda/samhita/shri-suktam/printouts/shlokam/sri-suktam.html`. The page has no svaras: those come from sanskritdocuments.org's accented printout (`s-sukta-accent`; private copy in scriptures-data at `…/shri-suktam/printouts/sanskritdocuments/s-sukta-accent.pdf`), mark by mark on our letters, which they never change (`reconciliation.md`, "Svaras"). The Devanagari follows the page exactly, except for its two titles and the corrections in `reconciliation.md`; the page's own transliteration is the second witness of every line.
- **Witnesses.** Sanskrit Wikisource's श्रीसूक्तम् (two texts) and GRETIL's Ṛgveda khilāni (Scheftelowitz), raw downloads in scriptures-data at `…/shri-suktam/printouts/wikisource/` and `…/gretil/`; every word is checked against them (`source/check.py`, `reconciliation.md`).
- **Recording.** Sri Sathya Sai Official, YouTube `r-HQ8MrQiDM` (487.3 s), whose downloaded file names it "Sri Suktam With Lyrics & Meaning, Vedic Chants". `audio/sri-sathya-sai/` (`source.json`, `recordings.json`); the private speech-quality copy is in scriptures-data at `…/shri-suktam/audio/sri-sathya-sai/r-HQ8MrQiDM.opus`. Transcribed (`transcripts/`), not yet timed (a draft). As far as its transcript shows, it sings verses 1–31 and the Gāyatrī (34), in the page's order, then the śānti; verses it leaves out stay in the text, untimed. It is a Vedic chant: it may sing the ṛks with svaras the page does not print.
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`; the readings decided: `reconciliation.md`, "Word meanings").
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the mantra's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator (Sāyaṇa's commentary is not at hand). Brief context and well-known second readings are in the footnotes (`notes`); the readings decided are in `reconciliation.md`, "Meanings". The English on the shlokam.org page was read only to check ours, which shares no run of ten words with it (`tools/meanings/overlap.py`).
- **Introduction:** written and checked (`intro` in `library/index.json`, Hindi and English alike): every sentence matched against the mantras and our meanings, every fact about the work confirmed online.

## Files
The folder's format: `tools/works/README.md`.
- `meanings/hi/scriptures.json`, `meanings/en/scriptures.json`: our meanings, with footnotes (`notes`).
- `source/extract.py <sri-suktam.html>` → `source/sri-suktam_raw.json`: the page's verse blocks (Devanagari and transliteration). Run it again only if the page changes.
- `source/settle.py` → `text.txt`: the settled text, with the corrections (`FIX`), the page's titles left out (`PAGE_TITLES`), the sections and our topic titles; `tools/site/regen_check.py` runs it. The export writes it by the library's standard and makes the transliteration (PLAYBOOK §3).
- `tools/works/shlokam.py`, shared by the six Sūktas: reads a shlokam.org page's HTML, converts its transliteration to Devanagari and compares the two (the Śrī Rudram's and the Taittirīya Upaniṣad's method, with one helper for the six alike pages).
- `source/witnesses.py <dir>` → `source/witness/<site>.txt`: each independent witness's words, from its raw download (in scriptures-data at `printouts/<site>/`, with `.meta.json`), as Devanagari runs headed by the verses they cover.
- `source/check.py`: compares `text.txt` with every witness, word for word (`tools/works/sukta_witness.py`, shared by the six Sūktas: what is read alike); it fails on any difference `reconciliation.md` does not record.
- `audio/sri-sathya-sai/`: `source.json`, `recordings.json`.
- `source/svara_raw.txt`: the text of the accented printout (`python3 tools/works/svara_overlay.py extract <the printout> source/svara_raw.txt`); `settle.py` puts its svaras on the settled text (`SVARA_FIX`, `SVARA_DIFF`).

Rebuild: `python3 tools/works/shri-suktam/source/settle.py && python3 tools/works/export.py shri-suktam && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the sūkta) › three sections (`sukta`: ṛks 1–15; `phala`: the phalaśruti, 16; `stotra`: verses 17–37) › verses.
- **Numbering:** each verse's `n` is the number the page prints at its end (॥१॥ … ॥३७॥), and it is cited by it (Mantra 5, Shloka 24).
- **Items:** `m01`–`m37`, one per printed number. 37 items. Ids are permanent.
- **Types** (`work.json` → `types`): mantra, the ṛks 1–15 (मं॰ / Man.); phalaśruti, 16 (फल॰ / Phala.); śloka, 17–33, 35, 36 (श्लो॰ / Shl.); Gāyatrī mantra, 34 (गा॰ / Gay.); closing mantra, 37 (उ॰ / Cl., as the Śrī Rudram's: य एवं वेद, the Gāyatrī again and the śānti, which the page prints as one verse).
- **Topics** (ours): calling Lakshmi to the home (1); Phalashruti (16); verses in praise of Lakshmi (17); Closing (37).
- **Reading plans:** none.
