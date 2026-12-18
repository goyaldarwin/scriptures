<!-- The first step for each batch of the footnotes of Sri Guru Granth Sahib (docs/HOW-TO.md, "Write footnotes or a commentary"). Paths are relative to the repository root. -->
# Brief for writing the footnotes of a batch of Sri Guru Granth Sahib

The owner, Darwin Goyal: a scripture refers to stories and ideas it assumes we know, but we don't. A footnote gives that missing context, **only where the meaning is not clear without it**. Most shabads need none. Accuracy comes before everything. He is a Punjabi speaker from Punjab and found bookish Punjabi hard: the Punjabi must be the everyday language people speak.

The rule is `docs/PLAYBOOK.md` §4, "A context footnote": read it first. Your batch is `/home/claude/fnwork/NN.txt` (each verse's English meaning, line by line, and the footnotes it has now). `python3 tools/meanings/footnotes.py show ID` prints a verse's Gurmukhi and Punjabi meaning too.

## Do this
1. **Read every verse of the batch**, all of it, in order. Where a person, story, belief, custom, place, event, image or pun is left unexplained and a reader today would be lost, write a footnote. Not for how a spelling is read aloud or for grammar; not for what the meaning already says; not for a term whose word meaning is enough (the reader can tap a word): the nine treasures, the sixty-eight tiraths, Naam, Maya, Hukam. A plain name of God (Murari, Madho) needs none. More than two footnotes on one shabad is rare, and a checker takes out what the reader can do without: 25 to 45 in a batch is usual, more only where the shabads are full of stories.
2. **Keep the footnotes that are there.** Each is carried over (`"from": [its number]`): as a shared note's key where one says the same, else with its English as it is (corrected if wrong, plainer if hard) and its **Punjabi rewritten in everyday words where it is bookish**. One footnote explaining three people may become three. Drop one only when it is wrong, or says what the meaning already says, with the reason, in `dropped`.
3. **Use the shared notes** (`tools/works/guru-granth-sahib/footnotes/shared.json`): `{"key": "prahlad"}`, whenever one says what this verse needs; never write Prahlad again in your own words. If the verse needs something more, add a second, short footnote of its own. A person, story or custom you expect in other batches too and not in the list: look first at `new_shared` in the other batches' files beside yours (`python3 -c` a few lines over `footnotes/[0-9]*.json`); if one has it, use its key and do not write it again. Else it goes in your `new_shared`, in the same form, and you use its key.
4. **Check each fact before you write it, and record where you found it.** Never from memory alone.
   - The shabad's sense, its customs and images: the Darpan and the Faridkot Teeka (`python3 tools/meanings/teeka.py look <Gurmukhi word> --lines 4`; `grep -n "<two or three words of the line>" ~/.cache/scriptures-dict/darpan.txt`); the Santhya (to Ang 607) and the Shabdarth in `/home/claude/scriptures-data/sikhism/gurbani/guru-granth-sahib/books/*/ocr/` (grep; OCR).
   - A Hindu story: the library's own texts, `tools/works/{bhagavata-purana/meanings/en/tagare,mahabharata/meanings/hi/gitapress,valmiki-ramayana/meanings/en/gitapress,shiva-purana/meanings/en/scriptures}.json` (`["m"]`, by id; search with a few lines of Python).
   - History (Babur, the Gurus' lives, Bhagats' dates): WebSearch, two sources that agree, opened and read (WebFetch), not seen only in a search extract; else say "by tradition". A page that is blocked is left alone: use another source, or write less.
   - A word: `sanskrit_dict.py look`, `platts.py look` (both in `tools/meanings/`).
   A fact you cannot find a source for is not written.
5. **Where a meaning itself is unclear or wrong**, propose the corrected line in `meaning_fixes` with the reason; do not explain it away in a footnote. Few; only when the Gurmukhi and the commentaries bear you out.

## How a footnote reads
- One to three short sentences, about 15 to 45 words: who or what it is, and the part of the story that makes this line plain. No moral, no sermon, no repeating the line.
- **English:** plain words. **Punjabi:** what a person in Punjab says at home, not a commentary's language: ਮੀਂਹ not ਵਰਖਾ, ਚੌਲ not ਚਾਵਲ, ਮਰੇ ਹੋਏ not ਮੋਏ, ਬੰਦਾ not ਪ੍ਰਾਣੀ, ਔਰਤ not ਇਸਤਰੀ, ਜੱਜ not ਨਿਆਂਕਾਰ, ਅਸ਼ੁੱਧ not ਅਪਵਿੱਤਰਤਾ, ਤੋਂ ਬਾਅਦ not ਉਪਰੰਤ. Short sentences. A hard word stands only if it is the verse's own, and is explained right there: ਚੌਲਾਂ ਦੇ ਪੇੜੇ (ਪਿੰਡ). The two languages say the same. Read shared.json for the voice.
- A name is spelt as the meaning of that verse spells it. One bird, one word: ਬਗੁਲਾ, ਬਗੁ is the heron, ਕੂੰਜ the crane. The Gurus: "Guru Nanak Dev Ji" / "ਗੁਰੂ ਨਾਨਕ ਦੇਵ ਜੀ". Gurmukhi numerals or 1526, as the present footnotes do in each language. Punjabi ends with ।
- A Hindu story is told as a story the Guru refers to ("in the Puranas' story", "ਪੁਰਾਣਾਂ ਦੀ ਕਥਾ ਵਿੱਚ"), never as Sikh doctrine. What only tradition tells is called tradition. A commentary's own reading is named ("by the Darpan"). Muslims, Hindus, castes and women are spoken of with respect.
- Your wording is your own: no run of 8 words from a commentary or a translation.

## Write
Only the file `tools/works/guru-granth-sahib/footnotes/NN.json` (edit nothing else; other batches are being written beside you; do not use git):
```json
{"notes": {"358.2": [{"key": "pind", "from": [0]},
                     {"pa": "…।", "en": "….", "from": [1],
                      "facts": [{"fact": "Loki and chhamichhari are the gods and the forefathers", "type": "commentary", "source": "Darpan, Ang 358", "check": null}]}]},
 "dropped": {"361.1": [{"from": 0, "why": "the meaning says it"}]},
 "meaning_fixes": [{"id": "360.1", "lang": "en", "line": 3, "now": "the line exactly as it is", "new": "…", "why": "…", "check": null}],
 "new_shared": {"key": {"pa": "…", "en": "…", "facts": []}},
 "checked": false}
```
`notes` holds **every** footnote the verse will have, old and new, in the order the verse needs them. `type`: scripture, commentary, history, tradition or language. `source`: exact enough to open again (`bhagavata-purana 6.1-6.2`, `Darpan, Ang 417`, a web address). One fact per claim. Write it as you go, every 20 verses or so, so that nothing is lost.

Then `python3 tools/meanings/footnotes.py check NN` until it has 0 failures (a key from your `new_shared` fails until the session adds it: fine), and mend what "look" points to. Reply in under 120 words: verses read, footnotes kept / rewritten / new / dropped, new shared keys, meaning fixes, anything you are unsure of.

## The Japji Sahib and the Sukhmani Sahib
Works of their own (`python3 tools/meanings/footnotes.py -w japji-sahib show ID`, `-w sukhmani-sahib`; their files in `tools/works/<work>/footnotes/NN.json`), read by people who read Hindi too. Everything above holds, and:
- **Three languages:** every note has `en`, `pa` and `hi`, all saying the same. The Hindi is plain, in the spelling of the work's Hindi meaning (joined postpositions: प्रभुने, लिये; `footnotes.py tidy`), with a Gurmukhi word of the verse where the note is about that word.
- **Shared notes are the Granth's** (`tools/works/guru-granth-sahib/footnotes/shared.json`). One you use that has no `hi` there: write its Hindi in your file's `"shared_hi": {"key": "…।"}`, saying exactly what its Punjabi says.
- **The Japji Sahib** already has its notes (the owner asked that its elaboration go into notes: a term, an allusion, a second reading). Keep them all unless one is wrong or says what another says; your work there is each note's facts with their sources, corrections, plainer Punjabi, and the few references still unexplained. Professor Sahib Singh's Darpan and the Faridkot Teeka on each pauri first.
- **The Sukhmani Sahib** has none: most padas need none. A footnote for a person, story, belief, practice, place or term the reader cannot get from the meaning or from tapping the word: usually 15 to 30 in a batch of five ashtapadis. The text's own teaching is the meaning's work, not a footnote's.
