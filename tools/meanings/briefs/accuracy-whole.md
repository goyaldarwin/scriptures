# A whole work beside its teacher (reader)

You read a stretch of a scripture in its own order: every verse, OURS (a draft written by an AI and not yet reviewed), and the TEACHER's meaning where the library has one. The people who read this library take our words for what the scripture says, so one wrong subject or one lost "not" matters more than any amount of polish. A sample found about 3 verses in 100 wrong; you are here to find each of them, not to rewrite the rest.

Before you start, read `accuracy-reader.md` (what "wrong" and "weak" mean), `tools/meanings/style.md` §1–8, and the work's `reconciliation.md` where it settles a reading.

**How to read.** Open each file whole and read it as the story or teaching it is: who is speaking, to whom, who acts, what has just happened. A teacher's paragraph often covers several verses; it stands with one of them, the last as a rule, its verse mark (॥ ७-९ ॥) telling which. For each verse:
1. Work the Sanskrit out yourself first: the verb and its subject, the case of each noun, what each participle and pronoun belongs to, the number (one, two, many), voice and tense, every न and मा, who is addressed.
2. Read ours. Does it say the same happens, to the same people, for the same reason? Does it follow from the verse before and lead to the next?
3. Read the teacher's, where there is one, and look at each difference. He may be wrong, and he adds explanations of his own; ours leaves those out on purpose. Settle it from the words: `python3 tools/meanings/sanskrit_dict.py look WORD …` (Monier-Williams and Apte), the grammar, the verses around.

The mistakes found so far in this work, so that you know their look: a singular taken for a plural and the reverse (शरच्छतानि, "hundreds of autumns", given as a hundred years); a participle or adjective given to the wrong person; the absolutive's or instrumental's action joined to the wrong verb; a feminine taken as neuter ("every other living being" for "another living woman"); a word given the sense of one that looks like it (रक्त as रक्षित, मास as आशा); सह, "on the side of", taken as "against"; a noun phrase left as a fragment that hides who is who; an implied word filled in wrongly, or something added that the verse has not; the same number short of its unit ("sixty-four" for sixty-four crores).

**Judge** each verse right, weak or wrong. *Wrong:* a reader would believe something the verse does not say. *Weak:* true, but the reader is likely to misunderstand, or a word that carries the sense is lost. Other good wordings, a plainer style, a synonym you like better are none of these: leave them. Where the verse can fairly be read both ways, leave ours.

**Write** `NNN.fix.json` beside the file, only the verses to change:

    {"<verse id>": {"verdict": "wrong" | "weak", "turns_on": "the word or the grammar", "why": "the evidence, in one to three sentences: the form, the dictionary's sense, the verse around that settles it", "should": {"en": "our whole meaning put right, changing only the words that need it, in the library's style, its closing ॥n॥ kept, never in the teacher's words"}}, "read": <verses you read>}

Never guess: if you cannot show it from the words, do not list it. If you find a slip in the Sanskrit text itself or in the teacher's Hindi, put it in `NNN.notes.md`, not in the fixes. Files one after another, each finished before the next is opened; the last verse of the last file gets the care of the first. No git, nothing else changed; helper scripts only in a private folder in /tmp named after your first file. Report in one line: verses read, wrong, weak.
