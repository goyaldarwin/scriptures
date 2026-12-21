# How verse times are made, checked and fixed

The method for every recording. What each step uses, what is built and what is still to build is marked. The Mānas
(Pt. Kamlesh Upadhyay) is the reference: its figures below are scored on the owner's confirmed starts and ends
(`tools/works/manas/audio/kamlesh-upadhyay/confirmed.json`; figures and method: `alignment.md` beside it).

## Why: a verse's end is the next verse's start

The app lights a verse until the next one starts, unless the verse has a set end. Machine timings set no ends, so a
verse that overruns into the next is the next verse's start being late. On the owner's 450 Mānas ends confirmed, the
next verse started:

| Next verse starts… | the owner's own start | Whisper's | MMS's |
|---|---|---|---|
| more than 2 s after the end | 63 | 137 | 104 |
| more than 5 s after (an overrun) | 8 | 72 | 9 |
| more than 1 s before (too early) | 1 | 176 | 6 |

The owner's 63 are real gaps: a refrain or music between two verses. MMS's 104 are mostly those gaps: the verse stays lit
through the refrain because it has no end.

## The steps

1. **Rough placement: Whisper** (built: the `transcription` workflow, `make_timings.py`). The transcript matched to the
   text gives each verse a rough start. It also shows a recording that skips, repeats or reorders verses (a forced
   aligner assumes the text is all there, in order), and it cuts the recording into windows for step 2.
2. **Exact starts: Meta's MMS forced aligner** (built: `alignment_windows.py` cuts the windows from step 1, the `alignment` workflow
   runs `alignment_mms.py` on each recording in this repository's free Actions, `alignment_merge.py` writes `alignment.json`, read by
   `make_timings.py`; the Mānas's first run is in `scriptures-data`, `experiments/align/`). In windows of a minute or two from step 1, overlapping by a verse,
   MMS is given the known text (romanised) with a wildcard between every two lines and at both ends, which absorbs
   refrains and music not in the text. A song whose transcript placed too few verses to cut windows by (fast singing, chant) is given
   one window, its whole track, with every verse it sings (`alignment_windows.py --whole`). Each start is moved by the recording's lean against the owner's starts (0.64 s
   for the Mānas; a new recording uses 0.6 s until the owner has confirmed 20 or so). A start MMS scores below 0.5
   keeps step 1's start and goes on the to-hear list (`to-hear.json`).
   **Each line's time is kept too** (the owner: MMS found them and they were thrown away): for a verse of two lines or more,
   `alignment_mms.py` keeps each line's first and last letters and score from the same alignment (`"_lines"`), `alignment_merge.py`
   writes those scored 0.5 or more, less the lean, to `alignment-lines.json`, and `make_timings.py` publishes the ones inside the verse
   as published (its start may be the owner's or a fix), its first line at the verse's start (`"once": true`: each line
   sung once, in order). A tall verse's page then follows its lines by where they are sung, not by their length; a line
   without a time is placed by length between the timed ones, and the verse's end closes the last. A recording gets them
   when it is aligned again (`docs/ROADMAP.md`, "Line times for every recording timed verse by verse").
   Mānas, on the owner's 637 starts: within 1 s 78% (Whisper alone 46%), more than 3 s off 5% (34%).
3. **Ends: from MMS** (built: `alignment_mms.py` saves each verse's end, `alignment_merge.py` passes it on, `make_timings.py` applies
   the rule). MMS knows where each line's last syllable ends. A verse's end is
   its last line's end + 0.3 s, kept only where the next start is more than 1.5 s later (a refrain or music), so a verse played alone stops when its words end. The light does not move at an end: a verse is lit until the next verse's start (`docs/PLAYBOOK.md` §8).
4. **Find the errors** (built in `alignment_merge.py`, into `to-hear.json`, except listener flags, which the app adds), with no ear needed. A verse is flagged when:
   - MMS and Whisper disagree by more than 2 s;
   - MMS scores any of its lines below 0.5;
   - its length is out of pace: its time against its length in mātrās (syllables for prose and Sanskrit), compared with
     the reciter's pace over the verses around it, is less than half or more than double (an overrun shows as one verse
     too long and the next too short);
   - it starts before the verse before it starts or ends;
   - a listener has marked it "Review audio timing".
5. **Fix them** (to build), in order, each only if the one before fails:
   1. align again just the stretch between the nearest trusted starts on each side (the owner's, or MMS's unflagged);
   2. move the start to the nearest onset of singing within ±1.5 s;
   3. spread it by its length between the trusted neighbours, and put it on the to-hear list.
   Until these are built, a session checks a flagged start by hearing its stretch in 5-s windows a second apart
   (`repair_clip_check.py`: the last window that still begins with the line's first words is at the start), never by a transcript
   segment's start (it may open on music or the line before), and sets it in `repair.json` with the windows in `repair.md`. A start so set leaves the to-hear list; where MMS's start agrees with the windows (within a second) the hand start is not kept and MMS's stands; where the windows do not settle a start, the start stays, `repair.md` says so and `to-hear.json` → `also` keeps it on the list. A word held long (a sung जय) or a line sung twice makes several windows in a row begin with the line's first words: then the windows that hear the line before, or the line's later words, decide, and where they cannot the start is listed.
6. **The owner's confirmation** (built: timing mode, the `confirmed-times` workflow, `confirmed.json`). His starts and ends always win. Each
   start he sets becomes an anchor: the stretch up to his next set start is aligned again (to build), so the verses
   around it improve without being touched, and his first starts on a recording measure its lean.
   **His lines win too** (built: in a verse of more than 5 lines, a clock and a stop square on each line in timing mode; the `timing`
   workflow writes them to `confirmed-alignment-lines.json`, `make_timings.py` publishes them in the audio file's `lines`). Each mark is a
   singing of that line, with its end where he set one. On that recording MMS's singings of a line he set are not used, an
   MMS singing of another line is used only before the next line he set (a late one would drag the lines after it), and
   the lines between his are spread by length; in a recording not timed line by line the verse's start and end close the
   spread. His starts are used as given, with no lean.

## Line by line: kirtan (every singing of every line)

In kirtan a verse (a whole shabad) is one recording of a few minutes, and its lines are sung again and again: the rahao
(refrain) opens the song and returns after every pada, lines are sung twice, padas again, and a ragi adds an alaap, a
manglacharan or a dhaarna, or lines of another shabad. A source like this (`source.json` `"alignment": "repeat-search"`) is timed line by
line: MMS finds every singing of every line (the audio file's `lines`, `docs/LIBRARY.md` §4). The app plays such a verse
like any other, lit as a whole with no line marked, and the page follows its lines by these times instead of a guess by
length, forward only (`docs/PLAYBOOK.md` §7).

1. **No transcript:** Whisper places little in singing, and each recording names the verses it sings (`recordings.json`
   `from`/`to`: a shabad; a salok with the rest of its vaar stanza; a bani of pauris), so the step 1 windows are not
   needed: each track is one window, its whole length, carrying its verses' text (`alignment_windows.py`, which a "lines"
   source always cuts so). A track over 40 minutes (a whole bani: the Oankar, the Sidh Gosht) is beyond one machine's memory
   searched whole, so it is cut into overlapping pieces of 8 minutes, each with the verses its stretch may sing (where they
   fall if the bani is sung evenly by length, give or take 5 minutes or 6% of the track, whichever is more: singing
   drifts from that estimate by up to about 5% of the track, 5.5 minutes in Sehaj Path Kirtan's 106-minute Savaiye); a piece may open and end anywhere in the song, and
   answers for the singings that start in its middle stretch.
2. **MMS on the whole track** (`alignment_mms.py` → `alignment_mms_repeat_search.py`): from MMS's frame-by-frame letter probabilities, the best
   path through a grammar of how a shabad is sung: a pada line by line (a line again, back to an earlier line of the
   pada, a line left out at a cost, a title line like any other: every line of a verse is read); the rahao before the first pada and after
   each, as often as sung; the next pada, or a later one at a cost, and so opening on a later pada or ending before the
   last (a chhant's stanza sung on its own, one recording each); and between any two lines a filler for what the text
   does not hold, which costs a frame its best letter less a penalty (small where MMS hears no letter), so a line is
   placed only where its own letters are heard about as well as anything else. Beside it the plain in-order alignment
   (each line once, in order, a filler between: step 2 above).
3. **Merge and checks** (`alignment_merge.py`): kept are the search's singings it scores 0.35 or more, and the in-order
   alignment's first singing of a line the search left out where the lines around it place it (`alignment_mms_repeat_search.merge`); a
   singing's end is cut to the next singing's start. **A singing that swallowed the lines before it is shared out**
   (`alignment_mms_repeat_search.split_swallowed`; the owner: the page jumped over a line, and every recording timed line by line is fixed
   so, always): where lines have no singing yet, the next line's singing follows the line before them within 1.5 s and
   lasts more than 1.6 times its own length at the song's pace, it is shared by length among those lines and its own (in
   Japji 27 of Sehaj Path Kirtan, ਗਾਵਹਿ ਇੰਦ held 16 s, its singing and ਗਾਵਹਿ ਈਸਰੁ ਬਰਮਾ's). **A title line is known from the work's data, never guessed from its words** (a verse's `tl`: the lines its source marks as naming the raag, the writer or the form; `tools/works/guru-granth-sahib/title-lines.json`): it is searched for and timed as any line, a verse starts at it where it is found, and it differs only in not being sung again with the rahao. A missing title line does not by itself list a verse to hear. Starts move by the lean (0.6 s until the owner has confirmed some).
   `to-hear.json` lists a verse when fewer than half its lines are found and the letters MMS hears are more like another
   verse of the work (`title`: the recording may not sing the verse its title names, or only part of it), when more than
   a quarter of its lines are not found (`unsung`), or when MMS hears letters well after the track's last singing
   (`beyond`: a video of several shabads; its track's `end` is set by hand, the evidence in `repair.md`).
4. **Repair by clip check:** a flagged line is heard in 5-s windows (`repair_clip_check.py`), as in step 5 above. The owner's marks in the app are
   per verse (its first singing) and, in a verse of more than 5 lines, per line (step 6); the other lines are MMS's.

The search's costs (`alignment_mms_repeat_search.py` `P`) were tuned on the Shabad Guru pilot's emissions (`scriptures-data`,
`experiments/kirtan/`), against the lines read from MMS's letters and the starts heard in 5-s windows (its `repair.md`).

## When a recording uses steps 2–5

**A new recording** uses steps 2–5 at once and is published without waiting for the owner's confirmation (the owner: "Don't wait
for me to review the recordings"); its lean is 0.6 s until he has set starts on it, and what the checks flag is on his
to-hear list.

**A recording already timed from step 1 alone** switches once steps 2–5 score better on the owner's confirmed starts for
it (20–30 are enough; the Kaṭha Upaniṣad has 75; `alignment_score.py`): within 1 s and more than 3 s off, against step 1 alone,
the same table as `alignment.md`, with the figures recorded beside the recording (`alignment.md`). On the owner's word it may
switch before he has set any start (the Gītā's, the Vālmīki Rāmāyaṇa's): it is then published for review (`source.json`
"status": "review"), so every start stays on his to-hear list until scored.

## Where it runs

In the public repo's Actions (free), the `alignment` workflow, like `transcription`, and like it with at most 14 jobs at once, so the checks, the site's
publishing and the owner's timing submissions are never queued behind it (`docs/PLAYBOOK.md`, "GitHub Actions minutes").
Many short recordings (kirtan: a few minutes each) share a job (`per_job`, e.g. 25), so a machine's setup (about a minute)
is paid once per job and a run of 256 jobs holds thousands of recordings. MMS takes about as long as the audio.
The whole Mānas with MMS is about 2,350 runner minutes.
MMS's weights (`model.pt`, about 1.2 GB) come from Meta's `dl.fbaipublicfiles.com`; when that download fails (its certificate
expired once), the `alignment` workflow takes the same file from its copy on Hugging Face (`seanghay/khmer-forced-aligner`) and
accepts it only with the SHA-256 pinned in `alignment.yml`: the file whose alignments of two recordings already aligned with
Meta's download (the Kuber and Chandraghanta āratīs) came out identical, start, end and score of every verse.

## Repair by rhythm
A reciter keeps a steady pace: nearby verses of one type, in one recording, take about the same time for a letter. So the
verses around an unsure start say about where it should be, and the aligner looks again only there
(`tools/audio/repair_rhythm.py`; the numbers are named in `tools/settings/common.json` → `audio`, `repair_…`).
1. **What is learned** belongs to the recording and to the place in it: the seconds a letter takes in each type of
   verse, from the 12 nearest verses of that type (a reciter changes pace and style part-way, and two reciters of one
   text differ).
2. **Which starts are unsure:** every verse on the to-hear list (the checks' signs, and a session's own `also`),
   with or without an aligned start. One sign is enough to look again, because looking again moves nothing by itself:
   the audio must confirm, and the recording's proof must hold. The owner's confirmed starts and a session's
   hand-checked ones are never unsure; they, the other aligned starts and what an earlier round settled are the fixed points.
3. **Rhythm proposes:** between the fixed points before and after, the time is shared out by each verse's letters at
   its type's pace. The window is the proposal less and plus the recording's own spread (how far the same proposal lands
   from the aligned start of the sure verses, nine times in ten; 3 s at least, 15 s at most).
4. **The audio confirms:** MMS is given the verse's opening between two wildcards in that window (the `alignment`
   workflow, stage `repair`). Its start is the repaired start when it scores `verse_score_min` or more and is not on the
   window's edge. A start is never moved on rhythm alone.
   Where the rhythm is a second witness, a lower score settles the start (the owner: once we know the verse lies between
   two points, a lower score may help): the score is `repair_fit_score_min` (0.3) or more, the verse after is a fixed
   point, and from the start found the verse runs at its type's pace up to that verse's start, within 15% of the time it
   takes. On the owner's times a second look scoring 0.3 to 0.5 is right 16 times in 17 where the verse so fits, and 4
   in 6 where it does not, so without the fit the lower score is not used. A start the fit settles takes its repaired
   time and **stays on the owner's to-hear list** (the owner: at 0.3 to 0.5 the audio does not tell one verse's words from
   another's, 14% to 39% of decoys pass the fit, so his ear decides); and the fit never moves a start the aligner itself
   scored `verse_score_min` or more by more than 1 s (Bhagavata Purana m.6.103: the aligner's start, 0.87, was right; a
   window placed 9 s late gave a second look of 0.45 that the fit took).
   **A refrain is not settled:** where the opening the aligner is given is sung word for word in a verse within three of
   it (`repeats`; Durga Saptashati 5.21, नमस्तस्यै, which 5.20 and 5.22 also sing), the aligner cannot tell which singing
   is this verse's, and the verse stays on the owner's list (5.21 had been put on 5.20's नमस्तस्यै, and the starts after
   it slid).
5. **What repair cannot settle stays on the owner's to-hear list**, and a repaired start leaves it. A repaired start is
   kept apart in `repair-rhythm.json`, with its score and the start it had before (the list of what this stage settled); a start's origin is the file that holds it (`confirmed.json`
   the owner, `repair.json` a session's clip check, `repair-rhythm.json` this stage, `alignment.json` the aligner; none of
   them: fill).
6. **The proof, in each recording:** every start the owner confirmed is put through the same steps as if it were unsure,
   its own aligned start hidden. A recording's repaired starts are used only where the audio confirmed at least 15 of his
   starts and nine in ten of those are within 1 s of his time (the recording's steady offset taken off).

| Recording | The owner's starts tried | The audio confirmed | Of those, within 1 s of his time | The proof |
|---|---|---|---|---|
| Sehaj Path Kirtan | 20 | 19 | 18 | holds |
| Sukhmani Sahib, Parminder Singh | 144 | 125 | 120 | holds |
| Sundarkand, Ashwin Pathak | 41 | 36 | 33 | holds |
| Durga Saptashati, Braja Beats | 86 | 84 | 77 | holds |
| Bhagavata Purana, Sanskrit parayan | 126 | 126 | 119 | holds |
| Katha Upanishad | 73 | 69 | 62 | does not hold (62 of 69 is under nine in ten) |
| Manas, Kamlesh Upadhyay | 614 | 601 | 475 | does not hold |

   **The self-proof**, for a source the owner has confirmed fewer than 15 starts in: starts the alignment was sure of
   (aligned, not on the to-hear list, scored `verse_score_min` or more; at most `repair_self_max`, spread over the
   source) are hidden and found again, and in each one's window a decoy (another verse's opening of about its length,
   not a refrain of it) is asked for, which the audio must refuse. The confirming score is learned from the decoys: the
   lowest, from `verse_score_min`, at which no more than 2 in 100 are confirmed; the fit is allowed only where the decoys
   do not then pass it more often. It holds where the audio finds 15 or more hidden starts again, nine in ten within 1 s
   of the aligned start, and refuses all but 2 in 100 of 15 or more decoys. It cannot see a fault the aligner makes everywhere: finding a start again agrees with the
   aligner wherever the aligner is wrong. Measured on the recordings with the owner's times, it holds in the Manas (146
   of 146 found again, 0 of 149 decoys confirmed) and the Katha Upanishad (37 of 37, 0 of 38), whose proofs on his times
   do not (475 of 601, 62 of 69), and in the Bhagavata Purana, Sundarkand and Sukhmani Sahib, whose proofs do. It is used
   (`SELF_PROOF_USED` in `repair_rhythm.py`, the owner's decision): his backlog is guesses today, and a start the audio
   confirmed is better. In every one of those recordings the decoys passed the fit (14% to 39% of them: at scores 0.3
   to 0.5 the audio does not tell one verse's words from another's), so where the self-proof is the gate the fit is
   not used.
   **The proof in two parts** (where the voice is read, "The voice" below): the starts that follow a pause of
   `repair_voice_gap_s` (2 s) or more, and the rest, each with its own proof, each used only where its own holds. After a
   pause (music between verses) where the owner puts a start is the recording's own habit; the self-proof cannot see it,
   so in a recording he has not confirmed those starts are left to him. Where fewer than 15 of his confirmed starts are
   in a run of the voice, that part is proved with all of them (Sehaj Path Kirtan: 11 of 12 in a run, 18 of 19 in all);
   the starts after a pause always need their own.
7. **Rounds:** what a round settles is a fixed point of the next, so the proposals for the rest come closer; the windows
   and the run are repeated until a round settles nothing more.

**Lines** (a recording timed line by line). Where the singing of a verse jumps over lines no singing has, a line took
the time of two: the singing after the jump may be one of the lines it jumped (Shabad 536.2 in Sehaj Path Kirtan: the
line ਕਰਿ ਪਰਪੰਚੁ… had no time and the next line was lit for two). The time between the lines around the jump is shared
out by letters among the jumped lines and the one after, and each is looked for in its own window, where that time is
0.6 to 1.8 times what those lines take at the recording's pace (less, and the recording does not sing them). The proof
has two parts: pairs of lines the alignment found one after the other are hidden and found again; and decoys, another
verse's line of about the same length asked for in the same window, which the audio must not confirm. The score a line
must reach is the lowest at which no more than 2 in 100 decoys are confirmed, learned in each source. In Sehaj Path
Kirtan: at 0.5 the audio confirmed 1 of 147 decoys and 253 of 300 hidden lines, 251 of them within 1 s of where the
alignment had them; 2,456 lines in 1,274 verses were repaired (`repair-rhythm-lines.json`). A repaired line takes its
place among the alignment's singings; the singing that was it under another line's name gives way.

In the Manas the starts that miss are where the verse type changes (a dohā after caupāīs): music plays between them, the
owner's start is before it and the aligner's after it (`tools/audio/measure_starts.py`: of the aligned starts, 4% are more
than 1 s from the owner's time where the verse before is of the same type, 43% where the type changes). A pace rule alone
finds one wrong start in ten and nine in ten of its flags are right, which is why two signs are asked before a start is
called unsure and why the audio must confirm.

## The voice

Where the voice stops and starts (`tools/audio/voice_mms.py`, the `alignment` workflow with stage `voice`): MMS reads each
whole recording; every 20 ms it says how likely each letter is and how likely nothing is. Over speech or singing a letter
comes every few frames; over silence and over music without a voice nothing holds. A gap is a stretch of 0.3 s or more
with no letter, kept from the last letter before it to the first after it, with its loudness against the voice (music
near it, silence far under it): `<source>/voice/<video id>.json`. `tools/audio/measure_voice.py` sets the owner's starts
against it.

What it shows on the owner's times:
- In a run of the voice (no pause before the verse) a verse's start is where its letters begin, and the second look finds
  it: the Manas 360 of 390 within 1 s, the Sundarkand 34 of 34, Sukhmani Sahib 96 of 98.
- After a pause of 2 s or more it depends on the recording. In the Manas the owner's start lies inside the music,
  often 1 to 5 s before the voice returns, and the second look, which finds the voice, is right 115 times in 211; in
  the Durga Saptashati his start is where the voice returns, 64 of 68. The pause's loudness does not tell them apart
  (both are music, near the voice). So the two are proved apart (Repair by rhythm, step 6), and a recording he has not
  confirmed leaves its starts after a pause to him.
- In continuous singing (the Hanumān Chālīsā inside the Sundarkand) there is no pause between verses: the voice does not
  say where one ends, and repair relies on the words.
- Sundarkand doha 55's first chaupai: the voice returns at 1:18:04 after 6 s of music, the owner's spot; it follows a
  pause, so it is his to set.

## Still to apply it to

The recordings `docs/WORKS.md` lists as timed from the transcript alone (its last section, made by the build).
