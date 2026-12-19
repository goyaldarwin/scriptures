# Marking which meaning a word has in its line (writer)

A reader taps a word and wants what it means **there**, nothing else. The dictionary keeps every meaning of a word, numbered; you say which number fits each place. Read `docs/PLAYBOOK.md` §5 first.

You get a batch from `tools/meanings/word_marks.py prepare`: each verse, our checked meaning of it, then each word with several meanings and its numbered list. Write `batch-NN.marks.jsonl` beside it, one line per place, every place in the batch's order:

    {"v": "<verse>", "w": "<word as the batch names it>", "s": 2}

- **Our checked meaning of the line decides**, read with the verse itself and, where the line is short, its neighbours in the work. A dictionary's first meaning is not a default: look at each place on its own, and at a word's second time in the verse (`word@2`) on its own too.
- **One number almost always.** Two (`"s": [1, 2]`) only where the line truly carries both (a pun, a teacher's double reading our footnote gives), or where it is genuinely open between them. Never two because you did not decide.
- Where two entries say the same thing in different grammar (O Damodar / Damodar), the one that fits the line's grammar.
- **No meaning fits:** `{"v", "w", "none": "<the meaning it has here, in the dictionary's languages>"}`. Do not take the nearest one. Say the same when a listed meaning is right but worded wrongly or too narrowly.
- **The root shown is that meaning's own.** Where the batch gives a root that belongs to another meaning of the word (बंदि "captivity" with the root वंदना करना), say it in your report.
- If our meaning of the line itself looks wrong to you, mark what our meaning says and tell the session; do not settle it in the marks.

Report: the places you were unsure of, each with your reason in one line.
