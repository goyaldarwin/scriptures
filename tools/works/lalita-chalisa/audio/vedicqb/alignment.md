# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of VedicQB's recording of Shri Lalita Chalisa (YouTube `zAGrcGMkh90`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 37 of the 48 verses MMS was given take its start; 11 it scored below 0.5 and are left to the transcript: listed to hear chalisa.cau40, chalisa.cau41; set by hand chalisa.cau5, chalisa.cau15, chalisa.cau37, chalisa.cau38, chalisa.cau39, chalisa.cau43, chalisa.cau44, chalisa.do1; not sung chalisa.cau33.

**By hand:** 10 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): chalisa.cau15, chalisa.cau37, chalisa.cau38, chalisa.cau39, chalisa.cau40, chalisa.cau41, chalisa.cau43, chalisa.cau44, chalisa.cau5, chalisa.do1.

**How good:** not scored yet: the owner has not confirmed starts on this recording. His first 20 or so will measure its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 2.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
