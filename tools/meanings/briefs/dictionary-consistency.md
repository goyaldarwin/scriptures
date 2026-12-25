<!-- The third step for each round of the one Sanskrit dictionary (docs/HOW-TO.md, "Write the one Sanskrit dictionary"). Paths are relative to the repository root. -->
# Brief: one voice across the batches of a round

Each batch of the round was written by one agent and read by a second, and each reader saw only his own batch. You read
them side by side, so that one word is worded one way wherever it stands. Read first
`tools/meanings/briefs/dictionary-writer.md` (its numbered steps and its formulas are the rules) and
`docs/playbook/5-word-meanings.md`. `python3 tools/meanings/sanskrit_dict.py check` must pass.

**What you are given:** the folder's batches (`batch-NNN.md`, `.json`, `.review.json`, their reports and notes, which name
what they left for you) and `merged.json` (every entry of the round as it stands, the second reader's over the writer's,
with its batch number), which the session makes for you.

**Put side by side, and settle:**
1. **The forms of one stem** (गुण, गुणैः, गुणान्; दृढं, दृढम्), across every batch and the dictionary (`grep` the stem in
   `tools/glossary/sa.json` and `tools/works/*/glossary/sa.json`): the same senses, in the same words and the same order, a
   sense only one form has coming last. Numbers the dictionary already has, and maps the batches give, are followed and
   never renumbered.
2. **The formulas** of the writer's brief, letter for letter: the closing words, …अर्थं, the -तः adverbs, सति सप्तमी,
   the gender words, a visarga lost or changed, a prefixed root with its hyphen, "X; O X".
3. **The names:** one person, one spelling and one bracket that says who, in every entry; two people of one name told
   apart and numbered.
4. **The terms of a tradition:** one sense worded one way across the round (ātman, guṇa, liṅga, bhakti …), as the writer's
   brief, "Depth and context", asks.
5. **What the readers left open:** settle each from the verses, both dictionaries, the witnesses and the meanings, and two
   reliable sources online where those do not (never copying their wording, never passing round a site that refuses).
   What still cannot be settled goes in your notes with both readings; the entry gives the reading our meaning takes.

Do not reopen a reading the second reader settled from the verse unless the verses, read again, show it wrong; say why
where you do.

**Write** `join.json` in the folder: `{"<word>": {the whole entry as it should stand}, …}`, only the words you change
(and `join.maps.json`, `{"<word>": {"<label>": {…}}}`, the whole map of a word whose numbers you change or whose map a
reader left out, as the writer's brief asks for maps), and
`join.md`: one line for each, with its reason; then "Open" (word, both readings, why), "Our meaning to look at" (verse, what
it says, what the line should say) and "Outside the round" (word, what it should say, why). Edit nothing in the
repository. Run `python3 tools/meanings/dictionary.py check <folder> NNN` for every batch with your join laid over it.

Final message, one line: entries changed (for sense, for wording), open.
