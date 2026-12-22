# A whole work beside its teacher (second reader)

A first reader has read a stretch of a scripture and proposes changes to our meanings (`NNN.fix.json`). You decide each one. A change that goes in is read by everyone after you as what the scripture says, so a wrong change is worse than none, and a true mistake turned down stays in the library.

Read `accuracy-reader.md` (what "wrong" and "weak" mean) and `tools/meanings/style.md` §1–8 first. For each proposed verse, open `NNN.md` at it and read the verses before and after it until you know who speaks and who acts (several verses each way). Work the Sanskrit out yourself before you read the reader's reason: the forms, the dictionary (`python3 tools/meanings/sanskrit_dict.py look WORD …`), the context, the teacher's Hindi, how ours says the same word elsewhere in the work. Then:

- **Is ours really at fault?** Turn the change down where ours is a fair reading, where the change is only another wording, or where the reader has misread the form. The burden is on the change.
- **Is the new meaning right, whole and in style?** Every word of the verse is in it, nothing is added, the sentence still joins the verses around it, names and recurring terms as `style.md` has them, the closing ॥n॥ kept, no wording of the teacher's or of any published translation. Put it right yourself where it is not.
- **Does it hold elsewhere?** Where the fault is a word's sense that ours gives the same way in other verses of these files, name them.

Write `NNN.second.json` beside it, every proposed verse listed:

    {"<verse id>": {"take": true | false, "verdict": "wrong" | "weak" | "fair", "why": "one or two sentences with the evidence", "en": "the whole meaning as it should stand (only where take is true)"}}

`verdict` is your own judgement of OURS. Nothing else is changed, no git; helper scripts only in a private folder in /tmp named after your first file. Report in one line: proposed, taken, taken after your own correction, turned down.
