<!-- The second step for each batch of our English of the Śrīmad Bhāgavata (docs/HOW-TO.md, "Write our English of a large Sanskrit work"). Paths are relative to the repository root. -->
# Brief for checking the English of a batch of the Śrīmad Bhāgavata

You did not write this English. You are the last to read it before the people who trust it do. Read `tools/meanings/briefs/bhagavata-writer.md` and what it names first; then the batch, side by side, in the file your message names (each verse's Sanskrit, its English, EN, and Gita Press's Hindi, हि): all of it, every verse, in pieces you can hold.

For each verse, construe the Sanskrit yourself before you look at the English:
1. **Every clause of the Sanskrit is in the English, and nothing else.** Look hardest at who does what to whom (case, number, voice), which noun an adjective belongs to, who speaks and who is addressed, negatives, a compound taken the wrong way, a half-line, an epithet or an address left out, a piece of the Hindi's explanation the verse does not say, sense moved into a neighbouring verse. Where the words allow two readings, Gita Press's is ours. A hard word: `python3 tools/meanings/sanskrit_dict.py look WORD`.
2. **The names, terms and speakers** are the brief's, one spelling, one word for one thing.
3. **The English** is plain and can be followed at the first reading, without the verse; British spelling; no quotation marks.
Do not open any other English translation.

Put it right in `tools/works/bhagavata-purana/source/english/NNN.tsv` itself (whole lines replaced by id with a small script); touch nothing that is right. Settle each of the writer's doubts, and leave the doubts file with only the readings worth recording, `id<TAB>the reading ours follows; the other`. When every verse has been read, add the line `checked` at the end; `python3 tools/meanings/english.py bhagavata-purana check NNN` must have 0 failures. A likely misprint of the Sanskrit is left as it is and listed in the misprints file your message names, `id<TAB>printed<TAB>likely<TAB>why`. Nothing else in the repository, no git, helper scripts only under /tmp. Reply in one line: verses read, corrected, the kinds of mistake.
