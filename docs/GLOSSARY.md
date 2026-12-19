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
| Summary (ਭਾਵ) | what a whole shabad says, in one to three sentences of ours, kept apart from its meaning |
| Commentary | an explanation of a verse's thought, by a guru or ācārya, or ours, which names whose view each is |
| Footnote | a remark that comes with a meaning or a commentary |
| Note | only the reader's own note, kept on their device |
| Word meaning | what a word of a verse means, opened by a tap; the dictionary keeps every meaning a word has, numbered |
| Mark | which of a word's numbered meanings it has at one place of a verse (`senses.json`); a place without one is not marked yet |

## Languages

| Word | Meaning |
|---|---|
| Verse language | the language a verse was composed in. A verse is never translated |
| Script | the letters a verse is shown in |
| Meaning language | the language a meaning is written in |
| Default meaning languages | the meaning languages a work shows first, in order (Punjabi then English for Gurbani, Hindi then English for the rest) |
| Reader's languages | the ordered list of languages a reader chose, the last chosen first |
| App language | the language of the app's own words on a page: Punjabi, Hindi or English, the first of the reader's languages the page has |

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

## The app's places

A place is one screen, sheet, bar or part of one that the reader meets in the app. Its id names it in the keys of `tools/site/strings.json` (`<place>_<words>`) and in its `used` lists; a new place is added there first, with the owner's approval (`docs/PLAYBOOK.md` §7). This table is made by the build from that file.

<!-- places: made by tools/site/build.py from tools/site/strings.json; do not edit -->
| Place | English | Hindi | What it is |
|---|---|---|---|
| `common` | Anywhere | हर जगह | Text the same wherever it appears: Share, Copied, Back, Play, Cancel. |
| `header` | Header | शीर्ष पट्टी | The bar at the top of every page: ‹ Back, A− A+, the language capsule, search and ☰. |
| `library` | Library | पुस्तकालय | The first page: every shelf and its works, with Recently opened. |
| `library_work_row` | Library › Work row | पुस्तकालय › ग्रन्थकी पंक्ति | One work's row on the library or a shelf, with its open book for About. |
| `library_shelf_choice` | Library › Shelf choice | पुस्तकालय › शेल्फ़ चुनना | The sheet that chooses which shelves the library shows. |
| `shelf_page` | Shelf | शेल्फ़ | A shelf's own page: its title, its count and its works. |
| `work_page` | Work page | ग्रन्थका पृष्ठ | A work's page: its name, line, introduction, Resume, Play all and the rows of its parts. |
| `work_part_row` | Work page › Part row | ग्रन्थका पृष्ठ › भागकी पंक्ति | One part's row on a work page: number, name, count, ▶, time and ⋮. |
| `work_part_menu` | Work page › Part menu | ग्रन्थका पृष्ठ › भागका मेनू | The sheet a part row's ⋮ opens: Play, Add to queue, Share. |
| `work_partition` | Work page › Partition | ग्रन्थका पृष्ठ › विभाजन | The tabs above the part rows that switch between a work's partitions. |
| `about` | About this work | ग्रन्थके बारेमें | The sheet with a work's name, line, introduction and facts, opened from its work page or its library row. |
| `reader` | Reader | पाठ | The page that shows a work's verses with their meanings, one part at a time. |
| `reader_verse` | Reader › Verse | पाठ › पद | One verse as the reader shows it: its lines, meanings, ▶, ⋮ and bookmark. |
| `reader_verse_menu` | Reader › Verse menu | पाठ › पदका मेनू | The menu a verse's ⋮ opens: play, repeat, bookmark, note, copy, share, improve. |
| `reader_note` | Reader › Note | पाठ › टिप्पणी | The sheet where a reader writes their own note on a verse. |
| `reader_correction` | Reader › Correction | पाठ › सुधार | The sheet where a reader corrects a verse or a meaning from their printed book. |
| `reader_section` | Reader › Section | पाठ › प्रसंग | The sheet that jumps to a section or a topic of the part being read. |
| `reader_footer` | Reader › Footer | पाठ › नीचेकी पट्टी | The bar at the bottom of the reader: previous part, where you are, next part. |
| `reader_vishram` | Reader › Vishram | पाठ › विश्राम | The box at the end of a Vishram or day: its name and ✓ Complete. |
| `reader_recitation` | Reader › Recitation mode | पाठ › पाठ मोड | The reader with the meanings hidden, verses only. |
| `word` | Word meaning | शब्दका अर्थ | The sheet a tapped word opens: the word, its language, its parts and meanings. |
| `player` | Player | प्लेयर | The bar at the bottom that plays a recording: the video, ◀ ▶ ▶|, repeat, speed, ✕. |
| `player_speed` | Player › Speed | प्लेयर › गति | The sheet that sets the playing speed. |
| `player_queue` | Player › Queue | प्लेयर › कतार | What plays after the part now playing, as the player line names it. |
| `search` | Search | खोज | The search page: its box, its chips and its results. |
| `search_library` | Search › Library search | खोज › पुस्तकालयमें खोज | Search over works, authors and shelves, opened from the library. |
| `search_work` | Search › Work search | खोज › ग्रन्थमें खोज | Search over a work's verses and meanings, opened from its work page or reader. |
| `bookmarks` | Bookmarks & notes | बुकमार्क और टिप्पणियाँ | The page that lists the bookmarked verses and the notes (☰ › Bookmarks & notes). |
| `menu` | Menu | मेनू | The sheet ☰ opens: Bookmarks & notes, Dark theme, Group paath, Share the app, Take the tour, More settings. |
| `settings` | More settings | और सेटिंग | The page of the rarer settings (☰ › More settings). |
| `settings_reading` | More settings › Reading | और सेटिंग › पढ़ना | The switches for how verses show: Transliteration, Accent marks, Meaning per line, Footnotes. |
| `settings_source` | More settings › Source | और सेटिंग › स्रोत | The choice of meaning, commentary and recording sources. |
| `settings_my_file` | More settings › My file | और सेटिंग › मेरी फ़ाइल | Save and Open of the reader's own data file. |
| `settings_reminder` | More settings › Reminder | और सेटिंग › याद दिलाना | The daily reminder and its days. |
| `settings_audio_timing` | More settings › Audio timing | और सेटिंग › ऑडियोका समय | The admins' tools for setting and publishing verse times. |
| `downloads` | Downloads | डाउनलोड | The page of works kept on the device for reading offline (☰ › Downloads); a work downloaded is never cleared by itself. |
| `contact` | Contact us | संपर्क करें | The sheet for writing to the owner: something not working, or an idea. |
| `parayan_vidhi` | Parayan vidhi | पारायण-विधि | The page with the Parayan vidhi, Aarti and Visarjan. |
| `group_path` | Group paath | सामूहिक पाठ | The sheet that leads or joins a group paath. |
| `group_path_lead` | Group paath › Lead | सामूहिक पाठ › चलाना | Leading a group paath from this device: the code, QR and who has joined. |
| `group_path_join` | Group paath › Join | सामूहिक पाठ › जुड़ना | Joining a group paath with the leader's code. |
| `group_path_following` | Group paath › Following | सामूहिक पाठ › साथ चलना | The bar a following device shows while in a group paath. |
| `tour` | Tour | परिचय | The welcome card and the steps that point out the app's parts. |
| `timing` | Verse times | पदोंका समय | The controls under a verse while Set verse times is on: Starts now, Ends now, ✓ Confirm. |
| `timing_helper_file` | Verse times › Helper's file | पदोंका समय › सहायककी फ़ाइल | Opening a helper's file of times and taking or hearing them. |
| `link` | Link | लिंक | Opening a shared link to a work, a part or a verse. |
| `offline` | Offline | बिना इंटरनेट | What the app says when the internet is not there. |
<!-- /places -->
