# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Braja Beats's recording of Shri Durga Saptashati (YouTube `zmGU9QbLUVM`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 2` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 2 s. 698 of the 867 verses MMS was given take its start; 169 it scored below 0.5 and are left to the transcript: listed to hear kilaka.namah, 1.25, 1.50, 1.72, 1.102, 2.1, 2.46, 3.1, 3.23, 3.39, 4.28, 4.38, 5.15, 5.17, 5.18, 5.19, 5.22, 5.28, 5.31, 5.34, 5.39, 5.40, 5.41, 5.42, 5.47, 5.50, 5.54, 5.57, 5.60, 5.66, 5.73, 5.74, 5.75, 5.80, 5.83, 5.105, 5.115, 5.117, 5.127, 6.6, 7.1, 7.6, 8.1, 9.1, 9.4, 11.1, 11.36, 12.1, 12.4, 13.1; confirmed by the owner argala.3, argala.11, argala.12, argala.15, argala.20, argala.22, argala.25, kavacha.namah, kavacha.16, kavacha.43, kavacha.49, kavacha.50, kavacha.55, kavacha.57; not sung 1.6, 1.12, 1.17, 1.29, 1.39, 1.44, 1.63, 1.64, 1.69, 1.79, 1.95, 1.96, 2.8, 2.20, 2.37, 3.15, 3.16, 3.31, 3.35, 3.41, 3.42, 3.iti, 4.22, 4.24, 4.37, 4.40, 5.1, 5.3, 5.9, 5.12, 5.13, 5.16, 5.20, 5.21, 5.29, 5.30, 5.32, 5.33, 5.35, 5.43, 5.52, 5.55, 5.56, 5.61, 5.62, 5.63, 5.64, 5.65, 5.67, 5.68, 5.69, 5.70, 5.71, 5.72, 5.76, 5.79, 5.92, 5.94, 5.107, 5.108, 5.109, 5.111, 5.114, 5.123, 5.129, 6.4, 6.9, 6.12, 6.17, 6.20, 7.11, 7.15, 8.3, 8.8, 8.29, 8.38, 8.39, 8.40, 8.58, 8.61, 9.3, 9.5, 9.10, 9.15, 9.20, 9.27, 9.36, 10.7, 10.21, 10.32, 11.23, 11.25, 11.48, 11.54, 12.10, 12.22, 12.24, 12.27, 12.34, 12.38, 13.3, 13.17, 13.24, 13.25, 13.29.

**How good:** scored on the owner's 101 starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):

87 owner starts scored; lean 1.98 s (median of MMS minus the owner: 1.98 s)
| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 23 (26%) | 35 | 29 | 1.90 s | 3.25 s |
| MMS, lean 1.98 s removed | 80 (92%) | 2 | 5 | 0.21 s | 0.96 s |

MMS is better on both counts.

**To hear** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 101.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
