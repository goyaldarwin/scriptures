# Madhvi Madhukar Jha, "Bhaj Govindam" (YouTube yAoD5iNDu1A): hand-checked starts

What the recording sings: verses 1–12 in the text's order, then **13a before 13** (780–842 s), then 13–31 in the text's
order. Each verse's lines are sung in pairs, each pair twice, with music between verses; the refrain is not sung between
them. After verse 31 (its last word, देवम्, ends by 2054 s) and music, it sings the two verses the text leaves out (32,
मूढः कश्चन वैयाकरणो…, from about 2068 s, and 33, भजगोविन्दं… नामस्मरणादन्यमुपायं…) and verse 1 again.

- **The track ends at 2062 s** (`recordings.json` → `end`): the windows from 2053 to 2063 s hear no words (music), the
  ones from 2065 s hear “वूड हम का…”, “मुडहम कास…” (मूढः कश्चन…), which is not in the text.
- **`sh13a` has no time** (`source.json` → `unsung`, the setting that leaves a verse untimed): it is sung, but before 13,
  and starts go forward in the text's order. Windows: 783 s “द्वादश मनजेरी काए”, 784 s “द्वादश मनजेरी का भी रशे” (द्वादशमञ्जरिकाभिरशेषः).

Every start is set with `tools/audio/repair_clip_check.py` (Whisper small): 5-s windows a second apart; the last window that
still begins with the line's first words is at, or less than a second before, the start. The time below is that window's plus the 0.4 s
that `make_timings.py` takes off a hand start, so a verse is published at the window quoted first.

| Verse | Start | Windows |
|---|---|---|
| sh1 | 16.4 | 16 s “बजी गो बिन्दम बजी गो बिन्दम”; next 17 s “बज़िगो बिन्दम” = भज गोविन्दं भज गोविन्दं |
| sh2 | 80.4 | 80 s “भूड़े जही दनागम तरे पार”; next 81 s “तब द़जे ही दना आगम त्रेशना” = मूढ जहीहि धनागमतृष्णां |
| sh3 | 144.4 | 144 s “नारी सन बर नावी देखा”; next 145 s “तब आब भी देशम देशा” = नारीस्तनभरनाभीदेशं |
| sh4 | 208.4 | 208 s “नली नी दल गत जल माती ता”; next 209 s “तब आद बद़ गद्द जल माथी तब रड़म” = नलिनीदलगतजलमतितरलं |
| sh5 | 272.4 | 272 s “यावडविद तो पाजने साथ तो तो”; next 273 s “तो पाजने सर्टा” = यावद्वित्तोपार्जनसक्तस्तावन्निजपरिवारो रक्तः । (the windows at 285 s hear the line sung again) |
| sh6 | 336.4 | 336 s “यावद पवनो निवसती देखा”; next 337 s “वावत पवनो निवसती दे” = यावत्पवनो निवसति देहे |
| sh7 | 400.4 | 400 s “बालर ठावर क्रीडास्ट्या”; next 401 s “अल तावर ग्रीडा सबत” = बालस्तावत्क्रीडासक्तः |
| sh8 | 464.4 | 464 s “काते कान्ता कस्तीपू”; next 465 s “तो ती कान्ता कस्ती पूट्र” = का ते कान्ता कस्ते पुत्रः |
| sh9 | 528.4 | 528 s “सच्संगत्वी, नीसंगत्वी,”; next 529 s “अदिए तो अगर” = सत्सङ्गत्वे निस्सङ्गत्वं |
| sh10 | 592.4 | 592 s “वयस्विगते कह कामविका”; next 593 s “शिगते कह कामविकार” = वयसि गते कः कामविकारः |
| sh11 | 656.4 | 656 s “माखुरुदहने जनु याँवन्गरु”; next 657 s “वाखुरुदहने जने यावन गर्वा” = मा कुरु धनजनयौवनगर्वं |
| sh12 | 720.4 | 720 s “दिनया मिन्यो सायम प्रा”; next 721 s “अपने” = दिनयामिन्यौ सायं प्रातः |
| sh13 | 848.4 | 848 s “काती कान्ता दल गती जे”; next 849 s “दधब दधी जिन्ता” = का ते कान्ता धनगतचिन्ता |
| sh14 | 912.4 | 912 s “जटी लो मुन्दी लोंची तक लोंगी तक लों”; next 913 s “विलो मुन्दि लुंचित केशा” = जटिलो मुण्डी लुञ्छितकेशः |
| sh15 | 976.4 | 976 s “अंगम्गली तम पली तम”; next 977 s “बदिद़़” = अङ्गं गलितं पलितं मुण्डं |
| sh16 | 1040.4 | 1040 s “अख्रेवन्ने रेश्थे प्रेवने रेश्थे”; next 1041 s “ख्रेवन्ने प्रिष्टेवानु” = अग्रे वह्निः पृष्ठे भानुः |
| sh17 | 1104.4 | 1104 s “खुरुते गंगा सागरे गंगा”; next 1105 s “तेगंगा सागर्गमलम” = कुरुते गङ्गासागरगमनं |
| sh18 | 1168.4 | 1168 s “सुर मन्दीर तरु मुलनी वाँ”; next 1169 s “बद्याद बा” = सुरमन्दिरतरुमूलनिवासः |
| sh19 | 1232.4 | 1232 s “यो गर तो वा बोगर तो वा”; next 1233 s “बोगर तोवा” = योगरतो वा भोगरतो वा |
| sh20 | 1296.4 | 1296 s “बखववद्गीता किन चिदद”; next 1297 s “वड़गीता किनची दधीता” = भगवद्गीता किञ्चिदधीता |
| sh21 | 1363.4 | 1363 s “पूनरभी जानाना पूनरभी बाद”; next 1364 s “अनरभी जनना पुनरभी मरेला” = पुनरपि जननं पुनरपि मरणं |
| sh22 | 1424.4 | 1424 s “रथ्या चर पद वीर चीद ख़ा”; next 1425 s “थ्या च्र पट विरचित खन्था” = रथ्याचर्पटविरचितकन्थः |
| sh23 | 1491.4 | 1491 s “कस्पम को, को ताया,”; next 1492 s “अपने” = कस्त्वं कोऽहं कुत आयातः |
| sh24 | 1555.4 | 1555 s “तवाई मैई चान्या तरेए को वेशाँ तरेए”; next 1556 s “तरेएको वीश्पू” = त्वयि मयि चान्यत्रैको विष्णुर्व्यर्थं कुप्यसि मय्यसहिष्णुः । |
| sh25 | 1616.4 | 1616 s “शट्रो मित्त्रे बच्छा”; next 1617 s “त्रो मित्रे बुत्रे बन्धाउ” = शत्रौ मित्रे पुत्रे बन्धौ |
| sh26 | 1680.4 | 1680 s “कामम क्रोदम, लोब हम वाँ,”; next 1681 s “बवाँ” = कामं क्रोधं लोभं मोहं |
| sh27 | 1744.4 | 1744 s “गेयम गीता नामसदा”; next 1745 s “अगर बादा व” = गेयं गीतानामसहस्रं |
| sh28 | 1811.4 | 1811 s “सुखत तधग्रीयती रामा”; next 1812 s “ख़त ख़ियती रामा वोगर” = सुखतः क्रियते रामाभोगः |
| sh29 | 1874.4 | 1874 s “अर्टम अने तम भाँ”; next 1875 s “बावयत” = अर्थमनर्थं भावय नित्यं |
| sh30 | 1939.4 | 1939 s “प्रानायाम, प्रत्या”; next 1940 s “अदियानायाम प्रत्याहार” = प्राणायामं प्रत्याहारं |
| sh31 | 2003.4 | 2003 s “गुरु चरनाम भूजे निर्व हर वुजे”; next 2004 s “उचरनाम बुजे निर्व रभाता” = गुरुचरणाम्बुजनिर्भरभक्तः |

sh1: भज गोविन्दं is sung again and again, so several windows begin with it; the first to hear it is the one from 12 s,
which in the other verses comes about 4 s before the start, so the start is at about 16 s.

**The pace agrees:** the starts are 64 s apart all through (16, 80, 144 … s; 13a at about 784 s takes a place of its own), and every verse is within
3 s of that grid.
