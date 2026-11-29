# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Saroj Amarnath Yadav's recording of Shri Brahma Chalisa (YouTube `7lfOLotn17A`, its track 52.0–348.74 s), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not timed by ear (20 or so of his starts measure it). 53 of the 55 verses MMS was given take its start; 2 it scored below 0.5 and are left to the transcript: set by hand chalisa.cau35, chalisa.cau36.

**By hand:** 5 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): chalisa.cau35, chalisa.cau36, chalisa.cau44, chalisa.cau45, chalisa.cau46.

**How good:** not scored yet: the owner has not set starts by ear on this recording. His first 20 or so will measure its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 0.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
