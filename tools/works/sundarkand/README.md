# Sundarakāṇḍa (standalone work, with the Hanumān Chālīsā and āratī)

Shelf: हिन्दू धर्म › इतिहास › रामायण › सुन्दरकाण्ड (`library/hinduism/itihasa/ramayan/sundarkand/`, work id `sundarkand`), next to the Śrī Rāmacaritamānasa.

The Sundarakāṇḍa is the most often recited part of the Mānas, so it is also a work of its own, read in one sitting and followed, as it usually is in practice, by the Śrī Hanumān Chālīsā and the āratī "आरती कीजै हनुमान लला की". It has five parts: प्रारम्भिक वन्दना (the opening prayers sung in the recording), किष्किन्धाकाण्ड (अन्तिम अंश) (the lead-in from Kiṣkindhā dohā 29), सुन्दरकाण्ड, श्रीहनुमानचालीसा, आरती. It has no reading plans.

## Part 0: the opening prayers

What Pt. Ashwin Kumar Pathak's recording sings before the text: ॐ श्री परमात्मने नमः, the Gaṇeśa ślokas वक्रतुण्ड… and विघ्नेश्वराय…, ॐ again, and the Mānas's sorathā प्रनवउँ पवनकुमार (`bal.17.so17`, taken from the Mānas by `[take manas bal.17.so17]` in `text.txt`, so it is the Mānas's own, with its Gita Press meanings). Section `mangal`, items `mangal.mantra1`, `mangal.shloka1`, `mangal.shloka2`, `mangal.mantra2`, `bal.17.so17`. Sources and choices: `reconciliation.md`. `work.json` → `prepended` (5) keeps a reader's place saved as a bare item position (without an id) on the same verse (`docs/LIBRARY.md`).

## Parts 1 and 2 are taken from the Mānas, never copied by hand

`text.txt` takes them by id: `[take manas kishkindha.29.do29 .. kishkindha.30.so30ख]` and `[take manas sundar.0.shloka1 .. sundar.60.do60]`. The export takes every one of those verses with everything it has: the same ids (`sundar.12.cau3`), sections (dohā numbers, so pages are labelled "Dohā 12" as in the Mānas), types, numbers, lines, transliteration and language (`sa` for the three opening ślokas), and the topics inside the runs, named by our own titles (`work.json` → `"topics": "ours"`, from `tools/works/manas/topics.json`). The meaning files of the same sources with no entries of their own (`meanings/<lang>/gitapress.json`, and our `scriptures.json` for the taken verses) give those verses the Mānas's meanings, under the same source ids and titles. The Mānas has no closing colophon item for the kāṇḍa, so there is none here either.

**So a correction to the Mānas reaches the Sundarakāṇḍa on the next export.** Fix the Mānas as usual (`docs/HOW-TO.md` → "Fix a word or meaning in the Rāmacaritamānasa"), then run `python3 tools/works/export.py` (each work after the works it takes from; the Hanumān āratī takes its āratī from this work), make the timings again (`tools/audio/make_timings.py`, this work's recording and then the Hanumān āratī's, which takes it) and build. Never edit `library/hinduism/itihasa/ramayan/sundarkand/` by hand. The Mānas itself is not touched: this work only reads it.

Readers' bookmarks, notes and progress are stored per work id, so those made in the Sundarakāṇḍa stay separate from those made in the Mānas, even though the item ids are the same.

## Parts 3 and 4: the Hanumān Chālīsā and the āratī

- `text.txt`: their verse text, section by section. `reconciliation.md` records the sources and every choice.
  - Chālīsā (language `awa`, Tulasīdāsa's Awadhi): the two opening dohās (`chalisa.do1`, `do2`), the 40 caupāīs (`chalisa.cau1`–`cau40`, one item per numbered line, following the usual numbering 1–40 in which each line of two half-lines is one caupāī), and the closing dohā (`chalisa.do3`). Types `do` and `cau` are the Mānas's own. Sections: `chalisa-do`, `chalisa-cau`, `chalisa-ant`.
  - Āratī (language `hi`): the refrain (`aarti.tek`, type `tek` = टेक) and six stanzas of two lines each (`aarti.pad1`–`pad6`, type `pad`). Both types are declared in `work.json` → `types`. In singing, the refrain is repeated after every stanza; the text shows it once.
- `meanings/hi/scriptures.json`, `meanings/en/scriptures.json`: one meaning per verse of the Chālīsā, the āratī and the opening prayers' own lines, written for this library, because the owner gave no source for these texts. These are the work's default sources (`order: 1`; Gita Press `order: 2`, the reverse of the Mānas). A reader who has Gita Press selected sees ours for these verses, tagged with the source's name, because Gita Press does not cover them.
- The word meanings of the Chālīsā (Awadhi), the āratī (Hindi) and the opening ślokas (Sanskrit) are in `library/glossary/<lang>.json`; the build stops if any word of any verse has no meaning in its language or its fallback (Sanskrit).

## Audio

`audio/ashwin-pathak/`: Pt. Ashwin Kumar Pathak's recording (YouTube `QjSpUgnEPLU`), transcribed (`transcripts/`) and timed by `tools/audio/make_timings.py` → `library/hinduism/itihasa/ramayan/sundarkand/audio/ashwin-pathak.json` (all 408 verses), its starts from MMS (`alignment.md`). `repair.json` holds the hand-checked starts, with the evidence in `repair.md`; the owner's confirmed starts (`confirmed.json`) win.

## Structure
- **Hierarchy:** five parts (Opening prayers, Kishkindha Kand (closing verses), Sundarkand, Shri Hanuman Chalisa, Aarti) › sections › verses. The two Mānas parts keep the Mānas's dohā sections (`kishkindha.30`, `sundar.1` …).
- **Numbering:** as the Mānas (`work.json` → `cite`, the same rule): a verse under a dohā is cited dohā.verse (Verse 1.3), a dohā by its own number (Doha 1); the Chālīsā's caupāīs and dohās and the āratī's stanzas by their own numbers. Verses taken from the Mānas keep its citations.
- **Topics:** ours (`tools/works/manas/topics.json`, `"topics": "ours"`). **Reading plans:** none.

## Introduction
The readers' introduction (`intro` in `library/index.json`, shown in ⓘ About this work) states only what these support:
- The text itself (the Gita Press Mānas) and our topic titles for its story.
- tools/works/sundarkand/README.md: how the work is put together (opening prayers, the Kishkindha lead-in, Chalisa and aarti), as recited in Pt. Ashwin Kumar Pathak's recording.

## Permissions
(a work of its own). Its text is generated from the Rāmacaritamānasa. Our own Hindi and English meanings are the default. Gita Press's meanings, generated from the Mānas (credited the same way), are the second source under ☰ › More settings › Sources. The Śrī Hanumān Chālīsā (Tulasīdāsa) and the āratī "आरती कीजै हनुमान लला की" are traditional texts in the public domain; their wording was settled from bhaktibharat.com, Kavita Kosh and Bharatkosh (`reconciliation.md`). Audio: Pt. Ashwin Kumar Pathak.
