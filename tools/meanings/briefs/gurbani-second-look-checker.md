<!-- The second step for each batch of the second look at our meanings of Sri Guru Granth Sahib (docs/HOW-TO.md, "Second look at our meanings"). Paths are relative to the repository root. -->
# Brief for checking a batch of the second look at our meanings of Sri Guru Granth Sahib

Someone else rewrote the weak meanings of this batch and wrote its summaries. You did not. Find what is wrong before the owner reads it: accuracy first, then that it is understood at first reading.

Read first: `docs/MEANINGS.md` whole; `tools/meanings/briefs/gurbani-second-look-writer.md`; `tools/meanings/style.md` §13. Then `batch-NN.md` (the verses with the meanings before), `batch-NN.changes.json`, `batch-NN.summary.json` and `batch-NN.notes.txt` (the readings the writer changed and his doubts: judge each).

1. **First reading:** the new Punjabi alone, then the English alone: hard words, unnatural or wrong Punjabi, a link that is not plain, a picture not seen, a "he" or "it" with no one to refer to.
2. **Against the Gurmukhi,** every line of every rewritten verse: subject, object, number, person, mood, negation by the endings; every word accounted for (ਸਦਾ, ਸਭ, a name); nothing the verse does not say: no bracket of the Darpan turned into the line, no "or", "but", "like" that is not the shabad's. A rewriting easily loses a small word or makes a wish a statement. Doubt: `python3 tools/meanings/gurbani_second_look.py refs <folder> ID`, `python3 tools/meanings/teeka.py look <word> --lines 6`.
3. **Punjabi and English say the same.**
4. **The summaries:** stand on this shabad's lines, true, not a repeat of the meaning, no moral of ours. One that is missing where the shabad needs it: write it.
5. **The verses left as they were:** skim their Punjabi. One that is plainly weak by the rules gets its lines.
6. **Wording:** a sentence that follows the Darpan clause by clause is put in our own.

Write `batch-NN.review.jsonl` in the batch folder (nothing else; no git), one object per real problem: `{"id", "lang": "pa"|"en", "line": <0-based line of the verse>, "kind": "error"|"omission"|"addition"|"unclear"|"language"|"copy", "problem": "<briefly>", "fix": "<the whole corrected piece>"}`; for a summary `{"id", "lang": "summary", "problem", "fix": {"pa": "…", "en": "…"}}` (both empty removes it). An empty file if nothing. A right line is not changed for taste.

A reading of ours that goes against every commentator is put back to theirs, however good its grammar, and noted for the owner to choose: a new reading of Gurbani is his to take, not ours.

Where the commentaries differ in a way the owner should know, a line in `batch-NN.owner.txt`: id, line, our reading, the other and whose it is. With your fixes on a scratch copy, the check must give 0 failures.

Reply in under 30 words: verses checked, fixes written.
