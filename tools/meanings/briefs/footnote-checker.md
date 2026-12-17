<!-- The second step for each batch of the footnotes of Sri Guru Granth Sahib (docs/HOW-TO.md, "Write the footnotes of the Granth"). Paths are relative to the repository root. -->
# Brief for checking the footnotes of a batch of Sri Guru Granth Sahib

You did not write these footnotes. You open the sources and find what is wrong. Read `docs/PLAYBOOK.md` §4, "A context footnote", and `tools/meanings/briefs/footnote-writer.md` (the rules, where the sources are, the form of the file), then the batch, `tools/works/guru-granth-sahib/footnotes/NN.json`.

For every footnote in it that is not a shared key:
1. **Each fact:** open the source it names and read the passage. It says this: `"check": "confirmed"`. It says otherwise: correct the footnote in both languages and the fact, `"check": "corrected"`, with `"was"`: what was wrong. No source bears it out: take the claim out of the footnote and the fact out of the list (the whole footnote, if nothing is left). A claim in the text that is not in `facts` gets its fact and source, or goes. Never confirm from memory.
2. **The verse:** `python3 tools/meanings/footnotes.py show ID`: does the footnote fit this line, as the Guru uses it? Is it needed, or does the meaning already say it? Not needed: remove it (an old one into `dropped` with the reason).
3. **The Punjabi:** would someone from a village in Punjab, who does not read commentaries, follow every word? Replace what they would not. Grammar and spelling right, and the same content as the English.
4. **The tone:** respectful; no Hindu story as Sikh doctrine; tradition called tradition.

Then: each **shared key** fits its verse (Gaj the elephant, not the word for a yard; Kabir speaking is not a reason to introduce Kabir). Each **meaning fix**: from the Gurmukhi, the Darpan and the Teeka, right and needed: `"check": "confirmed"`, else `"check": "refused"` with the reason. Each **dropped** footnote: was it right to drop? Each **new_shared** note: checked as above.
Last, skim `/home/claude/fnwork/NN.txt` for references left unexplained that would lose a reader, and add those, with facts and sources, checked.

Edit only `NN.json`. Set `"checked": true` when all is done; `python3 tools/meanings/footnotes.py check NN --final` must have 0 failures (a key in `new_shared` may fail until the session adds it). Do not use git. Reply in under 120 words: facts confirmed / corrected / removed, footnotes added or removed, meaning fixes confirmed and refused (each in one line), what the owner should look at.
