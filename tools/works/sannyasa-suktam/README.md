# Saṃnyāsa Sūkta (संन्याससूक्तम्)

Shelf: हिन्दू धर्म › वेद › यजुर्वेद › कृष्ण यजुर्वेद › आरण्यक › संन्याससूक्तम् (`library/hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/sannyasa-suktam/`, work id `sannyasa-suktam`). The four mantras न कर्मणा न प्रजया धनेन … यः परः स महेश्वरः of the Taittirīya Āraṇyaka's tenth prapāṭhaka (the Mahānārāyaṇa; its 10.10.3, the Āndhra Mahānārāyaṇa Upaniṣad's anuvāka 12, verses 14–17), on renunciation and liberation, chanted when sannyāsins are received; and the closing śānti the recording sings.

**Why this shelf.** A Vedic text sits by its Veda, śākhā and division (`docs/LIBRARY.md` §1). The mantras are in the Mahānārāyaṇa prapāṭhaka of the Taittirīya Āraṇyaka (the page's introduction says so; Sanskrit Wikisource's accented Taittirīya Āraṇyaka has them there), so the sūkta stands on the Kṛṣṇa Yajurveda's Āraṇyaka shelf beside the Nārāyaṇa, Durgā and Medhā Sūktas of the same prapāṭhaka. The page names it "Sanyasa Suktam"; its title here is the standard spelling, संन्याससूक्तम् / Sannyasa Suktam (saṃnyāsa, as the mantra itself writes संन्यासयोगात्).

## Sources
- **Text (source of truth).** shlokam.org's page [Sanyasa Suktam](https://shlokam.org/shloka/sanyasa-suktam.htm), the owner's saved copy in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/sannyasa-suktam/printouts/shlokam/sanyasa-suktam.pdf`; its verse blocks read from the page itself as `tools/works/shlokam.py` reads a page (`source/sannyasa-suktam_raw.json`, the page's SHA-256 in `reconciliation.md`). The Devanagari follows the page, except for the corrections in `reconciliation.md`; the page's own transliteration is the second witness of every line. The page has no svaras: they are the Taittirīya Āraṇyaka's, laid on its letters (`reconciliation.md`, "Svaras").
- **Witnesses.** Sanskrit Wikisource's accented Taittirīya Āraṇyaka and its Mahānārāyaṇa Upaniṣad, in scriptures-data at `…/sannyasa-suktam/printouts/wikisource/`; every word is checked against them (`source/check.py`, `reconciliation.md`), and the accented Āraṇyaka gives the svaras.
- **Recording.** Sri Sathya Sai Official, YouTube `v3lqvw32h6Y` (86.3 s), "Na Karmana Na Prajaya (Sanyasa Suktam) | With Lyrics (Devanagari) & Meaning | Vedic Chants". `audio/sri-sathya-sai/`; the private speech-quality copy is in scriptures-data at `…/sannyasa-suktam/audio/sri-sathya-sai/v3lqvw32h6Y.opus`. It sings ॐ, the four mantras and ॐ शान्तिः शान्तिः शान्तिः; the śānti is taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`), so the reader sees what is sung.
- **Word meanings:** every word, in the shared dictionary (`library/glossary/sa.json`).
- **Meanings.** Written for this library (`meanings/hi/scriptures.json`, `meanings/en/scriptures.json`), line by line, from the mantra's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. The page's English and its notes (from Swami Dayananda Saraswati's Prayer Guide) were read only to check ours, which shares no run of ten words with them (`tools/meanings/overlap.py`). The taken śānti keeps the Medhā Sūkta's meaning.

## Files
The folder's format: `tools/works/README.md`.
- `source/sannyasa-suktam_raw.json`: the page's verse blocks (Devanagari and transliteration).
- `source/settle.py` → `text.txt`: the settled text, with the corrections (`FIX`), the sections and our topic titles; `tools/site/regen_check.py` runs it.
- `source/witnesses.py <dir>` → `source/witness/<site>.txt` and `source/svara_raw.txt` (the Āraṇyaka's run with its svaras, laid on the text by `tools/works/svara_overlay.py`); `source/check.py`: compares `text.txt` with every witness, word for word (`tools/works/sukta_witness.py`), failing on any difference `reconciliation.md` does not record.
- `audio/sri-sathya-sai/`: the recording.

Rebuild: `python3 tools/works/sannyasa-suktam/source/settle.py && python3 tools/works/export.py sannyasa-suktam && python3 tools/site/build.py`.

## Structure
- **Hierarchy:** one part (the sūkta) › two sections (`sukta`: mantras 1–4; `end`: the taken śānti) › items.
- **Numbering:** the page numbers its blocks 1–4; each mantra is cited by its own number (Mantra 2).
- **Items:** `m01`–`m04` (type `mantra`, four lines each), and the Medhā Sūkta's `shanti.end`, taken (type `shanti`). Ids are permanent.
- **Types** (`work.json` → `types`): mantra (मं॰ / Man.), śānti mantra (शा॰ / Shan.).
- **Topics** (ours): Immortality through renunciation; Meditation in the lotus of the heart, and Om (3); Shanti.
- **Reading plans:** none.
