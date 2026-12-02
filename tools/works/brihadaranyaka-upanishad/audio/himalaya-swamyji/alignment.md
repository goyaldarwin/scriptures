# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Himalaya Swamyji's recording of Brihadaranyaka Upanishad (YouTube `kh7PcxqAx4s`, `y88-sA-YEhs`, `zRyS0bWrozY`, `hRtd9DvSfzY`, `KWxs0AhOOHE`, `d50yT4dzxwc`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 430 of the 436 verses MMS was given take its start; 6 it scored below 0.5 and are left to the transcript: listed to hear 2.6.1, 2.6.2, 2.6.3, 4.6.2; not sung 3.7.21, 4.3.27.

**How good:** not scored yet: the owner has not confirmed starts on this recording. His first 20 or so will measure its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 19.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
