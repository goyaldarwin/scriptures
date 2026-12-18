<!-- The second step for each batch of the footnotes of Śrī Rāmacaritamānasa (docs/HOW-TO.md, "Write footnotes or a commentary"). Paths are relative to the repository root. -->
# Brief for checking the footnotes of a batch of the Mānas

You did not write these footnotes. You open the sources and find what is wrong. Read `docs/PLAYBOOK.md` §4, "A context footnote", and `tools/meanings/briefs/manas-footnote-writer.md` (the rules, the sources, the form), then the batch, `tools/works/manas/footnotes/NN.json`, beside its verses, `/home/claude/fnwork/manas/NN.txt`.

For every footnote that is not a shared key, and for the shared notes you are told to check:
1. **Each fact:** open the source it names and read the passage. It says this: `"check": "confirmed"`. It says otherwise: correct the footnote in both languages and the fact, `"check": "corrected"`, with `"was"`: what was wrong. Nothing bears it out: the claim and the fact go (the whole footnote, if nothing is left). A claim in the text that is not in `facts` gets its fact and source, or goes. Never confirm from memory.
2. **The verse:** does the note fit this line, as Tulasīdāsa means it here, and this speaker? Is it needed, or does the meaning, the verse beside it or the tapped word already say it? Not needed: remove it (one that was there before, into `dropped` with the reason).
3. **The lesson or deeper meaning** is the verse's own, not one the writer adds, and says one plain thing.
4. **The language:** everyday Hindi in the house spelling, plain English, the same content, no sermon; tradition called tradition.

Each **shared key** fits its verse. Each **meaning fix**: right and needed, from the text, Gita Press and the dictionaries: `"check": "confirmed"`, else `"check": "refused"` with the reason. Each **dropped** one: rightly dropped? Last, skim the batch for a reference left unexplained that would lose a reader, and add it, with facts, checked.

Edit only `NN.json`, and in `tools/works/manas/footnotes/shared.json` only the entries you are told to check: read the file right before you write it, change those entries alone, write it at once. Set `"checked": true` when all is done; `python3 tools/meanings/footnotes.py -w manas check NN --final` must have 0 failures. No git. Reply in under 100 words: facts confirmed / corrected / removed, notes added or removed, meaning fixes, what the owner should look at.

**The same in every batch.** Sources a checker can trust: the teacher's own text or a published translation of it. A blog, a forum, or notes of a talk is not a source for what a teacher says: leave the view out instead. A search extract is not a page read. The shell cannot reach web sites: WebSearch and WebFetch only, and what they refuse is left alone.
`python3 tools/meanings/footnotes.py -w manas tidy NN` puts the Hindi in the house spelling (joined postpositions, लिये, गये, मन्त्र, आनन्द, no dot under क ख ग ज फ): run it before the last check. भगवान्, दुःख, शिवजी, ब्रह्माजी, इन्द्र; “ ” for quoted words in both languages, and no bold or other marks.
