# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of BhaktiDhaam's recording of Shri Ram Chalisa (YouTube `lCwPg0LRRjk`, its track 2710.89–3026.76 s), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 33 of the 40 verses MMS was given take its start; 7 it scored below 0.5 and are left to the transcript: listed to hear chalisa.cau21; set by hand chalisa.cau8, chalisa.cau9, chalisa.cau13, chalisa.cau17, chalisa.cau29; not sung chalisa.cau33.

**By hand:** 6 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): chalisa.cau11, chalisa.cau13, chalisa.cau17, chalisa.cau29, chalisa.cau8, chalisa.cau9.

**How good:** not scored yet: the owner has not confirmed starts on this recording. His first 20 or so will measure its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 6.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
