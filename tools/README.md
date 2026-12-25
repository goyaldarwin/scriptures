# Tools

Everything used to make `library/` and the website. Run all commands from the repository root. Procedures are in `docs/HOW-TO.md`.

What is not a script:

| | |
|---|---|
| `site/app.js`, `site/index_template.html`, `site/strings.json`, `site/privacy.html` | the app's behaviour, its layout and styles, its words, the privacy policy (→ `app/`, `index.html`, `privacy.html`) |
| `site/fixtures/` | data only the tests use (its README) |
| `group/` | the group paath relay, a Cloudflare Worker (its README): `worker.js`, `wrangler.toml`, `test.mjs` (its protocol test) |
| `share/` | the shared links' preview service, a Cloudflare Worker (its README) |
| `meanings/style.md`, `meanings/briefs/`, `meanings/LINES-BRIEF.md`, `meanings/pa-examples.json` | how our meanings are written, the brief of each step, the lines each Gurbani word meaning was read in |
| `settings/` | the settings in three layers and their schema (its README) |
| `fonts/` | Noto Serif Devanagari and Gurmukhi, Tiro Devanagari Sanskrit (svaras), Literata, Gentium Book Plus (the transliteration's letters only; OFL, `gentium-LICENSE.txt`) |
| `text/names.json` | a name's one spelling and its variants, on the shelves where it holds |
| `works/` | one folder per work, named by its id (`works/README.md`) |

## Every script
The first words of each script's own description; the rest, with its commands, is at the top of the script.

<!-- scripts: made by tools/site/catalogue.py from the scripts; do not edit -->
| Script | What it does |
|---|---|
| `audio/alignment_merge.py` | MMS's starts and ends (alignment_mms.py) → alignment.json and to-hear.json for make_timings.py (tools/audio/METHOD.md, steps 2–4) |
| `audio/alignment_mms.py` | Exact verse starts and ends with Meta's MMS forced aligner (tools/audio/METHOD.md, steps 2–3), one recording at a time |
| `audio/alignment_mms_repeat_search.py` | Every singing of every line, from MMS's emissions (tools/audio/METHOD.md, "Line by line: kirtan") |
| `audio/alignment_report.py` | Write a recording's alignment.md from its files: how its MMS starts were made, how many it takes, what is listed to hear, and how good they are on the owner's confirmed starts (tools/audio/alignment_score.py, where he has set some) |
| `audio/alignment_results.py` | The results an `alignment` job leaves behind (tools/audio/METHOD.md, "Where it runs"), for its commit step |
| `audio/alignment_score.py` | Score MMS's starts and the transcript's on the owner's confirmed starts, before a recording switches to MMS (tools/audio/METHOD.md, "Before a new recording uses steps 2–5") |
| `audio/alignment_windows.py` | Windows for Meta's MMS forced aligner (tools/audio/METHOD.md, step 2), from a recording's rough starts (step 1) |
| `audio/apply_confirmed_times.py` | Apply audio starts the owner confirmed in the app (☰ › More settings › Audio timing › Publish) |
| `audio/hear_list.py` | The owner's checklist: at most 30 starts to hear in a work, chosen for what his ear teaches the stages |
| `audio/make_timings.py` | Make an audio source: transcripts → library/<work>/audio/<id>.json (verse start times) |
| `audio/measure_starts.py` | How far the aligned starts stand from the owner's confirmed times, and whether a rule would find the wrong ones (tools/audio/METHOD.md, "Repair by rhythm") |
| `audio/measure_voice.py` | Where the owner's confirmed starts sit against where the voice stops and starts (tools/audio/METHOD.md, "The voice") |
| `audio/ordering_forward_only.py` | The order rule for audio timings — the same rule as the app (tools/site/app.js, buildAudio), kept in one place so the app and make_timings.py can be checked against each other (tools/site/ux_test.py does so on every build) |
| `audio/placement_transcript_match.py` | Match a transcript (speech recognised as Hindi text, with times) to the verses of a work |
| `audio/repair_clip_check.py` | Where does a line begin? Hear a stretch of a recording in 5-s windows one second apart |
| `audio/repair_rhythm.py` | Repair by rhythm (tools/audio/METHOD.md, "Repair by rhythm"): the pace of nearby verses proposes where an unsure start should be, and the aligner looks again in that small window; a start is moved only where the audio confirms it |
| `audio/sync_transcripts.py` | Copy finished transcripts from the private repo (written there by its cloud workflow) into this repo |
| `audio/transcription_whisper.py` | Transcribe the recordings of an audio source with Whisper (speech → text with times) |
| `audio/transcription_whisper_onnx.py` | Transcribe one recording with Whisper small (ONNX export from github.com/k2-fsa/sherpa-onnx, release "asr-models", sherpa-onnx-whisper-small.tar.bz2) into the transcript format that tools/audio/placement_transcript_match.py reads: one JSON line per segment {"s", "e", "t"} |
| `audio/voice_mms.py` | Where the voice stops and starts (tools/audio/METHOD.md, "The voice"): the stretches of a recording where MMS hears no speech sound (a pause, a breath, music between verses), one recording at a time |
| `fonts/subset_gentium.py` | The transliteration's font: Gentium Book Plus 6.200 (SIL, OFL: gentium-LICENSE.txt), cut down to the letters the library's transliterations use, so the reader downloads ~25 KB, not 1 MB |
| `group/simulate.py` | Group paath: a simulation of real use, against the real relay (wrangler dev, tools/group/worker.js) and the built site |
| `jsonio.py` | How shared library files are written, so that sessions working in parallel merge cleanly |
| `meanings/accuracy.py` | How accurate our meanings are: a blind sample of every work, read by someone who has not seen them (docs/HOW-TO.md, "Measure the accuracy of our meanings") |
| `meanings/apply_batches.py` | Merge written and checked batches (tools/meanings/prepare.py → writer → reviewer → copy audit → accuracy check, docs/HOW-TO.md) into a work's meaning files |
| `meanings/bhashya.py` | The traditional commentaries on the Upaniṣads, verse by verse, from the IIT Kanpur printouts in scriptures-data, for writing and checking our commentary: one file a work in ~/.cache/scriptures-dict/bhashya/ (outside the repository, always: read there, never copied) |
| `meanings/dictionary.py` | The one dictionary of each language (tools/glossary/<lang>.json) and what the app is given of it (docs/LIBRARY.md §5) |
| `meanings/english.py` | Our English of a large Sanskrit work (meanings/en/scriptures.json), written from the verse in batches of whole adhyāyas |
| `meanings/examples.py` | The example lines of the Gurbani dictionary (tools/glossary/pa.json), kept apart from its meanings |
| `meanings/footnotes.py` | Our footnotes and our commentaries, with the facts each one states and where each fact comes from |
| `meanings/gurbani_prepare.py` | Prepare batches of Sri Guru Granth Sahib for writing our own Punjabi and English meanings (docs/HOW-TO.md, "Write our own meanings for Sri Guru Granth Sahib"; tools/meanings/style.md §12, §13; the briefs tools/meanings/briefs/gurbani-*.md) |
| `meanings/gurbani_second_look.py` | The second look at our meanings of Sri Guru Granth Sahib (docs/MEANINGS.md; docs/HOW-TO.md, "Second look at our meanings"): every shabad read again for hard words, lines whose link is not plain and images not seen; only the weak ones rewritten; each shabad's summary written |
| `meanings/hard_words.py` | The hard words of our meanings: list the candidates, and check the entries (docs/LIBRARY.md §5, "hard": true) |
| `meanings/overlap.py` | Overlap check: is our meaning of a verse its own wording, or does it reuse a copyrighted source's? |
| `meanings/pa_words_new.py` | Batches of the Gurbani words that have no entry yet in tools/glossary/pa.json (docs/HOW-TO.md, "Write the Gurbani word meanings"): every word of the work's verses that the build's own look-up does not find (tools/site/library.py check_words: the app's cleanWord, then the word or its fold), in the order the Granth first uses it |
| `meanings/pa_words_new_apply.py` | Adds the reviewed batches of new Gurbani word meanings (tools/meanings/pa_words_new.py, the briefs pa-words-new-writer.md and pa-words-new-reviewer.md) to tools/glossary/pa.json: the writer's entry, with the reviewer's line for the word winning |
| `meanings/pa_words_prepare.py` | Batches for the Punjabi senses of tools/glossary/pa.json: each word with its entry, lines where it occurs (Sukhmani, Japji, then the Granth) and the Darpan/Faridkot ਪਦਅਰਥ glosses of it |
| `meanings/platts.py` | Look a Hindi, Awadhi or Braj word up in Platts, A Dictionary of Urdū, Classical Hindī and English (1884), the main dictionary for those languages (tools/meanings/style.md §11) |
| `meanings/prepare.py` | Prepare batches of verses for writing our own meanings (tools/meanings/style.md) |
| `meanings/sanskrit_dict.py` | Look up Sanskrit words in Monier-Williams (1899) and Apte (1890), from the Cologne Digital Sanskrit Lexicon |
| `meanings/stories.py` | Find a story in the library's own texts, to check a fact of a footnote or a commentary |
| `meanings/teeka.py` | Search the two Gurbani commentaries in the private scriptures-data repository (tools/meanings/style.md §11, §12): Prof |
| `meanings/versenum.py` | The verse number at the end of our own meanings |
| `meanings/witness.py` | Two machine witnesses for a Sanskrit word's division, stem, root and grammar, beside Monier-Williams and Apte (tools/meanings/sanskrit_dict.py), for the writers and second readers of the dictionary (docs/HOW-TO.md, "Write the one Sanskrit dictionary") |
| `meanings/word_marks.py` | Which of a word's meanings each verse has: the marks (tools/works/<work>/senses.json, docs/LIBRARY.md §5; docs/HOW-TO.md, "Mark which meaning a word has in each verse") |
| `settings/prove.py` | Proof that a check holds a rule: break the rule on purpose, in memory, and see the check refuse it |
| `settings/settings.py` | The settings of a work, from three layers (tools/settings/README.md) |
| `site/build.py` | Build the website and the single-file versions |
| `site/catalogue.py` | What the build writes into the documents: docs/WORKS.md, docs/PENDING.md (what each work still lacks) and the script list of tools/README.md |
| `site/check.py` | Every check before a commit, in one command, side by side: the build first, then the regeneration check, the history check, the proofs (tools/settings/prove.py), the tests of the tools (tool_test.py), the smoke test and the UX test (in shards) at once |
| `site/history_check.py` | Readers keep bookmarks, notes, progress and saved places by work id and verse id, and audio times point at verse ids: an id that disappears silently loses them |
| `site/library.py` | Register sources and check the library before every build (called by build.py) |
| `site/published.py` | Check the site GitHub Pages publishes (_config.yml): every file the app reads is there, byte for byte, and nothing we only work with (tools, sources, notes); and say how big it is |
| `site/regen_check.py` | Prove that library/ is exactly what the generators make |
| `site/smoke_test.py` | Smoke test before every push: the site starts, every work opens, the reader shows verses, no script errors, and the app looks words up by the same rule as tools/text/standard.py |
| `site/split_fixture.py` | A work loaded by part, for the tests (smoke_test.py, ux_test.py) |
| `site/tool_test.py` | Tests of the tools themselves: each holds a way a tool once failed, so that it cannot fail that way unseen |
| `site/ux_test.py` | End-to-end test of navigation and the reading experience, at phone size, for every work on the shelf |
| `store/check_listing.py` | Checks a store listing file against its store's limits: Google Play (docs/store/*-listing.md: name 30, short 80, full description 4000) and the App Store (docs/store/*-appstore.md: name and subtitle 30, promotional text 170, keywords 100 with no spaces and no word of the name or subtitle, description 4000) |
| `store/make_icons.py` | App icons from one design (indigo square, saffron ॐ in Noto Serif Devanagari bold), drawn in a browser so the glyph is the same on every device |
| `store/screenshots.py` | Store screenshots, made from the real app (the site in this repository) with a caption above each |
| `sweep/inventory.py` | Sweep inventory: every work on the shelf and in tools/works, with its sources, and what is missing where |
| `text/cite.py` | A verse's number as it is cited: one rule per work, the one source of every number the app shows or finds |
| `text/standard.py` | The library's writing standard for verses, in one place (docs/PLAYBOOK.md §3 "How verses are written") |
| `works/export.py` | One exporter for every work: tools/works/<work>/ → library/<path>/. The folder's format is in tools/works/README.md |
| `works/links.py` | A work's link numbers: the permanent numbers a shared link names a verse, a section or a part by (docs/LIBRARY.md §6, docs/PLAYBOOK.md §6, "A shared link") |
| `works/shlokam.py` | Helpers for works whose text is a shlokam.org page saved as HTML (the six Sūktas: tools/works/*-suktam/source/) |
| `works/sukta_witness.py` | Compares a Sūkta's text.txt with its independent witnesses (tools/works/*-suktam/source/check.py), shared by the six Sūktas because their texts and witnesses are alike: Vedic recitation texts in Devanagari, the base with svaras and the Taittirīya reciters' spellings, the witnesses with or without svaras |
| `works/svara_overlay.py` | Svaras from an accented printout onto a settled text that has none, shared by the works whose text came without them (the Taittirīya and Aitareya Upaniṣads, the Śrī Sūkta) |
| `works/textfile.py` | The verse text of a work, tools/works/<work>/text.txt: one format for every work (tools/works/README.md) |
<!-- /scripts -->

## Rebuild everything
```bash
(cd tools/works/manas/source && python3 make_appdata.py && python3 make.py)    # the Mānas from its book data (no PDFs needed)
python3 tools/works/export.py                                                  # every work → library/
for s in tools/works/*/audio/*/; do grep -q '"take"' $s/source.json || python3 tools/audio/make_timings.py $s; done   # timings
for s in tools/works/*/audio/*/; do grep -q '"take"' $s/source.json && python3 tools/audio/make_timings.py $s; done   # then those taken from them
python3 tools/site/build.py                                                    # check + website + dist/
```
`python3 tools/site/regen_check.py` does the same into an empty folder and compares it with `library/` (`--full` for every work; without it, only the works whose inputs or outputs changed since its last pass on this machine).
Needs Python 3 with `numpy` and Node.js (`build.py` checks that `app.js` parses). Transcription also needs `faster-whisper` and `ffmpeg`; reading the PDFs again needs `pymupdf` and `tesseract`; the tests, icons and screenshots need `playwright`.
