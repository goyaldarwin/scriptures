# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Nirvair Khalsa Jatha UK's recording of Japji Sahib (YouTube `wbuM4eyIBDM`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.55` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.55 s. 42 of the 42 verses MMS was given take its start; none scored below 0.5.

**By hand:** 7 starts set by hand win over these (`repair.json`, each with the 5-s windows or words it was read from in `repair.md`): p10, p11, p12, p13, p6, p8, p9.

**How good:** scored on the owner's 41 starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):

41 owner starts scored; lean 0.53 s (median of MMS minus the owner: 0.53 s)
| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 13 (32%) | 16 | 12 | 1.81 s | 5.52 s |
| MMS, lean 0.53 s removed | 40 (98%) | 1 | 0 | 0.13 s | 0.21 s |

MMS is better on both counts.

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 0.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
