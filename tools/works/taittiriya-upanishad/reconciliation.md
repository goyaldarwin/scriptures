# Taittirīya Upaniṣad — how the text is settled

**Source of truth:** the shlokam.org page <https://shlokam.org/text/taittiriya-upanishad.htm>, allowed by the owner. Its HTML (fetched 2026-11-14) is in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/upanishad/taittiriya-upanishad/printouts/shlokam/taittiriya-upanishad.html`. It has 54 verse blocks, numbered vallī.anuvāka.paragraph (2.0.x and 3.0.x for the openings of vallīs 2 and 3). Each block has the Devanagari (`div.detail-sanskrit`), the page's transliteration (the `div.detail-text` after it), a colloquial spelling and an English translation. There are no svaras.

## Method
1. **Extract.** `source/extract.py` parses the HTML (not the rendered page): each block's Devanagari and transliteration, split at `<br>`, zero-width spaces removed. Only these two are kept; the page's English is not in this repository.
2. **Two witnesses.** `source/settle.py` turns the transliteration back into Devanagari (`source/taittiriya_text.py`) and compares every line, letters only. The two agree in every line but nine, and those differ only in how they write the sāman's pluta and one anusvāra (the transliteration's hāāāvu, ṛtāāāsya, '''ham for हा३वु, ऋता३स्य, ऽ३हम; ahaṃśloka for अहꣳश्लोक; adhilokam adhi- with a space): `WITNESS` names them, and settle.py stops if any other line differs. The two scripts come from one edition, so their agreement shows the extraction is right, not that the edition is: a slip they share is corrected below where the grammar, the sense or the Upaniṣad's own parallel lines show it is wrong (PLAYBOOK §2).
3. **Titles left out.** 21 blocks open with an editor's title (प्रथमा शीक्षावल्ली, संहितोपासनम्, व्याहृत्युपासनम् …; `PAGE_TITLES` in settle.py). They are not the Upaniṣad's words and are not recited; our own topic titles stand in their place.
4. **The library's standard** (PLAYBOOK §3) is applied by the exporter: ꣳ before श ष स ह र (a Yajurveda text), a word-final ं before a vowel as म् (2.8.3 शतं आजानजानां → शतम् आजानजानां), the class nasal, ॥ and compact numbers (॥१॥), and the ISO 15919 transliteration made from the verse.

## Witnesses
Five web witnesses are compared with every paragraph by `source/check.py` (raw downloads in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/upanishad/taittiriya-upanishad/printouts/<site>/`, each with its `.meta.json`; `source/witnesses.py` makes `source/witness/<site>.txt` from them):
- **Vedic Heritage Portal** (`vedicheritage/`, the three vallīs, accented): the page's own text with its svaras. It has every slip the page has (सर्वेलोक, अधिजौतिषम्, अन्तहृदय, पाङ्क्तग्, भुतानि, आनन्दाध्येव, एदद्वा, लोकन्, तदात्मान …): the page is this text with the svaras taken out, so the two count as **one** witness. It runs 2.3 and 2.4 into one paragraph.
- **IIT Kanpur Heritage** (`iitk/`, text TTU, the primary मूल of each ref): independent of the page; many typing slips (ए and a final म्'s virama dropped, ध्द for द्ध, रू for रु, ड्ग for ङ्ग). Its ref 1.5.2 holds 1.5.3 again, so it lacks 1.5.2 (`check.py` → `LACKS`); it has no śānti pāṭhas for vallīs 2 and 3.
- **upanishads.org.in** (`upanishads-org/`, one page per anuvāka): close to the page (it shares उत्तराहनूत्तररूपम्, उपास्व), with fewer slips; no ॐ before the śānti pāṭhas, and हरिः ॐ around them (left out, as an invocation).
- **Sanskrit Wikisource** (`wikisource/`, with Śaṅkara's bhāṣya in vallīs 2 and 3): shares some of the page's slips (अधिजौतिषम्, आनन्दाध्येव, एदद्वा, लोकन्, पितृणां), so it and the page have a common digital ancestor; its own slips are many in 1.11 and 2.6.
- **GRETIL** (`gretil/sa_taittirIyopaniSad-zaMkarabhASya.xml`, Motilal Banarsidass 1964, with Śaṅkara's bhāṣya; IAST, read into Devanagari by `source/taittiriya_text.py`): shares several of the page's slips too (सर्वे लोक, सर्वे प्राण, चतुर्ध, सुमेध, तत्वेव, भुतानि, एदद्वै, लोकन्); its bhāṣya often quotes the right form.
- **How they weigh.** IIT Kanpur and upanishads.org.in are the witnesses independent of the page's slips; GRETIL and Wikisource are half-independent. A correction needs the page to be clearly wrong (a non-word, a broken form or sandhi, a member that breaks its list) and the witnesses to give the right form; a valid reading of the page stays.
- **What is compared.** Each anuvāka as one run of letters (the witnesses divide some anuvākas into paragraphs differently); the śānti pāṭhas of vallīs 2 and 3 where a witness has them. Not compared: the closing words of anuvākas and vallīs, which the witnesses word differently; spacing, daṇḍas, numbers, the avagraha (written or not), the nasal spellings the standard folds.
- **The witnesses' own readings** (`source/witness-readings.tsv`: witness, our paragraph, the witness's letters, ours, kind). Kinds: `own` (the witness's slip or variant: IIT Kanpur 126, GRETIL 33, Wikisource 18, the Vedic Heritage Portal 6, upanishads.org.in 4), `page` (the witness has the page's reading, which the text corrects: the Vedic Heritage Portal 17, GRETIL 8, Wikisource 4, IIT Kanpur 1, upanishads.org.in 1), `omits` / `adds` (Wikisource leaves out a sentence of 2.8.2; GRETIL adds a line शामायन्तु ब्रह्मचारिणः स्वाहा in 1.4.2–3; IIT Kanpur adds ऋतुं वदिष्यामि in 1.1.1). The lines are made by `check.py --write` only after each difference is reviewed; `check.py` then finds **no unexplained difference** with any witness.

## Corrections (source/settle.py → FIX)

| Where | Page (both scripts) | Text | Why |
|---|---|---|---|
| 1.3.1 | आकाशः सन्धिः वायुः सन्धानम् | आकाशः सन्धिः । वायुः सन्धानम् | The daṇḍa is in the page's transliteration (sandhiḥ. vāyuḥ) and between every other pair of the list. |
| 1.3.1 | उपनिषदम् व्याख्यास्यामः | उपनिषदं व्याख्यास्यामः | A word-final m before a consonant is the anusvāra (Pāṇini 8.3.23; PLAYBOOK §3), as everywhere else on the page. |
| 1.3.2 | अथाधिजौतिषम् | अथाधिज्यौतिषम् | A dropped य: the same paragraph closes इत्यधिज्यौतिषम्, and 1.3.1 lists अधिज्यौतिषम्. |
| 1.3.4 | इतीमामहासꣳहिताः | इतीमा महासꣳहिताः | A missing space: इमाः महासंहिताः, as the next line writes एता महासꣳहिता. |
| 1.3.4 | वे`द | वेद | A stray accent mark (both scripts). |
| 1.5.1 | सर्वेलोक महीयन्ते | सर्वे लोका महीयन्ते | सर्वे needs the plural लोकाः (लोका before म); the page itself has सर्वे वेदा and सर्वे प्राण… in the next two paragraphs. |
| 1.5.2 | सर्वेवेदा | सर्वे वेदा | A missing space. |
| 1.5.3 | सर्वे प्राण महीयन्ते | सर्वे प्राणा महीयन्ते | The plural प्राणाः, as सर्वे वेदा. |
| 1.5.3 | चतस्रश्चतुर्ध | चतस्रश्चतुर्धा | The adverb चतुर्धा, "fourfold"; चतुर्ध is no word here. |
| 1.5.3 | सर्वेऽस्मैदेवा | सर्वेऽस्मै देवा | A missing space (अस्मै देवाः). |
| 1.6.1 | एषोऽन्तहृदय | एषोऽन्तर्हृदय | अन्तः + हृदय: the र् is dropped. |
| 1.6.2 | प्राचीन योग्योपास्व | प्राचीन योग्योपास्स्व | उप + आस् + स्व, the imperative: IIT Kanpur, GRETIL and Wikisource read उपास्स्व, and so does Śaṅkara (prācīnayogya, upāssva); only the page, the Vedic Heritage Portal and upanishads.org.in drop an s. |
| 1.7.1 | चर्ममाꣳस स्नावास्थि | चर्ममाꣳसꣳ स्नावास्थि | Every member of the list is a nominative (चर्म, स्नावा, अस्थि, मज्जा): माꣳसम्, ꣳ before स. All four other witnesses read मांसं. |
| 1.7.1 | पाङ्क्तग् स्पृणोतीति | पाङ्क्तꣳ स्पृणोतीति | The page writes the anusvāra before a sibilant as ꣳ (gͫ) everywhere else; here only the g of it is left. |
| 1.8.1 | ॐꣳशोमिति | ओꣳशोमिति | ॐ already holds the nasal; with ꣳ after it the nasal is written twice. The syllable is ओꣳ (om̐ before श). |
| 1.9.1 | सत्यवचा राथी तरः | सत्यवचा राथीतरः | One name, Rāthītara (as पौरुशिष्टिः and नाको मौद्गल्यः after it). |
| 1.10.1 | सुमेध अमृतोक्षितः | सुमेधा अमृतोक्षितः | The predicate of (अहम्) अस्मि is the nominative सुमेधाः, सुमेधा before a vowel; सुमेध is no nominative. |
| 1.11.1 | आचार्योन्तेवासिनम् | आचार्योऽन्तेवासिनम् | आचार्यः + अन्तेवासिनम्: the avagraha is dropped. |
| 1.11.2 | त्वयोपास्यानि ।नो | त्वयोपास्यानि । नो | Spacing. |
| 1.11.4 | इत्येकादशऽनुवाकः | इत्येकादशोऽनुवाकः | एकादशः + अनुवाकः, as every other anuvāka closes. |
| 2.1.1 | ओषधीभ्योन्नम् | ओषधीभ्योऽन्नम् | ओषधीभ्यः + अन्नम्: the avagraha is dropped. |
| 2.6.1 | कश्चन गच्छती | कश्चन गच्छती३ । | The question's pluta, as its pair कश्चित्समश्नुता३ उ: गच्छती with a long ई is the plutated गच्छति, whose ३ is dropped; the daṇḍa closes the question as every line does. |
| 2.6.1 | बहुस्यां | बहु स्यां | Two words, "may I be many". |
| 2.7.1 | तदात्मान स्वयमकुरुत | तदात्मानꣳ स्वयमकुरुत | The accusative आत्मानम्, ꣳ before स; आत्मान is no form. |
| 2.7.1 | तत्वेव | तत्त्वेव | तत् + तु + एव. |
| 2.8.2 | पितृणां (twice) | पितॄणां | The genitive plural of पितृ has a long ॄ; GRETIL and upanishads.org.in read पितॄणां (IIT Kanpur and Wikisource share the page's short ृ). |
| 2.9.1 | आत्मान स्पृणुते (twice) | आत्मानꣳ स्पृणुते | As 2.7.1. |
| 3.2.1 | भुतानि | भूतानि | A typing slip; भूतानि in 3.1, 3.3–3.6. |
| 3.6.1 | आनन्दाध्येव | आनन्दाद्ध्येव | As अन्नाद्ध्येव, प्राणाद्ध्येव, विज्ञानाद्ध्येव (आनन्दात् + हि + एव). |
| 3.10.1 | एदद्वा | एतद्वा | As एतद्वै in the two lines before. |
| 3.10.1 | अन्ततोऽस्मा अन्न राध्यते | अन्नꣳ राध्यते | As अन्नꣳराध्यते in the lines before. |
| 3.10.5 | इमाँल्लोकन्कामान्नी | इमाँल्लोकान्कामान्नी | The accusative plural लोकान्, as इमान्. |
| 3.10.5 | हा ३ वु हा ३ वु हा ३ वु | हा३वु हा३वु हा३वु | The pluta mark joined to its syllable, as the page writes ऋता३स्य and समश्नुता३. |
| 3.10.6 | अहमन्नादोऽ३हमन्नादोऽ३अहमन्नादः | अहमन्नादोऽ३हमन्नादोऽ३हमन्नादः | The second repetition written as the first: the avagraha already stands for the elided अ. |
| 3.10.6 | मा३अऽवाः | मा३ऽवाः | The same: मा + अवाः, the अ elided and marked by ऽ. |
| every सह नाववतु | तेजस्विनावधीतमस्तु (2.0.1, 2.9.1, 3.0.1) | तेजस्वि नावधीतमस्तु | तेजस्वि नौ अधीतम्: the page itself divides the words so in the सह नाववतु it prints after 3.10.6, and the library's Kaṭha writes it so. One śānti pāṭha, one spelling. |

## Kept as the page has it
- **Readings the witnesses part on, where the page's is valid** (`source/witness-readings.tsv`): उत्तराहनूत्तररूपम् (1.3.4; upanishads.org.in and the Vedic Heritage Portal with the page; IIT Kanpur, GRETIL and Wikisource उत्तरा हनुरुत्तररूपम्); अन्तर्हृदय (1.6.1; IIT Kanpur and upanishads.org.in; GRETIL and Wikisource अन्तरहृदय); आशिष्ठो दृढिष्ठो (2.8.1; GRETIL, upanishads.org.in and Śaṅkara, dṛḍhiṣṭho dṛḍhatamaḥ; IIT Kanpur and Wikisource द्रढिष्ठो); ना३भाइ (3.10.6; the four others ना३भायि, the same pluta written another way); सुवर्न ज्योतीः (3.10.6; Wikisource सुवर्णज्योतीः, GRETIL ज्योतिः).
- **शीक्षा** with a long ī (ॐ शीक्षां व्याख्यास्यामः, इत्युक्तः शीक्षाध्यायः, शीक्षावल्ली): the page's spelling in the text and the closing words alike, a valid Vedic form; the part's title follows it.
- Words written together that the grammar allows either way: अनुकृतिर्हस्म, अप्योश्रावयेत्याश्रावयन्ति, आमायन्तु, प्रमाभाहि प्रमापद्यस्व, भूरिविश्रुवम्, य एषस्तन, प्राचीन योग्योपास्व, ओमितीदꣳसर्वम्, इदꣳसर्वम्, प्रवचनꣳसन्धानम्.
- कदाचनेति (2.4.1) beside कुतश्चनेति (2.9.1): the Upaniṣad has both.
- The pluta in the sāman of 3.10.6 (ऋता३स्य, ना३भाइ, मा३ऽवाः, अदन्तमा३द्मि, अभ्यभवा३म्) and the page's ऽ३ order in अहमन्नादोऽ३हम्.

## Structure (not on the page as such)
- **ब्रह्मविदाप्नोति परम् is the first paragraph of anuvāka 2.1.** The page prints it as a block of its own (2.0.2, under the title उपनिषत्सारसङ्ग्रहः, with no number) and starts 2.1 at तस्माद्वा एतस्मादात्मन; the anuvāka's one number, ॥१॥, closes तदप्येष श्लोको भवति after both. The tradition reads them as one paragraph, the first of the Brahmānandavallī's first anuvāka, so item 2.1.1 holds both, the page's 2.0.2 first.
- **The anuvāka's closing words** (इति प्रथमोऽनुवाकः ॥) stand on their own line at the end of its last paragraph; the page sometimes runs them on after the number.
- **The vallīs' closing words** (॥ इति शीक्षावल्ली समाप्ता ॥ …) are items of type `iti`, and the सह नाववतु the page prints again after those of vallīs 2 and 3 is left out: the recording does not sing it there (its transcript goes from इति आनन्दवल्ली समाप्ता to अथ भृगुवल्ली and vallī 3's opening सह नाववतु, and ends समाप्ता च तैत्तिरीयोपनिषत्, हरिः ॐ), and a śānti printed again at the end is not an item (PLAYBOOK §3; the Kaṭha, Kena and Muṇḍaka). Of the witnesses, upanishads.org.in and the Vedic Heritage Portal print it after both vallīs, Wikisource and GRETIL after vallī 3 only, IIT Kanpur after neither; the vallīs' opening सह नाववतु (`shanti.2`, `shanti.3`) stay, as the recording sings them.

## Svaras (source/settle.py → SVARA_FIX, SVARA_DIFF)
The svaras come from sanskritdocuments.org, *taittirIya upanishad (with Vedic accents)* (`taitaccent`, encoded by Kartik and Avinash Sathaye, from *Mantrapushpam*); the private copy is in scriptures-data at `hinduism/veda/yajurveda/krishna-yajurveda/upanishad/taittiriya-upanishad/printouts/sanskritdocuments/taitaccent.pdf`, its text in `source/svara_raw.txt` (`tools/works/svara_overlay.py extract`, pdftotext in reading order). All three vallīs are marked, in the Taittirīya style of the Rudram (anudātta ॒ below, svarita ॑ above, dīrgha svarita ᳚; udātta unmarked).

Every letter stays as settled above: `svara_overlay.py` writes each of the printout's marks after the same letter of ours wherever the two spell alike (a class nasal and ꣳ read as ं; a mark before an anusvāra written after it, as the printout writes it). Where they spell otherwise no mark is taken; these are the stretches, with the printout's letters around them (`SVARA_DIFF`: a new one, or one no longer found, stops `settle.py`):

- 1.5.1: ours लोका; the printout ्वे॑लो॒कमही॑यन्
- 1.5.3: ours प्राणा; the printout े᳚प्रा॒णमही॑यन्
- 1.6.1: ours एषोऽन्तर्हृदय; the printout षो᳚ऽन्त॑हृदयआक
- 1.6.2: ours योग्योपास्स्व; the printout योपा᳚स्वइतिषष
- 1.7.1: ours चर्ममाꣳसꣳ; the printout ्म॑मा॒ꣳसस्नावा
- 1.7.1: ours पाङ्क्तꣳ; the printout ाङ्क्तग्॑स्पृणो॒
- 1.8.1: ours ओꣳशोमिति; the printout ायन्तिॐꣳशोमित
- 1.10.1: ours सुमेधा; the printout ्सुमेधअ॑मृतो॒क
- 1.11.1: ours वेदमनूच्याचार्योऽन्तेवासिनमनुशास्ति; the printout चार्योन्तेवा
- 1.11.4: ours इत्येकादशोऽनुवाकः; the printout येकादशऽनुवाक
- 2.1.1: ours वायोरग्निः; the printout युःवाय्॒ओर॒ग्निः
- 2.1.1: ours ओषधीभ्योऽन्नम्; the printout धी॒भ्योन्नम्᳚अ
- 2.3.1: ours भूतानामायुः; the printout ू॒तानाम्॒आयुः॑तस्
- 2.7.1: ours तदात्मानꣳ; the printout ात्मानस्वय॑मक
- 2.8.2: ours पितॄणां; the printout एकःपितृणांचिर
- 2.9.1: ours आत्मानꣳ; the printout आत्मा॑नस्पृ॒णु
- 3.2.1: ours भूतानि; the printout ि॒मानि॒भुता॑नि॒जा
- 3.6.1: ours आनन्दाद्ध्येव; the printout आ॒नन्दा॒ध्ये॑वख
- 3.10.1: ours एतद्वा; the printout ध्यतेएदद्वाअन
- 3.10.1: ours अन्नꣳ; the printout माअ॑न्न॑रा॒ध्यत
- 3.10.5: ours इमाँल्लोकान्कामान्नी; the printout ँल्लोकन्कामा
- 3.10.6: ours अहꣳश्लोककृदहꣳश्लोककृदहꣳश्लोककृत्; the printout ꣳश्लोकअ॒हमस्म

Marks the printout gives where its spelling differs, placed by hand on our letters (`SVARA_FIX`):

- 1.7.1: पाङ्क्तꣳ स्पृणो॒तीति॑ → पाङ्क्तꣳ॑ स्पृणो॒तीति॑
- 2.3.1: भू॒तानामायुः॑ → भू॒ताना॒मायुः॑
- 3.10.6: द॒हꣳश्लोककृत् → द॒हꣳश्लोक॒कृत्

## Meanings
`meanings/hi/scriptures.json` and `meanings/en/scriptures.json` follow Śaṅkara's reading; every reading attributed to him, in the meanings and the footnotes, is checked against his Sanskrit bhāṣya (IIT Kanpur, and GRETIL). Where the words allow more than one reading:

| Paragraph | Settled reading | Why |
|---|---|---|
| 1.10.1 | ऊर्ध्वपवित्रो वाजिनीव स्वमृतमस्मि: "my pure source is on high; as the immortal is in the sun, rich in food, so I am the pure immortal" | Śaṅkara: the purifying cause on high is the supreme Brahman, वाजिनि a locative (the sun, rich in food), स्वमृतम् as सु + अमृतम्; "my own immortality" (स्व + अमृतम्) is not needed beside it |
| 2.8.1 | आशिष्ठः: "most able to command"; "quickest" (Monier-Williams, the superlative of आशु) in the footnote | Śaṅkara, आशिष्ठः आशास्तृतमः |
| 2.9.1 | एते आत्मानꣳ स्पृणुते: he treats both as the Self and strengthens himself | Śaṅkara, स्पृणुते प्रीणाति बलयति वा, परमात्मभावेन उभे पश्यति; "delivers himself from both" (Apte's स्पृ) is not his reading |
| 3.10.2 | समाज्ञाः: the meditations | Śaṅkara, समाज्ञा ज्ञानानि विज्ञानान्युपासनानि; the passage says what to meditate on as what (Monier-Williams' "appellation" fits the words less) |
| 3.10.3 | मानवान् भवति: he becomes able to think | Śaṅkara, मननं मनः, मानवान् भवति मननसमर्थो भवति, matching तन्मन इत्युपासीत as महः → महान्; "honoured" (मान, Monier-Williams) is not his reading |
| 3.10.5 | अस्माल्लोकात्प्रेत्य: "turning away from this world", the same words and rendering as 2.8.5; "after death", the common sense, in the footnote | Śaṅkara (on 2.8.5): turning back from all objects, seen and unseen |
| 3.10.6, 3.10.2, 2.9.1 | य एवं वेद standing alone: "He who knows this.", no predicate supplied | the words supply none; Śaṅkara's fruit is the passage's own, and the same formula reads the same in all three |
| 3.10.6 | अभ्यभवा३म्: "I have overcome the whole world" | a past form; Śaṅkara's present (अभिभवामि) is the state it leaves, not another reading |

## Open
- None.
