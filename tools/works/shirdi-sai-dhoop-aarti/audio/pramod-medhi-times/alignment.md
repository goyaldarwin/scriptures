# Verse starts from Meta's MMS forced aligner (`alignment.json`)

**What:** for every verse of Pramod Medhi's recording of Dhoop Aarti (YouTube `b_JJzjc2Rgk`), the start and end found by torchaudio's `MMS_FA` aligner run on the known text (its transliteration in plain letters), with a wildcard between every two lines and at both ends for anything not in the text (`tools/audio/METHOD.md`, steps 2–4), in the windows `alignment_windows.py` cut from the transcript's rough starts (`alignment/windows.json`); one run per recording in the public `alignment` workflow (`alignment_mms.py`, raw results in `alignment/<video id>.json`); `alignment_merge.py --lean 0.46` writes `alignment.json` and `to-hear.json`. Each start is MMS's minus 0.46 s. 57 of the 64 verses MMS was given take its start; 7 it scored below 0.5 and are left to the transcript: confirmed by the owner naman.abhang1, naman.shloka4, namasmaran.mantra, namaskarashtak.pad1, namaskarashtak.pad3, aisa-yei-ba.pad1, prarthana.jay3.

**How good:** scored on the owner's 62 starts confirmed (`confirmed.json`; `tools/audio/alignment_score.py`):

55 owner starts scored; lean 0.45 s (median of MMS minus the owner: 0.45 s)
| Starts | within 1 s | 1–3 s | more than 3 s | median miss | mean miss |
|---|---|---|---|---|---|
| Whisper transcript matched to the text (`make_timings.py` alone) | 2 (4%) | 3 | 50 | 26.40 s | 31.04 s |
| MMS, lean 0.45 s removed | 55 (100%) | 0 | 0 | 0.11 s | 0.16 s |

MMS is better on both counts.

**To check** (`to-hear.json`, the checks of METHOD.md step 4, verses the owner has not set): 0.
The owner's starts (`confirmed.json`) and hand fixes (`repair.json`) win over these.
