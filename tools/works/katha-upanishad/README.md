# Kaṭha Upaniṣad (कठोपनिषद्)

Shelf: हिन्दू धर्म › वेद › यजुर्वेद › कृष्ण यजुर्वेद › उपनिषद् › कठोपनिषद् (`library/hinduism/veda/yajurveda/krishna-yajurveda/upanishad/katha-upanishad/`, work id `katha-upanishad`). The Upaniṣad of the Kaṭha śākhā of the Kṛṣṇa Yajurveda: two adhyāyas of three vallīs each, 119 mantras (29 + 25 + 17, 15 + 15 + 18), with the śānti mantra सह नाववतु before them; the work ends with 2.3.18.

## Sources
- **Text.** The owner's book: Swami Gurubhaktananda, *Katha Upanishad — A Leap into the Beyond* (The Sandeepany Experience, Text 20; web edition 2018). The private copy is in scriptures-data at `<work path>/books/sandeepany/katha-upanishad-gurubhaktananda.pdf`. Its Devanagari is set in a legacy font (BRH Devanagari) whose text layer cannot be read, so the text is taken from the book's **IAST transliteration** (clean, once the font's Latin-1 symbols are decoded: `source/extract.py`) and converted letter for letter to Devanagari (`source/settle.py`). The result is checked against Devanagari witnesses of the standard text (`source/check.py`, `source/witness/`): shlokam.org (mantras 1.1.1–20, all that its page serves) and the owner's saved copy of sanskritdocuments.org (all 120 items). Three slips in the book's transliteration (रथिनं, वसुरन्तरिक्षसद्, जरयन्ति) and the Devanagari conventions (ꣳ, सङ्ग्रहेण, किं च) are settled from the full witness; every decision is in `reconciliation.md`.
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`): one to three sentences per mantra, in the verse's order, following Śaṅkara's reading, with the speaker named where he changes (Naciketā / Yama / the father). The book's word-by-word English is read as a guide for the words, never copied; its prose is not in this repository. Other readings and brief context are in the footnotes.
- **Word meanings.** Written for this library, in `library/glossary/sa.json`. Five words whose shared entry carries another text's sense (हर, परा, प्रथमो, विश्वे, देवा) have this work's sense in `glossary/sa.json`.
- **Audio.** SMVedroad, “Kathopnishad … With Lyrics” (YouTube `NQhdLn7FHwA`, 35 min), in `audio/smvedroad/` (`source.json`, `recordings.json`). The private copy is in scriptures-data at `<work path>/audio/smvedroad/`. Transcribed in the cloud (`docs/HOW-TO.md` → “Add a new audio source”); `make_timings.py` times all 120 items. Ten hand-checked starts are in `audio/smvedroad/repair.json` with the evidence in `repair.md` (2.3.18 confirmed by the owner); the eleven starts placed by text length between them (1.1.3, 1.1.5, 1.1.6, 1.1.9, 1.1.18, 1.3.4, 1.3.10, 1.3.13, 2.2.11, 2.3.15, 2.3.16) are listed under `check` for the owner to confirm.

## Files
The folder's format: `tools/works/README.md`.
- `source/extract.py <the PDF>` → `source/pdf_raw.json`: each mantra's transliteration lines, decoded (and the śānti mantra's).
- `source/settle.py` → `text.txt`: the settled text, one verse per mantra, in Devanagari, with the topics; the export writes it by the library's standard and makes the transliteration (PLAYBOOK §3).
- `source/witness/*.txt`: Devanagari witnesses (verses separated by blank lines, `# 1.2` naming a vallī).
- `source/check.py`: every witness verse must spell the same words as `text.txt` (only the differences in `reconciliation.md` are allowed). Run it after any change to the text.
- `meanings/hi/scriptures.json`, `meanings/en/scriptures.json`: our meanings, with footnotes (`notes`).
- `glossary/sa.json`: the work's own senses of five words.

Rebuild: `python3 tools/works/katha-upanishad/source/settle.py && python3 tools/works/katha-upanishad/source/check.py && python3 tools/works/export.py katha-upanishad && python3 tools/site/build.py`. Run `extract.py` again only if the PDF changes.

## Structure
- **Parts:** प्रथम अध्याय, द्वितीय अध्याय.
- **Sections (pages):** the six vallīs (`v1.1` … `v2.3`), plus `shanti` (opening).
- **Hierarchy:** two adhyāyas (parts) › three vallīs each (sections) › mantras.
- **Items:** `shanti.1`; `1.1.1` … `2.3.18`.
- **Numbering:** a mantra's `n` is its number within the vallī, as the book prints it at its end (॥१॥); it is cited adhyāya.vallī.mantra, the standard numbering (`work.json` → `cite`: Mantra 2.1.1, in the reader's places, the player and search). The book and sanskritdocuments.org print the closing śānti as “2.3.19”; the work ends with 2.3.18 (the owner's decision; the recording ends there too). Ids are permanent.
- **Types:** `shanti` (शा॰ / Śā.) and `mantra` (मं॰ / Man.).
- **Topics:** one per vallī with its theme, plus the śānti pāṭha.
- **Reading plans:** none; the Upaniṣad is read in one or two sittings.

## Introduction
The readers' introduction (`intro` in `library/index.json`, shown in ⓘ About this work) states only what these support:
- The owner's book: Swami Gurubhaktananda, Katha Upanishad — A Leap into the Beyond (with Shankara's bhashya), scriptures-data …/katha-upanishad/books/sandeepany/: the story of Nachiketa, the three boons, preyas and shreyas, the structure.
- The text itself and our valli titles (the chariot and "arise, awake" in 1.3).

## Permissions
The text is in the public domain. It is taken from the IAST of the owner's book, Swami Gurubhaktananda, *Katha Upanishad — A Leap into the Beyond* (The Sandeepany Experience), and checked against shlokam.org; every choice is in `reconciliation.md`. The meanings are our own; the book's prose is not included. Audio: SMVedroad (`NQhdLn7FHwA`).
