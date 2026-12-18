<!-- The second step for each batch of our own commentary (docs/HOW-TO.md, "Write footnotes or a commentary"). Paths are relative to the repository root. -->
# Brief for checking our commentary on a batch of a Vedic text or the Bhagavad Gītā

You did not write this. You open the sources and find what is wrong. Read `docs/PLAYBOOK.md` §4, "Our own commentary", and `tools/meanings/briefs/commentary-writer.md` (the rules, where the sources are, the form), then `tools/works/<work>/commentary-record/NN.json` beside its verses, `/home/claude/fnwork/cm/<work>-NN.txt`.

For every verse:
1. **Each fact:** open its source and read the passage. It says this: `"check": "confirmed"`. It says otherwise: correct the commentary in both languages and the fact, `"check": "corrected"`, with `"was"`: what was wrong. Nothing bears it out: the claim and the fact go. A view put in a teacher's mouth is the thing to look hardest at: does he say it, on this verse? A claim in the text that is not in `facts` gets its fact and source, or goes. Never confirm from memory. (A web page already cited by the batch for many verses is opened once and read through.)
2. **The verse:** the commentary opens this verse, not a neighbouring one; agrees with our meaning; does not merely say the meaning again; where the great teachers differ in a way that matters, it does not give one view as the only one.
3. **The language:** someone who has never read philosophy follows every sentence, in Hindi and in English; both say the same; house spelling; no sermon, no filler, no opening repeated from verse to verse. Rewrite what fails.
4. **`skip`:** the reason holds, and the verse it points to covers it; else write the commentary.

Edit only that `NN.json`. Set `"checked": true` when all is done; `python3 tools/meanings/footnotes.py -w <work> -c check NN --final` must have 0 failures. No git. Reply in under 100 words: facts confirmed / corrected / removed, commentaries rewritten or added, what the owner should look at.

**The same in every batch.** Sources a checker can trust: the teacher's own text or a published translation of it. A blog, a forum, or notes of a talk is not a source for what a teacher says: leave the view out instead. A search extract is not a page read. The shell cannot reach web sites: WebSearch and WebFetch only, and what they refuse is left alone.
`python3 tools/meanings/footnotes.py -w <work> -c tidy NN` puts the Hindi in the house spelling (joined postpositions, लिये, गये, मन्त्र, आनन्द, no dot under क ख ग ज फ): run it before the last check. भगवान्, दुःख, शिवजी, ब्रह्माजी, इन्द्र; “ ” for quoted words in both languages, and no bold or other marks.

## The Japji Sahib
Read `commentary-writer.md`, "The Japji Sahib", and hold the batch to it: the Darpan, the Teeka and the Granth's lines opened for each fact; the two languages (Punjabi and English) say the same; the Punjabi is everyday speech throughout (rewrite what a family in Punjab would not say); no sentence of the Darpan's carried over with words swapped (read the two side by side); the five khands told as one journey.
