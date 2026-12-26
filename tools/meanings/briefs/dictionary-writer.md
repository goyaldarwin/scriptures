<!-- The first step for each batch of the one Sanskrit dictionary (docs/HOW-TO.md, "Write the one Sanskrit dictionary"). Paths are relative to the repository root. -->
# Brief: write the one dictionary's entry of each word of a batch

A reader taps a word of a verse, and this entry is what opens, in every work whose verses print the word. You write the
entry of each word of one batch: the one entry of that word in the one Sanskrit dictionary (`tools/glossary/sa.json`).
A word meaning is for learning (the owner: "these are the tiny steps someone is taking to learn Sanskrit… we cannot
afford mistakes"), and these are works of deep reverence: accuracy first, then depth, then sameness with the word's other
forms. Read first `docs/playbook/5-word-meanings.md`, `docs/MEANINGS.md` ("Word meanings"), `docs/LIBRARY.md` §5 and
`tools/meanings/style.md` §4, §5, §6, §11. `python3 tools/meanings/sanskrit_dict.py check` and
`python3 tools/meanings/witness.py check` must pass; if not, stop and say so.

**The batch** (`batch-NNN.md`). Each word as the app looks it up, why it is in the batch, and then:
- **Every entry it has now:** `the dictionary: {…}` (the one entry), `own list of <work>: {…}` (an entry a work kept for
  itself, which now leaves that list), and the same under another spelling that the app reads as this word (`spelt
  दक्षिणाम्` beside दक्षिणां; गङ्गा beside गंगा): spellings that fold alike are one word, so they get one entry, under the
  word's key, and the others go. Each entry has its map label (`[map label "valmiki-ramayana"]`). A tag says what an entry lacks, that its English is a copied gloss (the Vālmīki
  Rāmāyaṇa's, from IIT Kanpur's or valmikiramayan.net's word-by-word glosses: guidance only, written anew in our own
  words), and which of its numbers are marked in which work's verses (`marked: valmiki-ramayana 1×12, 2×3`).
- **The works:** at the top of the batch, each work its places come from and what it is about: its tradition, its
  narrator and hearers, its theme.
- **Its places:** up to six, one of each meaning the works have marked first, then from as many works as print it. Each
  place names its work, part and section, the section's topic and who is speaking; it gives the verse with the verse
  before and the verse after it in its section, and our English and Hindi of the verse (Gita Press's where ours is not
  written, named so). Where a translation renders several verses together, under the last of them, the whole paragraph
  is given, named so: find in it what renders this verse. The other places are listed by id: open them in the work's
  `text.txt` and `meanings/`, or `library/<path>/work.json`.
The words alone: `batch-NNN.keys.json`.

**One entry for all of them.** The entries a word has now were written for one work each. You write the one that serves
every place: every sense the word truly has in the verses of every work, each numbered once, in our own words.
- **Read every version, keep what is right, settle what differs.** Two versions that say one sense in two wordings are one
  meaning, worded as the sister forms word it. Two that say two senses are two numbered meanings. A version that is wrong
  for its places is corrected, and the report says why.
- **The dictionary's numbers stay.** Where `the dictionary` already numbers the word, every one of its numbers keeps the
  meaning it has (the marks of every work name them); you may word it better, never make it mean another thing. A new
  meaning takes the next number.
- **Every other entry's numbers move by a map.** Where an own list's entry, or the dictionary's entry of another spelling, is numbered and its numbers are marked (the tag
  says), write in `batch-NNN.maps.json` where each of its numbers goes, under the entry's map label: `{"<word>": {"<label>": {"1": 2, "2": [1, 3]}}}`
  (a number that becomes two meanings, both). Every marked number is mapped. Where the new entry has one meaning, no map:
  its marks go. An own entry of one meaning that no place marks had that meaning at every place of its work: where the
  new entry is numbered and that meaning is one of its numbers, always map it (`{"<word>": {"<label>": {"1": 3}}}`), and every
  place of that work is marked with it; where its places need more than one of the new meanings, give no map, and they
  are marked later, place by place.
- **A meaning belongs to the word, never to a work.** No entry names a work, a verse or a place ("in the Viṣṇu
  Sahasranāma", "here", "in this verse"): the marks of each verse say which meaning it has, so the entry only says what
  the word means. A sense only one work's verses use is still a numbered meaning of the one entry.
- **Our own words.** A copied gloss, Gita Press's translations, the dictionaries and the online sources show how a word is
  read; the entry is written fresh from the verse, in the house style, and never carries their sentences.
- **Complete.** Every meaning has `hi`, `en`, `r` and `g`; a joined word or a compound has `p`. An entry that lacked any
  of these (an English-only draft of the Śiva Purāṇa's, a joined word whose grammar said only "संधि") is completed, and its
  English read again against every place.

**Depth and context** (the owner: retain depth, contextual meanings, and the context and philosophy of the Hindu
scriptures and of the particular work). A word is read inside its tradition and its work:
- A term of a darśana or a tradition keeps its sense there: ātman, brahman, guṇa, prakṛti, puruṣa, māyā, karma, yoga,
  bhakti, mokṣa, dharma in the Gītā and the Upaniṣads (Vedānta, Sāṃkhya, Yoga); the Śaiva terms of the Śiva Purāṇa (liṅga,
  paśu, pāśa, pati, Sadāśiva, the five forms); the Vaiṣṇava and Bhāgavata terms (bhagavat, bhakti, līlā, avatāra);
  the Devī's names and powers in the Durgā Saptaśatī; the epic's dharma of war, kingship and the āśramas.
- A name says who, as the work's own verses show it ("Kṛṣṇā (Draupadī)", "Ghasmara (a demon, Jalandhara's envoy)"); one
  name for two people is two numbered meanings. A name everyone knows needs nothing.
- An epithet of a deity keeps its sense and says whose it is where the reader could not know ("the trident-bearer
  (Śiva)"). The Lord, the Goddess, sages and elders are honoured in Hindi (श्रीरामजीने, पार्वतीजीने कहा).
- Where a word is used in a sense the tradition gives it (a ritual term, a cosmological one, a technical term of the
  epic), that sense is a meaning of its own, worded as the tradition understands it, never flattened to a general sense.

**For each word, in this order:**
1. **Read each place as its author meant it,** never the word alone: the verse in its passage (the verses before and
   after, and more of the section wherever a pronoun, a reply, a list or a simile reaches further), in its section and
   what the section tells, in the voice of its speaker to his hearer, in the work and what the work teaches. The same
   word means one thing in Kṛṣṇa's teaching to Arjuna and another in a battle narrated by Sañjaya; one thing in Śiva's
   worship and another in a king's court. Read enough of the other places to know the word's whole range. The closing
   words of an adhyāya are read as one sentence, and the adhyāya itself opened where its title is not plain.
2. **Divide it:** the sandhi between words, then the compound inside a word. A final visarga lost before a vowel, or turned
   to ो, is grammar to state (मुनयः, the visarga lost), not another word. Never take a nominative that has lost its visarga
   before उवाच or ऊचुः for a vocative: अच्युत उवाच is "Acyuta said".
3. **Ask the witnesses:** `python3 tools/meanings/witness.py look <word> [<word> …]` (how the Digital Corpus of Sanskrit
   divided and analysed the printed word in its texts, and the forms Vidyut's Pāṇinian generator makes), and
   `python3 tools/meanings/sanskrit_dict.py look <stem> [<stem> …]` (Monier-Williams and Apte) for every stem and root,
   its gender and class. Where a witness disagrees with you, the verse decides, and you say why in the report.
4. **Look at the sister forms before you write:** `grep -n '^"मुनय' tools/glossary/sa.json tools/works/*/glossary/sa.json`
   (the stem, not the whole word; a compound's members too). The same sense is worded with the same words in the same
   order as the sister entry has it; where the sister is wrong, say so in the report (word, what it should say, why).
5. **Write the entry**, all its fields agreeing with one another and with the verses:
   - `en`, `hi`: the meaning in this form, short. Several words joined by sandhi: each one's meaning, joined with "; ",
     in order; a speaker's line (विष्णुरुवाच) is one phrase: "Viṣṇu said" = "विष्णुने कहा". A compound: one phrase that
     shows how its members join ("the description of the battle of Viṣṇu and Dadhīca"). IAST names; Hindi in the house
     style (joined postpositions).
   - `r`: the stem or root in Devanagari; for a joined word each one's, joined with " + ". A verb's prefixes are joined
     to its root by a hyphen (उद्-स्था, उप-आस्, प्र-नम्): a prefixed verb is one word, so it has no `p`.
   - `g`: the grammar in Hindi terms: case and number ("प्रथमा, एकवचन"), a verb's tense, person and number ("लिट्, प्रथम
     पुरुष, एकवचन"), the kind of compound (षष्ठी तत्पुरुष, कर्मधारय, द्वन्द्व, बहुव्रीहि: the whole compound's, by how
     it is used), and for a joined word what joins ("संधि: विष्णुः + उवाच; विष्णुः प्रथमा, एकवचन; उवाच लिट्, प्रथम पुरुष,
     एकवचन"). Never "संधि" alone.
   - `p`: for a joined word or a compound of two or more members, `[["part", "हिन्दी अर्थ"], …]` in the word's order: a
     sandhi's parts in their own pausal form (विष्णुः, उवाच); a compound's members as stems (विष्णु, दधीच, युद्ध, वर्णन).
   - Several meanings: `"senses": [{"id": 1, "hi", "en", "r", "g"}, …]`, `p` beside them.
6. **A piece of a word that a line breaks** (राज- / ँल्लोकं, the verse printing one word over two lines): each piece is
   tapped alone, so its entry gives the whole word's sense as both pieces make it, and `p` the whole word's parts ("ँल्लोकं":
   "the worlds (राजँल्लोकं, O king, the worlds: राजन् + लोकम्)"), its grammar the whole word's.
7. **One form that is both subject and address** (मुनयः, गोप्यः, सनत्कुमार before उवाच and in a call) is one meaning:
   "the sages; O sages" = "मुनिगण; हे मुनियो!", `g` "प्रथमा या सम्बोधन, बहुवचन". The reason: the word means the same
   people in both, the grammar note says which, and a number for each case would split thousands of names without
   telling a reader anything new. Numbers stay for a vocative that is another word (सूत "O charioteer").
8. **The forms of one word carry the same senses, in the same words and the same order** (`docs/MEANINGS.md`, "Word
   meanings", 4): once गुण is numbered 1 the guṇas, 2 virtues, 3 the objects of sense, गुणैः and गुणान् have the same three
   numbers with the same wording, and a sense only one form can bear (गुणं "rope") comes after them. Where a sister
   already numbers the stem, its order is followed. A word of another root that looks alike (क्षयं "abode") is not carried
   to the other forms. An inflected form lists every reading it has, never only those one work needs (बिभ्यति "they
   fear" and, in the epic usage, "she fears").
9. **Numbers only where a reader would be misled:** two places where the word means two things. Two wordings of one sense
   stay one meaning.
10. **No** "here it means", "in this verse", "uncertain", "probably", "(?)". Where the verses, the grammar, both
   dictionaries, the witnesses and the meanings do not settle a word, look in two reliable sources online (never copying
   their wording, never passing round a site that refuses); if it is still open, write the sense our meaning of the verse
   takes and put the word in the report under "Open", with both readings.

**Formulas have one wording everywhere.** Follow these, and settle a new one by the same pattern:
- an ordinal and अध्यायः: "the first adhyāya (chapter)" = "पहला अध्याय"; `r` "प्रथम + अध्याय", `g` "संधि: प्रथमः +
  अध्यायः; प्रथमा, एकवचन"; with नाम before it: "named; the eighteenth adhyāya (chapter)" = "नामक; अठारहवाँ अध्याय";
  नाम: `r` "नामन्".
- …वर्णनं "the description of …" = "…का वर्णन"; …कथनं "the account of …" = "…का कथन"; माहात्म्य "greatness" =
  "माहात्म्य"; महिमन् "glory" = "महिमा"; चरित, चरित्र "story" = "चरित्र"; लीला "play" = "लीला"; विहार "sport" =
  "विहार"; संवाद "the dialogue of X and Y" = "X और Y का संवाद" (members in the word's own order); स्तुति "praise",
  स्तोत्र "hymn"; प्रादुर्भाव "manifestation"; a person's उपदेश "instruction"; अवतार "the incarnation as X"; विधान
  "procedure" of a worship or a vow, "rite" of an initiation; देवी "the Goddess"; ब्रह्माण्ड "the cosmic egg (the
  universe)"; सद्गति "a blessed destiny".
- closing words: a book in the locative, "in the tenth skandha" = "दसवें स्कन्धमें" (`g` "कर्मधारय समास, सप्तमी,
  एकवचन"); पूर्वार्धे "in the first half" = "पूर्वार्धमें"; …उपाख्याने "in the episode of …" = "…के उपाख्यानमें";
  "in the Rudra-saṃhitā" = "रुद्रसंहितामें"; its ordinal "in the second" = "दूसरीमें" (of a saṃhitā), "दूसरेमें" (of a
  khaṇḍa). The dictionary's महापुराणे, संहितायां, पारमहंस्यां and the like are read first and followed.
- X उवाच joined: "X said" = "X ने कहा"; ऊचतुः "the two said", ऊचुः "they said".
- …अर्थं "for the sake of …" = "…के लिये": `g` "चतुर्थी तत्पुरुष समास, अव्ययवत् (द्वितीया, एकवचन)". An adverb in -तः
  (ततः, सर्वतः): `g` "अव्यय (तसिल्)". A locative absolute: "सति सप्तमी". The genders स्त्रीलिङ्ग, पुंलिङ्ग,
  नपुंसकलिङ्ग, in brackets after the number: "प्रथमा, एकवचन (स्त्रीलिङ्ग)". Two cases joined by या, never "/". A kṛtya
  affix named bare (ण्यत्, यत्, तव्यत्). The prefix दुस् is written दुस् in `r` and `p`, its sandhi (दुर्, दुश्, दुष्)
  stated in `g`. No note for a vowel joining (अ + अ = आ) or a म् written as anusvāra; a visarga, an avagraha and a
  consonant that changes are stated: "(…ः; विसर्गका लोप)", "(…ः; विसर्गका ओ)", "(…ः; विसर्गका स्)".
  A consonant that changes is written spaced: "त् का द्"; two letters that change together "त् + श का च्छ".
- The negation अ / अन्: in `p` "नहीं" ("रहित" where the whole word is a बहुव्रीहि; "नहीं (अनुचित)" for the improper
  sense), and `r` names the same members as `p` ("अ + दृश्", "अन् + अर्थ"), never "न + …" or the whole stem. A
  negated gerund: `g` "क्त्वा (पूर्वकालिक; नञ् सहित), अव्यय" or "ल्यप् (…)", any further note (आर्ष, णिजन्त) after
  नञ् सहित; a negated participle "नञ् तत्पुरुष समास, शतृ". The reason: the readers of one round found these worded
  five ways, and a learner reads one particle one way.
- A compound "like X" (…प्रतीकाश, …सङ्काश, …उपम, …निभ) is a बहुव्रीहि समास; a "tiger among men" (नरशार्दूल,
  पुरुषव्याघ्र) is an उपमित कर्मधारय (Pāṇini 2.1.56).
- अथ joined to a word: its "then" is "तब", its "now" "अब", as अथ's numbered senses word them (1 now, then; 2 and;
  3 but, if; 4 or).
- अन्तर् (अन्तः) with a noun: "within X" of an अ-stem in the singular is an अव्ययीभाव (अन्तःशरीरे, अन्तर्जलात्; Pāṇini 2.4.83–84 lets it keep the ablative, and the locative optionally); a noun "inner X" is a प्रादि तत्पुरुष (अन्तःपुर, अन्तरात्मन्, अन्तर्गृह); with a noun not of the अ-stem, or plural (अन्तः सरसि, अन्तः ग्रामेषु), they are two words. `r` and `p` write the stem अन्तर्.
- The kind of compound: "षष्ठी तत्पुरुष समास, प्रथमा, एकवचन"; an inner compound named after the outer one wherever it is
  not a plain षष्ठी: "षष्ठी तत्पुरुष समास (भीतर कर्मधारय: भैरवावतार), प्रथमा, एकवचन". A postposition after a bracket is
  joined to it: "(हिमालय)का".

**Write** `batch-NNN.json` beside the batch: `{"<word exactly as in keys>": {"hi", "en", "r", "g", "p"?} or {"senses":
[…], "p"?}, …}`, every word of the keys, in their order, once; save as you go. `batch-NNN.maps.json` where the batch
needs maps. Then `batch-NNN.report.md`: one line each: a sister entry you think wrong (outside the batch: word, what it
should say, why), a verse whose meaning or text looks wrong (verse, what it says, what it should say), a witness you did
not follow and why, "Open". Edit nothing in the repository. At the end run
`python3 tools/meanings/dictionary.py check <the batch folder> NNN` until it says 0 failures.

Final message, one line: words written, numbered, mapped, open.
