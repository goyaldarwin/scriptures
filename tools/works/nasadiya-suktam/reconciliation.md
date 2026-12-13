# Nāsadīya Sūkta — how the text is settled

**Source of truth:** sanskritdocuments.org's नासदीयसूक्तम् (ऋग्वेद), <https://sanskritdocuments.org/doc_veda/naasadiiya.html> (the owner's saved copy: scriptures-data, `hinduism/veda/rigveda/samhita/nasadiya-suktam/printouts/sanskritdocuments/naasadiiya.pdf`). The page was read as served (15,473 bytes, SHA-256 `aded1d50ecc4ee2fce35f82d320f7d3068c70804b0559808415b72a1ba6a944e`), its `pre#content` kept as text beside the PDF (`naasadiiya.txt`, SHA-256 `536505fb648623194a97076d949604de1563d62bb576fe09157620b8cf6c28fb`). The page gives the seven ṛks with svaras, each followed by A. L. Basham's English (© its publisher, never kept here).

## Method
1. **Extract.** `source/extract.py` keeps the lines with svaras: two per ṛk, the second closed by its number (॥ १॥). The English, the heading and the page's note are left out.
2. **Witness.** Sanskrit Wikisource's Ṛgveda 10.129 (raw wikitext; an excerpt kept: the header, the plain saṃhitā, and the accented ṛks its Sāyaṇa page gives before each pada-pāṭha; the page's SHA-256 and the excerpt's rule in its `.meta.json`). `source/check.py` compares every letter and every svara: **no difference**.
3. **Corrections:** none.
4. **The writing standard** (docs/PLAYBOOK.md §3) applies at export: ॥ and the compact number (॥१॥), Pāṇini's spelling, the ISO 15919 transliteration made from the verse, with the svaras as accents. The pluta ३ of आसी३त् (ṛk 5) stays, as printed.

## Kept as the page has it
- **ळ्ह** in गू॒ळ्हम् (ṛk 3), the Ṛgveda's ḷh, as both have it.
- **The line division:** two lines a ṛk, each half ending । and the ṛk ॥.

## The recording
Sri Sathya Sai Official's chant (`audio/sri-sathya-sai/`) sings the seven ṛks and closes with ॐ शान्तिः शान्तिः शान्तिः (its transcript), which is taken from the Medhā Sūkta (`[take medha-suktam shanti.end]`), as the Nārāyaṇa Sūkta takes the Puruṣa Sūkta's धाता पुरस्तात् that its recording sings.

## Witnesses
- **Sanskrit Wikisource**, Ṛgveda 10.129 (user-contributed; Sāyaṇa's text): independent of sanskritdocuments.org's encoding (Avinash Sathaye's). Letters and svaras agree throughout.
- **The owner's second PDF** ("Nāsadīya Sūkta", no site named): its English is Basham's and its order the page's; its Devanagari text layer is broken. Kept in scriptures-data, not counted as an independent witness.

## Word meanings
Every word has an entry in the shared dictionary (`library/glossary/sa.json`), checked in Monier-Williams and Apte.

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the ṛk's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. Where the words allow more than one reading:

| Ṛk | Settled reading | Why |
|---|---|---|
| all | the hymn's questions stay questions; the last line's doubt (यदि वा न वेद) stays a doubt | the hymn answers none of them |
| m01 | किमावरीवः: "what covered it?" | ā-√vṛ, the intensive; the reading "what stirred?" (√vṛt) is not well known enough for a footnote |
| m03 | आभु: "all-pervading" | "void" (Monier-Williams for this line) would say the same as तुच्छ्येन, "by the void", beside it |
| m05 | रश्मिः: "cord", the subject of the two questions | Monier-Williams "measuring cord"; it answers बन्धु, the bond, of ṛk 4 |
| m05 | रेतोधाः: "those who laid seed" | -धा, "placing, impregnating" (Monier-Williams), not "bearing" |
| m07 | दधे: "whether it was established or whether not", no agent named | naming one would answer what the hymn leaves open |
| m07 | सो अङ्ग वेद: "he surely knows" | अङ्ग stresses the verb; not "he alone" |
