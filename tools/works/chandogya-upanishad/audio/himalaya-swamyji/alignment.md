# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Himalaya Swamyji's recording of Chandogya Upanishad (YouTube `OhCjI726VAk`, `k3aTyQeXJW4`, `Mc1Q13Fnrt4`, `hb70MYF1N70`, `foAEXZosBfM`, `jCHUgtLF9Cg`, `a_9YayMp_H0`, `x6yyfqQfZI4`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.6` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.6 s, the default lean for a recording the owner has not confirmed (20 or so of his starts measure it). 625 of the 630 verses MMS was given take its start; 5 it scored below 0.5 and are left to the transcript: listed to hear 2.1.3, 3.12.4, 3.18.3; not sung 5.1.8, 7.21.1.

**How good:** not scored yet: the owner has not confirmed starts on this recording. His first 20 or so will measure its lean and score MMS against the transcript (`tools/audio/alignment_score.py`).

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 29.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
