# Audio sources

The website plays recordings from YouTube and highlights each verse as it is recited, so a reader can listen hands-free. An audio source therefore needs only the video ids and the time each verse starts. No audio is stored in the repository. To add a reciter, follow `docs/HOW-TO.md` → "Add a new audio source". The state of each work's recordings is in `docs/START-HERE.md`.

## How the timings are made

The method as a whole (rough placement, exact starts, ends, finding and fixing errors, the owner's confirmation), what is built and what is to build: `METHOD.md`.
1. **`transcription_whisper.py`**: Whisper small (CTranslate2 int8; e.g. `Systran/faster-whisper-small`) converts speech to text with times.
   - Audio is cut into 10-minute chunks with ffmpeg so memory stays low on a small machine.
   - Settings: Hindi mode for Hindi, Awadhi, Sanskrit and Punjabi (it writes Devanagari, which `placement_transcript_match.py` needs), beam 1, no carry-over of earlier text (stops runaway repetition).
   - For chant and singing, `source.json` → `"window": 6` transcribes each 6-second stretch on its own, so the recogniser cannot skip long passages it takes for music.
   - Speed is about 1× real time per worker on 2 CPU cores. Run as many workers as you have cores.
   - In the cloud it runs in this repository's `transcription` workflow (`.github/workflows/transcription.yml`), one free machine per recording; the recording comes from `scriptures-data` and stays on that machine.
   - Output is `transcripts/<video id>.jsonl`, plus `.done` when finished. A stopped run resumes from its last chunk.
   - `transcription_whisper_onnx.py` does the same with Whisper's ONNX export from GitHub, for when the faster-whisper model can't be downloaded.
2. **`placement_transcript_match.py`**: the verses are split into half-lines. Both sides are reduced to a key that ignores the spelling slips speech recognition makes (vowel length, nasal marks, ब/व, श/ष/स, ण/न …). Gurmukhi is read by mapping it onto Devanagari (`gur2dev`), and Vedic svara marks are ignored.
   - A trigram vote finds where the recording starts.
   - Dynamic programming pairs transcript lines with half-lines, allowing one line to cover two or three half-lines.
   - It skips what reciters add: refrains, repeated dohās, kīrtana and tunes.
   - For recordings heard only in patches (chant, kīrtan), `source.json` → `"placement": "anchors"` keeps only confident matches (`anchor_min`).
3. **`make_timings.py`**: takes each verse's first matched time, drops matches that go backwards, and fills short gaps (≤ 8 verses, or `source.json` → `fill`) by text length.
   - The first verses of a day are back-filled to the day's start.
   - Each recording's alignment is cached as `placement/<video id>.json`. Delete the cache to realign.
   - `alignment.json` (starts from a forced aligner run on the known text, its lean against the owner's starts removed; how they were made and scored in `alignment.md`) replaces the transcript's matches where it has a start. The Mānas uses Meta's MMS aligner: on the owner's 637 starts confirmed it is within 1 s on 78% and more than 3 s off on 5%, against 46% and 34% for the transcript match (`tools/works/manas/audio/kamlesh-upadhyay/alignment.md`).
   - `repair.json` (hand-checked starts, with the evidence in `repair.md`) wins over the automatic match and the aligner; `confirmed.json` (times the owner confirmed in the app) wins over both. `confirmed-alignment-lines.json` (the lines of long verses he confirmed) wins over MMS's line times (`METHOD.md`, step 6). `to-hear.json` (`{why, ids}`) lists starts in doubt (e.g. where the aligner is unsure); they join the app's to-hear list (Next ▸) until the owner sets them, and no time changes.
   - Around the owner's times, `ordering_forward_only.py` places the other verses again so that starts never go backwards. The app applies the same rule (`buildAudio` in `tools/site/app.js`), and `tools/site/ux_test.py` checks that both agree.
   - With `"estimate": true` and no transcript, the verses are spread over the recording by text length, as a starting point for confirming times.

4. **Forced alignment (MMS)**, after the transcript has placed the verses (`METHOD.md`, steps 2–4):
   - `alignment_windows.py <source>` cuts each recording into windows of about 90 s of the rough starts, overlapping by a verse → `<source>/alignment/windows.json` (commit it to the branch the workflow runs on).
   - The `alignment` workflow (`.github/workflows/alignment.yml`, one free machine per recording, like `transcription`) runs `alignment_mms.py` → `<source>/alignment/<video id>.json`, each verse's start, end and score.
   - `alignment_merge.py <source> [--lean s]` → `alignment.json` (starts less the lean, ends) and `to-hear.json` (the verses step 4 flags); then `make_timings.py`. Score first: `alignment_score.py <source>` compares MMS's starts and the transcript's alone with the owner's confirmed starts and prints the lean and the table; switch only when MMS is better, and record the figures in the source's `alignment.md` (a run not yet used: `alignment/score.md`, why).
   - `alignment_report.py <source>` writes the recording's `alignment.md` from its files (how its starts were made, how many MMS gives, what is listed to hear, and the score on the owner's starts where he has set 20 or more); `regen_check.py` refuses a recording that uses MMS without one, or whose `alignment.json` and `to-hear.json` differ from what `alignment_merge.py` makes. A verse set by hand (`repair.json`) or by the owner leaves the to-hear list; one a session lists by hand stays (`to-hear.json` → `also`).

5. **Line by line** (kirtan, `source.json` `"alignment": "repeat-search"`; `METHOD.md`, "Line by line"): no transcript; `alignment_windows.py` gives each
   track one window with its verses' text, `alignment_mms.py` runs `alignment_mms_repeat_search.py` on MMS's emissions (every singing of every line,
   and the in-order alignment beside it), `alignment_merge.py` writes `alignment.json` (each verse's first singing), `alignment-lines.json` (the singings kept: `alignment_mms_repeat_search.merge`)
   and `to-hear.json`, and `make_timings.py` passes `lines` on to the app. Workflow inputs: `data_ref` (the
   recordings on a branch of `scriptures-data`), `per_job` (several short recordings per job).

Reading the verse ids in a recording's first/last printout is the quickest check. The key works for Devanagari and Gurmukhi texts; another script needs its own mapping in `placement_transcript_match.py`'s `key()`.
