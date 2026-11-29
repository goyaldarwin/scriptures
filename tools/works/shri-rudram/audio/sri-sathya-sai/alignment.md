# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Sri Sathya Sai Official's recording of Shri Rudram (YouTube `GbQM33333xs`, `0Gap1jjn2EM`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.36` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.36 s. 302 of the 342 verses MMS was given take its start; 40 it scored below 0.5 and are left to the transcript: set by hand namakam.uttara.u7, chamakam.a06.m03; confirmed by the owner namakam.a04.m01, namakam.a04.m05, namakam.a06.m01, namakam.a06.m08, namakam.a06.m09, namakam.a06.m10, namakam.a07.m09, namakam.a07.m10, namakam.a07.m12, namakam.a07.m13, namakam.a07.m14, namakam.a07.m15, namakam.a07.m16, namakam.a08.m07, namakam.a08.m08, namakam.a08.m09, namakam.a08.m10, namakam.a08.m11, namakam.a08.m12, namakam.a08.m13, namakam.a08.m14, namakam.a08.m15, namakam.a08.m16, namakam.a08.m17, namakam.a09.m01, namakam.a09.m05, namakam.a09.m06, namakam.a09.m07, namakam.a09.m08, namakam.a09.m09, namakam.a09.m10, namakam.a09.m11, chamakam.a04.m17, chamakam.a07.m02, chamakam.a10.m12, chamakam.a10.m15, chamakam.a10.m16, chamakam.a11.m07.

**By hand:** 19 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): chamakam.a05.m09, chamakam.a05.m10, chamakam.a05.m11, chamakam.a05.m12, chamakam.a05.m13, chamakam.a05.m14, chamakam.a06.m01, chamakam.a06.m02, chamakam.a06.m03, chamakam.a06.m04, chamakam.a06.m06, chamakam.a06.m09, chamakam.a06.m10, chamakam.a06.m11, namakam.uttara.u1, namakam.uttara.u2, namakam.uttara.u5, namakam.uttara.u6, namakam.uttara.u7.

**How good:** scored on the owner's 339 starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):

298 owner starts scored; lean 0.36 s (median of MMS minus the owner: 0.36 s)
| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 189 (63%) | 75 | 34 | 0.74 s | 2.73 s |
| MMS, lean 0.36 s removed | 293 (98%) | 5 | 0 | 0.17 s | 0.22 s |

MMS is better on both counts.

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 0.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
