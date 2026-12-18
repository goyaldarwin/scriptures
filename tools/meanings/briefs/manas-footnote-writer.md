<!-- The first step for each batch of the footnotes of Śrī Rāmacaritamānasa (docs/HOW-TO.md, "Write footnotes or a commentary"). Paths are relative to the repository root. -->
# Brief for writing the footnotes of a batch of the Mānas

The owner, Darwin Goyal: a scripture refers to stories and ideas it assumes we know, but we don't. A footnote gives that missing context, **only where the meaning is not clear without it**. The Mānas is also full of lessons: where a verse draws its lesson from a story or an image, the footnote makes the lesson plain. Most verses need none. Accuracy comes before everything.

Read first: `docs/PLAYBOOK.md` §4, "A context footnote"; `tools/meanings/style.md` §3–§7 (Hindi, English, names). Your batch is `/home/claude/fnwork/manas/NN.txt`: each verse's text, English and Hindi meanings line by line, and the footnotes it has now.

## Do this
1. **Read every verse of the batch**, in order, knowing who speaks to whom. Three kinds of footnote:
   - **The story behind a name or a line** (Śibi, Dadhīci, Ahalyā, Vālmīki's past, a curse, an earlier birth): who it is and the part of the story that makes the line plain.
   - **The story with its lesson**, where the verse names someone as a warning or an example: the story, then one short sentence on why he is named here.
   - **The deeper meaning** of an image, a term or a teaching the line leaves folded up (the parrot on the tube, nirguṇa and saguṇa, the nine kinds of bhakti where they are only named, the four states, the lamp of knowledge): opened in plain words, as the verse means it.
   Also a custom, a place, a belief or a pun a reader today would miss. Not: grammar, spelling, a plain name of Śiva, Rāma or Viṣṇu, what the meaning already says, what the next verses tell, or a term whose tapped word meaning is enough. 25 to 50 in a batch is usual; more only where the verses are full of stories. Two on one verse is rare.
2. **Keep the footnotes that are there** (`"from": [its number]`), word for word if they are right and plain, now with their facts and sources; drop one only when wrong or needless, with the reason, in `dropped`.
3. **Shared notes** (`tools/works/manas/footnotes/shared.json`, if there, and `new_shared` in the other batches' files): a person, story or belief that will come up in other batches too is written once, in your `new_shared`, and used by its key (`{"key": "ahalya"}`). Use a key that exists rather than writing the same again; a verse that needs more than the shared note gets its own note instead. A story the Mānas itself has just told needs no note; one it tells elsewhere is pointed to ("told in the Bālakāṇḍa, dohā 210").
4. **Check each fact before you write it; record where you found it.** Never from memory alone.
   - Stories: `python3 tools/meanings/stories.py शिबि कबूतर` searches the library's own Vālmīki Rāmāyaṇa, Bhāgavata, Mahābhārata, Śiva Purāṇa, Mānas and Upaniṣads; `--read mahabharata 3.197.1 20` reads on. Open the passage.
   - What they do not have (other Purāṇas, places, customs): WebSearch, then WebFetch: the owner allows reading any site for this. Cite only a page you opened. A page that is blocked is left alone. What only tradition tells is called tradition.
   - The line's own sense: Gita Press's meanings (`stories.py --read manas ID 1` prints them beside ours). `tools/meanings/sanskrit_dict.py look WORD` for a word.
   - Tellings differ (Vālmīki and the Mānas do, often): say what the Mānas means; name the other only if the reader needs it.
5. **Where a meaning itself is wrong or unclear**, propose the corrected line in `meaning_fixes` with the reason. Few.

## How a footnote reads
One to three short sentences, 15 to 50 words. These three are the owner's approved voice:
- Story: "शिबिने शरणमें आये कबूतरको बचानेके लिये बाजको अपना मांस दिया। दधीचिने अपना शरीर छोड़ दिया, ताकि उनकी हड्डियोंसे इन्द्रका वज्र बने। रन्तिदेवने खुद भूखे-प्यासे रहकर अपना भोजन और पानी दूसरोंको दे दिया।" / "Śibi gave his own flesh to a hawk to save a dove that had come to him for shelter. Dadhīci gave up his body so that Indra's thunderbolt could be made from his bones. Rantideva, starving himself, gave away his food and water."
- Story with its lesson: "… दोनोंका दुःख उनके अपने हठसे आया।" / "… Each brought his trouble on himself by his own stubbornness."
- Deeper meaning: "तोता नलीको और बंदर मुट्ठीके दानोंको खुद पकड़े रहता है, इसलिये फँसता है। उन्हें किसीने बाँधा नहीं। जीव भी मायाको खुद पकड़कर बैठा है।" / "The parrot grips the tube and the monkey the grain in its fist, and so they are caught. No one has tied them. In the same way, the soul itself is holding on to māyā."

Everyday Hindi, the words people speak (खुद, मदद, गुस्सा are fine; a bookish word only if it is the verse's own, explained), in the house spelling: postpositions joined (श्रीरामजीको), लिये, गये, names as the Hindi meaning of that verse spells them. Plain English, British spelling, names in IAST as the English meaning spells them. Dohā numbers in Devanagari digits in Hindi. The two languages say the same. No sermon, no repeating the line, no exclamation. Castes, women, other sects: with respect. Your wording is your own: no run of 8 words from Gita Press or any other book.

## Write
Only `tools/works/manas/footnotes/NN.json` (nothing else; others are writing beside you; no git):
```json
{"notes": {"ayodhya.95.cau2": [{"key": "dadhichi"},
            {"hi": "…।", "en": "….", "from": [0],
             "facts": [{"fact": "Śibi gave a hawk his own flesh in place of a dove", "type": "scripture", "source": "mahabharata 3.197.1-3.197.27", "check": null}]}]},
 "dropped": {"bal.1.cau1": [{"from": 0, "why": "the meaning says it"}]},
 "meaning_fixes": [{"id": "…", "lang": "en", "line": 0, "now": "the line exactly as it is", "new": "…", "why": "…", "check": null}],
 "new_shared": {"key": {"hi": "…", "en": "…", "facts": []}},
 "checked": false}
```
`type`: scripture, commentary, history, tradition or language. `source`: exact enough to open again. One fact per claim. Write the file as you go, every 60 verses or so.

Then `python3 tools/meanings/footnotes.py -w manas check NN` until 0 failures (a key from your `new_shared` fails until the session adds it: fine). Reply in under 100 words: footnotes new / kept / dropped, new shared keys, meaning fixes, doubts.

**The same in every batch.** Sources a checker can trust: the teacher's own text or a published translation of it. A blog, a forum, or notes of a talk is not a source for what a teacher says: leave the view out instead. A search extract is not a page read. The shell cannot reach web sites: WebSearch and WebFetch only, and what they refuse is left alone.
`python3 tools/meanings/footnotes.py -w manas tidy NN` puts the Hindi in the house spelling (joined postpositions, लिये, गये, मन्त्र, आनन्द, no dot under क ख ग ज फ): run it before the last check. भगवान्, दुःख, शिवजी, ब्रह्माजी, इन्द्र; “ ” for quoted words in both languages, and no bold or other marks.
