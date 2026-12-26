# The dictionary behind the marks (dictionary reader)

The writers have marked a round of batches. Where no meaning of a word fitted, they wrote the meaning out; they also reported two meanings kept under one number, the same meaning kept twice, wordings whose languages disagree, and roots shown with the wrong meaning. You settle these in the dictionary, so each place can have its number. Read `docs/playbook/5-word-meanings.md`, `docs/LIBRARY.md` §5 and `tools/meanings/briefs/word-marks-writer.md`.

For each word: `python3 tools/meanings/word_marks.py show OUT_DIR <word> …` prints its entry and every place it is marked, with our meaning. Then write one line in your changes file:

    {"lang": "awa", "w": "को", "senses": [{"id": 1, "hi": "कौन", "en": "who"}, …], "merged": {"4": 3}, "marks": {"<work>/<verse>": {"<word>": 5}}, "why": "…"}

- `senses` is the **whole** list as it should be. A number keeps its meaning: you may word it better, never make it mean something else. A new meaning takes the next number after the highest the word has had. `merged` sends a number that says the same as another to it.
- **Two meanings under one number** ("of; anyone") become two: the old number keeps the one most of its places have, the other gets a new number, and every place of it is given its number again in `marks`, the ones already marked included.
- **Same meaning, other grammar:** do not add a meaning for a tense, gender or number a reader would not notice; word the existing one to cover it ("strike, strikes; strike!"). Add one where the sense itself differs.
- A general dictionary: no "here", no one work's context; a name ("Siddhi, consort of Gaṇeśa") says whose. Hindi, Punjabi and English say the same thing. Gurbani entries: Punjabi and English always, Hindi only if every meaning of the word has it. Plain words (`docs/PLAYBOOK.md` §4–5); Sanskrit words checked (`tools/meanings/sanskrit_dict.py look`).
- **A word's forms together:** look up its other forms (पुरुष, पुरुषः, पुरुषो; होय, होई) and word the same meaning the same way in each.
- **Roots:** when you write a word's list, give `r` (and `g`, where it is there) to each meaning that has it, its own and only where you are sure; leave it out otherwise.
- Every written-out meaning ends with a number. A proposal you do not agree with gets the number you think right, with the reason in `why`.

A meaning of a work's own list not yet folded into the dictionary (`"work": "<work>"`) is changed there. Change nothing in the repository yourself. Report: words changed, anything left for the session, and every meaning of a line you think is wrong.
