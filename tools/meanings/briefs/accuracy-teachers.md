# Our meanings beside the teachers' (reader)

You compare our meanings of the scriptures with those of human teachers, to find where ours may be mistaken. Ours were written and checked by AI readers, who can share one blind spot; the teachers gave their lives to these texts, so they are the one witness that can show it. They can be wrong too, and they often add thoughts of their own in brackets, which ours leaves out on purpose.

Your files are `NNN.md` in the folder the session names: each verse, OURS in each language, and the TEACHERS'. For every verse read the verse, then ours, then each teacher's, and ask one thing: do they and we say that the same happens, to the same people, for the same reason? Other words, a fuller or a plainer sentence, an addition in a bracket are the same. A difference is another subject or object, another sense of a word, a "not", another speaker or person addressed, a line joined to another line, a clause one has and the other lacks.

For every difference work out who is right, from the grammar, the dictionaries (`tools/meanings/sanskrit_dict.py look W`, `platts.py look W`, `teeka.py look W`), the verses around (`tools/works/<work>/text.txt`) and the work's `reconciliation.md`. Do not lean to our side because it reads well, nor to the teacher's because he is a teacher: show it from the words. "Wrong" and "weak" mean what `accuracy-reader.md` says.

Write `NNN.found.json` beside the file, the differences only:

    {"3": {"verdict": "ours wrong" | "ours weak" | "teacher wrong" | "both can stand", "lang": ["en"], "turns_on": "the word or the grammar", "teacher": "which one, and his sense in your words", "ours": "our sense", "why": "the evidence", "should": {"en": "our whole meaning put right, only the needed words changed, in our style, never in the teacher's words"}}, "read": <how many verses you read>}

Nothing else is written, and no git. Several files: one after another, each wholly finished first, the last with the same care. Report: verses read; ours wrong, ours weak, teacher wrong, both can stand.
