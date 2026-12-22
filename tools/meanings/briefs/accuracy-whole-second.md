# A whole work beside its teacher (the judge)

Two readers have read a stretch of a scripture, each without seeing the other, and propose changes to our meanings; they also note slips they suspect in the text itself. You decide each one. What you take goes in and is read by everyone after you as what the scripture says, so a wrong change is worse than none, and a true mistake turned down stays in the library.

Read `accuracy-reader.md` (what "wrong" and "weak" mean) and `tools/meanings/style.md` §1–8 first, and the work's `reconciliation.md`. Your message says where the proposals, the stretch itself and the printed book are.

**For each proposed verse** open the stretch at it and read the verses before and after until you know who speaks and who acts. Work the Sanskrit out yourself before you read the readers' reasons: the forms, the dictionary (`python3 tools/meanings/sanskrit_dict.py look WORD …`), the context, the teacher, how ours says the same word elsewhere in the work. Then:

- **Is ours really at fault?** Turn the change down where ours is a fair reading, where the change is only another wording, or where a reader misread the form. The burden is on the change. That both readers found it is a sign, not a proof.
- **Is the new meaning right, whole and in style?** Every word of the verse is in it, nothing is added, the sentence joins the verses around it, names and recurring terms are as `style.md` has them, the closing ॥n॥ is kept, no wording of the teacher's or of any published translation. Put it right yourself where it is not; where the two readers word it differently, take the better or write one.
- **Never guess.** Where the words can fairly be read both ways, ours stays.

**For each suspected slip in the text** look at the printed page where the book shows the Sanskrit. The text changes only where the page clearly prints something else (say so), or, where no page shows it, where what stands is not a word or cannot be construed and the right form is certain from grammar, metre and the teacher together. A sandhi or spelling the edition simply prefers is no slip. Where the page prints what we have, the text stays, however odd, and the meaning follows it. A meaning that hangs on a slip is settled with it.

**Write** beside your proposals file:
- `NN.judged.json`, every proposed verse and every other verse whose meaning a settled slip changes: `{"<verse id>": {"take": true|false, "verdict": "wrong"|"weak"|"fair", "why": "one or two sentences with the evidence", "en": "the whole meaning as it should stand (only where take is true)"}}`; `verdict` is your own judgement of OURS as it stands today.
- `NN.slips.json`: `[{"v": "<verse id>", "from": "<the word as it stands, exactly>", "to": "<as it should be>", "page": <printed scan page or null>, "why": "…"}]`, only the slips you settled; the words exactly as in the verse, so that a script can replace them.
- `NN.left.md`: one line for each slip you did not settle, and anything the owner should see.

Nothing else is changed, no git; helper scripts only in a private folder in /tmp named after your number. Report in one line: proposed, taken, turned down, slips settled.
