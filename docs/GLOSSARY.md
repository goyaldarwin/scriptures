# Glossary: one word for one thing

Every doc, script, setting, file name, comment and reply uses these words in these senses, and no second word for the same thing. A new thing gets one word, added here first.

## A work and its structure

| Word | Meaning |
|---|---|
| Work | a text the reader opens |
| Partition | one way of cutting a work into parts. A work may have several: the Mānas has Kand, Mas Parayan and Navah Parayan; Sri Guru Granth Sahib has its own parts (the Jap, the raags, the closing compositions), Writer, Bani and Ang. A book partition whose parts the tradition gives no one name is named Part. A partition either covers every verse or only some, and either follows the book's order or regroups the verses. Its kind says how its parts are made: `book` (the book's own, which every verse belongs to), `plan` (a reading plan that cuts the book's order at chosen verses) or `grouping` (parts gathered by something the verses share; or the work's sections listed for opening, as the Ang partition lists the Granth's Angs) |
| Part | a unit of a partition: a Kand, a Vishram, a writer, a bani. An Ang is a section, also where the Ang partition lists it. Every work has at least one; a partition with a single part is not shown |
| Group | a set of parts inside one partition (the Writer partition's Gurus, Bhagats, Bhatts, Others); shown only when a partition has two or more |
| Section | the book's own physical breakup of a part, which a verse's number counts from: a Doha in the Mānas, a Sarga in the Vālmīki Rāmāyaṇa, an Ang in the Granth. Not every work has sections |
| Topic | a logical grouping of verses by subject, shown as a blue title where it begins. It may run across sections or begin inside one |
| Verse | the unit of a work. It has a type (shabad, chaupai, shlok, or simply verse) and a permanent id |
| Line | a verse is made of one or more lines. Every line of a verse is read |
| Link number | the permanent number a shared link names a verse or a part by: library-wide (`s.craadle.org/5170`, `/p49`, `tools/works/links-global.json`) over each work's own (`v37`, `s4`, `p2`, `tools/works/<work>/links.json`); never its id, which may change |
| Setting | a named value a script or a check reads, declared once in `tools/settings/schema.json` |
| Rule | what a check holds for every work of a shelf |
| Layer | where a setting lives: common, shelf or work; the nearest wins |
| Rule set | the settings and rules the shelves of one kind share (`tools/settings/shelves/`) |
| Verse title | the name a single verse is known by (a shabad's first line), kept on the verse (`vt`) and shown as a blue title, as a topic's is |
| Title line | a line of a verse that names its raag, writer or form (ਰਾਗੁ ਗਉੜੀ ਮਹਲਾ ੯ ॥), or the invocation above them (ੴ ਸਤਿਗੁਰ ਪ੍ਰਸਾਦਿ ॥). It is a line like any other, read and lit with its verse; the work's data says which lines they are (`tl`) |
| Type banner | the line that names a verse type where the type changes (॥ चौपाई ॥) |

Nothing is called a title.

## Sources

| Word | Meaning |
|---|---|
| Source | where something comes from, always said with its kind: text source, meaning source (Hindi, English, Punjabi), commentary source, audio source |
| Base | the source a work's text follows |
| Verification source | a source used to check the base |
| Copy | the file of a source that is held in `scriptures-data` |
| Use | what one source does in one work: what it provides, its role, and whether it is shown in the app |
| Independent | two sources are independent when neither is made from the other and they are not made from one common copy. Two pages of one website are not independent; a website that does not say where its text comes from is not independent until shown otherwise |
| Meaning | a rendering of a verse in a language the reader reads |
| Commentary | an explanation of a verse by a guru or ācārya |
| Footnote | a remark that comes with a meaning or a commentary |
| Note | only the reader's own note, kept on their device |

## Languages

| Word | Meaning |
|---|---|
| Verse language | the language a verse was composed in. A verse is never translated |
| Script | the letters a verse is shown in |
| Meaning language | the language a meaning is written in |
| Default meaning languages | the meaning languages a work shows first, in order (Punjabi then English for Gurbani, Hindi then English for the rest) |
| Reader's languages | the ordered list of languages a reader knows |

## Audio

| Word | Meaning |
|---|---|
| Recording | one audio or video of an audio source |
| Form | how a recording delivers the text: plain reading or singing |
| Start | the moment a verse or a line begins in a recording |
| End | the moment its words stop |
| Queue | the parts and sections a reader added (a row's ⋮ › Add to queue) to play, in order, after what is playing ends; any ▶ tapped empties it |
| Lit | a verse is lit while its audio plays: from its own start until the next verse's start |
| Stage | one job in making the times of a recording (below) |
| Origin | what set a time: a stage, or the owner |
| Confirmed | the owner has accepted a time in Audio timing mode: he set it or tapped ✓ Confirm. Both count alike, and nothing else confirms a time. A recording whose status is `confirmed` has been heard through by him |
| Status | where a recording stands: `draft` (played only in Audio timing mode), `review` (published, every unconfirmed start on the to-hear list), `published`, `confirmed`, or `hidden` (kept, not offered to the reader) |
| To-hear list | the starts the owner is asked to hear, at most 30 a work (`asked.json`, `tools/audio/hear_list.py`), chosen from those in doubt: the starts the stages could not settle and he has not confirmed (`to-hear.json`) |

### The stages, and the algorithms of each

An algorithm is named `<stage>-algo-<method>`; a stage may gain more methods.

| Stage | Its job | Algorithms |
|---|---|---|
| Transcription | turn the recording into words with times | `transcription-algo-whisper` |
| Placement | match those words to the text, giving each verse a rough start | `placement-algo-transcript-match` |
| Alignment | given the known text, find where each verse and line is sung | `alignment-algo-mms-in-order`, `alignment-algo-mms-repeat-search` |
| Offset | remove the recording's steady lateness | `offset-algo-fixed`, `offset-algo-measured` |
| Checking | find starts that look wrong | `checking-algo-score`, `checking-algo-disagreement`, `checking-algo-pace`, `checking-algo-order` |
| Repair | settle what checking found | `repair-algo-rhythm` (the pace of the verses around proposes, the aligner confirms in that window), `repair-algo-clip-check` (a session hears it in 5-s windows) |
| Fill | give a time to a verse no other stage found | `fill-algo-spread-by-length` |
| Ordering | keep starts in order around confirmed times | `ordering-algo-forward-only` |
| Lighting | decide which verse is lit, in the app | `lighting-algo-start-to-start` |
