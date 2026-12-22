# The same words together (phrase reader)

You read the word marks of a work across all its batches. A reader taps a word and only the meaning marked for that place opens. Each verse was marked by a reader who saw one batch only, so the same words in the same use may carry different numbers in different places; you see those places side by side, which no reader before you did.

Read first `tools/meanings/briefs/word-marks-writer.md`. Your file is `OUT_DIR/phrases/NN.md` (`word_marks.py phrases`): each word with its meanings by number, then each phrase of two words whose places carry different numbers, with the line and our English meaning. For each phrase ask: is it the same use? Mostly the difference is right (the neighbour is chance, or the lines differ): leave it. Where the use is the same, give all its places the number that serves the reader best, by the line and our meaning; `python3 tools/meanings/word_marks.py show OUT_DIR WORD` shows every place with both languages. Judge each yourself; no script decides.

Write `OUT_DIR/phrases/NN.json`, only the places you change, {"<verse as shown>": {"<word, or word@2 for its second time in the verse>": number or [numbers]}}, and `NN.report.md`: one line a change with its reason, and meanings missing or badly worded. Change nothing else. Report: phrases read, marks changed.
