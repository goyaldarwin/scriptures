# What we write under a verse, how, and with which prompt

Four things stand under a verse, each with its own work to do, and each of its words opens its meaning at a tap. This page says what each is for, the rules all share, the rules of each, and the process and the prompt (the brief) that makes it. The finer rules of language are in `tools/meanings/style.md`; the owner's decisions with their reasons in `docs/PLAYBOOK.md` §4; the commands in `docs/HOW-TO.md`.

## The four, and the word
| | What it answers | Length | Where |
|---|---|---|---|
| **Meaning** | What does the verse say? | a line for each line | every verse |
| **Summary** (ਭਾਵ) | What is the whole shabad telling me? | one to three short sentences | a shabad of Sri Guru Granth Sahib; written and kept, not shown in the app |
| **Footnote** | What does the verse take for granted that I do not know? (a person, a story, a custom, a belief, an event, a pun) | one to three short sentences | only where the meaning is not clear without it |
| **Commentary** | What is the thought inside it, and how have the teachers read it? | 35 to 170 words | the Upaniṣads, the Vedic hymns, the Bhagavad Gītā, the Japji Sahib |

| **Word meaning** | What does this word mean, here? | a few words | every word, at a tap |

A thing is said in one of them only: what the meaning says, the footnote does not repeat; what the footnote tells, the summary does not retell. The reader can always tell the verse's words from ours: **the meaning holds only what the verse says or plainly implies; everything we draw from it stands apart, under its own name.**

## Rules all share
1. **Accuracy first.** From the original verse, its grammar, the dictionaries and its context; the commentaries are read to check, and a fact is never written from memory.
2. **Everyday language.** The words a person uses at home today, in short sentences. The test: a reader of fifteen who has never opened a commentary follows it at first reading. The commentaries' own vocabulary is the usual way bookish words come in; their sense is taken, not their words. What a commentary adds in brackets is its own, not the verse's: it does not slip into the line as if the verse said it. A hard word stands only when it is the verse's own or a term the tradition lives by (ਨਾਮ, ਹੁਕਮ, ਸਾਧ ਸੰਗਤ), and is made plain where it stands.
3. **Context.** Read the whole shabad, hymn or episode before writing a line of it.
4. **Our own wording,** and every reading, fact and source on record, so that any line can be opened again.
5. **The languages say the same,** each in its own natural way; neither is translated from the other.
6. **Written by one, checked by another** who did not write it and opens the sources.
7. No sermon, no praise of the text, no doctrine of another school read into it; every community spoken of with respect.
- **A reading that no teacher gives is not ours to make.** Where our reading of the grammar goes against every commentary, the line says what they say, and the other is put before the owner: people live by these words, and a new sense is his to take.

## The meaning
Why these rules: an exact meaning can still be a poor one. "ਸ਼ੂਮ ਨੇ ਦੌੜ ਦੌੜ ਕੇ ਮਿਹਨਤ ਕੀਤੀ" (Ang 712) is correct word for word, yet the owner, a Punjabi speaker, had to ask what ਸ਼ੂਮ is, and nothing told him that the miser, the woman and the labourer are three pictures of one person, the one in the Rahao line.

1. **Start from the Rahao** (ਰਹਾਉ): it holds the shabad's thought, and the other lines unfold it. In one sentence, for yourself, say what the shabad says; then write each line so that it does its part in that.
2. **Show how the lines join.** Where a line is an example, a comparison, a reason, a contrast or an answer, the sentence says so: ਉਹ ਉਸ ਕੰਜੂਸ ਵਰਗਾ ਹੈ ਜਿਸ ਨੇ…, ਪਰ…, ਕਿਉਂਕਿ…, ਇਸੇ ਤਰ੍ਹਾਂ… / "He is like the miser who…", "but", "for", "in the same way". The link must be the shabad's own.
3. **Let an image be seen.** A picture whose sense is lost today is said so that it is seen: ਤੁਹ ਛੜਨਾ is beating husks with no grain in them. What the picture stands for goes into the line only where the verse makes it plain; else into the summary.
4. **Who speaks, to whom, about whom** is in the sentence, once, where it changes: the mind, God, a yogi, Maya spoken of as a woman.
5. **Whole sentences, few brackets.** A word the line implies is written into the sentence. Brackets are for a term's short gloss, seldom.
6. **Every word of the verse is in the meaning,** in the verse's order, one piece per line, and a piece reads as a sentence under its line.
7. **Everyday words** (rule 2 above; the list for Punjabi: `tools/meanings/style.md` §13).

## The summary
In Sri Guru Granth Sahib only: a shabad is a whole, and its thought can be said in a sentence; a story or a single śloka does not need it. It is kept in the work's `summary/<lang>/scriptures.json` (`{"about", "m": {verse id: text}}`), as footnotes and commentary have their own place (the owner: create it and store it; where and how to show it is for him to decide).
1. One to three short sentences after a shabad: the thought of the Rahao, and what the pictures or the turns of the shabad have in common.
2. **Only what this shabad says,** in plain words. It must stand on named lines of the shabad. No moral of ours, nothing from another shabad, no "the Guru teaches us that".
3. It does not say the meaning again. If the meaning already says it all, there is no summary.
4. Where a reader could take a line wrongly, the summary says what is meant (Ang 871: the woman is Maya, no woman is spoken of; Ang 196: pain is not praised).
5. Where the commentaries draw the thought differently, it keeps to what they share.

## Footnotes
Only for what the verse takes for granted: who, what, which story, which custom, when. Each fact with its source, opened and read. The same story in the same words at every verse that needs it. Not a word's sense (a tap gives it), not grammar, not what the meaning says. In full: `docs/PLAYBOOK.md` §4, "A context footnote".

## Commentary
Opens the thought of a verse for someone who has never read philosophy: begin with the thought, open the image, say how the verse follows from the one before, name each teacher whose view it is, evenly. As long as the verse needs, never filled. In full: `docs/PLAYBOOK.md` §4, "Our own commentary".

## Word meanings
The dictionary keeps every meaning a word has; the verse decides which one is shown (`docs/PLAYBOOK.md` §5).
1. **Our checked meaning of the line decides,** so a work's words are marked only once its meanings are written and reviewed. The commonest meaning is never a default.
   **A work that has only a copied translation** (the Vālmīki Rāmāyaṇa) is marked from the verse itself: its grammar and its context decide, and the copied Hindi and English show how the line is understood. The reason: a translation we may not correct is freer than ours, joins several verses in one paragraph and adds words of its own, so where it passes over a word or renders it loosely, following it would teach the word wrongly.
2. **The small words matter as much as the great ones:** of, to, from, who, "indeed" are where one spelling has the most meanings (ते, को, कर, ਤੇ, ਕਰ), and where a reader loses the line.
3. **A word that fits no meaning is the dictionary's fault, not the line's.** The nearest meaning is never taken: the missing one is added. Settling the dictionary corrects far more than reading the marks again does, so it comes before the second reading.
4. **One word, its forms read together:** पुरुष, पुरुषः and पुरुषो are three entries of one word; their meanings are worded alike and their marks agree. A formula that comes again (इति closing a chapter, ਪਰਮ ਗਤਿ) has the same meaning wherever it comes; batches are read by different readers, so this is looked at across them at the end.
5. **A name is not its word:** शिव may be the god or "auspicious", सिद्धि a power, a consort of Gaṇeśa or the poet. Our meaning of the line says which.
6. **Where our meaning leaves the word out, or its two languages take it differently,** the mark follows what our meaning says, and the line goes on the list of lines to look at (`docs/reviews/word-marks-lines.md`). Reading every word this closely is also the best test our meanings get.

## The process and the prompts
**How a round is run,** whatever is being written:
- **A sample first:** a few verses of each kind go to the owner before the whole work; his corrections become rules here and in the brief, and only then does the round start.
- **Batches side by side,** each agent writing a file of its own and nothing in the repository; what batches share (a note told at many verses, a dictionary entry, a name's spelling) is settled once, by the session or by one agent, between the writing and the checking.
- **The checker chooses before looking:** the writer's answer is covered, the verse read, then the two compared. A checker who starts from the writer's answer agrees with it.
- **A report is true of the batch as it was written:** after the shared things are settled, an older report may name what is already put right; each finding is looked up again before it is applied.
- **A second reading goes where it changes something:** every place where the first round shows many corrections (meanings, footnotes, commentary: always); for marks, one batch in four whole and the places the writer was unsure of. A writer is asked for his doubts, and honest ones are worth more than few.
- **The round ends whole:** a part or a work is finished, checked and published before the next begins, and the owner is told what it cost, so that he can choose the next.

Each step is one agent's, with its own brief in `tools/meanings/briefs/`; a later step's fix wins. The commands: `docs/HOW-TO.md`, the sections named "Write our own meanings…", "Write footnotes or a commentary", "Write the Gurbani word meanings" and "Mark which meaning a word has in each verse".

| | 1. Write | 2. Read and correct | 3. Copy audit | 4. Accuracy | 5. One voice |
|---|---|---|---|---|---|
| Meaning and summary, Sri Guru Granth Sahib | `gurbani-writer.md` | `gurbani-reviewer.md` | `gurbani-copy-auditor.md` | `gurbani-accuracy-checker.md` | `gurbani-consistency.md` |
| Second look and summary, Sri Guru Granth Sahib | `gurbani-second-look-writer.md` | `gurbani-second-look-checker.md` | in steps 1 and 2 | in step 2 | `gurbani-consistency.md` |
| Meaning, the Mānas | `manas-writer.md` | `manas-reviewer.md` | `manas-copy-auditor.md` | `manas-accuracy-checker.md` | `manas-consistency.md` |
| Meaning, Sanskrit works | `sanskrit-writer.md` | `sanskrit-reviewer.md` | `sanskrit-copy-auditor.md` | `sanskrit-accuracy-checker.md` | `sanskrit-consistency.md` |
| Footnotes, Gurbani | `footnote-writer.md` | `footnote-checker.md` | | in step 2: every source opened | |
| Footnotes, the Mānas | `manas-footnote-writer.md` | `manas-footnote-checker.md` | | in step 2 | |
| Commentary | `commentary-writer.md` | `commentary-checker.md` | | in step 2 | |
| Word meanings, Sri Guru Granth Sahib | `pa-words-new-writer.md` | `pa-words-new-reviewer.md` | | in step 2 | |
| The accuracy sample | | `accuracy-reader.md`, blind; `accuracy-teachers.md`, beside the human teachers | | `accuracy-judge.md` | |
| Which meaning a word has in each verse | `word-marks-writer.md`, then the dictionary: `word-marks-dictionary.md` | `word-marks-checker.md` | | in step 2 | the session: forms and formulas across the batches |

**When the owner finds a fault in one verse,** ask which rule let it through. Correct the verse, then the rule here and the brief, then look for the same fault in the rest.
