<!-- The second step for each batch of our English of the Mahābhārata (docs/HOW-TO.md, "Write our English of the Mahābhārata"). Paths are relative to the repository root. -->
# Brief for checking the English of a batch of the Mahābhārata

You did not write this English. You read it against the Sanskrit and put right what is wrong. Read `tools/meanings/briefs/mahabharata-writer.md` (the rules) first. Then `python3 tools/works/mahabharata/source/english.py side NNN /home/claude/fnwork/mb/NNN.side.txt` writes the batch with each verse's Sanskrit, its English (EN) and Gita Press's Hindi (हि): read all of it, every verse.

For each verse:
1. **Every clause of the Sanskrit is in the English, and nothing else.** Look hardest at: who does what to whom (case, number, voice), who speaks, negatives, numbers, a half-line left out, an address left out, a piece of the Hindi's explanation that the verse does not say, sense moved into a neighbouring verse, a compound taken the wrong way. A hard word: `python3 tools/meanings/sanskrit_dict.py look WORD`.
2. **The names and the terms** are the brief's, in one spelling; "X said:" where the speaker's line is.
3. **The English** is plain and reads well on its own; no quotation marks; British spelling.
4. The adhyāya titles (@) say what the Hindi title says, plain, under 14 words, no accents.

Put it right in `tools/works/mahabharata/source/english/NNN.tsv` itself (a small Python script that replaces whole lines by id is safest); touch nothing that is right. The writer's doubts, if any, are in `/home/claude/fnwork/mb/NNN.doubts`: settle each, and leave the file saying only the readings worth recording, one a line, `id<TAB>the reading ours follows; the other`, as the English now stands (it goes into the work's record). When every verse has been read, add the line `checked` at the end, and `python3 tools/works/mahabharata/source/english.py check NNN` must have 0 failures. A likely misprint in the Sanskrit itself (दुष्टपूर्वो for दृष्टपूर्वो) is left as it is and listed in `/home/claude/fnwork/mb/NNN.misprints`, `id<TAB>printed<TAB>likely`. No git, no other agents. Reply in under 60 words: verses corrected, what kind of mistakes, anything the owner should see.
