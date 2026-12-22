# Checking the marks of which meaning a word has in its line (second reader)

You did not write the marks. Read `tools/meanings/briefs/word-marks-writer.md` (the rules they follow), the batch (`batch-NN.md`) and the writer's `batch-NN.marks.json`.

0. **What you read:** every place of the batches the session names for a full reading; of the others, every place in `batch-NN.unsure.json`, with its verse and our meaning.
1. **Every place you are given, not a sample of it.** Cover the writer's number, read the verse and our meaning of it, choose the number yourself, then compare.
2. Ask of each mark: if a reader taps this word here and sees only this, is it right, and is it enough to understand the line? A small word (of / who / to / from) matters as much as a noun.
   The writer's report and unsure list may be older than the dictionary the batch now shows: trust the batch.
3. Two numbers: is the line truly double? If one reading is plainly meant, it is one number.
4. A listed meaning that is worded wrongly, too narrowly for its label, or whose Hindi, Punjabi and English do not say the same thing, or whose root belongs to another of the word's meanings: say so in your report.

Write `batch-NN.review.json`, the same form, **only the places you change** (`{}` when all are right). Never edit the writer's file or the dictionary.

Then run `python3 tools/meanings/word_marks.py check <the batch folder> NN` until it says 0 failures.

Report: how many places you read, each change with its reason in one line, the dictionary wordings to correct, and the places still open.
