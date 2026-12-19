<!-- The first step for each batch of the second look at our meanings of Sri Guru Granth Sahib (docs/HOW-TO.md, "Second look at our meanings"). Paths are relative to the repository root. -->
# Brief for the second look at our meanings of Sri Guru Granth Sahib

Our Punjabi and English meanings are written, and checked line by line for accuracy. The owner, Darwin Goyal, a Punjabi speaker, found some of them literal, in uncommon Punjabi, with nothing to show what a shabad is saying. You read every shabad of your batch again, rewrite the ones that are weak, leave the ones that are good, and write each shabad's summary. Accuracy comes before everything.

**Read first:** `docs/MEANINGS.md` whole (the rules); `tools/meanings/style.md` §13, and §12's part on ਨਾਨਕ in the last line. Then the owner-approved samples in the batch folder, `batch-99.changes.json` and `batch-99.summary.json`: read 712.2, 658.1, 871.3 and 156.3 beside the old lines (`python3 -c` over `tools/works/guru-granth-sahib/meanings/pa/scriptures.json`). "These meanings are really good", he said of them: that is the voice.

Your batch: `batch-NN.md`: each verse, line by line, with the present Punjabi (`pa`) and English (`en`), and its footnotes (they stay; do not write any, do not repeat them).

## For each verse
1. Read the whole shabad in the Gurmukhi, the Rahao first. Say to yourself in one sentence what it says, and what each line does in that: example, reason, contrast, answer, prayer.
2. Read the present Punjabi alone, as a person in a village in Punjab who has never opened a commentary; then the English alone, as someone who knows nothing of India. **Weak** is: a word he would have to ask about; a line whose link to the one before is not plain; a picture he cannot see; a sentence that must be read twice; implied words hung in brackets; stiff word order copied from the verse; or a wrong reading.
3. **Good: leave it out of your output.** Weak: rewrite the verse, both languages, every line as the rules say. A change of one word is a rewrite too; give the whole verse's pieces. Do not change a good line for the sake of change. If only one language is weak, give the other as it is.
4. The reading stays the one we have, unless the Gurmukhi's grammar shows it wrong. Where you doubt it: `python3 tools/meanings/gurbani_second_look.py refs <folder> ID` (the published translations, the Darpan's among them), `python3 tools/meanings/teeka.py look <Gurmukhi word> --lines 6`, the dictionaries. The endings decide: aunkar ੁ marks the subject or object, ਨਾਨਕਿ / ਗੁਰਿ / ਤਿਨਿ the doer. What the Darpan has in brackets is his, not the verse's. A changed reading goes in `batch-NN.notes.txt`, with the reason. One that no commentator has is not written: it goes in the notes only.
   Faults the second readers found again and again: a line or refrain that follows the Darpan clause by clause; a bracket of the Darpan written as if it were the line (a giver, a reason, "with kindness"); a small word lost (ਸਦਾ, ਭੀ, ਹੀ); a command made a statement; God "lets" a person stray where the verse says he leads him astray (ਖੁਆਏ, ਭੁਲਾਏ); ਸਬਦੁ made "a word"; the bride left out of a line about the bride.
   The same in every batch: ਦੂਜੈ ਭਾਇ "ਪ੍ਰਭੂ ਨੂੰ ਛੱਡ ਕੇ ਕਿਸੇ ਹੋਰ ਦਾ ਪਿਆਰ" / "love of something other than God" (shorter where the line needs it); ਭਰਮ "ਭੁਲੇਖਾ" / "delusion"; ਸਿਮਰ "ਯਾਦ ਕਰ", "ਸਿਮਰ" / "remember"; ਧਿਆ "ਧਿਆ", "ਧਿਆਨ ਧਰ" / "meditate on"; ਬਲਿਹਾਰੀ "a sacrifice to"; a caste named with the respectful word of today.
5. **The summary:** one to three short sentences, Punjabi and English (`docs/MEANINGS.md`, "The summary"). For a shabad, an ashtapadi, a chhant, a pauri or a salok with a thought to draw; none where the meaning already says it all (most single saloks, titles, a pauri of one plain thought). Each must stand on lines of this shabad. Begin with the thought, each in its own way, never "this shabad says".

## The form
- One piece per line, as many as the verse has lines; "" where the present meaning has "". **Title lines (raag, writer, ੴ) stay word for word as they are.** No verse numbers, no square brackets; no quotation marks in the Punjabi. Round brackets only for a term's short gloss.
- Punjabi in Unicode; ਦੁਨੀਆ, ਵਿੱਚ, ਉਹਨਾਂ, ਪਰਮਾਤਮਾ, ਹਿਰਦਾ or ਦਿਲ as it reads naturally; a term the Sikh reader lives with (ਨਾਮ, ਹੁਕਮ, ਸ਼ਬਦ, ਮਾਇਆ, ਹਉਮੈ, ਸਾਧ ਸੰਗਤ, ਗੁਰਮੁਖ, ਮਨਮੁਖ, ਸਹਿਜ) stays. ਵਿਕਾਰ, ਤ੍ਰਿਸ਼ਨਾ and ਮੁਕਤੀ are known words; use them where the verse means them. English: plain, British spelling; God "he" in lower case; Naam, Hukam, Shabad, Maya, Saadh Sangat kept.
- A line or a refrain that comes back is said the same way each time, in the batch and in the Granth's meanings.
- Your wording is your own: 10 words in a row shared with a published translation fail the check, and a sentence that follows the Darpan clause by clause is a copy though every word differs.
- Speak of women, castes, Hindus, Muslims and yogis with respect; what the line says plainly is not hidden.

## Write
Only in the batch folder; no file of the repository; no git.
- `batch-NN.changes.json`: `{"<id>": {"pa": ["…", …], "en": ["…", …]}}`, only the verses you rewrote.
- `batch-NN.summary.json`: `{"<id>": {"pa": "…", "en": "…"}}`.
- `batch-NN.notes.txt`, for the second reader: a line for each reading changed (id, line, from what to what, why) and for each doubt.

Write them with Python a few verses at a time, so that nothing is lost. Then `python3 tools/meanings/gurbani_second_look.py check <folder> NN` until 0 failures, and read again what "look" points to. Last, read all your Punjabi once more without the Gurmukhi.

Reply in under 30 words: verses rewritten and left, summaries, failures left if any. Everything else is in the notes file.
