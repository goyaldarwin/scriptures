# Nārāyaṇa Upaniṣad — how the text is settled

**Source of truth:** vignanam.org's Nārāyaṇa Upaniṣad, the page the owner named (<https://vignanam.org/english/narayana-upanishad.html>; his saved copy: scriptures-data, `hinduism/veda/yajurveda/krishna-yajurveda/upanishad/narayana-upanishad/printouts/vignanam/narayana-upanishad-english.pdf`). Its Roman-script page renders the accents as a broken glyph, so the text is the site's Devanagari page of the same text, <https://vignanam.org/devanagari/narayana-upanishad.html>, read as served (96,201 bytes, SHA-256 `35edb038601b955ff75f5dc723db29b3b5e44f22b3eb48f0e3a6c7690e0ef808`): the text of its stotram span, its `<br>` as line breaks, kept beside the PDF (`narayana-upanishad-devanagari.txt`, SHA-256 `ec3373bf435a59224c38084ad0ef7c4dfe4563eb0ba2b69d0b120bf472431f2e`). It gives the śānti, the Upaniṣad and the śānti again, with svaras, in the Taittirīya reciters' spelling (-ङ्क, -विँ, ग्ं, -स्स).

## Method
1. **Extract.** `source/extract.py` keeps every line of the page in order, grouped as the page groups them (a blank line between the lines of a passage, none between passages): the śānti, khaṇḍas 1, 2 and 3, khaṇḍa 4 with the phalaśruti, the śānti.
2. **Khaṇḍas.** The base prints no headings; the khaṇḍas are those of the witness (प्रथमः … चतुर्थः खण्डः), which fall exactly where the base begins a new passage. The base runs the fourth khaṇḍa's last words into the phalaśruti on one line (एतदथर्व शिरो॑यो-ऽधी॒ते प्रा॒तर॑धीया॒नो॒ रात्रिकृत-म्पाप॑-न्नाश॒यति ।); it is divided there, as the witness divides it (एतदथर्वशिरोयोऽधीते ॥, then विद्याऽध्ययनफलम् and the phalaśruti), and the khaṇḍa's last line ends ॥ (`source/settle.py` → `SPLIT`).
3. **The closing śānti**, printed again after the phalaśruti, is not an item: the work ends with its last verse (PLAYBOOK §3, the Kaṭha's rule).
4. **Correction** (`FIX`, below).
5. **The writing standard** (docs/PLAYBOOK.md §3) applies at export: ॥, Pāṇini's spelling, ꣳ (a Yajurveda text: the page's typed ग्ं), the ISO 15919 transliteration made from the verse, with the svaras as accents.

## Correction (`source/settle.py` → `FIX`)

| Khaṇḍa | Page | Text used | Why |
|---|---|---|---|
| 4 | तस्मात्तदिदा॑वन्मा॒त्रम् [तटिदाभमात्रम्] । | तस्मात्तटिदा॑भमा॒त्रम् । | तटिदाभमात्रम्, "having only the brightness of lightning" (तटित्, "lightning" + आभा + मात्र): तदिदावन् is no word of Sanskrit; the page itself prints the right form in brackets after it, and the witness reads तस्मात्तटिदाभमात्रम्. The svaras stay on the same syllables (दा॑, मा॒), the words having as many. |

## Kept as the page has it
- **कालश्च नारायणः** (khaṇḍa 2): the witness has a bare नारायणः there, a word dropped.
- **ऊर्ध्वश्च** (khaṇḍa 2): the witness ऊर्ध्वंश्च, a slip.
- **ओम् । अथ नित्यो** (khaṇḍa 2): the witness ॐ ।; the same syllable.
- **नम इति** (khaṇḍa 3, twice): the witness नमो इति. Both are found; the base's stands.
- **ब्रह्मण्यो मधुसूदनोम्** (khaṇḍa 4), without the line ब्रह्मण्यः पुण्डरीकाक्षो ब्रह्मण्यो विष्णुरच्युत इति that the witness has after मधुसूदनः (the witness's own variant note gives the base's ब्रह्मण्यो मधुसूदनओम्); the recording does not sing the line (its transcript goes from मधुसूदनोम् to सर्वभूतस्थम्).
- **कारणरूपमकार परब्रह्मोम्** (khaṇḍa 4): the witness परं ब्रह्म ॐ, the same words.
- **The phalaśruti without तत्सायंप्रातरधीयानोऽपापो भवति**, a line the witness has after the evening's; the recording does not sing it (its transcript goes from दिवसकृतं पापं नाशयति to माध्यन्दिन…).
- **पञ्चपातकोपपातकात्** (phalaśruti): the witness पञ्चमहापातकोपपातकात्, "from the five great sins and the lesser". पञ्चपातक, "the five sins", is a valid word of the same sense; kept.
- **The reciters' spellings and spacing:** -ङ्क, -म्प, -न्न joined by a hyphen, -विँ, -यँ, -लँ, ग्ं, -स्स, -ऽ for the avagraha; सर्व वेद पारायण पु॑ण्यं; एतदथर्व शिरो॑यो-ऽधी॒ते.

## The recording
Sri Sathya Sai Official's chant (`audio/sri-sathya-sai/`) sings the śānti, the four khaṇḍas and the phalaśruti as the base has them, and the śānti again at the end, which is not an item (above): the last verse stays lit through it. It sings तस्मात्तदिदावन्मात्रम्, the base's printed word, where the text has the corrected तटिदाभमात्रम् (above); the text is never changed to a recording (PLAYBOOK §2, §8).

## Witness (`source/check.py`)
- **sanskritdocuments.org's नारायणोपनिषत् अथवा नारायण अथर्वशीर्ष** (doc_upanishhat/nArAyaNopaniShat.html, encoded and proofread by Sunder Hattangadi; unaccented): independent of vignanam.org's text. Its khaṇḍa headings, its bracketed notes (एतदृग्वेदशिरोऽधीते and the like, a bhāṣya's reading), its variant note, the heading विद्याऽध्ययनफलम् and its closing dhyāna śloka (शान्ताकारं भुजगशयनं …) are not the Upaniṣad's text and are not compared. Every difference is listed in `source/check.py` (`EXPECTED`) and decided above.
- The owner's Roman-script copy of the base (vignanam.org's English page) is the same site's text and is not counted as another witness.

## Word meanings
Every word has an entry in the shared dictionary (`library/glossary/sa.json`), checked in Monier-Williams and Apte.

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` rest on the words, their grammar and Monier-Williams and Apte; no reading is put to any commentator. Where the words allow more than one reading:

| Khanda | Settled reading | Why |
|---|---|---|
| k3 | अनपब्रुवः: "free from reproach" | अपब्रुव, "speaking ill, reproach" (Monier-Williams), with अन्-; it qualifies the one who reaches his full span of life |
| k3 | प्राजापत्यम्: "lordship over offspring" | "relating to Prajāpati", in a list of worldly gains beside wealth and cattle; the shared entry gives both senses |
| k4 | ब्रह्मण्यः: "friend of the Veda and the brāhmaṇas" | ब्रह्मण्य, "devoted to sacred knowledge or to brāhmaṇas" (Monier-Williams; Apte), said of Devakī's son and Madhusūdana |
| k4 | तानेकधा समभरत्: "He brought them together as one", the subject the Puruṣa of the first line | the sentence's verb has no other subject; the three sounds (तान्) are its object |
