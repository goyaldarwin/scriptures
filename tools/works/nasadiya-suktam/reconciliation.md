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
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the ṛk's words, their grammar and Monier-Williams and Apte; no reading is put to any commentator.
