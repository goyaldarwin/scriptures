# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of M. S. Subbulakshmi's recording of Shri Vishnu Sahasranamam (YouTube `0tubv1OKDjg`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 157 of the 178 verses MMS was given take its start; 21 it scored below 0.5 and are left to the transcript: listed to hear mangala.sh1, mangala.sh2, nyasa.rishyadi, nyasa.kara, nyasa.anga, sankalpa, stotra.harih, stotra.sh51, uttara.sh28, uttara.sh29; set by hand dhyana.dh1, stotra.sh50, stotra.sh79, stotra.sh101, stotra.sh108, uttara.sh27; confirmed by the owner mangala.mantra; not sung stotra.sh62, stotra.sh74, stotra.sh75, stotra.sh78.

**By hand:** 7 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): dhyana.dh1, dhyana.dh7, stotra.sh101, stotra.sh108, stotra.sh50, stotra.sh79, uttara.sh27.

**How good:** not scored yet: of the owner's 2 starts confirmed here, 1 are timed by both MMS and the transcript, fewer than the 20 or so a score needs (`tools/audio/alignment_score.py`).

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 11.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
