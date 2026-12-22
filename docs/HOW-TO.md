# How to

Each procedure ends with the same three steps: **build, test, publish**.
```bash
python3 tools/site/check.py        # every check below, side by side (how long: tools/site/README.md); --fast: the first three only
  # tools/site/build.py          registers sources, checks the library, builds the site
  # tools/site/regen_check.py    the text generators make the committed texts; library/ is exactly what the exporters and make_timings.py make
  # tools/site/history_check.py  no work or verse id that readers' data points at has disappeared
  # tools/site/smoke_test.py     every work opens in a browser without script errors
  # tools/site/ux_test.py        navigation and reading, every work, at phone size (in shards: --shard K/N)
python3 -m http.server 8000        # open http://localhost:8000 at phone size (390×844) and look
git pull && git add -A && git commit -m "…" && git push   # GitHub Pages updates in about a minute
```
A work's files are in `tools/works/<work>/` (the format: `tools/works/README.md`); `python3 tools/works/export.py <work>` writes it into `library/`. After a change to a work's text, make its recordings' timings again too (`python3 tools/audio/make_timings.py tools/works/<work>/audio/<source>`, then the same for any work whose recording takes from it, `source.json` → `take`): the starts not confirmed are spread by verse length, and `regen_check.py` fails on a stale timing file.

If `build.py` prints `LIBRARY PROBLEM: …`, fix what it names. It never builds a broken library. Large work (a new work, a change to shared code) goes on a branch and a pull request (`docs/PLAYBOOK.md` §10). Always `git pull` first: the `confirmed-times` workflow also pushes to `main`.

---

## Add a new meaning source (another translation)

1. Choose the source's name: the publisher or translator, e.g. `swami-ramsukhdas` or `griffith`; its library id is `<lang>-<name>`.
2. Write `tools/works/<work>/meanings/<lang>/<name>.json` (`tools/works/README.md` → meanings): `title` (bilingual), `order`, `"copied": true`, `m` {verse id: meaning, or a list of one piece per line}, and `footnotes` for footnotes. Match by the verse ids in `text.txt`, and check the verse text where possible, not by position alone. Copy the source's meanings faithfully (`docs/LIBRARY.md` §3). When a script makes the file from a book, keep the script and its intermediate files in `tools/works/<work>/source/` so it can be redone.
3. Export the work and build. The source appears under ☰ › More settings › Sources. The default stays as it was unless the new file has a lower `order`.
4. Record the edition and the permission status in the work's `README.md`.

## Add a commentary

A commentary explains the verse (a guru's or ācārya's ṭīkā, a bhāṣya); a translation, however free, is a meaning source (above).
1. Keep the owner's copy in `scriptures-data` at the work's path, under `books/<publisher>/` or `printouts/<site>/`, with its `.meta.json`.
2. Name it after its author or publisher (`shridhara`, `ramsukhdas`); its library id is `<lang>-<name>`, in the language it is written in (`sa` for a Sanskrit ṭīkā).
3. Write `tools/works/<work>/commentary/<lang>/<name>.json` in the meaning format (`tools/works/README.md` → commentary): `title` (bilingual), `order`, `"copied": true`, `m` {verse id: the commentary on it}, `footnotes` for its footnotes. A commentary on several verses sits under the last of them. Make it with a script in `tools/works/<work>/source/` when it comes from a book, and record every choice in `reconciliation.md`.
4. Export the work and build. ☰ › More settings › Sources then shows its switch under "Commentary" for this work (off by default).
5. Record the edition and permission status in the work's `README.md` as for a meaning.

Our own meanings (`meanings/<lang>/scriptures.json`) follow `tools/meanings/style.md`; `tools/meanings/prepare.py --work <work>` makes the batches to write, `apply_batches.py --work <work>` merges them, and the export checks them against the copied sources (`overlap.py`).

## Write our own meanings for a kāṇḍa of the Mānas

The rules are `tools/meanings/style.md` (above all §1) and `docs/PLAYBOOK.md` §4; each step has its brief in `tools/meanings/briefs/`, and every step reads its brief, `style.md` and the owner-approved Sundarakāṇḍa samples (the `sundar.` entries of `tools/works/manas/meanings/hi/scriptures.json` and `en/scriptures.json`) first.

0. **Dictionaries:** `python3 tools/meanings/sanskrit_dict.py fetch`, then `check`. They live outside the repository, so a new machine or cloud session never has them; nothing below runs without them (`prepare.py` and `apply_batches.py` refuse).
1. **Batches:** `python3 tools/meanings/prepare.py <scratch folder> <first id> <last id> --work manas --size 50`, the scratch folder outside the repository (e.g. `/home/claude/work/bal/`), the ids the kāṇḍa's first and last (`library/hinduism/itihasa/ramayan/ramcharitmanas/work.json`; the Bāla-kāṇḍa is `bal.0.shloka1` to `bal.361.so361`, 1,957 verses). It writes `batch-NN.md` (verses, transliteration, word meanings, context) and `batch-NN.ids`, and marks a verse that already has our meaning ALREADY WRITTEN (an owner-approved one, such as the Sundarakāṇḍa's opening prayer `bal.17.so17`, stays as it is).
2. **For every batch, in this order, each step by its own agent** (the session launches them with its agent tool, many batches in parallel; each is told its brief, the scratch folder and its batch number, writes only into the scratch folder, names any helper file with the kāṇḍa and batch, and never edits the repository; a step whose agent stopped without its output file is run again):
   1. writer — `manas-writer.md`: the whole draft from the verse, its word meanings, the dictionaries and its context in the work overall and in the nearby verses, before opening any published meaning;
   2. reviewer — `manas-reviewer.md` → `batch-NN.review.jsonl`;
   3. copy audit — `manas-copy-auditor.md` → `batch-NN.audit.jsonl` (rewords wording only, never sense);
   4. accuracy and dictionary check — `manas-accuracy-checker.md` → `batch-NN.dict.jsonl` (every reworded piece read against the verse again).

   Each later step's fix wins over an earlier one for the same piece (writer < review < audit < accuracy check).
3. **Apply:** `python3 tools/meanings/apply_batches.py <scratch folder> --work manas --doubts docs/reviews/manas-<kāṇḍa>-doubts.jsonl` on a branch `manas-meanings-<kāṇḍa>` (one doubts file per kāṇḍa). It applies the writer's files and then the three steps' fixes, refuses a batch that missed a step (`--steps` names the steps required, all three by default), appends the doubts, and gathers every word issue into `<scratch folder>/words-to-settle.jsonl`. Check that no entry outside the kāṇḍa changed.
4. **Consistency pass** over the kāṇḍa — `manas-consistency.md`.
5. **Dictionary:** each issue of `words-to-settle.jsonl` that is clearly right for the word goes into `library/glossary/<lang>.json` as a new meaning with the next number (the others stay: other verses are marked with them), and its places are marked ("Mark which meaning a word has in each verse", below); the rest into `docs/reviews/dictionary-doubts.jsonl`.
6. **Copy check of the whole file:** `python3 tools/meanings/overlap.py tools/works/manas/meanings/hi/scriptures.json library/hinduism/itihasa/ramayan/ramcharitmanas/meanings/hi-gitapress.json` and `python3 tools/meanings/overlap.py tools/works/manas/meanings/en/scriptures.json library/hinduism/itihasa/ramayan/ramcharitmanas/meanings/en-gitapress.json`, 0 runs of 10+ for both.
7. `python3 tools/works/export.py`, then every check of `CLAUDE.md`; diff the regenerated data; one pull request per kāṇḍa. Before it merges, the session settles every doubt the writer or reviewer recorded (`docs/PLAYBOOK.md` §2): it applies the decision and removes the doubt from its file (`docs/reviews/README.md`).

## Write our own meanings for a Sanskrit work (the Bhagavad Gītā, the Durgā Saptaśatī)

The same four steps as the Mānas, with the briefs for Sanskrit works (`tools/meanings/briefs/sanskrit-*.md`; the writer's brief holds the works table: library folder, traditional reading, copied sources). A work whose meanings are the owner's drafts is reviewed the same way: the writer works out each verse first, then keeps the draft's wording where it is accurate and in style.

0. **Dictionaries:** `python3 tools/meanings/sanskrit_dict.py fetch`, then `check`.
1. **Batches:** `python3 tools/meanings/prepare.py <scratch folder> <first id> <last id> --work <work> --size 40 --within` (`--within`: a batch may end inside an adhyāya, never leaving fewer than 10 of its verses).
2. **For every batch, each step by its own agent:** writer (`sanskrit-writer.md`: one piece per verse line, and `batch-NN.footnotes.json` for the rare footnote), reviewer (`sanskrit-reviewer.md`), copy audit (`sanskrit-copy-auditor.md`, against the work's copied English), accuracy and dictionary check (`sanskrit-accuracy-checker.md`).
3. **Apply:** `python3 tools/meanings/apply_batches.py <scratch folder> --work <work> --doubts docs/reviews/<work>-doubts.jsonl` on a branch `meanings-<work>`: it also replaces each verse's footnotes from the batches.
4. **Consistency pass** over the work (names, address, speaker openings, recurring terms), then the dictionary step and the copy check of the whole file (`overlap.py` against each copied source), then `export.py` and the checks; settle every doubt before the pull request merges.

## Write our own meanings for Sri Guru Granth Sahib

Punjabi and English (`pa-scriptures`, `en-scriptures`; no Hindi), line by line with a few notes (`docs/PLAYBOOK.md` §4; `tools/meanings/style.md` §12, §13). One part at a time (the Nitnem banis first, then the parts in the Granth's order), one branch and pull request per part (`ggs-meanings-<part>`). The Japji and the Sukhmani are taken with their own meanings.

0. **Materials:** `python3 tools/meanings/sanskrit_dict.py fetch && python3 tools/meanings/sanskrit_dict.py check`; a checkout of `scriptures-data` (its `reference/pa/` and `sikhism/gurbani/guru-granth-sahib/` folders); `python3 tools/meanings/teeka.py fetch <checkout>` and `python3 tools/meanings/platts.py fetch <checkout>`; the Shabad OS database, unpacked from the checkout's `sikhism/gurbani/guru-granth-sahib/printouts/shabados/shabados-database-4.8.7.tgz` into a folder outside both repositories.
1. **Batches:** `python3 tools/meanings/gurbani_prepare.py <scratch folder> <first id> <last id> --db <database.sqlite> --lines 150` (the scratch folder outside the repository): `batch-NN.md`, `.ids`, `.refs.md` (the published translations line by line, private) and `copied-*.json` for the overlap checks.
2. **For every batch, each step by its own agent**, many batches in parallel, each told its brief, the scratch folder, its batch number and the checkout: writer (`tools/meanings/briefs/gurbani-writer.md`), reviewer (`gurbani-reviewer.md`), copy auditor (`gurbani-copy-auditor.md`: lenient, the owner), accuracy checker (`gurbani-accuracy-checker.md`). A later step's fix wins.
3. **Apply:** `python3 tools/meanings/apply_batches.py <scratch folder> --work guru-granth-sahib --langs pa,en --doubts docs/reviews/guru-granth-sahib-doubts.jsonl`; check that no verse outside the batches changed.
4. **Consistency pass** over the part (`gurbani-consistency.md`), its fixes applied the same way; then the word issues into `library/glossary/pa.json` (as for the Japji's), and the copy check of the whole files: `overlap.py` of `meanings/pa/scriptures.json` and `en/scriptures.json` against each `copied-*.json` of their language, 0 runs of 10+.
5. Settle every doubt (`docs/PLAYBOOK.md` §2) and empty the doubts file; `python3 tools/works/export.py guru-granth-sahib`, every check of `CLAUDE.md`, then the pull request. The batch folder (it quotes copyrighted translations) goes to `scriptures-data`, `sikhism/gurbani/guru-granth-sahib/meaning-records/scriptures/<part>/`, never here.

## Second look at our meanings (Sri Guru Granth Sahib)
Every shabad read again by `docs/MEANINGS.md`; the weak ones rewritten in both languages, each shabad's summary written. `DIR` is a folder outside the repository (it holds published translations); `T` is `tools/meanings/gurbani_second_look.py`.

1. `python3 T prepare DIR <first id> <last id> --db <database.sqlite> --lines 400 --from <NN>` (the database: step 0 of the section above; `teeka.py fetch` too).
   The Japji Sahib and the Sukhmani Sahib are works of their own: add `--work japji-sahib` (or `sukhmani-sahib`) to each step of `T` but `twins`, and to `apply_batches.py`; a footnote that opens with words of its line follows the new line.
2. Ten batches or so side by side: one agent writes (`briefs/gurbani-second-look-writer.md`), another checks (`gurbani-second-look-checker.md`), each told the folder and its batch. `python3 T check DIR NN`: 0 failures.
3. `python3 T fill DIR`, then `python3 tools/meanings/apply_batches.py DIR --work guru-granth-sahib --langs pa,en --steps review`, then `python3 T twins`.
4. Read a few shabads of each batch yourself. Export the Granth and the banis that take from it (next section, step 4), build, check, commit; one pull request per round.

## Write footnotes or a commentary
Our footnotes (Sri Guru Granth Sahib, the Japji Sahib, the Sukhmani Sahib, the Mānas) are written and corrected in the work's `footnotes/`, our commentary (the Upaniṣads, the Vedic hymns, the Bhagavad Gītā, the Japji Sahib) in its `commentary-record/`, each with the facts it states and the source of each fact (`tools/meanings/footnotes.py` says what each file is); the footnotes of the meanings and the files in `commentary/` are made from there. Every command is for the Granth; `-w manas` names another work, `-c` its commentary.

1. `python3 tools/meanings/footnotes.py -w manas status` lists the batches to do; `work NN OUT` writes one out (a work without batches: `split` first).
2. One agent writes a batch, another, which did not write it, opens every source and checks it; the briefs, in `tools/meanings/briefs/`: `footnote-writer.md` and `footnote-checker.md` (the Granth and the two banis, whose shared notes are the Granth's), `manas-footnote-writer.md` and `manas-footnote-checker.md`, `commentary-writer.md` and `commentary-checker.md`. Each agent writes its own `NN.json` only. Sources: `stories.py` (the library's own texts); for a commentary, `python3 tools/meanings/bhashya.py <scriptures-data checkout>` first.
3. Once a round of footnote batches is written, the session moves their `new_shared` notes to `shared.json` (one key for one thing), before they are checked, and gives each shared note to one checker.
4. `apply NN ...` (or `all`), then export the work and every work that takes its verses, and so its footnotes, from it: `python3 tools/works/export.py guru-granth-sahib anand-sahib asa-di-vaar barah-maha-majh bavan-akhri kirtan-sohila lavan salok-mahala-9 shabad-hazare sidh-gosht`; `python3 tools/works/export.py japji-sahib sukhmani-sahib guru-granth-sahib` (the Granth takes their verses); `python3 tools/works/export.py manas sundarkand shri-ramchandra-kripalu`; a work with a commentary, itself. Build, check, commit after each round.

**To correct a footnote or a commentary:** `python3 tools/meanings/footnotes.py -w <work> [-c] find <word>` shows where it is written; change it there (a shared note once, for every verse that uses it), with its fact and source, then `apply` the batch (`apply all` for a shared one) and export.

## Write our English of the Mahābhārata
Written from the Sanskrit in batches of whole adhyāyas, about 600 verses each (`tools/works/mahabharata/source/english.py`, whose top says what each file is).
1. `english.py status` lists the batches to do; `work NNN /home/claude/fnwork/mb/NNN.txt` writes one out. The dictionaries first: `python3 tools/meanings/sanskrit_dict.py fetch && python3 tools/meanings/sanskrit_dict.py check`.
2. One agent writes a batch (`tools/meanings/briefs/mahabharata-writer.md`), another reads it against the verse (`mahabharata-checker.md`); up to twenty side by side, each in its own `NNN.tsv`.
   A print slip in the Sanskrit is judged by its own brief, `mahabharata-misprints.md`.
3. `english.py names` shows a speaker named in two ways: one name, one spelling. Then `english.py add NNN ...` puts the checked batches into `meanings/en/scriptures.json`; export, build, commit after each round. The meaning is `partial` until the last batch is in.

## Write the Gurbani word meanings (the Granth's words without an entry)
Punjabi and English only (`docs/PLAYBOOK.md` §5; the owner: no Hindi and no grammar for the Granth): a tapped word of the Granth opens its senses in both.
0. **Materials:** `python3 tools/meanings/sanskrit_dict.py fetch && python3 tools/meanings/sanskrit_dict.py check`, `python3 tools/meanings/teeka.py fetch <scriptures-data checkout>`, `python3 tools/meanings/platts.py fetch <checkout>`.
1. **Batches:** `python3 tools/meanings/pa_words_new.py <scratch folder>` (outside the repository): every word of the Granth's verses the build's look-up does not find, 125 a batch, in the order the Granth first uses them, each with up to five of its lines, our meaning of each line and the commentaries' glosses; words only in parts without our meanings come last, to be written once those meanings are in.
2. **For every batch, each step by its own agent:** writer (`tools/meanings/briefs/pa-words-new-writer.md`) → `batch-NNN.json`; reviewer (`pa-words-new-reviewer.md`) → `batch-NNN.review.jsonl`. The reviewer's line wins.
3. **Apply:** `python3 tools/meanings/pa_words_new_apply.py <scratch folder> [batch numbers]`: it refuses a batch without its review or an entry whose senses do not line up, adds only new words (their example lines go to `tools/meanings/pa-examples.json`), and lists in `mk.jsonl` the words still to check in the Mahan Kosh (on srigranth.org; the browser needs the owner to allow the site), which the session settles before the pull request merges. Where the Mahan Kosh has no entry or the sources still disagree, the session reads the further sites the owner allows: searchgurbani.com, the Sikh Digital Library and gurbanifiles, SikhiToTheMax and GurbaniNow, learnpunjabi.org (Punjabi University's dictionaries and the Encyclopaedia of Sikhism), punjabipedia.org, gurugranthdarpan.net, the Panjab Digital Library and archive.org; any other site only with the owner's yes (the owner: ask permission for more websites to resolve such confusions), and where every source reads a line otherwise than our meaning of it, our line meaning is corrected with the word.
4. `python3 tools/site/check.py --fast`, one pull request per run of batches (`ggs-words-<first>-<last>`). Every word of the Granth has an entry, and the build checks it; this is the way for the words of another Gurbani text.

## Mark which meaning a word has in each verse
A tapped word shows only the meaning it has there (`docs/PLAYBOOK.md` §5). The marks are `tools/works/<work>/senses.json`, made from our checked meaning of each line:
1. `python3 tools/meanings/word_marks.py prepare <scratch folder> <work> [work…] [--from ID --to ID]`: batches of about 350 places, each verse with our meanings and each unmarked word's numbered meanings. A taken verse is marked in the work that writes it (the Hanumān Chālīsā in `sundarkand`) and brings its marks to every work that takes it; a verse the work repeats comes once.
2. **Each batch, each step by its own reader:** writer (`tools/meanings/briefs/word-marks-writer.md`) → `batch-NN.marks.json`; second reader (`word-marks-checker.md`), every place of one batch in four and the places the writer was unsure of in the others (measured: where every place was read twice, about 1 mark in 500 changed; of the unsure ones, 1 in 55) → `batch-NN.review.json`. The second reader's line wins.
3. **Between the two, the dictionary:** the writers' written-out meanings and reports go to a dictionary reader (`word-marks-dictionary.md`; one per language family), whose changes `word_marks.py revise` applies to the dictionary and the marks together; `word_marks.py again` writes the batches anew for the second readers.
4. `python3 tools/meanings/word_marks.py apply <scratch folder> [batch numbers]`: refuses a batch without its review, a place left out or a number the word has not, and lists the places no meaning fits: add the meaning to `library/glossary/<lang>.json` (below), then mark them.
5. **Across the batches,** the session looks at the forms of one word and the formulas that come again (`docs/MEANINGS.md`, "Word meanings", 4), and puts the lines the readers doubted into `docs/reviews/word-marks-lines.md`.
6. Export the work and the works that take it, then `python3 tools/site/check.py`. `word_marks.py count` says how many places each work has marked; `docs/PENDING.md` lists the works with places left.

**After a work's meanings are written or reviewed,** its words are marked the same way before it is called complete.

**A new meaning of a word:** add it to the entry's `senses` with the next number, or, where the word had one, write both joined by " / " in each language and the build numbers them. Never change what a number means: verses are marked with it. A word that had one meaning and now has two is unmarked everywhere until its places are marked. A verse whose meaning we correct has its marks read again; a word the verse no longer has stops the build.

## Measure the accuracy of our meanings
Every meaning went through several readers, but only a sample read blind says how many mistakes they left (the owner: "lets measure the accuracy"). `tools/meanings/accuracy.py`, whose top says what each file is; `OUT` is a folder outside the repository.
1. The dictionaries and commentaries: step 0 of the sections above. `accuracy.py sample OUT --seed N` (a new seed for a new round): more verses from a bigger work, at least six from each.
2. **Mistakes put in on purpose:** one agent writes about sixty, of every kind the reader's brief calls wrong, some plain and some fine, into a plants file, and `accuracy.py plant` puts them in. No reader is told which.
3. A reader for each batch (`tools/meanings/briefs/accuracy-reader.md`), then for its findings a judge who is another agent (`accuracy-judge.md`).
4. **Beside the teachers:** `accuracy.py teachers OUT2 --works <work>:<verses>,…` for every work that carries a human teacher's meaning, a reader a file (`accuracy-teachers.md`). It finds more than the blind reading, because readers of one kind pass over the same mistake; where the two disagree, believe this one.
5. `accuracy.py score OUT --json docs/reviews/accuracy.json`, and the same for `OUT2`: the share wrong in each work with its 95% range, and the share of planted mistakes found, by which the real number is higher. A small work's sample says little by itself: read its shelf together.
6. **Repair:** the session reads every judged "wrong" itself and corrects it (`docs/MEANINGS.md`, "When the owner finds a fault in one verse": the verse, then the rule and the brief, then the same fault elsewhere). A work whose range reaches past 3% wrong is read whole again, the highest first.

## Add the Punjabi sense to the Gurbani word meanings (`library/glossary/pa.json`)
Every entry has `pa` beside `hi` and `en`, for each of its meanings. The batches show and take the meanings joined by " / ", in the same order in each language. For new words:
1. `python3 tools/meanings/teeka.py fetch`, then `python3 tools/meanings/pa_words_prepare.py DIR`: batches of 125 words, each with its entry, up to three lines where it occurs and the Darpan/Faridkot word glosses.
2. For each batch, a writer (`tools/meanings/briefs/pa-words-writer.md`) and then a reviewer (`pa-words-reviewer.md`), each its own agent; the reviewer gives `hi`/`en` for any sense a line needs that the entry lacks.
3. Merge (the reviewer's line wins), check that `hi`, `en` and `pa` list the same number of senses, and look up every word marked `mk` on srigranth.org (its dictionary page gathers the Mahan Kosh and the SGGS dictionaries; the browser needs the owner to allow the site).
4. Write `pa` into each entry with `jsonio.joined` and `jsonio.dump_glossary` (`tools/jsonio.py`), which keep the meanings' numbers; `python3 tools/site/check.py`.

## Add a new audio source (another reciter)

1. Choose the id: the reciter's name, e.g. `anup-jalota`. Create `tools/works/<work>/audio/<id>/`.
2. In it, write `source.json`:
   ```json
   {"id": "anup-jalota", "work": "hinduism/itihasa/ramayan/ramcharitmanas", "type": "youtube", "lang": "hi",
    "title": {"hi": "अनूप जलोटा", "en": "Anup Jalota"}}
   ```
   A recording's settings (`order`, `status`, `status_reason`, `placement`, `anchor_min`, `alignment`, `alignment_reason`, `window`, `fill`, `estimate` and the rest) are declared in `tools/settings/schema.json` → `recording`, each with its values and its reason; `python3 tools/settings/settings.py` refuses one that is not declared. A status is one of `draft`, `review`, `published`, `confirmed`, `hidden` (`docs/GLOSSARY.md`); a hidden recording stays in the library and is not offered to the reader.
3. Write `recordings.json`, one entry per YouTube video in reading order: `{"yt": "<11-char video id>", "file": "<original download name>", "data": "<path of its copy in scriptures-data>", "dur": <seconds>, "order": <n>}`; a work that is one song of a longer video (a jukebox) adds `"start"` and `"end"`, the seconds where its song begins and ends there, found on the audio (the silence between songs) and checked in the transcript, with the evidence in `repair.md`. First add the recording to the private repo `scriptures-data` at `<work path>/audio/<source id>/` (speech-quality copy + `.meta.json`, see its README). The video id is in the YouTube link (`watch?v=…`) and in the downloaded file name `[…]`.
4. Transcribe (`tools/audio/README.md`).
   - **In the cloud (preferred):** run the `transcription` workflow of this repository (Actions tab, or `gh api repos/goyaldarwin/scriptures/actions/workflows/transcription.yml/dispatches -X POST -f ref=main -f inputs[source]=<this source folder> -f inputs[ids]=<ids> -f inputs[ref]=<branch>`; at most 256 ids a run). It uses one GitHub machine per recording, free because this repository is public: each job fetches only its own recording from `scriptures-data` with the read-only token in the secret `DATA_TOKEN` (a fine-grained token of the owner's, Contents: read on `scriptures-data` only; when it expires the jobs fail at that step, and the owner makes a new one), and commits only the transcript to the branch `ref`. `git pull` the branch afterwards.
   - **In the private repo:** the `transcription` workflow of `scriptures-data` does the same on the owner's included minutes (`docs/PLAYBOOK.md` §10); then run `python3 tools/audio/sync_transcripts.py <clone of scriptures-data>`.
   - **Locally** (hours; resumable): `DATA_DIR=<clone of scriptures-data> WHISPER_MODEL=<model folder> python3 tools/audio/transcription_whisper.py tools/works/<work>/audio/<id> 0 2`, and the same with `1 2` in parallel.
   - **If the faster-whisper model can't be downloaded** (Hugging Face blocked), or the private repo's Actions cannot run (GitHub billing): `python3 tools/audio/transcription_whisper_onnx.py <audio file> <model folder> tools/works/<work>/audio/<id>/transcripts/<video id>.jsonl` with a Whisper model from GitHub (see the script's header), then mark it finished with an empty `<video id>.jsonl.done`.
   - Commit `transcripts/` as you go, because they are the expensive part.
5. Make the timings: `python3 tools/audio/make_timings.py tools/works/<work>/audio/<id>`. It prints, for each recording, the first and last verse it found. Check that these match the recording. If the speech recogniser missed a line and a verse starts at the wrong place, find its real start with `python3 tools/audio/repair_clip_check.py <audio file> <Whisper small ONNX dir> <from s> <to s>` (a transcript segment's start is not the line's: the last 5-s window that still begins with the line's first words is at the start), add it to `repair.json` beside `source.json` (`{video id: {item id: seconds}}`) with those windows as the evidence in `repair.md`, under the verse's id (the build refuses a hand start `repair.md` does not name), and run this step again. Never edit the generated timings by hand.
6. Build and test: tap ▶ on a reading, then check that the highlighted verse follows the voice at the start, middle and end.

**Kirtan (a verse sung with its lines again and again):** set `"alignment": "repeat-search"` in `source.json` and give each recording its verse in `recordings.json` (`from`, `to`; a chhant's stanzas in several recordings each name the same verse). No transcript: `make_timings.py` (verses spread by length), `alignment_windows.py` (one window per track, with its text), the `alignment` workflow (`-f inputs[per_job]=25` for many short recordings; `-f inputs[data_ref]=<branch>` when the recordings are on a branch of `scriptures-data`), then `alignment_merge.py`, `make_timings.py`, `alignment_report.py`. Read `to-hear.json`: a `title` flag means the recording may not sing the verse its title names (`alignment_merge.py` prints the verse it sounds most like). `tools/audio/METHOD.md`, "Line by line".

## Confirm a recording's times (owner and helpers)
Use this when automatic timing is weak (kīrtan, chant) or a recording has no transcript.
1. Make a starting point: in `source.json` set `"estimate": true` (starts spread by text length) and `"status": "draft"` with `"status_reason": {"en": "<why>"}`, run `make_timings.py`, build and push. A draft plays only while Audio timing is on.
2. The owner opens the work, turns on ☰ › More settings › Audio timing, plays, and marks verses ("Starts now", "Ends now"); the light moves as it does with Audio timing off, and the page stays still while the lit verse is on screen, so the verse before can still be marked. In a verse of more than 5 lines each line has the clock and the stop square too: tap them as the line starts and ends, and the page follows those lines. "Next ▸" in the player bar goes to the next verse still to hear and plays it. Helpers do the same and send the owner a file ("Save timings as a file"); the owner opens it ("Open a file") and checks each mark.
3. The owner taps "Publish": this opens a GitHub issue "Timing: <path> / <source>". The `confirmed-times` workflow applies it (issues from the owner's accounts only: `goyaldarwin`, `darwingoyal`) and closes it. For a draft, the switch "This recording is checked: publish it for everyone" goes with the send: the recording goes live and is marked checked.
4. To verify a send: `gh api repos/goyaldarwin/scriptures/issues/<n>` and `/comments` (REST; GraphQL is unavailable), compare the issue's JSON with `library/<path>/audio/<source>.json` (each sent time exact), read `ordered`, and check `gh api repos/goyaldarwin/scriptures/commits/main/check-runs`.
5. Never edit `confirmed.json`, `confirmed-alignment-lines.json` or the generated timings by hand; the issue is the record.

## Read a text out of a file
The rule is `docs/PLAYBOOK.md` §2 ("No OCR"). What has worked for each kind of file:
- **A scan with no text layer the owner chose to OCR** (the Śiva Purāṇa's Hindi: `tools/works/shiva-purana/source/hindi/`): two Tesseract passes (`hin`, `Devanagari`) merged word by word; a word they read differently, or that the word list lacks, is read by eye on a crop of its printed line, with the reader's whole line kept to set right a word both passes misread alike; a two-column page is read in bands cut where a line crosses the column rule (fitted down a leaning page); the walk through the adhyāyas follows the printed closing lines; footnotes, running heads, chapter titles and subtitles are kept out of the paragraphs. Then every paragraph is proofread against its page: words both passes misread alike are not flagged (about one paragraph in ten held one), so the flagged-word reading alone is not enough.
- **Gita Press Hindi PDFs** have a broken text layer: decode from glyph ids (PyMuPDF `get_texttrace()`) with a glyph → Unicode map (pre-base ि, reph combinations, conjuncts, nukta forms, empty placeholder glyphs; after a halant a zero-advance space means ZWNJ, between consonants a missing ्). Where the font is an open one (Noto Sans Devanagari), map each glyph by shaping the official font and confirm the outlines match (`tools/works/valmiki-ramayana/source/hindi/`).
- **Gita Press Sanskrit in the legacy Chanakya font** (the Vālmīki Rāmāyaṇa): the text layer gives each glyph as the Mac Roman character of its code; `tools/works/valmiki-ramayana/source/chanakya.py` maps all 171 codes and puts the pieces in Unicode order.
- **Gita Press English PDFs** mix fonts: Devanagari in a legacy 8-bit font (Chanakya/Kruti style), transliteration in a custom encoding (å=ā, ∂=ī …). Convert, then check by turning the transliteration back into Devanagari and diffing.
- **Footnotes run across pages** (one starting lowercase continues the previous) and restart their marks per page: match notes to marks in order. A note is one paragraph: its printed lines are joined (a new note starts with its mark); a line-end hyphen stays in a hyphenated word (forty-eight) and goes where the printer split a word (expand-ing), each such hyphen decided by hand (`tools/works/manas/source/make.py`).
- **Web-page printouts** often have a broken Devanagari text layer: OCR the page images, or read the text layer by position (`pdftotext -bbox`) where an overlay hides lines.
- **A book whose Devanagari is in a legacy font** can still be the source through its IAST layer, converted letter for letter and checked against another witness.
- **A video's on-screen text** can be the source when the owner says so: crop the subtitle band at full width, transcribe line by line with the frame number; repeated screenshots of a line are one line. Where the video's Devanagari and its transliteration disagree, follow the correct one.

## OCR a scanned book (only where the owner has chosen OCR for it)
`docs/PLAYBOOK.md` §2 ("No OCR") is the rule. Where the owner chooses OCR for a scan without a text layer (the work's `README.md` and the scan's `.meta.json` in `scriptures-data` say so), the OCR runs on GitHub, free here: the `ocr` workflow (Actions tab, or `gh api repos/goyaldarwin/scriptures/actions/workflows/ocr.yml/dispatches -X POST -f ref=main -f inputs[script]=<the work's OCR script> -f inputs[data]=<the PDF's path in scriptures-data> -f inputs[layout]=<layout> -f inputs[ranges]=13-60,61-110 -f inputs[out]=<folder> -f inputs[ref]=<branch>`; at most 256 ranges a run, 14 jobs at once). Each job fetches only that PDF with `DATA_TOKEN` and commits only the OCR text to the branch `ref`. The text is a draft: every word the work's checks flag is read by eye on the page image before it is used (`tools/works/shiva-purana/source/hindi/`).

## Correct or remove a verse in a generated text
- Put the change where the work's text is made (`text.txt`, or, when a script in `source/` makes it, that script's corrections: the Mānas's `text_fixes.json`, `settle.py`'s `FIX` / `ITEM_FIX`), never only in `library/`: a regeneration undoes it. Diff the regenerated file against the previous one and explain every change.
- Item ids are permanent. A removed verse's id is not reused; re-point any topic that started at it; regenerate meanings and audio timings; record it in the work's `reconciliation.md`.
- A changed word: update every meaning of the verse and the work's glossary entry for that word.

## Add a new work (an Upanishad, Japji Sahib …)

1. Place it on the shelf at its address, `<tradition>/<genre>/<group…>/<work>` (`docs/LIBRARY.md` §1), reusing existing levels: choose the genre by the tradition's own basis (`docs/PLAYBOOK.md` §6, "The genres follow the tradition's own basis": a Vedic sukta or Upanishad under its Veda and śākhā; a Ramayan or Mahabharat text under Itihasa; a Purana under Puranas; a later hymn under Stotras, on its author's shelf; a sahasranama or namavali under Namavali; a chalisa or aarti under its deity), and name a new deity shelf with its salutation by the same reasoning (§6, "How a deity is named"; write the new name there), the same name in the work's `by` and in "The aarti of …"; title a chalisa "Shri <name> Chalisa" (श्री <नाम> चालीसा, separate words); give a story work (on Itihasa or Puranas) `topicWord` when its topics are prasangs. The build refuses a genre out of order, a deity without its salutation, a Stotra off its author's shelf, a chalisa titled otherwise and `topicWord` outside a story work (`tools/site/library.py`, `check_classes`). For example, a Hanumān Chālīsā goes to `hinduism/chalisa/hanuman/hanuman-chalisa`, the Kena Upaniṣad to `hinduism/veda/samaveda/upanishad/kena-upanishad`, Japji Sahib to `sikhism/gurbani/guru-nanak-dev/japji-sahib`. Add the missing shelves to `library/index.json`, ending in `{"id", "work", "path", "title", "by", "edition", "desc"}` (and `salute` if the work has its own). The work id is the shelf id unless that is taken. Its title, writer and description are written in Hindi, English and Punjabi (`docs/LIBRARY.md` §1; the words: `docs/PLAYBOOK.md` §7).
2. Create `tools/works/<work id>/` (`tools/works/README.md`): `work.json` (the manifest, with the work's `path`), `text.txt` (the verses, with each verse's language), `README.md`, `reconciliation.md` (the source and every choice), the meanings in `meanings/<lang>/`, and any scripts that make the text from PDFs or pages in `source/`. Add the new words to `library/glossary/<lang>.json` (`docs/LIBRARY.md` §5). `python3 tools/works/export.py <work id>` writes it through the writing standard (PLAYBOOK §3) and makes the transliteration. A new language needs its own entry first (below).
3. Choose the book's own parts (the first of `partitions`), the `topics`, and any reading plans (e.g. daily pāṭha). Ask the owner which plans they want. Pages follow the item's section `s`; use a name (e.g. `aarti`), not a number, unless sections are dohā numbers. Verse types the app doesn't know (viniyoga, dhyāna, pada, abhaṅga …) go in the work's `types` (`docs/LIBRARY.md` §2).
   **Write down the hierarchy and its numbering** (part › section › verse) in the work's `README.md`, and give each verse in `text.txt` its own number as the book prints it (`[1.1.1 mantra 1]`, never the full `1.1.1`). If numbers restart in each section or part, say how a verse is cited in `work.json` → `cite` (`docs/LIBRARY.md` §2: the Kaṭha `{"by": ["part", "sec", "n"]}`), or name the sections (`sections`) when they are separate compositions (the Dhūpa Āratī). The build refuses a number printed at a verse's end that is not its `n`, and two verses cited alike.
4. Models: `tools/works/katha-upanishad/` (a Sanskrit text from a book, checked against witnesses), `tools/works/shiv-aarti/` (a short text from printouts and pages), `tools/works/shirdi-sai-dhoop-aarti/` (a multilingual āratī from two printouts), `tools/works/sukhmani-sahib/` (Gurmukhi, line-by-line meanings), `tools/works/sundarkand/` (a work that takes its verses from another), `tools/works/anand-sahib/` (a bani taken from Sri Guru Granth Sahib: `text.txt` one `[take guru-granth-sahib <first> .. <last>]`, its first and last lines checked against the Granth's data in `reconciliation.md`, meaning and commentary files that take the Granth's, an `audio/<source>/source.json` with `"take"` for each Granth recording that sings it, and its place on the Gurbani shelf, `docs/PLAYBOOK.md` §6).
5. Add audio as above if there is a recording.
6. Give the hard words of its meanings an entry (`docs/LIBRARY.md` §5, "hard"): `python3 tools/meanings/hard_words.py candidates OUT` lists the words of every meaning without one; a writer chooses the hard ones and writes each entry from the dictionaries (`tools/meanings/style.md` §11), a reviewer checks them against their places, then `hard_words.py apply OUT/*.out.json` and `hard_words.py report --reach` (every key reaches only its own word). A sense nobody can confirm goes to `docs/reviews/dictionary-doubts.jsonl`, not to a reader.
7. Build (`python3 tools/site/check.py --works <work id>` while working; the full `check.py` before the pull request) and test the shelf screen, the work's home, the reader, search, and bookmarks at phone size.
8. Compare its row in `docs/WORKS.md` (written by the build) with the works like it: levels, verse types, citation, meanings line by line, word meanings, recordings timed by MMS. A difference is fixed, or its reason written in the work's README.

## Add a new language (for a work in Marathi, Gurmukhi, Braj …)
1. Add it to `library/glossary/languages.json`: ISO 639 code, bilingual name, script, fallback chain (e.g. Braj → Sanskrit), suffix rules and stems. Leave `suffixes` empty until you know the language's inflections; a wrong rule gives wrong roots. Add a `meaning` block only if meanings will be written in it (`docs/LIBRARY.md` §5).
2. Create `library/glossary/<code>.json` with the words of the work's verses (`docs/LIBRARY.md` §5). Write meanings for that language; do not copy Hindi or Awadhi senses because a spelling matches.
3. Set the work's `lang`, and give `l` to any verses in another language. For example, a Gurmukhi Japji Sahib uses `pa`, and a Marathi āratī uses `mr`.
4. If the script is not Devanagari or Gurmukhi, add a font (`tools/fonts`, registered in `tools/site/build.py`) and teach `key()` in `tools/audio/placement_transcript_match.py` to read it before aligning audio.
5. Build: the check refuses unknown languages, dictionaries without an entry in `languages.json`, and fallbacks to languages that don't exist.

## Fix a word or meaning in the Rāmacaritamānasa
- Verse text: add the fix to `tools/works/manas/source/text_fixes.json` (and the witness to `reconciliation.md`), then run `(cd tools/works/manas/source && python3 make_appdata.py && python3 make.py) && python3 tools/works/export.py`. The works that take its verses follow (the Sundarakāṇḍa, Śrī Rāmacandra Kṛpālu, and through the Sundarakāṇḍa the Hanumān āratī); make the recordings' timings again (top of this page).
- A Gita Press meaning: the same files and steps (see `tools/works/manas/source/README.md`).
- Our own meaning: `tools/works/manas/meanings/hi/scriptures.json` or `en/scriptures.json`, then `python3 tools/works/export.py`.
- A word meaning: edit `library/glossary/<lang>.json` directly, in the language of the verse (`sa` for the ślokas and Sanskrit stutis, otherwise `awa`).

## Change the app
Edit `tools/site/app.js` (behaviour) or `tools/site/index_template.html` (layout and styles), then build and test. Read `docs/PLAYBOOK.md` §7 (the app) first.

## Add or change a text in the app
Every fixed word the reader sees or hears is in `tools/site/strings.json` › `strings` (`docs/PLAYBOOK.md` §7).
1. Change a text: edit its `hi`, `en` and `pa` there; nothing else changes. Find it by searching the file for the words.
2. Add a text: find the place it belongs to in `places` (`docs/GLOSSARY.md` › The app's places). Name the key `<place>_<words>`, whole English words, singular, joined by `_` (`reader_verse_menu_share`); if the same text with the same meaning is used in several places, `common_<words>`. Add `{"hi": "…", "en": "…", "pa": "…", "used": ["<place>", …]}` with every place it shows in; a number or a name is a slot in all three (`"{n} पद"`, `"{n} verses"`), and an English singular a second key ending `_one`.
3. Use it: `ST('<key>')` in `tools/site/app.js` (`ST('<key>', {n: 3})` with slots, `STN('<key>', n)` for one or many); in `tools/site/index_template.html`, `data-s="<key>"` (the element's text), `data-s-ph` (a placeholder) or `data-s-aria` (a screen reader's label). Never write the words into either file.
4. A screen, sheet or bar that no place names: stop and ask the owner; a new place is added to `places` (id, `hi`, `en`, `is`, `parent`) only with his approval.
5. `python3 tools/site/build.py`: it fails, saying why, on a text without Hindi, English or Punjabi, Devanagari in a Punjabi text, a key the app does not use or does not have, a key outside its places, a text under two keys, or one English with two Hindi (which goes in `allow_same_en` with the reason, only when the two are truly different things). It writes the places table into `docs/GLOSSARY.md`.

## Try a change on claude.ai before publishing
Publish `dist/Scriptures-artifact.html` as an artifact. YouTube is blocked inside claude.ai artifacts, so test audio on the website.
