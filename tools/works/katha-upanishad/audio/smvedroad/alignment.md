# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of SMVedroad's recording of Katha Upanishad (YouTube `NQhdLn7FHwA`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.08` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.08 s. 118 of the 120 verses MMS was given take its start; 2 it scored below 0.5 and are left to the transcript: listed to hear 1.2.16; confirmed by the owner 2.2.10.

**By hand:** 8 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): 1.1.10, 1.1.2, 1.1.4, 1.1.7, 1.1.8, 2.3.14, 2.3.17, 2.3.18.

**How good:** scored on the owner's 75 starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):

62 owner starts scored; lean 0.08 s (median of MMS minus the owner: 0.08 s)
| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 11 (18%) | 25 | 26 | 2.38 s | 6.37 s |
| MMS, lean 0.08 s removed | 57 (92%) | 4 | 1 | 0.19 s | 0.65 s |

MMS is better on both counts.

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 6.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
