# Shabad Hazare (Guru Arjan Dev Ji)

Shelf: सिख धर्म › गुरबाणी › गुरु अर्जन देव जी › शबद हज़ारे (`library/sikhism/gurbani/guru-arjan-dev/shabad-hazare/`, work id `shabad-hazare`, language `pa`, Gurmukhi script). Sri Guru Granth Sahib,
Raag Majh, Ang 96–97: 1 shabad, taken from the Granth's work unchanged (`text.txt` → `[take guru-granth-sahib 96.2 .. 96.2]`), so
its text, meanings, commentary and recordings' timings are the Granth's, and a correction there reaches this work at
the next export (`docs/PLAYBOOK.md` §3, "A verse that belongs to a bigger work is taken from it by id").

- **Text:** the Granth's, from the Shabad OS database (`tools/works/guru-granth-sahib/README.md`, "Sources and
  permissions"; CC BY-SA 4.0 for the typing, credited in the edition line); its first and last lines checked against
  the Granth's data (`reconciliation.md`).
- **Meanings:** `meanings/pa/scriptures.json` and `meanings/en/scriptures.json` take the Granth's own (`pa-scriptures`,
  `en-scriptures`). Every verse has them.
- **Commentary:** `commentary/pa/faridkot.json` takes the Granth's Faridkot Teeka.
- **Recordings:** Sehaj Path Kirtan (the default, as in the Granth); Bhai Pishora Singh Ji (Sahaj Paath); Kirtan (Shabad Guru and the others), kept and not offered to the reader, as in the Granth; each `audio/<source>/source.json` takes the Granth's timings (`"take"`), so a start confirmed on
  the Granth's recording reaches this work (`tools/audio/apply_confirmed_times.py` makes the works that take it again).
- **Word meanings:** every word, from `library/glossary/pa.json`, as the Granth's.
- **Introduction:** `intro` in `library/index.json`, from the verses and the web sources below, each sentence checked by a
  separate check against the verses and online (`docs/PLAYBOOK.md` §6, "About a work").

The folder's format: `tools/works/README.md`.

## Structure
- **Hierarchy:** one part (Shabad Hazare) › sections, the Ang each verse begins on ("Ang 96", `work.json` → `sections`, as the
  Granth names them) › the verse: 1 shabad, as the Granth divides them (`tools/works/guru-granth-sahib/reconciliation.md` §4).
- **Numbering:** the Granth's: a verse keeps its id and its citation, the Ang it begins on and its place among the verses
  beginning there ("Shabad 96.2"). The part's line counts its verses by type, in the bani's own words (1 shabad).
- **Topics:** the Granth's titles for these verses. **Reading plans:** none.

## Introduction sources
The verses themselves, and: <https://www.sikhiwiki.org/index.php/Shabad_Hazaray>, <https://www.sikhiwiki.org/index.php/Sakhi_relating_to_Shabad_Hazaray>, <https://sikhri.org/articles/my-mind-pines-for-gurus-vision>.
