# Reconciliation: the Mahābhārata and its source

The base is the owner's Gita Press e-books (codes 32–37). Every change below is one the book itself settles (its own sequence of numbers, its Hindi, its own counts) or a fault of the e-book's encoding, never a reading taken from another edition, but for one garbled word settled by a witness (below). Every place is listed, with what the book has and what the text has, in `source/check.md` (made by `source/make_text.py` with the text); the rules are these.

## The e-book's encoding
- **Lost virāmas.** Between two consonants the e-book often has a zero-width joiner where the virāma belongs (बुद्ध‍या for बुद्ध्या, वह‍ने for वह्ने, द्व‍यधिक for द्व्यधिक: 925 places in the verses), or a zero-width non-joiner before य (विद्ध‌यनादी for विद्ध्यनादी). The joiner is read as the virāma it stands for (`source/epub.py` → `joiners`). Every other joiner only steers the glyphs (भगवान्‌, महद्‌दिव्यं, a non-joiner before र) and is dropped; the letters are the same.
- **The ½ of a verse number** is an image in the e-book (॥ ८½ ॥); it is written ½.
- **Marks:** ।। is ॥ (the standard), word joiners and no-break spaces are spaces; an ASCII colon typed for the visarga in a verse (सोमपा:) is ः (11 places).
- **Styles set by mistake** are read by what the block is: Sanskrit prose set in the Hindi paragraph's style (6 passages: Vana 192 (two), Śānti 190, Śānti 342 (three)) is prose; Hindi set in the prose's bold (3 paragraphs) is Hindi; a speaker's line set as a paragraph is a speaker's line; closing words set as prose are closing words. A verse that ends "। २३ ॥", "॥ ११।" or "॥ ३५" ends ॥ २३ ॥ (11 places).
- **A half verse printed after the number at an adhyāya's end** (its Hindi covers both) is a line of the verse before it (Droṇa 60, 112, 138; Anuśāsana 96).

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
- **Likely misprints of the e-book's Sanskrit** (`source/misprints.tsv`: verse, as printed, as it probably should be) stand in the text as printed until a printed copy settles them; where the printed word gives no sense, the English follows the word the Hindi reads.
- **A verse the book prints twice among the Gītā's notes** (Bhīṣma 34.41 and 39.1) has the same English both times.
- **Two passages are missing from the text,** set by the e-book in the Hindi paragraph's style: Nārada's prose hymn of two hundred names (after Śānti 338.3) and Vana 199.18. They can be read in the Hindi meaning there, and have no English.
