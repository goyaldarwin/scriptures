# Reconciliation: the Mahābhārata and its source

The base is the owner's Gita Press e-books (codes 32–37). Every change below is one the book itself settles (its own sequence of numbers, its Hindi, its own counts) or a slip of the e-book's typing, never a reading taken from another edition: where editions differ, Gita Press's reading stays. Every place is listed, with what the book has and what the text has, in `source/check.md` (made by `source/make_text.py` with the text); the rules are these.

## The e-book's encoding
- **Lost virāmas.** Between two consonants the e-book often has a zero-width joiner where the virāma belongs (बुद्ध‍या for बुद्ध्या, वह‍ने for वह्ने, द्व‍यधिक for द्व्यधिक: 925 places in the verses), or a zero-width non-joiner before य (विद्ध‌यनादी for विद्ध्यनादी). The joiner is read as the virāma it stands for (`source/epub.py` → `joiners`). Every other joiner only steers the glyphs (भगवान्‌, महद्‌दिव्यं, a non-joiner before र) and is dropped; the letters are the same.
- **The ½ of a verse number** is an image in the e-book (॥ ८½ ॥); it is written ½.
- **Marks:** ।। is ॥ (the standard), word joiners and no-break spaces are spaces; an ASCII colon typed for the visarga in a verse (सोमपा:) is ः (11 places).
- **Styles set by mistake** are read by what the block is: Sanskrit prose set in the Hindi paragraph's style (8 passages: Vana 192 (two), Vana 199.18, Śānti 190, Śānti 338 (Nārada's hymn of two hundred names, which the book leaves unnumbered: `12.338.stotra`), Śānti 342 (three)) is prose; Hindi set in the prose's bold (4 paragraphs, with the bracketed line after Virāṭa 46.24) is Hindi; a picture's caption set as a verse line (Bhīṣma 26.7) is left out; a speaker's line set as a paragraph is a speaker's line; closing words set as prose are closing words. A verse that ends "। २३ ॥", "॥ ११।" or "॥ ३५" ends ॥ २३ ॥ (11 places).
- **A half verse printed after the number at an adhyāya's end** (its Hindi covers both) is a line of the verse before it (Droṇa 60, 112, 138; Anuśāsana 96).

- **The nasal l** typed after its vowel (सर्वाल्लोँकान्, ईप्सिताल्लँभते) is written where it is said (सर्वाँल्लोकान्, ईप्सिताँल्लभते), as the book prints it elsewhere; **a line break's hyphen** left inside prose (शमयितु-मन्तरेण) goes (`source/make_text.py`, 92 lines).
- **A verse broken in two:** fifteen verses have their first lines closed with ॥ as if they were a verse of their own (Bhīṣma 34.41, the Gītā's यद् यद् विभूतिमत् सत्त्वं). They stand outside the brackets of the dākṣiṇātya reading and the book counts none in the adhyāya, so they open the numbered verse after them (`source/make_text.py`, `OPENS`).

## Misprints
- **Every line was laid beside three other editions** (`source/witness.py`): the Calcutta text printed with Dutt's English (D), the Kumbakonam edition (K) and the critical edition (B); the Gītā's adhyāyas and the Viṣṇu Sahasranāma beside this library's own. Each difference that could be a slip of the typing was judged by one reader and read again by another, from the letters, the grammar, the book's Hindi and the editions.
- **Corrected:** about 2,300 slips, each in `source/corrections.json` with the word as printed, the word as it should be, and why (the editions that have it are named by their letters): a word that is not Sanskrit (श्रीतुं for श्रोतुं), a letter or a mark lost or doubled (गुढम for गूढम), a form the sentence cannot take (भवन्तों for भवन्तो).
- **Left as printed:** another edition's different word, epic grammar, and spellings the dictionaries allow (निष्ठानक, शिविर, बालखिल्य beside वालखिल्य).
- **Open** (`source/misprints.tsv`, 25): words that can stand, or where the evidence does not decide between two; a printed copy of the book settles them.

## Verse numbers
- **A misprinted number** that breaks the run while its neighbours keep it (… १२, ५३, १४ … in Virāṭa 1) is corrected to its place in the run, and the printed number with it (17 places, each listed with its neighbours in `source/check.md`).
- **A verse printed without its number** between n and n+2 (a bare ॥, outside brackets), whose Hindi names n+1, or a run of such verses that fills a gap exactly (a list of names in Ādi 116), is numbered (6 places).
- **A verse the book numbers twice** (16 and 16½ in Vana 176) keeps both, as printed.
- **Adhyāya numbers** follow the book's order in each parva; where its closing words print another number (Bhīṣma 30 "६", Bhīṣma 93 "१३"), the closing words keep it as printed.

## The dākṣiṇātya reading
- The book prints the southern reading among the numbered verses, without numbers: in ( … ) through most of the epic, and without brackets in the long passages of the Anuśāsana (13, 96, 145) and Āśvamedhika (92). Every unnumbered verse is an item of its own (`dshloka`, `dgadya`), the brackets left out (the type says what it is). Its count is checked against the one the book prints under the adhyāya (462 counts: 460 agree within one śloka; Ādi 80 and Virāṭa 3 count about two ślokas more than the unnumbered lines the book prints there; the text keeps what is printed).
- Where a passage opens inside a numbered verse (between its halves), the numbered verse stays whole and the passage follows it. Where the book leaves a bracket open, the next numbered verse closes it (Sabhā 38, Vana 157, Vana 233). A bracket closed inside a line ends the passage there (a prose passage in Vana 199; elsewhere before the line's daṇḍa). A bracket opened while one is open (Ādi 123) ends the first passage in a half verse.

## What is left out
- The pictures and their captions; the Gītā verse printed under a picture (Udyoga 7); the tables of verse counts after the Vana and Virāṭa parvas and at the end; the Bhārata-sāvitrī printed on the last page of each volume (it is in the text at Svargārohaṇa 5.60–64); the "श्रवण-महिमा" printed after the Droṇaparva, which repeats its last adhyāya's last three verses.
- The Sanskrit closing words of Udyoga 95, which the book does not print (its Hindi closing words are there): the adhyāya has no `iti` item.
- The book's bracketed titles inside a few long dākṣiṇātya passages (95) are not shown yet (they need English).

## Hindi and notes
- Copied as printed; each paragraph under the last verse its mark names (27 marks name a verse its paragraph does not follow, a misprint of the mark: the paragraph stays under the verse it follows, its mark as printed); a paragraph printed before its verse ends joins the next one (the Vālmīki Rāmāyaṇa's rule). A paragraph after the last verse of an adhyāya with its verse still running on (4) goes under the verses before it.
- **Three stray marks taken out of a verse** (`source/corrections.json`), each a slip of the e-book that opens and never closes: Vana 192.3 and 236.22 begin a line with ‘, the Hindi paragraphs' continuing-speech mark (no other Sanskrit verse of those adhyāyas has one); Anuśāsana 61, the dākṣiṇātya line after verse 9, prints “ज्ञानदानांशभाग् (भवेत् ।)” inside the passage's own ( … ), a second “(” that closes nowhere before भवेत्, the line's own word (the half-verse needs its two syllables; the Hindi reads भागी होता है). `library.py` refuses a verse whose brackets or quotation marks do not close.
- **Four broken letters** (`source/corrections.json`), each two vowel signs on one letter as the e-book types them (`library.py` refuses one): Udyoga 191.6 जगााम → जगाम; Droṇa 25.47 द्रोणायाभिुमुखं → द्रोणायाभिमुखं (as the book prints the phrase elsewhere in the parva); Droṇa 140.16 बाणैर्निश्तिैर् → बाणैर्निशितैर् (sharpened arrows: the Hindi तीखे बाणोंद्वारा); Āśramavāsika 36.37 युधिाष्ठिरम् → युधिष्ठिरम्. Each is read in the book's Hindi of its verse.
- **Two corrections of a verse by hand** (`source/corrections.json`), each a word the e-book's glyphs garbled: Śalya 46.39 तथद्ध्र्या → तथर्द्ध्या (तथा + ऋद्ध्या, as the Hindi reads it); Ādi 2.129 शाङ्गर्या → शार्ङ्ग्यां (Sørensen's index of the Mahābhārata, from the Calcutta edition, the vulgate Gita Press follows: *maharṣer Mandapālasya śārṅgyāṃ tanayasambhavaḥ*; the critical edition śārṅgyaṃ; the book's Hindi शार्ङ्गी पक्षीके गर्भसे).

## English
- **Ours, from the verse.** Gita Press's Hindi helps with the sense, but where it explains, softens or differs, the English keeps the plain Sanskrit. Every place where a choice was made is in `source/readings_en.tsv` (verse, what ours says, what Gita Press or the dictionaries say).
- **The Gītā's verses** are the library's one Gītā's (`README.md`, Structure), so seven words there are that text's valid readings where Gita Press prints another: 1.19 अभ्यनुनादयन् (व्यनुनादयन्), 2.64 विमुक्तैः (वियुक्तैः), 8.7 असंशयः (असंशयम्), 13.21 कार्यकारण (कार्यकरण), 14.23 इत्येवं (इत्येव), 18.25 अनपेक्ष्य (अनवेक्ष्य), 18.68 य इदं (य इमं); and 13.1, Arjuna's question, which Gita Press's Mahābhārata does not number, is left out here.
- **A verse the book prints twice** (Bhīṣma 39.1, again among the notes after 39.2) stands once.
