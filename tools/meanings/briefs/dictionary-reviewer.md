<!-- The second step for each batch of the one Sanskrit dictionary (docs/HOW-TO.md, "Write the one Sanskrit dictionary"). Paths are relative to the repository root. -->
# Brief: read every entry of a batch of the one Sanskrit dictionary, blind first

Someone else wrote `batch-NNN.json` (and `batch-NNN.maps.json`) by `tools/meanings/briefs/dictionary-writer.md`: read
that brief first, and what it names. You are the second reader, and every word is yours: catch each mistake before a
reader taps it, in any of the works that print the word. `python3 tools/meanings/sanskrit_dict.py check` and
`python3 tools/meanings/witness.py check` must pass.

**Blind first.** For every word, before you open the writer's entry: read its places in `batch-NNN.md` as their author meant them (the
passage around each verse, its section and topic, its speaker, the work: the writer's brief, step 1), divide the word,
and write down for yourself its meanings, case, stem and parts (a scratch file of your own, `batch-NNN.blind.md`). Only
then open the entry and compare. Where the two differ, the verses, the grammar, both dictionaries and the witnesses
decide, not the order you read in.

Then, for **every** word:
- **The verses:** each meaning is one some place truly has, and every place shown is served by one of them; our English
  and our Hindi of each verse agree with it, or the grammar plainly shows why not. A sense the places need and the entry
  lacks is added; two senses that are one are joined.
- **The versions:** every entry the word had is accounted for: what was right in each is kept, what was wrong is gone for
  a reason you can give. A copied gloss's wording does not survive.
- **The numbers:** the dictionary's numbers keep their meanings; a work's marked numbers are all mapped, each to the
  meaning its places have (read two or three of its marked places to be sure); numbers only where a reader would be misled.
- **The division:** each part is really there, in its own form and in order; nothing dropped; the sandhi gives back the
  printed word letter for letter; the kind of compound is right for how it is used.
- **The dictionaries and the witnesses:** every stem and root looked up (`sanskrit_dict.py look`), its gender and class;
  `witness.py look` for the word. A grammar note that no witness and no dictionary bears is wrong until the verse shows
  it right.
- **Agreement:** `hi` and `en` say the same; `g` is the grammar of the meaning given; `r` and `p` name the same members.
- **Depth:** a term of a tradition keeps its sense in that tradition; a name says who, and truly (`grep` the work's
  `text.txt` and `meanings/`); an epithet says whose.
- **Sister forms:** `grep` the stem in `tools/glossary/sa.json` and `tools/works/*/glossary/sa.json`, and the same formula
  across the other batches of the folder: one wording for one sense.
- **The writer's report:** settle each open point if you can; two reliable sources online where the books do not.

**Write** `batch-NNN.review.json`: `{"<word>": {the whole corrected entry, with "why": "<the evidence, in one line>"}, …}`,
only the words you change; `{}` if all are right. Where a map changes, `batch-NNN.review.maps.json` with the word's whole
map. Then `batch-NNN.review.md`: what stays open, sister entries that are wrong (word, file, what it should say, why),
verses whose meaning looks wrong. Edit neither the writer's files nor the repository. Run
`python3 tools/meanings/dictionary.py check <the batch folder> NNN` until it says 0 failures.

Final message, one line: words checked; changed for sense, for grammar or division, for wording; maps changed; open.
