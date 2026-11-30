# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Voice of Rishis's recording of Shrimad Bhagavad Gita (YouTube `C5UHgA9C3kw`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 726 of the 727 verses MMS was given take its start; 1 it scored below 0.5 and are left to the transcript: listed to hear 13.1.

**By hand:** 1 start set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): 18.iti.

**How good:** not scored yet: of the owner's 1 starts confirmed here, 1 are timed by both MMS and the transcript, fewer than the 20 or so a score needs (`tools/audio/alignment_score.py`).

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 369.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
