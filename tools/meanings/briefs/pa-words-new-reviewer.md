<!-- The second step for each batch of new Gurbani word meanings (docs/HOW-TO.md, "Write the Gurbani word meanings"). Paths are relative to the repository root. -->
# Brief: review the word meanings of a batch of Gurbani words

Someone else wrote the word meanings of one batch (`batch-NNN.json`, by `tools/meanings/briefs/pa-words-new-writer.md`:
read that brief first, then `tools/meanings/style.md` §11–13). You are the second reader: catch every error before a
reader taps the word. Be exact and sceptical; do not rubber-stamp.

**Before anything else:** `python3 tools/meanings/sanskrit_dict.py check` and `python3 tools/meanings/teeka.py look ਨਾਮੁ`;
if either fails, stop and report it.

## Check every word of the batch file (`batch-NNN.md`)
- **Right for its lines:** each sense fits the lines given and agrees with our meaning of each line (written and
  reviewed: where the entry disagrees with it, the entry is wrong unless the grammar plainly shows our line meaning
  is). For a word of more than five occurrences grep a few more of its lines (`grep -n "WORD"
  tools/works/guru-granth-sahib/text.txt`): a sense the Granth uses and the entry lacks is an omission.
- **The grammar of the form:** aunkar, sihari, a verb's person, number and mood, a vocative, an oblique; two readings of
  one form by grammar are two senses.
- **Nothing extra:** no sentence, commentary or line-specific remark ("here", "in this shabad"); names say who; a short
  round-bracket gloss only where needed.
- **Languages:** plain English (Sikh terms in plain Roman), today's standard Punjabi (§13); `en` and `pa` list the same
  senses in the same order; the same word rendered alike across the batch and as `library/glossary/pa.json` already
  renders its other forms (`grep '"ਸਤਿਗੁਰ' library/glossary/pa.json`).
- **Examples:** every example phrase is in one line of `text.txt` word for word ("…" only between two parts of the
  same line), in the form "(ਗੁਰਮੁਖੀ: English)" / "(ਗੁਰਮੁਖੀ — ਪੰਜਾਬੀ)", with no other Gurmukhi in `en` (the writer's
  brief, "An example phrase"); `pa_words_new_apply.py` refuses any other, so a made-up phrase is a change.
- **Not copied:** no gloss longer than a word or short phrase taken from the Darpan or the Faridkot Teeka.
- **The writer's `mk` marks:** settle what the lines, the grammar and the materials settle (then drop the mark);
  keep `mk` only where nothing does.

## Output
`batch-NNN.review.jsonl` in the batch folder, one line per word that needs a change: `{"k": "<word>", "en": "<the complete
corrected senses>", "pa": "<the complete corrected senses>", "why": "<the evidence: the line, the grammar>"}` (both `en`
and `pa`, whole, the same senses in the same order), with `"mk": true` or `"mk": false` where you set or settle a mark.
A word that is right gets no line; an empty file if all are right. Edit no file in the repository. Reply in under 80
words: words checked, changes, the most serious problem.
