# Medhā Sūkta (मेधासूक्तम्)

Shelf: हिन्दू धर्म › वेद › यजुर्वेद › कृष्ण यजुर्वेद › आरण्यक › मेधासूक्तम् (`library/hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/medha-suktam/`, work id `medha-suktam`). The prayer for medhā of the Taittirīya Āraṇyaka's tenth prapāṭhaka (the Mahānārāyaṇa, its anuvākas 41–44), opened, as the page and the recording open it, by the student's prayer यश्छन्दसामृषभो … of the Āraṇyaka's 7.4 (the Taittirīya Upaniṣad's Śikṣāvallī) with its śānti, and closed by the Haṃsa Gāyatrī and the śānti.

**Why this shelf.** A Vedic text sits by its Veda, śākhā and division (`docs/LIBRARY.md` §1). The sūkta is in the Mahānārāyaṇa prapāṭhaka of the Taittirīya Āraṇyaka (the page's introduction and sanskritdocuments.org's heading, "तैत्तिरीयारण्यकम् - ४ प्रपाठकः १० - अनुवाकः ४१-४४", say so), so it stands on the Kṛṣṇa Yajurveda's Āraṇyaka shelf beside the Nārāyaṇa and Durgā Sūktas, which are from the same prapāṭhaka, for the reason their README gives: a reader looks for the sūkta among the Vedic hymns, and the Āraṇyaka is the book it is from.

## Sources
- **Text (source of truth).** shlokam.org's page [Medha Suktam](https://shlokam.org/shloka/medha-suktam.htm), the owner's saved copy in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/medha-suktam/printouts/shlokam/medha-suktam.pdf`; its verse blocks read from the page itself as `tools/works/shlokam.py` reads a page (`source/medha-suktam_raw.json`, the page's SHA-256 in `reconciliation.md`). The Devanagari, with its svaras, follows the page exactly; the page's own transliteration is the second witness of every line.
- **Witnesses.** sanskritdocuments.org's मेधासूक्तम् (with svaras), Sanskrit Wikisource's accented Taittirīya Āraṇyaka and its Mahānārāyaṇa Upaniṣad, in scriptures-data at `…/medha-suktam/printouts/sanskritdocuments/` and `…/printouts/wikisource/`; every word, and every svara the accented ones have, is checked against them (`source/check.py`, `reconciliation.md`).
- **Recording.** Sri Sathya Sai Official, YouTube `EwTppFPdFV4` (172.4 s), "Medha Suktam | Vedic Chant for Good Memory & Intelligence | With Lyrics & Meaning (Devanagari)". `audio/sri-sathya-sai/` (`source.json`, `recordings.json`); the private speech-quality copy is in scriptures-data at `…/medha-suktam/audio/sri-sathya-sai/EwTppFPdFV4.opus`. It sings the opening mantra, then (without the śānti after it) the four mantras, the Haṃsa Gāyatrī and the closing śānti.
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`).
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the mantra's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator (none is among the sources). The English on the shlokam.org page was read only to check ours, which shares no run of ten words with it (`tools/meanings/overlap.py`).

## Files
The folder's format: `tools/works/README.md`.
- `source/medha-suktam_raw.json`: the page's verse blocks (Devanagari and transliteration), read from the page as `tools/works/shlokam.py` → `page` reads one.
- `source/settle.py` → `text.txt`: the settled text, with the sections and our topic titles; `tools/site/regen_check.py` runs it. The export writes it by the library's standard and makes the transliteration (PLAYBOOK §3).
- `source/witnesses.py <dir>` → `source/witness/<site>.txt`: each witness's words, from its copy in scriptures-data, as runs of Devanagari headed by the verses they cover.
- `source/check.py`: compares `text.txt` with every witness, word for word and, where a witness has svaras, svara for svara (`tools/works/sukta_witness.py`); it fails on any difference `reconciliation.md` does not record.
- `audio/sri-sathya-sai/`: the recording.

Rebuild: `python3 tools/works/medha-suktam/source/settle.py && python3 tools/works/export.py medha-suktam && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the sūkta) › three sections (`open`: the opening mantra and its śānti; `sukta`: mantras 2–5; `end`: the Haṃsa Gāyatrī and the closing śānti) › items.
- **Numbering:** the page prints no numbers; the mantras are numbered 1–5 in the page's order, each cited by its own number (Mantra 3). The śāntis and the Gāyatrī have none.
- **Items:** `m01` (type `mantra`, the page's block 1 without its last line), `shanti.1` (type `shanti`, that last line, ॐ शान्ति॒-श्शान्ति॒-श्शान्तिः॑), `m02`–`m05` (type `mantra`, blocks 2–5), `gayatri` (type `gayatri`, block 6), `shanti.end` (type `shanti`, block 7). 8 items. Ids are permanent. `shanti.end` is also taken by the Nāsadīya, Samāna and Saṃnyāsa Sūktas, whose recordings sing it.
- **Types** (`work.json` → `types`): mantra (मं॰ / Man.), śānti mantra (शा॰ / Shan.), Gāyatrī mantra (गा॰ / Gay.).
- **Topics** (ours): A prayer for medha; Calling Medha Devi (2); Hamsa Gayatri and shanti.
- **Reading plans:** none.
