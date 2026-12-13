# Nārāyaṇa Upaniṣad (नारायणोपनिषद्)

Shelf: हिन्दू धर्म › वेद › यजुर्वेद › कृष्ण यजुर्वेद › उपनिषद् › नारायणोपनिषद् (`library/hinduism/veda/yajurveda/krishna-yajurveda/upanishad/narayana-upanishad/`, work id `narayana-upanishad`). The short Upaniṣad also called the Nārāyaṇa Atharvaśiras (नारायणोपनिषत् अथवा नारायण अथर्वशीर्ष): four khaṇḍas on Nārāyaṇa as the source and the whole of all, his eight-syllable mantra ॐ नमो नारायणाय and Om, and the fruit of its recitation; opened by the śānti सह नाववतु. It is not the Mahānārāyaṇa Upaniṣad (the Taittirīya Āraṇyaka's tenth prapāṭhaka), as the witness's own note says.

**Why this shelf.** An Upaniṣad sits under its Veda and śākhā (`docs/LIBRARY.md` §1). sanskritdocuments.org heads it कृष्णयजुर्वेदीया, "of the Kṛṣṇa Yajurveda", and its śānti सह नाववतु is the Kṛṣṇa Yajurveda's, so it stands on the Kṛṣṇa Yajurveda's Upaniṣad shelf, beside the Kaṭha and the Taittirīya.

## Sources
- **Text (source of truth).** vignanam.org's Nārāyaṇa Upaniṣad (Vaidika Vignanam), the page the owner named (its Roman-script page; his saved copy in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/upanishad/narayana-upanishad/printouts/vignanam/narayana-upanishad-english.pdf`). The text is the site's Devanagari page of it, with svaras, in the Taittirīya reciters' spelling, kept as served beside it (`narayana-upanishad-devanagari.txt`, its SHA-256 in its `.meta.json`) and read by `source/extract.py` into `source/narayana-upanishad_raw.json`. The Devanagari, with its svaras, follows the page, except for the correction in `reconciliation.md`.
- **Witness.** sanskritdocuments.org's नारायणोपनिषत् अथवा नारायण अथर्वशीर्ष (unaccented), the owner's saved copy and the page's text as served, in scriptures-data at `…/narayana-upanishad/printouts/sanskritdocuments/`; every word is checked against it (`source/check.py`), and its khaṇḍa numbers give the text's khaṇḍas.
- **Recording.** Sri Sathya Sai Official, YouTube `rWbV9Kn_YQc` (336.1 s), "Narayana Upanishad | With Lyrics & Meaning (Vedic Chants)". `audio/sri-sathya-sai/`; the private speech-quality copy is in scriptures-data at `…/narayana-upanishad/audio/sri-sathya-sai/rWbV9Kn_YQc.opus`. It sings the śānti, the four khaṇḍas, the phalaśruti and the śānti again (`reconciliation.md`, "The recording").
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`).
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the words, their grammar and Monier-Williams and Apte; Śaṅkara wrote no bhāṣya on it, and no reading is put to any commentator. No published English is among the owner's copies, so there was none to check against. The śānti keeps the Kaṭha Upaniṣad's reviewed meaning of the same mantra.

## Files
The folder's format: `tools/works/README.md`.
- `source/extract.py <narayana-upanishad-devanagari.txt>` → `source/narayana-upanishad_raw.json`: the page's passages, line by line.
- `source/settle.py` → `text.txt`: the settled text, with the correction (`FIX`), the line the page joins divided (`SPLIT`), the sections and our topic titles; `tools/site/regen_check.py` runs it.
- `source/witnesses.py <dir>` → `source/witness/sanskritdocuments.txt`; `source/check.py`: compares `text.txt` with the witness, word for word (`tools/works/sukta_witness.py`), failing on any difference `reconciliation.md` does not record.
- `audio/sri-sathya-sai/`: the recording.

Rebuild: `python3 tools/works/narayana-upanishad/source/settle.py && python3 tools/works/export.py narayana-upanishad && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the Upaniṣad) › six sections (`shanti`; `k1`–`k4`, the khaṇḍas; `phala`, the phalaśruti) › items, one each.
- **Numbering:** the khaṇḍas are numbered 1–4 as the witness numbers them (प्रथमः … चतुर्थः खण्डः; the base prints no numbers) and cited by their own number (Khanda 3). The śānti and the phalaśruti have none.
- **Items:** `shanti.1` (type `shanti`), `k1`–`k4` (type `khanda`, 10–12 lines each, a line for each of the page's lines), `phala` (type `phalashruti`). 6 items. Ids are permanent. The śānti printed again at the end is not an item (PLAYBOOK §3).
- **Types** (`work.json` → `types`): śānti mantra (शा॰ / Shan.), khaṇḍa (खं॰ / Kh.), phalaśruti (फल॰ / Phala.).
- **Topics** (ours): Shanti Paath; All is born of Narayana; Narayana alone is all; The eight-syllable mantra of Narayana; Om and Narayana; The fruit of recitation.
- **Reading plans:** none.
