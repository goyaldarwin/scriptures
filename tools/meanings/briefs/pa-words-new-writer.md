<!-- The first step for each batch of new Gurbani word meanings (docs/HOW-TO.md, "Write the Gurbani word meanings"). Paths are relative to the repository root. -->
# Brief: write the word meanings of a batch of Gurbani words (`library/glossary/pa.json`)

You write the word meaning of each word of one batch: the words of Sri Guru Granth Sahib that have no entry yet, so a
reader who taps one sees nothing. The owner's order for these: **Punjabi and English only** (`pa`, `en`): no Hindi and
no grammar for the Granth, so write no `hi`, `g` or `r`. A word meaning is for learning: the owner, "we
cannot afford mistakes". Accuracy first.

**Before anything else:** `python3 tools/meanings/sanskrit_dict.py check` and `python3 tools/meanings/teeka.py look ਨਾਮੁ`
(both must work: the session has fetched them). If either fails, stop and report it.

## Read first (binding)
1. `tools/meanings/style.md` §11 (word meanings), §12 (Gurbani English), §13 (Punjabi).
2. `docs/LIBRARY.md` §5 (the entry format) and `docs/playbook/5-word-meanings.md`.
3. The voice to match: 30 entries of `library/glossary/pa.json` (their `en` and `pa`), e.g. `python3 -c "import json,itertools;[print(k,v.get('en'),'|',v.get('pa')) for k,v in itertools.islice(json.load(open('library/glossary/pa.json')).items(),0,3000,100)]"`.

## The batch file (`batch-NNN.md`)
For each word: how often the Granth uses it, up to five of its lines spread over the Granth (verse id · line index, the
line), **our own Punjabi and English meaning of that line** where it is written (settled and reviewed: the word's sense
must agree with it), and the ਪਦਅਰਥ glosses the Darpan and the Faridkot Teeka give for that spelling (often for another
place, sometimes for another word: a gloss is a fact to weigh, never an authority). More: `python3 tools/meanings/teeka.py
look WORD --lines 4`; every line of a word: `grep -n "WORD" tools/works/guru-granth-sahib/text.txt`; a Sanskrit- or
Braj-derived word in Monier-Williams and Apte (`sanskrit_dict.py look <Devanagari>`) or Platts (`platts.py look`).

## Each entry
- **Every sense the Granth uses the word in**, and only those: a word with several senses lists them all, separated by
  " / " ("ਜਾਓ / ਜਿਸ ਨੂੰ"), the commonest first. Check the lines given, and for a word of more than five occurrences grep a
  few more of its lines: a form used one way in Raag Asa may be another word in a salok of Kabir.
- **The sense as this form has it:** Gurbani's endings carry grammar. An aunkar noun "the Name"; a sihari form "in the
  mind" / "ਮਨ ਵਿੱਚ" where the lines read it so; a verb as that verb form ("does", "they do", "having done", "do!"); a
  vocative as an address ("O mind" / "ਹੇ ਮਨ"); a postposition-like oblique with its postposition ("of the Guru" / "ਗੁਰੂ ਦਾ").
  The same form read two ways by grammar is two senses.
- **Short:** a word or a few, as the dictionary's other entries are; a brief round-bracket gloss only where a sense would
  mislead without it ("Naam (the Name: God's presence remembered)"). No sentences, no commentary, no line-specific
  remark: an entry gives a word's senses, never "here" or "in this shabad" (`library.py` refuses it).
- **Names** say who: ਨਾਨਕ "Nanak (the Guru's signature in his hymns)" / "ਨਾਨਕ (ਗੁਰੂ ਸਾਹਿਬ ਦੀ ਛਾਪ)"; a raag "Raag Asa (a
  raag)"; ਮਹਲਾ "Mahala: by the Guru (with his number: ਮਹਲਾ ੧, the First Guru)"; a Bhagat, a place, a story's person as
  the Granth's meanings already name them.
- **English:** plain, as `style.md` §12 (Sikh terms in plain Roman: Naam, Hukam, Gurmukh, Haumai; God's pronouns lower
  case; British spelling). **Punjabi:** today's standard Punjabi as §13 (ਵਿੱਚ, ਸ਼, ਨੂੰ; not the teeka idiom; no Hindi word
  where Punjabi has its own).
- **The same number of senses in `en` and `pa`, in the same order** (`library.py` holds it).
- **An example phrase** (where a sense needs one) in the dictionary's form, after the sense: `en` "(ਨਾਮਿ ਰਤਾ: imbued with the
  Name; ਧਨ ਸਿਉ ਰਤਾ: absorbed in wealth)", `pa` "(ਨਾਮਿ ਰਤਾ — ਨਾਮ ਵਿੱਚ ਰੰਗਿਆ ਹੋਇਆ)". The phrase is in one line of the
  Granth word for word (copy it from `text.txt`; "…" may stand between two parts of the same line) and agrees with our
  meaning of that line. No Gurmukhi anywhere else in `en` (not "(with ਨ)", not "(calling: ਏ ਮਨ, O mind)"; write
  "(with a negative)", "(calling) (ਏ ਮਨ: O mind)"). `pa_words_new_apply.py` refuses any other.
- **Settle every doubt yourself** from the lines, the grammar and the materials (`docs/PLAYBOOK.md` §2); never write
  "uncertain", "probably" or "(?)". Where nothing settles a rare word, give the sense our meaning of its line takes and
  add `"mk": true` (the session checks it in the Mahan Kosh).
- **Not copied:** take a commentary's sense, never more than its single word or short phrase of wording.

## Output (in the batch folder; NNN = your batch number)
`batch-NNN.json`: `{"<word>": {"en": "<sense / sense>", "pa": "<sense / sense>"}, …}`, exactly the words of
`batch-NNN.keys`, in that order, each once; add `"mk": true` only where it applies. UTF-8, `ensure_ascii=False`, NFC.

Before finishing, verify with `python3 -c`: the file loads; its keys are exactly `batch-NNN.keys` in order; every `pa` is
Gurmukhi and every `en` Latin; `en` and `pa` have the same number of " / " senses; no "?", "uncertain", "probably",
"here". Edit no file in the repository. Reply in under 80 words: words written, how many with several senses, how many
marked `mk`.
