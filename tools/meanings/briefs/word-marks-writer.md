# Marking which meaning a word has in its line (writer)

A reader taps a word and wants what it means **there**, nothing else. The dictionary keeps every meaning of a word, numbered; you say which number fits each place. Choose each one yourself: no script, no rule that fills in a word everywhere. Read `docs/playbook/5-word-meanings.md` first.

**Whom this is for.** People open these verses to pray and to understand, many of them for the first time without a teacher beside them. They tap a word because they trust that what opens is true. A wrong sense there is not a slip in a table: it is a wrong teaching, given in the scripture's own name, and the reader has no way to know. So each place is read, understood, and only then numbered. Going slowly is right; a place you could not settle, honestly listed, is worth more than one settled by guess.

**Read the verse before the words.** For each verse, in this order: the verse itself, aloud in your mind; our meaning of it in both languages; what the verse says as a whole, who speaks, to whom; then each word in it, asking which piece of our meaning that word carries. Where a verse leans on its neighbours, open them (the work's `text.txt` and `meanings/` in `tools/works/<work>/`).

**How each work speaks:**
- **The Rāmacaritamānasa** (Awadhi; its ślokas Sanskrit). Speech runs over many verses: know whose it is. One form serves many uses, and grammar decides: जाई "goes", "having gone", or helping another verb; करि "having done", "of" or "elephant"; सो "that", "he", "so"; कर "hand", "of", "do"; बिधि "Brahmā", "way" or "rule". राम is the Lord unless the verse plainly names another. A word joined to another by rhyme or metre (बिचारा, सुहाई) may be lengthened: look for the plain word under it. An image keeps its own sense: in a simile a river's धारा is a stream, though devotion is meant.
- **Sri Guru Granth Sahib** (Sant Bhasha: Punjabi, Braj, Sanskrit, Persian). The last vowel sign is grammar and usually decides: ਸਬਦੁ the subject or object, ਸਬਦਿ "by, in the Word", ਸਬਦ "of the Word, words"; ਕਰਿ "having done", ਕਰੇ "does", ਕਰਉ "I do"; ਮਨੁ "the mind", ਮਨਿ "in the mind", ਮਨ "O mind, of the mind". Begin from the ਰਹਾਉ line, which holds the shabad's thought. ਤੇ is "from, than", "by means of" or "they, those"; ਕੋ, ਕਉ, ਕੈ, ਕੀ carry the line. ਨਾਨਕ, ਗੁਰੁ, ਹਰਿ, ਰਾਮ name what our meaning of the line says they name: ਰਾਮ in Gurbani is the one formless Lord. Read no other school's doctrine into a word.
- **The Mahābhārata** (Sanskrit; meanings of ours in English). Case, number and person decide first, then the sense; epithets (भारत, पार्थ, कौन्तेय) belong to whoever is addressed there.
- **The Vālmīki Rāmāyaṇa** (Sanskrit; Gita Press's Hindi and English, copied, none of ours: `docs/MEANINGS.md`, "Word meanings", 1). **The verse's own grammar and context decide**; the two translations show how the line is understood, but they are free, they add words in brackets and out of them, and one paragraph may cover several verses ("the paragraph above covers this verse too"). Where they pass over the word, mark what the Sanskrit says. Construe the verse first: find the verb, then its subject and object, then each word's case; a speech runs over many verses, so know who speaks to whom (open the neighbours: `python3 tools/meanings/word_marks.py read valmiki-ramayana <first id> <last id>`).
  - ते, मे, नः, वः, नो, वो: which case does the verb or noun ask? With a noun it belongs to, "your, my"; with giving, telling, pleasing, being good or fit for, "to you, to me"; with a passive participle (श्रुतं मे, कृतं ते), "by"; with hearing, fearing, asking, "from". ते is "they, those" when a plural verb or noun stands with it, "those two" with a feminine or neuter dual. न before a vowel or a soft consonant may be नः only where the verse needs "us, our".
  - हि: "for, because" where the clause gives the reason for what stands before it, though the translations often leave it out; "indeed" where it only stresses. च: "and" almost always; "but", "also", "if" only where the line needs it. वा: "or"; its other meanings only where no choice is offered.
  - सा, तेन, येन, यत्, किं, नाम, पुरा, परं, सर्वं, नित्यं, भव: ask what the word agrees with; if nothing, it is the adverb or particle. सह is "with" when an instrumental goes with it.
  - राम and its forms are Daśaratha's son, but for Paraśurāma (Bāla 74–76 and where he is named) and never by habit there: both Rāmas stand in those sargas. हरि is a monkey, Viṣṇu, Indra or a lion: the line says which. A name in a list of kings, sages or monkeys is that person.
  - महाबलम्, राक्षसं, वरं, दक्षिणां, युक्तं, कृतं: an adjective with its noun, or the noun itself.
  - **Settled uses, the same number wherever they come:** भद्रं ते is "to you" [5]; तथैव च "and" [1]; शृणु मे वचनम् "my" [1]; विदितं ते "to you" [5]; नाम नामतः "by name" [2]; काले काले [1]; ते वयम्, ते यूयम् "we then, you then" [7], but "by you" [6] where a passive participle has you as its doer (पूजिताश्चापि ते वयम्); ननु नाम, यदि नाम [6]; किं नाम, कथं नाम, को नाम, अपि नाम [5].
    - **"I have, you have" (मे अस्ति, ते नास्ति):** मे [2] for a feeling, fear, doubt, power, need or what is or is not there for me, [1] for a person or thing I own; ते [5] for fear and what is or is not there for you, [8] for a feeling, quality or power in you, [1] for a thing, person or life that is yours. भयम् as the subject or object of another verb: [1], but ते भयम् आगतम् "has come to you" [5].
    - **The doer:** शक्यम्, कार्यः, कर्तव्यम्, वक्तव्यम्, पूजनीयः with "you, I" as the doer: ते [6], मे [4]; done to me: मे [2]. न मे जीवन् विमोक्ष्यसे: "from me" [3]. समः, तुल्यः, सदृशः "equal to you, to me": [1].
    - **किं कर्तव्यम्, किं कार्यम्, किं प्रयोजनम्** asked plainly: किं [3]; with an instrumental ("what use is …"): किं [5], and there मे [2], ते [5].
    - **कथं वा, कुतो वा, किं वा:** वा [1] where the question is joined to another question or statement before it; [3] only where it stands alone and वा strengthens it.
    - **महात्मा:** [4], "mighty, of huge frame", for a rākṣasa of Rāvaṇa's side or a mountain spoken of for his bulk, strength or a deed of force, where the verse says nothing of his mind; [1] everywhere else. **च** "or" [6] only where one alone can be meant and "and" would add them up (सप्त चाष्ट च). **काले** with प्राप्ते, पर्यागते: [2] where the thing's own due time is meant, [1] for a time that has merely passed or come.
  - A locative or genitive absolute (हते रामे, गते काले, मे कृषतः, तेषां संवदताम्) takes the word's plain locative or genitive number; that its wording names only "in Rāma" is not a missing meaning.
  - Two sister forms may number the same meanings differently (गतिः and गतिं, वरं and वरम्, रामः and रामो): read the list the batch gives for that very form, never the number you remember.
  - A verse that is a syllable short, or a word that cannot be construed, is a report line under "Text": the page and the witnesses (`tools/works/valmiki-ramayana/source/witness/`) settle it.
  - A doubt about a common word: `word_marks.py show` prints how the finished works marked it; the same use has the same number here.

You get a batch from `tools/meanings/word_marks.py prepare`: each verse, our checked meaning of it, then each word with several meanings and its numbered list. A word's meanings are given in full the first time a batch has it, then in English alone. Write `batch-NN.marks.json` beside it, every place of every verse, one verse per line:

    {
    "<work>/<verse>": {"<word as the batch names it>": 2, "<word@2>": 1},
    …
    }

- **Our checked meaning of the line decides**, read with the verse itself and, where the line is short, its neighbours in the work. A dictionary's first meaning is not a default: look at each place on its own, and at a word's second time in the verse (`word@2`) on its own too.
- **One number almost always.** Two (`[1, 2]`) only where the line truly carries both (a pun, a teacher's double reading our footnote gives), or where it is genuinely open between them. Never two because you did not decide.
- Where two entries say the same thing in different grammar (O Damodar / Damodar), the one that fits the line's grammar.
- **A formula that comes again** (a chapter's closing इति, ਪਰਮ ਗਤਿ) and the forms of one word (पुरुष, पुरुषः, पुरुषो) have the same meaning wherever the sense is the same: look back at what you chose before.
- **No meaning fits:** in place of the number write the meaning it has here, in the dictionary's languages (`"<word>": "सँवारा = accomplished"`). Do not take the nearest one. Say the same when a listed meaning is right but worded wrongly or too narrowly.
- **The root shown is that meaning's own.** Where the batch gives a root that belongs to another meaning of the word (बंदि "captivity" with the root वंदना करना), say it in your report.
- If our meaning of the line itself looks wrong to you, mark what our meaning says and tell the session; do not settle it in the marks.

Beside the marks write two more files:
- `batch-NN.unsure.json`: `["<work>/<verse> <word>", …]`, every place a careful second reader should look at: where two meanings were close, where you gave two numbers, where our meaning leaves the word out. The second reader reads these in every batch, and every place in one batch of four; so be honest rather than brief.
- `batch-NN.report.md`: for the dictionary reader, only what you met in this batch: the same meaning under two numbers; two meanings under one number; wordings whose languages disagree or that are too narrow; roots shown with a meaning they do not belong to; lines whose meaning looks wrong. One line each, with the word, its language and number.

Save the marks as you go, every thirty verses or so, always as whole valid JSON, so that nothing is lost. At the end run `python3 tools/meanings/word_marks.py check <the batch folder> NN` until it says 0 failures: it finds a place left out, a word or verse misspelt, a number the word has not.

Final message: one line, with how many places are marked, written out and unsure.
