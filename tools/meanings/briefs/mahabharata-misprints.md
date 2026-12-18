# Brief: judge likely misprints in the Mahābhārata's Sanskrit

The text is the owner's Gita Press e-book. Its typing has slips. Other editions have been laid beside every line
(D: the Calcutta text printed with M. N. Dutt's English; K: the Kumbakonam edition; B: the Pune critical edition). D is closest
to Gita Press and sometimes shares its slips. K and B often have a DIFFERENT READING: a real difference between editions is
never a misprint, and Gita Press's reading stays.

**A misprint** is a printed word that cannot be what Gita Press meant: not a Sanskrit word; or a form the grammar of the
sentence cannot take (a wrong case, a short vowel for a long one, a lost or stray visarga, anusvāra, r or letter) with the sense
plain from the sentence and Gita Press's own Hindi; or a word the Hindi plainly does not translate while it does translate the
other editions' near-identical word. Words wrongly joined or split count when the sense or a sandhi breaks.
**Not a misprint:** another edition's different word, where ours is good Sanskrit in its place; epic grammar (an irregular form
that is found often in the epic: an optional augment, गृह्य for गृहीत्वा, a missing sandhi); a permitted spelling (र्म/र्म्म, पत्त्र/पत्र, फाल्गुन/फल्गुन,
व/ब where the dictionary gives both, युद्ध्य/युध्य, word-splitting or sandhi by another convention); the other edition's own slip.
When in doubt it is not a misprint: leave it out, or (only for a line you think is wrong but cannot settle) mark it `?`.

**Do:**
1. Read the batch file, in parts, every entry. Each entry: `id | our line | editions: their line` ; an entry starting `LISTED` is
   one the readers already suspected (`printed → proposed`), with what each edition does: `+` agrees with the proposal, `-` with
   the printed word, `=` neither.
2. For any entry that may be a misprint and is not plain at sight, run `python3 tools/works/mahabharata/source/witness.py show <id> [<id> …]`: the whole verse, the Hindi,
   our English, and each edition's line. Dictionaries: `python3 tools/meanings/sanskrit_dict.py <word>`.
3. Write the output file, one line per misprint, tab-separated, and nothing for the others (but every LISTED entry gets a line):
   `id<TAB>printed<TAB>correct<TAB>reason<TAB>english`
   - `printed`: the exact letters as they stand in our line, enough of them to be found once in the verse; `correct`: what replaces them,
     changing only what is wrong (keep Gita Press's spelling and word division; keep sandhi right with the next word).
   - `reason`: at most 12 words (e.g. "not a word; D K B; Hindi पुत्र").
   - `english`: `-` if our English already fits the corrected word; else the whole corrected English of the verse.
   - A LISTED entry that should stay as printed: `correct` is `=`; the reason says why. One you cannot settle: `correct` is `?`, with the likely word in the reason.
4. Check the file: `python3 tools/works/mahabharata/source/witness.py test <output file>`: every `printed` must be found once.
Change no other file. Never take a whole different reading from another edition. Never write from memory what a verse "should" be: the
evidence is the letters, the grammar, the Hindi and the editions shown.
Report in at most 60 words: how many entries, how many misprints, how many `?`, anything the owner should see.
