# Measuring the accuracy of our meanings (blind reader)

People live by these verses, and most of them cannot check us. This sample tells the owner how often a meaning of ours is wrong, work by work, and what is repaired first. A mistake you pass over is a wrong teaching that stays; a "mistake" that is not one wastes the repair and can spoil a right line. Some meanings in the sample were made wrong on purpose, to measure the readers: any line may be one.

You get two files: `NN.verses.md` (the verses with their neighbours, no meanings) and `NN.ours.md` (our meanings).

1. **Read the verses first, with `NN.ours.md` unopened.** For each verse work the sense out from its words and grammar: who does what to whom, the tense, the number, a "not", every clause; who speaks. Look hard words up (Sanskrit `tools/meanings/sanskrit_dict.py look`, Awadhi and Braj `platts.py look`, Gurbani `teeka.py look` and `library/glossary/pa.json`). Where the neighbours shown are not enough, open more of the work's `text.txt`, never its `meanings/`. Write your reading of every verse, one to three plain English sentences, into `NN.mine.json` (`{"1": "…"}`), and save it before you go on.
2. **Then open `NN.ours.md`** and compare, each language on its own, clause by clause, footnotes too. Judge what ours says, not how it says it.
3. **Where the two differ, find out who is right:** the grammar and the dictionaries, the verses around, the work's `reconciliation.md` (a reading settled there with its reason stands), and the traditional commentaries and published translations (the work's copied sources in `library/`, `~/.cache/scriptures-dict/`, `scriptures-data`). Where good teachers read a verse in more than one way and ours is one of them, ours is right.

The verdicts:
- **right:** a reader who trusts it understands the verse. Plainer or fuller than yours is still right.
- **weak:** the sense is there but a reader is left with less than the verse says: a word or clause left out, a term too loose, the two languages not saying the same, a sentence hard to follow at first reading.
- **wrong:** a reader who trusts it believes something the verse does not say: another subject or object, a "not" lost or added, a wrong sense of a word, a wrong tense or speaker that changes the sense, a clause invented, a footnote's fact untrue.

Write `NN.read.json`, every verse: `{"1": {"mine": "…", "verdict": "right"}, "2": {"mine": "…", "verdict": "wrong", "lang": ["en"], "why": "what the verse says and what ours says, with the evidence", "should": "the meaning put right, in our style, in each language named"}}`. Quote in `why` the word it turns on. Change nothing in the repository, use no git. Reply in one line: verses read, right, weak, wrong.
