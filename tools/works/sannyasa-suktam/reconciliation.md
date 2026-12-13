# Saṃnyāsa Sūkta — how the text is settled

**Source of truth:** shlokam.org's page <https://shlokam.org/shloka/sanyasa-suktam.htm> (the owner's saved copy: scriptures-data, `hinduism/veda/yajurveda/krishna-yajurveda/aranyaka/sannyasa-suktam/printouts/shlokam/sanyasa-suktam.pdf`). Its verse blocks were read from the page as served (69,262 bytes, SHA-256 `2744c36952bafc415b60527978657028d2f99722274c89cccfdd14cc5de49415`) in the way `tools/works/shlokam.py` → `page` reads a page, into `source/sannyasa-suktam_raw.json` (the blocks' JSON, SHA-256 `c40308d8f53fab6fbac284e66714f9b9af6c44a458f8b4ca94f6dc4917cd96aa`). The page gives 4 verse blocks, each with the Devanagari (no svaras), a transliteration, an English rendering and notes.

## Method
1. **Extract.** For each verse block: the Devanagari and the transliteration after it, split at `<br>`, zero-width spaces removed. The page's English and notes are © their authors and are not kept in this repository.
2. **Second witness.** `source/settle.py` converts the page's transliteration back to Devanagari (`shlokam.tr2deva`) and compares it line by line (`shlokam.compare`). Every line agrees, save two where the transliteration divides the words before a vowel (amṛtatvam ānaśuḥ; yad antas tad upāsitavyam) as the Devanagari joins them: the same letters. The transliteration is the page's own copy of its Devanagari, so it shares the page's slips; the corrections rest on the metre, the grammar and the independent witnesses.
3. **Corrections** (`FIX`, below).
4. **The writing standard** (docs/PLAYBOOK.md §3) applies at export: ॥, Pāṇini's spelling, ꣳ (a Yajurveda text), the ISO 15919 transliteration made from the verse.

## Corrections (all in `source/settle.py` → `FIX`)

| Mantra | Page | Text used | Why |
|---|---|---|---|
| 3 | दहरं विपापं | दह्रं विपापं | The mantra is a triṣṭubh of 11 syllables a line: दहरम् gives 12 (द-ह-रं), दह्रम् 11. दह्र is the Vedic form of दहर, "small" (Monier-Williams). Both witnesses: दह्रं / द॒ह्र॒-. |
| 3 | पुरमध्यसग्म्स्थम् | पुरमध्यसꣳस्थम् | सꣳस्थम्, "abiding (in the midst of the city)", सम् + स्थ: the Yajurveda's ꣳ (typed ग्ं) is broken into ग्म्, which is no letter group of Sanskrit. Both witnesses: सꣳस्थम् / स॒ꣳ॒स्थम्. |
| 3 | तत्रापि दहरं गगनं विशोक | तत्रापि दह्रं गगनं विशोकम् | दह्रम्, as above (the metre; both witnesses). विशोक has lost its ending, a broken form: विशोकम्, agreeing with गगनम् ("the sorrowless space"), as the Mahānārāyaṇa reads; the Āraṇyaka reads विशोकस्तस्मिन् (विशोकः). The neuter agrees with the noun it qualifies, so the Mahānārāyaṇa's reading is taken. |

## Kept as the page has it
- **तद्यतयो विशन्ति** (mantra 1): both witnesses read यद्यतयो (relative: "which the ascetics enter"). The page's तद् ("that the ascetics enter") is a valid reading with the same sense; kept (PLAYBOOK §2: a valid reading of the base stays).
- **सुनिश्चितार्थाः** (mantra 2): as the Āraṇyaka; the Mahānārāyaṇa विनिश्चितार्थाः.
- **परामृतात्** (mantra 2): as the Āraṇyaka; the Mahānārāyaṇa परामृताः.
- **विपापं** (mantra 3): as the Mahānārāyaṇa; the Āraṇyaka विपाप्मम् (another form of the same word).
- **परवेश्मभूतं** (mantra 3): as the Āraṇyaka; the Mahānārāyaṇa वरवेश्मभूत.
- **यो वेदादौ** (mantra 4): as the Mahānārāyaṇa; the Āraṇyaka यद्वेदादौ.
- **Line division:** the page's four lines a mantra, each half-verse ending । and the mantra ॥.

## Svaras
The page has no svaras: they are the Taittirīya Āraṇyaka's (Sanskrit Wikisource's accented text, `source/svara_raw.txt`, made by `source/witnesses.py`), laid on the page's letters by `tools/works/svara_overlay.py`, which takes a mark only where the two texts have the same letters. The Āraṇyaka writes the mantras in the reciters' joined spelling, so the overlay leaves out the marks at these joins (`source/settle.py` → `SVARA_DIFF`): गुहायां विभ्राजते (गुहा॑याव्विँ॒भ्राज॑ते), तद्यतयो (यद्यत॑यो), the joins of mantra 2 (॒र्थास्सन्न्या॑सयो॒गाद्यत॑यश्शुद्ध॒सत्वाः᳚), दह्रं विपापं (द॒ह्र॒व्विँ॒पा॒प्मं), परवेश्मभूतं यत् (प॒रवे᳚श्मभूत॒य्यँत्), गगनं विशोकम् (ग॒गन॑व्विँशोक॒स्), यो (यद्वेदादौ, unmarked) and परः स (पर॑स्स). Where the Āraṇyaka's mark falls on a syllable of ours all the same, it is set by hand (`SVARA_FIX`): वि॒भ्राज॑ते (व्विँ॒), वि॒पा॒पं (व्विँ॒पा॒प्मं), and परः॑ (पर॑स्स: the syllable रः is marked, the mark after its visarga as in शान्तिः॑). The words where the two differ in letters (तद्/यद्, विपापं/विपाप्मं, सत्त्वाः/सत्वाः, यो/यद्) keep only the marks of their letters in common.

## The recording
Sri Sathya Sai Official's chant (`audio/sri-sathya-sai/`) opens with ॐ before mantra 1 (not in the page; not added, as the Upaniṣads' recordings' opening ॐ is not) and closes with ॐ शान्तिः शान्तिः शान्तिः, which is taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`, as the Nārāyaṇa Sūkta takes the Puruṣa Sūkta's धाता पुरस्तात् that its recording sings).

## Witnesses (`source/check.py`)
- **Sanskrit Wikisource, the Taittirīya Āraṇyaka with svaras** (`तैत्तिरीय-आरण्यकम्`, one page, no edition named): TA 10.10.3, न कर्म॑णा … म॒हेश्व॑रः.
- **Sanskrit Wikisource, the Mahānārāyaṇa Upaniṣad** (Āndhra recension, unaccented): anuvāka 12, verses 14–17. The two are independent transcriptions of different recensions.
- Every difference is listed in `source/check.py` (`EXPECTED`) and decided above.

## Word meanings
Every word has an entry in the shared dictionary (`library/glossary/sa.json`), checked in Monier-Williams and Apte.

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the mantra's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. Where the words allow more than one reading:

| Mantra | Settled reading | Why |
|---|---|---|
| m02 | वेदान्तविज्ञानसुनिश्चितार्थाः: "who, through the knowledge of the Vedānta, have well ascertained its meaning" | a bahuvrīhi whose meaning (अर्थ) is ascertained by the knowledge (विज्ञान) of the Vedānta |
| m02 | परामृतात् परिमुच्यन्ति: "are all wholly freed through the supreme immortal" | परामृत, "the best nectar, the immortal" (Monier-Williams); the ablative with the plural subject is of the cause or means. The reading in which they are freed from the world of Brahmā at the end of Brahmā's life is in the footnote |
| m02 | ब्रह्मलोके: the world of Brahman (Brahman itself) | the footnote gives the second reading, Brahmā's world |
| m04 | स्वरः: the sound, the syllable Om | spoken at the beginning of the Veda and established at its end; the shared entry gains the sense |
| m04 | तस्य प्रकृतिलीनस्य: "of that sound, when it is dissolved into prakṛti, its primal cause" | यो … स्वरः pairs with तस्य: the word refers to the sound of the first line |
