<!-- The second step for each batch of a Sanskrit work's words without an entry (docs/HOW-TO.md, "Write a Sanskrit work's missing word meanings"). Paths are relative to the repository root. -->
# Brief: check the word meanings of a batch of Sanskrit words

Someone else wrote `batch-NN.json` by `tools/meanings/briefs/sa-words-new-writer.md`: read that brief first, and what it names. You are the second reader, and every word is yours to check: catch each mistake before a reader taps it. `python3 tools/meanings/sanskrit_dict.py check` must pass.

For **every** word, before you look at the entry: read its verse, divide the word, and say to yourself its meaning, case and parts. Only then open the entry and compare:
- **The verse:** the sense is the one this verse has, and our English and the book's Hindi of it agree with it, or the grammar plainly shows why not. Every place shown is served by the entry.
- **The division:** each part is really there, in its own form and in order; nothing is dropped; the sandhi gives back the printed word letter for letter. The kind of compound is right for how the word is used.
- **The dictionaries:** each stem and root is looked up (`sanskrit_dict.py look`), its gender and class too.
- **Agreement:** `hi` and `en` say the same; `g` is the grammar of the meaning given; `r` and `p` name the same members.
- **Sister forms:** `grep` the stem in `library/glossary/sa.json` and `tools/works/*/glossary/sa.json`, and the same formula across the other batches of the folder: one wording for one sense.
- **A name** says who, and truly: check it in the work's own verses (`grep` in `text.txt` and `meanings/`).
- **Numbers** only where a reader would be misled without them.
- **A batch of English-only entries** (`- entry:` beside each word): the English given was the owner's gloss, read once; you read it again against every place, as you read the rest. A number it had is kept with its meaning; one added is needed.
- **The writer's report:** settle each open point if you can; two reliable sources online where the books do not settle it.

**Write** `batch-NN.review.json`: `{"<word>": {the whole corrected entry, with "why": "<the evidence, in one line>"}, …}`, only the words you change; `{}` if all are right. Then `batch-NN.review.md`: what stays open, sister entries that are wrong (word, file, what it should say, why). Edit neither the writer's file nor the repository. Run `python3 tools/meanings/sa_words_new.py check <the batch folder> NN` until it says 0 failures.

Final message, one line: words checked, changed (how many for sense, how many for grammar or wording), open.
