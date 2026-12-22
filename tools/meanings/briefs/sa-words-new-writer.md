<!-- The first step for each batch of a Sanskrit work's words without an entry (docs/HOW-TO.md, "Write a Sanskrit work's missing word meanings"). Paths are relative to the repository root. -->
# Brief: write the word meanings of a batch of Sanskrit words that have no entry

A reader taps a word of a verse and sees nothing. You write the entry of each word of one batch. A word meaning is for learning (the owner: "we cannot afford mistakes"): accuracy first, then sameness with the word's other forms. Read first `docs/playbook/5-word-meanings.md`, `docs/LIBRARY.md` §5 and `tools/meanings/style.md` §4, §5, §11. `python3 tools/meanings/sanskrit_dict.py check` must pass; if not, stop and say so.

**The batch** (`batch-NN.md`): each word as printed, how many verses have it, and up to four of them with our English and the printed book's Hindi. The words alone: `batch-NN.keys.json`. A place not shown: the work's `text.txt` and `meanings/`.

**For each word, in this order:**
1. **Read its verse** (every one shown), never the word alone. The closing words of an adhyāya are read as a whole sentence, and the adhyāya itself opened where its title is not plain.
2. **Divide it:** the sandhi between words, then the compound inside a word. A final visarga lost before a vowel, or turned to ो, is grammar to state (मुनय: मुनयः, the visarga lost), not another word. Never take a nominative that has lost its visarga before उवाच or ऊचुः for a vocative: अच्युत उवाच is "Acyuta said".
3. **Look at the sister forms before you write:** `grep -n '^ *"मुनय' library/glossary/sa.json tools/works/*/glossary/sa.json` (the stem, not the whole word; the compound's members too). The same sense is worded with the same words in the same order as the sister entry has it; where the sister is wrong for the verse, say so in the report and write what is right.
4. **Check every stem and root** in Monier-Williams and Apte: `python3 tools/meanings/sanskrit_dict.py look <stem> [<stem> …]`. A dictionary's sentences are never copied.
5. **Write the entry**, all its fields agreeing with one another and with the verse:
   - `en`, `hi`: the meaning in this form, short. Several words joined by sandhi: each one's meaning, joined with "; ", in order; a speaker's line (विष्णुरुवाच) is one phrase: "Viṣṇu said" = "विष्णुने कहा". A compound: one phrase that shows how its members join ("the description of the battle of Viṣṇu and Dadhīca"). IAST names; Hindi in the house style (joined postpositions). A lord, goddess or sage is honoured in Hindi (ब्रह्माजीने कहा, पार्वतीजीने कहा).
   - `r`: the stem or root in Devanagari; for a joined word each one's, joined with " + ".
   - `g`: the grammar in Hindi terms: case and number ("प्रथमा, एकवचन"), a verb's tense, person and number ("लिट्, प्रथम पुरुष, एकवचन"), the kind of compound (षष्ठी तत्पुरुष, कर्मधारय, द्वन्द्व, बहुव्रीहि; the whole compound's, by how it is used in the verse), and for a joined word what joins ("संधि: विष्णुः + उवाच; विष्णुः प्रथमा, एकवचन; उवाच लिट्, प्रथम पुरुष, एकवचन").
   - `p`: for a joined word or a compound of two or more members, `[["part", "हिन्दी अर्थ"], …]` in the word's order. A sandhi's parts in their own pausal form (विष्णुः, उवाच); a compound's members as stems (विष्णु, दधीच, युद्ध, वर्णन).
6. **A name says who** wherever the reader could not know: "Cañculā (the wife of Binduga)", "Ghasmara (a demon, Jalandhara's envoy)", from this work's own verses. A name everyone knows needs nothing.
7. **Numbers only where a reader would be misled:** two places where the word means two things. Then `"senses": [{"id": 1, "hi", "en", "r", "g"}, …]`, `p` beside them. Two wordings of one sense stay one meaning.
8. **No** "here", "in this verse", "uncertain", "probably", "(?)". Where the verse, the grammar, both dictionaries and the two meanings do not settle a word, look in two reliable sources online (never copying their wording, never passing round a site that refuses); if it is still open, write the sense our meaning of the verse takes and put the word in the report under "Open", with both readings.

**Formulas have one wording in the whole work.** Follow these, and settle a new one by the same pattern:
- an ordinal and अध्यायः: "the first adhyāya (chapter)" = "पहला अध्याय"; `r` "प्रथम + अध्याय", `g` "संधि: प्रथमः + अध्यायः; प्रथमा, एकवचन"; with नाम before it: "named; the eighteenth adhyāya (chapter)" = "नामक; अठारहवाँ अध्याय".
- …वर्णनं: "the description of …" = "…का वर्णन"; its case by the sentence (वर्णनं नाम … अध्यायः: प्रथमा, एकवचन).
- a saṃhitā or khaṇḍa in the locative: "in the Rudra-saṃhitā" = "रुद्रसंहितामें"; its ordinal: "in the second" = "दूसरीमें" (of a saṃhitā), "दूसरेमें" (of a khaṇḍa).
- X उवाच joined: "X said" = "X ने कहा"; ऊचतुः "the two said", ऊचुः "they said".
- …कथनं "the account of …" = "…का कथन"; माहात्म्य "greatness" = "माहात्म्य"; महिमन् "glory" = "महिमा"; चरित, चरित्र "story" = "चरित्र"; लीला "play" = "लीला"; विहार "sport" = "विहार"; संवाद "the dialogue of X and Y" = "X और Y का संवाद". Members stand in the word's own order (शिवाशिव: Śivā and Śiva), whatever order our meaning of the verse has.
- नाम before अध्यायः: `r` "नामन् + …", as in the shared entry नाम.
- स्तुति "praise", स्तोत्र "hymn"; प्रादुर्भाव "manifestation"; a person's उपदेश "instruction"; अवतार "the incarnation as X"; विधान "procedure" of a worship or a vow, "rite" of an initiation; देवी "the Goddess"; ब्रह्माण्ड "the cosmic egg (the universe)"; सद्गति "a blessed destiny".
- The grammar notes: "(मुनयः; विसर्गका लोप)", "(संवादः; विसर्गका ओ)", a pair or another compound inside "(भीतर द्वन्द्व: विष्णु और दधीच)". A postposition after a bracket is joined to it: "(हिमालय)का".
- An inner compound is named after the outer one wherever it is not a plain षष्ठी: a pair, an …आदि (बहुव्रीहि), a named अवतार, ज्योतिर्लिङ्ग or liṅga (कर्मधारय), a numeral (द्विगु), another case (तृतीया, सप्तमी …): "षष्ठी तत्पुरुष समास (भीतर कर्मधारय: भैरवावतार), प्रथमा, एकवचन". `r` and `p` name the same members in the same stem form. Who does what to whom in a title is read in the adhyāya, not in our English of its closing words.
- The kind of compound is written "षष्ठी तत्पुरुष समास", then case and number: "षष्ठी तत्पुरुष समास, प्रथमा, एकवचन".

**Write** `batch-NN.json` beside the batch: `{"<word exactly as in keys>": {"hi", "en", "r", "g", "p"?}, …}`, every word of the keys, in their order, once; save as you go. Then `batch-NN.report.md`: one line each: sister entries you think wrong, a verse whose meaning or text looks wrong, "Open". Edit nothing in the repository. At the end run `python3 tools/meanings/sa_words_new.py check <the batch folder> NN` until it says 0 failures.

Final message, one line: words written, numbered, open.
