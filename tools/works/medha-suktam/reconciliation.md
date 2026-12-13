# Medhā Sūkta — how the text is settled

**Source of truth:** shlokam.org's page <https://shlokam.org/shloka/medha-suktam.htm> (the owner's saved copy: scriptures-data, `hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/medha-suktam/printouts/shlokam/medha-suktam.pdf`). Its verse blocks were read from the page as served (66,029 bytes, SHA-256 `4a833bb92b426085b8bc22a0b8a702222e978a629c469c4b34a37adb78a24c4c`) in the way `tools/works/shlokam.py` → `page` reads a page, into `source/medha-suktam_raw.json` (the blocks' JSON, SHA-256 `f1df4475add918f1f9401dcb06cd6caf268dd28e126773a6b85eac89d4a31c98`). The page gives 7 verse blocks, each with the Devanagari (with svaras), a transliteration (with accents), an English rendering and notes.

## Method
1. **Extract.** For each verse block (`div.verse-section`): the page's verse number, the Devanagari and the transliteration after it, split at `<br>`, zero-width spaces removed, empty lines dropped. The svaras are kept as the page has them (॑ ॒ ᳚). The page's English is © shlokam.org and is not kept in this repository.
2. **Second witness.** `source/settle.py` converts the page's transliteration back to Devanagari, accents included (`shlokam.tr2deva`), and compares it with the Devanagari line by line (`shlokam.compare`). Every line agrees letter for letter and svara for svara, save two that cannot be compared and are not differences: the page gives no transliteration for the opening block's last line (ॐ शान्ति॒-श्शान्ति॒-श्शान्तिः॑), and mantra 3's last line writes ꣳ as g̱ͫ (the anudātta between g and ͫ), which the converter reads only as gͫ: the letters and svaras are the same (ꣳ॒).
3. **Corrections:** none. Every reading the witnesses word otherwise is valid and kept (below).
4. **The writing standard** (docs/PLAYBOOK.md §3) applies at export: ॥, Pāṇini's spelling, ꣳ (a Yajurveda text), the ISO 15919 transliteration made from the verse, with the svaras as accents.

## Structure (not on the page as such)
- **Numbering.** The page's Devanagari has no verse numbers; its blocks are numbered 1–7 in the HTML (`data-verse`). Block 1 is the opening mantra यश्छन्दसामृषभो … with the śānti ॐ शान्तिः … as its last line, which is an item of its own (`shanti.1`); blocks 2–5 are mantras 2–5; block 6 the Haṃsa Gāyatrī; block 7 the closing śānti.
- **The opening mantra** is the Taittirīya Āraṇyaka's 7.4 (the Śikṣāvallī of the Taittirīya Upaniṣad, its anuvāka 4), the student's prayer for medhā; the page and the recording open the sūkta with it, and sanskritdocuments.org's मेधासूक्तम् does too.
- **Sections:** `open` (block 1), `sukta` (blocks 2–5), `end` (blocks 6–7).
- **The opening mantra is this text's own, not taken from the Taittirīya Upaniṣad** (`taittiriya-upanishad` 1.4.1, the same mantra): the sūkta is the reciters' text of its own source, with its own ॐ, spelling (छन्दो॒भ्यो-ऽध्य॒मृता᳚थ्सम्ब॒भूव॑, शरी॑र-म्मे॒) and line division, where the Upaniṣad follows the Vedic Heritage Portal's (…मृता᳚त्सम्ब॒भूव॑, शरी॑रं मे॒) and ends the mantra with its number (॥१॥); as the Nārāyaṇa Sūkta's सह नाववतु is its own and not the Kaṭha's. The two works' meanings of the mantra say the same thing.

## The recording
Sri Sathya Sai Official's chant (`audio/sri-sathya-sai/`) sings the opening mantra and goes on to the four mantras without the śānti after it; `shanti.1` stays in the text, as the page has it, and is marked unsung (`source.json` → `"unsung"`, with `"fill": 0`), so no start is set for it.

## Witnesses (`source/check.py`)
- **sanskritdocuments.org's मेधासूक्तम्** (doc_veda/medhasukta.html, "Encoded with Accents by Rajagopal Iyer"; the page text as served, SHA-256 in its `.meta.json`): the accented text. It agrees with ours letter for letter and svara for svara. It has one more line, a second Gāyatrī (ॐ म॒हा॒दे॒व्यै च॑ वि॒द्महे॑ ब्रह्मप॒त्नी च॑ धीमहि । तन्नो॑ वाणी प्रचो॒दया᳚त्), before the Haṃsa Gāyatrī; the page does not have it and the recording does not sing it (its transcript goes from मयि सूर्यो भ्राजो दधातु to the Haṃsa Gāyatrī), so it is not in the text.
- **Sanskrit Wikisource, the Taittirīya Āraṇyaka with svaras** (one page, no edition named): the opening mantra (its 5.4.1, TA 7.4), the sūkta (its 6.39.1–6.42.1, in the recension it prints) and मयि मेधाम् (its 7.42.3).
- **Sanskrit Wikisource, the Mahānārāyaṇa Upaniṣad** (Āndhra recension, unaccented): anuvākas 41–44. The two Wikisource pages are independent of each other and of sanskritdocuments.org; shlokam.org and sanskritdocuments.org agree in every letter, svara and reading (the recited text of the Taittirīya reciters), so they are not counted as independent of each other.
- **Kept, the recited text's readings where both Wikisource witnesses word otherwise** (each valid; the recording sings the first two, its transcript shows):
  - नुदमाना दुरुक्तान्, "driving away ill speech" (both: जुषमाणा); sung नुदमाना.
  - द्रविणो न मेधे (both: द्रविणेन मेधे); sung so.
  - the ॐ before the opening mantra and before मेधादेवी (both lack it).
  - दैवीं मेधा सरस्वती (both: दैवी). The base and its fellow agree on दैवीं᳚, the form the reciters' texts print; nothing shows it a slip of one copy, so it stands as printed (PLAYBOOK §2: where nothing settles a reading, the base stays).
  - सा मां मेधा सुप्रतीका जुषन्ताम् (both: जुषताम्), on the same ground.
- **Kept against one witness:** पुष्करस्रजा (the Mahānārāyaṇa: -स्रजौ; the Āraṇyaka -स्रजा, as ours); सा मां (the Mahānārāyaṇa: स मां, a slip); the Āraṇyaka's own recension of mantra 3 (अश्विनौ देवौ for अश्विनावुभौ, दैवी मेधा मनुष्यजा … सुरभिर्जुषताम् for दैवीं मेधा सरस्वती … सुरभिर्जुषताꣳ स्वाहा, अफ्सरासु for अप्सरासु) and its svaras on those words; its typed विच॑र््षणम्.
- **Svaras:** wherever the Āraṇyaka spells a word as we do, its svaras are ours.

## Word meanings
Every word has an entry in the shared dictionary (`library/glossary/sa.json`), checked in Monier-Williams and Apte. No commentary is at hand, so where a reading is open the dictionaries and the grammar decide, and no sense is put to any commentator. A word the recitation joins with a hyphen (the Taittirīya way) is one key, its words in `p`.

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the mantra's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. Where the words allow more than one reading:

| Mantra | Settled reading | Why |
|---|---|---|
| m01 | the meaning of Taittirīya Upaniṣad 1.4.1 in this library (`taittiriya-upanishad`), line for line: स्पृणोतु "strengthen", विचर्षणम् "able" | the same mantra has one meaning in every work; the opening mantra is that anuvāka, and its pieces (ॐ। / Om.) follow it |
| m02 | ब्रह्मा: a brāhmaṇa who knows the Veda, not the god Brahmā | beside ऋषि and आगतश्री, the masculine ब्रह्मन् of one who knows the Veda (Monier-Williams); the footnote says so |
| m02 | सा नो जुषस्व द्रविणो न मेधे: "O Medhā, such as you are, cherish us as wealth is cherished" | न after द्रविणः is the Vedic particle of comparison, "like", not a negative |
| m03 | मेधा: "medhā, the power of understanding and retaining knowledge", glossed at its first use | the word runs through the sūkta; the gloss is given once |
| m04 | आ … जगम्या: "may come", the optative of गम् with आ (आमां … जगम्या); जगती: "moving" | the line opens with आ मां, "to me"; the reading "to be approached" is left out; the shared entry gives the optative only |
| gayatri | हंस (first word): a vocative, "O Haṃsa" | it stands before हंसाय विद्महे as the call to the one addressed; the footnote gives Haṃsa and Paramahaṃsa as names of the Self |
