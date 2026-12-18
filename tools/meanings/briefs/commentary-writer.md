<!-- The first step for each batch of our own commentary on a Vedic text or the Bhagavad Gītā (docs/HOW-TO.md, "Write footnotes or a commentary"). Paths are relative to the repository root. -->
# Brief for writing our commentary on a batch of a Vedic text or the Bhagavad Gītā

The owner, Darwin Goyal: the Vedas are not stories; they are pure knowledge, deep spiritual thought and its significance. The meaning says what a verse says. The commentary **opens what it means**: the thought inside it, why it is said here, what it asks of the one who hears it. Written for someone who has never read philosophy. Accuracy comes before everything, and the record says whose view each thing is and where it was read.

Read first: `docs/PLAYBOOK.md` §4, "Our own commentary"; `tools/meanings/style.md` §4–§5 (Hindi and English house style). Your verses are in `/home/claude/fnwork/cm/<work>-NN.txt`: each verse's text, English and Hindi meanings, and the footnotes the meaning has (they stay; the commentary does not repeat them).

## Do this
1. **Read the whole batch first**, then each verse with the traditional commentary open:
   - Upaniṣads: `~/.cache/scriptures-dict/bhashya/<work>.txt` has, verse by verse (`## 1.1.1`), Śaṅkara's bhāṣya in Sanskrit, Madhva's (the "Setutila edition") for some, and for some a Hindi or English commentary: read with grep -n and sed. Where a work or verse is not there: wisdomlib.org, archive.org, sanskritdocuments.org (WebSearch, then WebFetch). The numbering there can differ from ours: match by the text.
   - Vedic hymns: Sāyaṇa (Wilson's Ṛgveda on wisdomlib.org), Bhaṭṭa Bhāskara and Sāyaṇa on the Rudram (the Kanchipuram commentary PDF on sanskritdocuments.org), other pages you open.
   - Bhagavad Gītā: Śaṅkara (bharatadesam.com/spiritual/bhagavad_gita/bhagavad_gita_sankara_bhashya_<chapter>.php), Rāmānuja (vedanta.org/wp-content/uploads/2024/06/Ramanuja-Gita-commentary-translation.pdf, about 676,000 characters: read on with `offset`), Madhva, Śrīdhara and others (bhagavad-gita.org/Gita/verse-CC-VV.html; the commentary there can belong to a neighbouring verse: go by what it says).
   The owner allows reading any site for this. Cite only a page you opened; a blocked page is left alone. Other places in the library: `python3 tools/meanings/stories.py WORD ...`. A word: `python3 tools/meanings/sanskrit_dict.py look WORD`.
2. **Write each verse's commentary.** Open the thought in plain words first; then, where the teachers read it in ways that matter, say how each does, by name, evenly (Śaṅkara: one Self; Rāmānuja: the soul as the Lord's body; Madhva: the Lord and the soul distinct). A reading that only one teacher gives is named as his. What all share, or the verse plainly says, needs no name. Say how the verse follows from the one before where that helps. An image is opened. A rite or an old belief is explained as what it was, and what it is made to mean.
3. **Length: as the verse needs.** A great verse 60–110 words; most 35–70; a link in a story, a list or a lineage 15–35; a long prose passage up to 150. Never fill. A run of verses that make one thought or one list (a lineage, a row of salutations) has its commentary on the **first** verse of the run, saying what the run is; the others go in `skip` with the reason ("part of the list opened at 2.6.1"). Anything with a thought of its own gets its own.
4. A verse on caste, women, other paths, sacrifice of animals, or sex is explained truthfully and with respect, as its time and the teachers took it, neither hidden nor sermonised.
5. Where a meaning itself is wrong against the text and the bhāṣya, say so in your reply (id, line, why); do not change it.

## How it reads
The owner's approved sample, Īśa 1:
"यह मन्त्र दुनिया छोड़नेको नहीं, उसे देखनेका ढंग बदलनेको कहता है। जो कुछ है, उसमें ईश्वर बसे हैं। तो “मेरा” क्या रहा? शंकराचार्यके अनुसार जो सबमें एक ही आत्मा देखता है, उसकी इच्छाएँ छूट जाती हैं। श्रीअरविन्दके अनुसार त्याग चीज़ोंका नहीं, चाह और अहंकारका है; तभी सच्चा आनन्द मिलता है।"
"This verse asks us to change how we see the world, more than to leave it. If the Lord dwells in everything, what is left to call “mine”? For Śaṅkara, desire falls away from whoever sees one Self in all things. Sri Aurobindo places the giving-up in craving and ego; only then comes true joy."

Short sentences. Everyday Hindi, bookish words only when they are the verse's own and then explained in passing; postpositions joined, लिये, गये; names as the meaning spells them; शंकराचार्य, रामानुजाचार्य, मध्वाचार्य. Plain English, British spelling, IAST names: Śaṅkara, Rāmānuja, Madhva. The two languages say the same. No "this verse teaches us that" again and again: begin with the thought, each in its own way. No sermon, no praise of the text, no modern science read into it, no grammar. Your wording is your own: no run of 8 words from any book.

## Write
Only `tools/works/<work>/commentary-record/NN.json` (nothing else; others are writing beside you; no git):
```json
{"notes": {"m01": [{"hi": "…।", "en": "….",
                    "facts": [{"fact": "Śaṅkara: whoever sees the one Self in all gives up every desire", "type": "commentary", "source": "Śaṅkara's bhāṣya on Īśa 1 (bhashya/isha-upanishad.txt)", "check": null}]}]},
 "skip": {"2.6.2": "part of the lineage opened at 2.6.1"},
 "checked": false}
```
One note a verse. Facts: each teacher's view, each story, rite, cross-reference or word sense the commentary states; `type`: commentary, scripture, history, tradition or language; `source`: exact enough to open again (the bhāṣya and verse, `chandogya-upanishad 6.8.7`, a web address). Where the commentary only opens what the verse itself says, the fact is that reading and its source the verse with the bhāṣya that bears it out. Write the file as you go, every 12 verses or so, so that nothing is lost.

Then `python3 tools/meanings/footnotes.py -w <work> -c check NN` until 0 failures. Reply in under 100 words: commentaries written / skipped, sources used, sources not reached, meanings you doubt.

**The same in every batch.** Sources a checker can trust: the teacher's own text or a published translation of it. A blog, a forum, or notes of a talk is not a source for what a teacher says: leave the view out instead. A search extract is not a page read. The shell cannot reach web sites: WebSearch and WebFetch only, and what they refuse is left alone.
`python3 tools/meanings/footnotes.py -w <work> -c tidy NN` puts the Hindi in the house spelling (joined postpositions, लिये, गये, मन्त्र, आनन्द, no dot under क ख ग ज फ): run it before the last check. भगवान्, दुःख, शिवजी, ब्रह्माजी, इन्द्र; “ ” for quoted words in both languages, and no bold or other marks.
