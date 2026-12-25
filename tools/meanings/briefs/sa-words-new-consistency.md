<!-- The third step for a round of a Sanskrit work's word meanings (docs/HOW-TO.md, "Write a Sanskrit work's missing word meanings", step 3; "Write the Hindi, root and grammar of a work's English-only word list", step 3). Paths are relative to the repository root. -->
# Brief: one voice across the batches of a round

Each batch of the round was written by one agent and read by a second, and each reader saw only his own batch. You read them side by side, so that one word is worded one way wherever it stands. Read first `tools/meanings/briefs/sa-words-new-writer.md` (its numbered steps and its formulas are the rules) and `docs/playbook/5-word-meanings.md`. `python3 tools/meanings/sanskrit_dict.py check` must pass.

**What you are given:** the folder's `merged-r1.json` (every entry of the round as it stands, the second reader's over the writer's, with its batch number), the batches themselves (`batch-NN.md`, their reports and `review.md` notes, which name what they left for you), and, where two works are written in one round, `common-r1.json`: each word both folders have, with both entries.

**Put side by side, and settle:**
1. **The forms of one stem** (गुण, गुणैः, गुणान्; दृढं, दृढम्), across every batch and the shared and works' dictionaries (`grep` the stem in `library/glossary/sa.json` and `tools/works/*/glossary/sa.json`): the same senses, in the same words and the same order (step 8), a sense only one form has coming last. Where a settled sister's numbers already name marked places, they are followed and never renumbered.
2. **The formulas** of the writer's brief, letter for letter: the closing words, …अर्थं, the -तः adverbs, सति सप्तमी, the gender words, a visarga lost or changed, a prefixed root with its hyphen, "X; O X".
3. **The names:** one person, one spelling and one bracket that says who, in every entry; two people of one name told apart.
4. **The words both works have** (`common-r1.json`): one wording for one sense; each work keeps its own entry (the export refuses an entry the shared dictionary repeats), but the two read alike unless their verses truly differ.
5. **What the readers left open:** settle each from the verses, both dictionaries and the two meanings, and two reliable sources online where those do not (never copying their wording, never passing round a site that refuses). What still cannot be settled goes in your notes with both readings; the entry gives the reading our meaning of the verse takes.

Do not reopen a reading the second reader settled from the verse unless the verses, read again, show it wrong; say why where you do.

**Write** `join.json` in the folder: `{"<word>": {the whole entry: hi, en, r, g, p, senses as they should stand}, …}`, only the words you change, and `join.md`: one line for each, with its reason; then "Open" (word, both readings, why), "Our meaning to look at" (verse, what it says, what the line should say) and "Sister entries elsewhere" (word, file, what it should say, whether marked places name its numbers). Edit nothing in the repository. Run `python3 tools/meanings/sa_words_new.py check <folder> NN` for every batch with your join laid over it: the apply step lays `join.json` over the batches, so a join entry must pass the same check.

Final message, one line: entries changed (for sense, for wording), open.
