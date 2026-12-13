# Samāna Sūkta — how the text is settled

**Source of truth:** sanskritdocuments.org's संज्ञानसूक्त, <https://sanskritdocuments.org/doc_veda/sangyaanasuukta.html> (the owner's saved copy: scriptures-data, `hinduism/veda/rigveda/samhita/samana-suktam/printouts/sanskritdocuments/sangyaanasuukta.pdf`). The page was read as served (11,958 bytes, SHA-256 `7fed7ff512a9fa843f474446a1e7d51de460606831d21836c22a3d6490841a54`), its `pre#content` kept as text beside the PDF (`sangyaanasuukta.txt`, SHA-256 `b902d446d552bfa29cf7de04bc0937c11d46fdd8c0dbcac684239b5de6626c25`). It gives the anukramaṇī (ṛṣi Saṃvanana; devatā Agni for ṛk 1, saṃjñāna for 2–4; the metres) and the four ṛks with svaras, each closed by its Ṛgveda address.

## Method
1. **Extract.** `source/extract.py` keeps the ṛks' lines as printed; the heading, ॥ ॐ ॥, the anukramaṇī lines and the credits are not recited and are left out.
2. **Numbers.** Each ṛk ends with its own number (॥१॥ … ॥४॥) in place of the page's address (॥ १०.१९१.०१ …), which `by` and the README give: a verse's number is its own (PLAYBOOK §3).
3. **Witness.** Sanskrit Wikisource's Ṛgveda 10.191 (raw wikitext, the whole page; its SHA-256 in its `.meta.json`): the accented ṛks its Sāyaṇa page gives before each pada-pāṭha. `source/check.py` compares every letter and every svara: the letters agree throughout.
4. **Corrections:** none.
5. **The writing standard** (docs/PLAYBOOK.md §3) applies at export.

## Svaras: ᳚ and ॑
Where an udātta follows an independent svarita, the Ṛgveda marks the svarita specially (the kampa); the page writes it ᳚ (विश्वा᳚न्य॒र्य, मनां᳚सि, पूर्वे᳚, चि॒त्तमे᳚षाम्, म᳚न्त्रये, ह॒विषा᳚, आकू᳚तिः, यथा᳚), the witness ॑ like any other svarita. The same svarita on the same syllable, marked two ways: the page's ᳚ is kept (the eight places are in `source/check.py`, `EXPECTED`).

## Kept as the page has it
- **The line division:** two lines a ṛk; the triṣṭubh (ṛk 3) in four, as the page prints its quarters.
- **ळ** in इ॒ळस्प॒दे (ṛk 1), the Ṛgveda's ḷ, as both have it.

## The recording
Sri Sathya Sai Official's chant (`audio/sri-sathya-sai/`) sings the four ṛks and closes with ॐ शान्तिः शान्तिः शान्तिः (its transcript), taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`), as the Nārāyaṇa Sūkta takes the Puruṣa Sūkta's धाता पुरस्तात् that its recording sings.

## Witnesses
- **Sanskrit Wikisource**, Ṛgveda 10.191 (user-contributed; Sāyaṇa's text): independent of sanskritdocuments.org's encoding (Sunder Hattangadi's).

## Word meanings
Every word has an entry in the shared dictionary (`library/glossary/sa.json`), checked in Monier-Williams and Apte.

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the ṛk's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. Where the words allow more than one reading:

| Ṛk | Settled reading | Why |
|---|---|---|
| m01 | संसमिद्युवसे … विश्वान्यर्य आ: "you, the lord, unite all things fully together" | सम्-√यु, "unite, join" (Monier-Williams; also "take into oneself"); अर्यः "lord" (Monier-Williams: master); सं सम् इत् emphatic; विश्वानि all things. The other senses (Agni taking the offerings into himself; अर्य "kind") are not well known enough for a footnote |
| m03 | अभि मन्त्रये वः: "to you all I address one mantra" | Monier-Williams, abhi-√mantr, cites this verse: to address a mantra (acc.) to someone (dat.) |
| m03 | समानेन वो हविषा जुहोमि: "with one oblation I make offering for you" | वः dative, as in the line before; "your one oblation" (genitive) says the same |
| all | समान "एक" / "one", सम्- "मिलकर" / "together", the same word throughout | one word for one word of the hymn |
