# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Sri Sathya Sai Official's recording of the Śrī Rudram (`0Gap1jjn2EM`, `GbQM33333xs`), the start and end found by
torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two
lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut
from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow
(`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.36` writes `alignment.json` and `to-hear.json`.
Each start is MMS's minus 0.36 s, the median lean of MMS against the owner's starts set by ear. 302 of the 342 verses
take MMS's start; those MMS scored below 0.5 keep the transcript's and are listed to check.

**How good:** scored on 298 of the owner's starts set by ear (`confirmed.json`) that MMS and the transcript both time
(`tools/audio/alignment_score.py`):

| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 189 (63%) | 75 | 34 | 0.74 s | 2.73 s |
| MMS, lean 0.36 s removed | 293 (98%) | 5 | 0 | 0.17 s | 0.22 s |

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 0.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) still win over these.
