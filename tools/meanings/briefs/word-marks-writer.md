# Marking which meaning a word has in its line (writer)

A reader taps a word and wants what it means **there**, nothing else. The dictionary keeps every meaning of a word, numbered; you say which number fits each place. Choose each one yourself: no script, no rule that fills in a word everywhere. Read `docs/PLAYBOOK.md` §5 first.

You get a batch from `tools/meanings/word_marks.py prepare`: each verse, our checked meaning of it, then each word with several meanings and its numbered list. A word's meanings are given in full the first time a batch has it, then in English alone. Write `batch-NN.marks.json` beside it, every place of every verse, one verse per line:

    {
    "<work>/<verse>": {"<word as the batch names it>": 2, "<word@2>": 1},
    …
    }

- **Our checked meaning of the line decides**, read with the verse itself and, where the line is short, its neighbours in the work. A dictionary's first meaning is not a default: look at each place on its own, and at a word's second time in the verse (`word@2`) on its own too.
- **One number almost always.** Two (`[1, 2]`) only where the line truly carries both (a pun, a teacher's double reading our footnote gives), or where it is genuinely open between them. Never two because you did not decide.
- Where two entries say the same thing in different grammar (O Damodar / Damodar), the one that fits the line's grammar.
- **A formula that comes again** (a chapter's closing इति, ਪਰਮ ਗਤਿ) and the forms of one word (पुरुष, पुरुषः, पुरुषो) have the same meaning wherever the sense is the same: look back at what you chose before.
- **No meaning fits:** in place of the number write the meaning it has here, in the dictionary's languages (`"<word>": "सँवारा = accomplished"`). Do not take the nearest one. Say the same when a listed meaning is right but worded wrongly or too narrowly.
- **The root shown is that meaning's own.** Where the batch gives a root that belongs to another meaning of the word (बंदि "captivity" with the root वंदना करना), say it in your report.
- If our meaning of the line itself looks wrong to you, mark what our meaning says and tell the session; do not settle it in the marks.

Beside the marks write two more files:
- `batch-NN.unsure.json`: `["<work>/<verse> <word>", …]`, every place a careful second reader should look at: where two meanings were close, where you gave two numbers, where our meaning leaves the word out. The second reader reads these in every batch, and every place in one batch of four; so be honest rather than brief.
- `batch-NN.report.md`: for the dictionary reader, only what you met in this batch: the same meaning under two numbers; two meanings under one number; wordings whose languages disagree or that are too narrow; roots shown with a meaning they do not belong to; lines whose meaning looks wrong. One line each, with the word, its language and number.

Final message: one line, with how many places are marked, written out and unsure.
