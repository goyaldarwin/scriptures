'use strict';
/* =====================================================================
   Scripture reader — library of works; each work = text (verse + number)
   with selectable sources for Hindi meaning, English meaning, commentary (off unless chosen) and audio; footnotes come with
   the meaning or commentary they belong to.
   Word meanings come from one dictionary per language (library/glossary), chosen by the verse's language.
   ===================================================================== */
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
// Every fixed text of the app (labels, buttons, toasts, hints, placeholders, screen-reader labels, the tour, the share text)
// lives in tools/site/strings.json, one key each; the build writes them here (docs/PLAYBOOK.md §7). ST(key, vars): the text
// in the interface language, English where a language lacks it; {n}, {name} … take vars (a {hi, en} value is chosen by
// language). STN(key, n): key_one when n is 1, else key. SP(key): [hi, en], for the tables a work's own data adds to.
const STR = {"about_edition":{"hi":"संस्करण","en":"Edition","pa":"ਸੰਸਕਰਣ"},"about_language":{"hi":"भाषा","en":"Language","pa":"ਭਾਸ਼ਾ"},"about_length":{"hi":"विस्तार","en":"Length","pa":"ਲੰਬਾਈ"},"bookmarks_bookmark_title":{"hi":"बुकमार्क ","en":"Bookmarks ","pa":"ਬੁੱਕਮਾਰਕ "},"bookmarks_empty":{"hi":"किसी भी पदके पास बुकमार्क चिह्न दबाएँ।","en":"Tap the bookmark sign beside any verse.","pa":"ਕਿਸੇ ਵੀ ਪਦ ਕੋਲ ਬੁੱਕਮਾਰਕ ਦਾ ਨਿਸ਼ਾਨ ਦਬਾਓ।"},"bookmarks_note_empty":{"hi":"किसी पदके ⋮ मेनूसे अपनी टिप्पणी लिखें।","en":"Use the ⋮ menu of any verse to write a note.","pa":"ਟਿੱਪਣੀ ਲਿਖਣ ਲਈ ਕਿਸੇ ਪਦ ਦਾ ⋮ ਮੀਨੂ ਖੋਲ੍ਹੋ।"},"bookmarks_note_title":{"hi":"टिप्पणियाँ ","en":"Notes ","pa":"ਟਿੱਪਣੀਆਂ "},"bookmarks_read":{"hi":"बुकमार्क किये पद पढ़ें","en":"Read the bookmarked verses","pa":"ਬੁੱਕਮਾਰਕ ਕੀਤੇ ਪਦ ਪੜ੍ਹੋ"},"bookmarks_read_all":{"hi":"सभी {n} बुकमार्क किये पद पढ़ें","en":"Read all {n} bookmarked verses","pa":"ਬੁੱਕਮਾਰਕ ਕੀਤੇ ਸਾਰੇ {n} ਪਦ ਪੜ੍ਹੋ"},"bookmarks_read_part":{"hi":"पढ़ें","en":"Read","pa":"ਪੜ੍ਹੋ"},"bookmarks_remove":{"hi":"बुकमार्क हटाएँ","en":"Remove bookmark","pa":"ਬੁੱਕਮਾਰਕ ਹਟਾਓ"},"bookmarks_show_next":{"hi":"अगले {n} दिखाएँ","en":"Show the next {n}","pa":"ਅਗਲੇ {n} ਦਿਖਾਓ"},"bookmarks_title":{"hi":"बुकमार्क और टिप्पणियाँ","en":"Bookmarks & notes","pa":"ਬੁੱਕਮਾਰਕ ਅਤੇ ਟਿੱਪਣੀਆਂ"},"common_app_name":{"hi":"शास्त्र","en":"Scriptures","pa":"ਧਰਮ ਗ੍ਰੰਥ"},"common_back":{"hi":"वापस","en":"Back","pa":"ਵਾਪਸ"},"common_bookmark_removed":{"hi":"बुकमार्क हटाया","en":"Bookmark removed","pa":"ਬੁੱਕਮਾਰਕ ਹਟਾਇਆ"},"common_cancel":{"hi":"रहने दें","en":"Cancel","pa":"ਰਹਿਣ ਦਿਓ"},"common_complete_suffix":{"hi":" पूर्ण","en":" complete","pa":" ਦਾ ਪਾਠ ਪੂਰਾ"},"common_connecting":{"hi":"जुड़ रहा है…","en":"Connecting…","pa":"ਜੁੜ ਰਿਹਾ ਹੈ…"},"common_copied":{"hi":"कॉपी हुआ","en":"Copied","pa":"ਕਾਪੀ ਹੋ ਗਿਆ"},"common_copy_failed":{"hi":"कॉपी नहीं हो सका","en":"Could not copy","pa":"ਕਾਪੀ ਨਹੀਂ ਹੋ ਸਕਿਆ"},"common_english_meaning":{"hi":"अंग्रेज़ी अर्थ","en":"English meaning","pa":"ਅੰਗਰੇਜ਼ੀ ਅਰਥ"},"common_footnote":{"hi":"पाद-टिप्पणियाँ","en":"Footnotes","pa":"ਪਦ-ਟਿੱਪਣੀਆਂ"},"common_go_to_verse":{"hi":"पदपर जाएँ ›","en":"Go to verse ›","pa":"ਪਦ ’ਤੇ ਜਾਓ ›"},"common_hindi_meaning":{"hi":"हिंदी अर्थ","en":"Hindi meaning","pa":"ਹਿੰਦੀ ਅਰਥ"},"common_hour_short":{"hi":" घं","en":" h","pa":" ਘੰ"},"common_iphone_app":{"hi":"iPhone ऐप","en":"iPhone app","pa":"iPhone ਐਪ"},"common_link_copied":{"hi":"लिंक कॉपी हुआ","en":"Link copied","pa":"ਲਿੰਕ ਕਾਪੀ ਹੋ ਗਿਆ"},"common_link_failed":{"hi":"यह लिंक नहीं बन सका","en":"Could not make this link","pa":"ਇਹ ਲਿੰਕ ਨਹੀਂ ਬਣ ਸਕਿਆ"},"common_meaning_suffix":{"hi":" अर्थ","en":" meaning","pa":" ਅਰਥ"},"common_minute_short":{"hi":" मि","en":" m","pa":" ਮਿੰ"},"common_no_group_path_code":{"hi":"इस कोडसे कोई सामूहिक पाठ नहीं — अंक जाँचें","en":"No group paath with this code — check the number","pa":"ਇਸ ਕੋਡ ਨਾਲ ਕੋਈ ਸਾਂਝਾ ਪਾਠ ਨਹੀਂ ਮਿਲਿਆ — ਅੰਕ ਦੇਖ ਲਓ"},"common_nothing_found":{"hi":"कुछ नहीं मिला","en":"Nothing found","pa":"ਕੁਝ ਨਹੀਂ ਮਿਲਿਆ"},"common_off":{"hi":"बंद","en":"Off","pa":"ਬੰਦ"},"common_ok":{"hi":"ठीक है","en":"OK","pa":"ਠੀਕ ਹੈ"},"common_open":{"hi":"खोलें","en":"Open","pa":"ਖੋਲ੍ਹੋ"},"common_play":{"hi":"सुनें","en":"Play","pa":"ਸੁਣੋ"},"common_playing_need_internet":{"hi":"सुननेके लिए इंटरनेट चाहिए।","en":"Playing needs the internet.","pa":"ਸੁਣਨ ਲਈ ਇੰਟਰਨੈੱਟ ਚਾਹੀਦਾ ਹੈ।"},"common_recently_opened":{"hi":"हालमें खोले","en":"Recently opened","pa":"ਹਾਲ ਹੀ ਵਿੱਚ ਖੋਲ੍ਹੇ"},"common_recording":{"hi":"रिकॉर्डिंग","en":"Recording","pa":"ਰਿਕਾਰਡਿੰਗ"},"common_save":{"hi":"सेव करें","en":"Save","pa":"ਸੇਵ ਕਰੋ"},"common_share":{"hi":"साझा करें","en":"Share","pa":"ਸਾਂਝਾ ਕਰੋ"},"common_verse_suffix":{"hi":" पद","en":" verses","pa":" ਪਦ"},"common_verse_type_chaupai":{"hi":"चौपाई","en":"Chaupai","pa":"ਚੌਪਈ"},"common_verse_type_chhand":{"hi":"छंद","en":"Chhand","pa":"ਛੰਦ"},"common_verse_type_doha":{"hi":"दोहा","en":"Doha","pa":"ਦੋਹਾ"},"common_verse_type_shloka":{"hi":"श्लोक","en":"Shloka","pa":"ਸ਼ਲੋਕ"},"common_verse_type_soratha":{"hi":"सोरठा","en":"Soratha","pa":"ਸੋਰਠਾ"},"common_work_count":{"hi":"{n} ग्रन्थ","en":"{n} works","pa":"{n} ਰਚਨਾਵਾਂ"},"common_work_count_one":{"hi":"{n} ग्रन्थ","en":"{n} work","pa":"{n} ਰਚਨਾ"},"common_write_note":{"hi":"टिप्पणी लिखें","en":"Write a note","pa":"ਟਿੱਪਣੀ ਲਿਖੋ"},"common_yes_remove":{"hi":"हाँ, हटाएँ","en":"Yes, remove","pa":"ਹਾਂ, ਹਟਾਓ"},"contact_address":{"hi":"आपके अपने मेल ऐपसे जाता है। हमारा पता: ","en":"Sent from your own mail app. Our address: ","pa":"ਇਹ ਤੁਹਾਡੀ ਆਪਣੀ ਮੇਲ ਐਪ ਤੋਂ ਜਾਂਦਾ ਹੈ। ਸਾਡਾ ਪਤਾ: "},"contact_already_open":{"hi":"ईमेल खुल चुका है — मेल ऐप देखें","en":"Already opened — check your mail app","pa":"ਈਮੇਲ ਖੁੱਲ੍ਹ ਚੁੱਕੀ ਹੈ — ਆਪਣੀ ਮੇਲ ਐਪ ਦੇਖੋ"},"contact_mail_message":{"hi":"संदेश","en":"Message","pa":"ਸੁਨੇਹਾ"},"contact_mail_problem":{"hi":"समस्या","en":"Problem","pa":"ਸਮੱਸਿਆ"},"contact_mail_problem_ask":{"hi":"क्या हुआ, और क्या होना चाहिये था?","en":"What happened, and what did you expect?","pa":"ਕੀ ਹੋਇਆ, ਅਤੇ ਕੀ ਹੋਣਾ ਚਾਹੀਦਾ ਸੀ?"},"contact_mail_suggestion":{"hi":"सुझाव","en":"Suggestion","pa":"ਸੁਝਾਅ"},"contact_mail_suggestion_ask":{"hi":"आपका सुझाव:","en":"Your suggestion:","pa":"ਤੁਹਾਡਾ ਸੁਝਾਅ:"},"contact_mail_where":{"hi":"कहाँ (कृपया रहने दें)","en":"Where (please keep)","pa":"ਕਿੱਥੇ (ਕਿਰਪਾ ਕਰਕੇ ਇਸਨੂੰ ਨਾ ਹਟਾਓ)"},"contact_message":{"hi":"हमें लिखें","en":"Write to us","pa":"ਸਾਨੂੰ ਲਿਖੋ"},"contact_message_hint":{"hi":"कोई और बात","en":"Anything else","pa":"ਕੋਈ ਹੋਰ ਗੱਲ"},"contact_problem":{"hi":"समस्या बताएँ","en":"Report a problem","pa":"ਸਮੱਸਿਆ ਦੱਸੋ"},"contact_problem_hint":{"hi":"कुछ ठीक नहीं चल रहा","en":"Something is not working","pa":"ਕੁਝ ਠੀਕ ਨਹੀਂ ਚੱਲ ਰਿਹਾ"},"contact_suggestion":{"hi":"सुझाव दें","en":"Share a suggestion","pa":"ਸੁਝਾਅ ਦਿਓ"},"contact_suggestion_hint":{"hi":"ऐपको और अच्छा बनानेका विचार","en":"An idea to make the app better","pa":"ਐਪ ਨੂੰ ਹੋਰ ਵਧੀਆ ਬਣਾਉਣ ਲਈ ਕੋਈ ਵਿਚਾਰ"},"contact_title":{"hi":"संपर्क करें","en":"Contact us","pa":"ਸਾਡੇ ਨਾਲ ਸੰਪਰਕ ਕਰੋ"},"downloads_busy":{"hi":"डाउनलोड हो रही है","en":"downloading","pa":"ਡਾਊਨਲੋਡ ਹੋ ਰਿਹਾ ਹੈ"},"downloads_empty":{"hi":"कोई ग्रन्थ खोलें; वह यहाँ दिखेगा।","en":"Open a work and it shows here.","pa":"ਕੋਈ ਰਚਨਾ ਖੋਲ੍ਹੋ; ਉਹ ਇੱਥੇ ਦਿਖੇਗੀ।"},"downloads_failed":{"hi":"डाउनलोड पूरा नहीं हुआ। इंटरनेट जाँचकर फिर कोशिश करें।","en":"The download did not finish. Check the internet and try again.","pa":"ਡਾਊਨਲੋਡ ਪੂਰਾ ਨਹੀਂ ਹੋਇਆ। ਇੰਟਰਨੈੱਟ ਦੇਖ ਕੇ ਫਿਰ ਕੋਸ਼ਿਸ਼ ਕਰੋ।"},"downloads_get":{"hi":"डाउनलोड","en":"Download","pa":"ਡਾਊਨਲੋਡ ਕਰੋ"},"downloads_kept_mark":{"hi":"डाउनलोड हो गया","en":"Downloaded","pa":"ਡਾਊਨਲੋਡ ਹੋ ਗਿਆ"},"downloads_kept_title":{"hi":"इस डिवाइसपर","en":"On this device","pa":"ਇਸ ਡਿਵਾਈਸ ’ਤੇ"},"downloads_offline_note":{"hi":"डाउनलोड किये ग्रन्थ बिना इंटरनेटके पढ़े जाते हैं।","en":"Downloaded works read without the internet.","pa":"ਡਾਊਨਲੋਡ ਕੀਤੀਆਂ ਰਚਨਾਵਾਂ ਇੰਟਰਨੈੱਟ ਤੋਂ ਬਿਨਾਂ ਵੀ ਪੜ੍ਹੀਆਂ ਜਾਂਦੀਆਂ ਹਨ।"},"downloads_remove":{"hi":"हटाएँ: ","en":"Remove: ","pa":"ਹਟਾਓ: "},"downloads_remove_question":{"hi":"यह ग्रन्थ इस डिवाइससे हटेगा; इंटरनेटसे फिर खुलेगा।","en":"This work will be removed from this device; it still opens with the internet.","pa":"ਇਹ ਰਚਨਾ ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਹਟ ਜਾਵੇਗੀ; ਇੰਟਰਨੈੱਟ ਨਾਲ ਫਿਰ ਵੀ ਖੁੱਲ੍ਹੇਗੀ।"},"downloads_size":{"hi":"लगभग {n} MB","en":"about {n} MB","pa":"ਲਗਭਗ {n} MB"},"downloads_title":{"hi":"डाउनलोड","en":"Downloads","pa":"ਡਾਊਨਲੋਡ"},"group_path_code_needed":{"hi":"6 अंकोंका कोड डालें","en":"Enter the 6-digit code","pa":"6 ਅੰਕਾਂ ਦਾ ਕੋਡ ਭਰੋ"},"group_path_following_audio_here":{"hi":"ऑडियो इस डिवाइसपर भी चलता है।","en":"Audio plays on this device too.","pa":"ਆਡੀਓ ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਵੀ ਚੱਲਦੀ ਹੈ।"},"group_path_following_audio_leader":{"hi":"ऑडियो लीडरके डिवाइसपर चल रहा है","en":"Audio is playing on the leader's device","pa":"ਆਡੀਓ ਲੀਡਰ ਦੇ ਡਿਵਾਈਸ ’ਤੇ ਚੱਲ ਰਹੀ ਹੈ"},"group_path_following_audio_leader_note":{"hi":"ऑडियो केवल लीडरके डिवाइसपर चलता है।","en":"Audio plays only on the leader's device.","pa":"ਆਡੀਓ ਸਿਰਫ਼ ਲੀਡਰ ਦੇ ਡਿਵਾਈਸ ’ਤੇ ਚੱਲਦੀ ਹੈ।"},"group_path_following_audio_leader_only":{"hi":"इस सामूहिक पाठमें ऑडियो केवल लीडरके डिवाइसपर चलता है","en":"In this group paath, only the leader's device plays audio","pa":"ਇਸ ਸਾਂਝੇ ਪਾਠ ਵਿੱਚ ਆਡੀਓ ਸਿਰਫ਼ ਲੀਡਰ ਦੇ ਡਿਵਾਈਸ ’ਤੇ ਚੱਲਦੀ ਹੈ"},"group_path_following_code_deleted":{"hi":"लीडरने यह सामूहिक पाठ समाप्त कर दिया","en":"The leader has ended this group paath","pa":"ਲੀਡਰ ਨੇ ਇਹ ਸਾਂਝਾ ਪਾਠ ਖ਼ਤਮ ਕਰ ਦਿੱਤਾ ਹੈ"},"group_path_following_ended":{"hi":"आजका सामूहिक पाठ समाप्त हुआ। अगली बार भी यही कोड चलेगा।","en":"Today's group paath has ended. The same code works next time.","pa":"ਅੱਜ ਦਾ ਸਾਂਝਾ ਪਾਠ ਖ਼ਤਮ ਹੋ ਗਿਆ। ਅਗਲੀ ਵਾਰ ਵੀ ਇਹੀ ਕੋਡ ਚੱਲੇਗਾ।"},"group_path_following_join_again":{"hi":"फिर जुड़ें","en":"Join again","pa":"ਫਿਰ ਜੁੜੋ"},"group_path_following_leader_away":{"hi":"लीडरके डिवाइसके फिर जुड़नेकी प्रतीक्षा","en":"Waiting for the leader's device to reconnect","pa":"ਲੀਡਰ ਦੇ ਡਿਵਾਈਸ ਦੇ ਫਿਰ ਜੁੜਨ ਦੀ ਉਡੀਕ ਹੈ"},"group_path_following_leave":{"hi":"पाठ छोड़ें","en":"Leave","pa":"ਪਾਠ ਛੱਡੋ"},"group_path_following_left":{"hi":"सामूहिक पाठ छोड़ा","en":"Left the group paath","pa":"ਸਾਂਝਾ ਪਾਠ ਛੱਡ ਦਿੱਤਾ"},"group_path_following_on":{"hi":"साथ चल रहे हैं","en":"Following","pa":"ਨਾਲ ਚੱਲ ਰਹੇ ਹੋ"},"group_path_following_paused":{"hi":"रुका हुआ","en":"Paused","pa":"ਰੁਕਿਆ ਹੋਇਆ"},"group_path_following_playing_here":{"hi":" · यहाँ चल रहा है","en":" · Playing here","pa":" · ਇੱਥੇ ਚੱਲ ਰਿਹਾ ਹੈ"},"group_path_following_waiting":{"hi":"लीडरके शुरू करनेकी प्रतीक्षा","en":"Waiting for the leader to start","pa":"ਲੀਡਰ ਦੇ ਸ਼ੁਰੂ ਕਰਨ ਦੀ ਉਡੀਕ ਹੈ"},"group_path_following_with_audio":{"hi":"ऑडियोके साथ चलें","en":"Follow with audio","pa":"ਆਡੀਓ ਸਮੇਤ ਨਾਲ ਚੱਲੋ"},"group_path_following_without_audio":{"hi":"बिना ऑडियो साथ चलें","en":"Follow without audio","pa":"ਆਡੀਓ ਤੋਂ ਬਿਨਾਂ ਨਾਲ ਚੱਲੋ"},"group_path_idle_end":{"hi":"एक घंटे कुछ न चलनेसे सामूहिक पाठ समाप्त हुआ","en":"Group paath ended after an hour with nothing playing","pa":"ਇੱਕ ਘੰਟਾ ਕੁਝ ਨਾ ਚੱਲਣ ਕਰਕੇ ਸਾਂਝਾ ਪਾਠ ਖ਼ਤਮ ਹੋ ਗਿਆ"},"group_path_join_audio_hint":{"hi":"यदि आप लीडरके साथ एक ही कमरेमें हैं, तो “बिना ऑडियो साथ चलें” चुनें।","en":"If you are in the same room as the leader, choose Follow without audio.","pa":"ਜੇ ਤੁਸੀਂ ਲੀਡਰ ਵਾਲੇ ਕਮਰੇ ਵਿੱਚ ਹੀ ਹੋ, ਤਾਂ “ਆਡੀਓ ਤੋਂ ਬਿਨਾਂ ਨਾਲ ਚੱਲੋ” ਚੁਣੋ।"},"group_path_join_audio_question":{"hi":"इस डिवाइसपर भी ऑडियो चलाएँ?","en":"Play audio on this device too?","pa":"ਕੀ ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਵੀ ਆਡੀਓ ਚਲਾਉਣੀ ਹੈ?"},"group_path_join_button":{"hi":"जुड़ें","en":"Join","pa":"ਜੁੜੋ"},"group_path_join_checking":{"hi":"जाँच रहे हैं…","en":"Checking…","pa":"ਦੇਖ ਰਹੇ ਹਾਂ…"},"group_path_join_code_label":{"hi":"लीडरका 6 अंकोंका कोड","en":"The leader's 6-digit code","pa":"ਲੀਡਰ ਦਾ 6 ਅੰਕਾਂ ਦਾ ਕੋਡ"},"group_path_join_failed":{"hi":"जुड़ नहीं सके। इंटरनेट जाँचकर फिर कोशिश करें।","en":"Could not connect. Check the internet and try again.","pa":"ਜੁੜ ਨਹੀਂ ਸਕੇ। ਇੰਟਰਨੈੱਟ ਦੇਖ ਕੇ ਫਿਰ ਕੋਸ਼ਿਸ਼ ਕਰੋ।"},"group_path_join_hint":{"hi":"कोई और जो सामूहिक पाठ चला रहा है, उससे जुड़ें।","en":"Join the paath someone is leading.","pa":"ਕਿਸੇ ਹੋਰ ਦੇ ਚਲਾਏ ਪਾਠ ਨਾਲ ਜੁੜੋ।"},"group_path_join_joining":{"hi":"सामूहिक पाठसे जुड़ रहे हैं","en":"Joining the group paath","pa":"ਸਾਂਝੇ ਪਾਠ ਨਾਲ ਜੁੜ ਰਹੇ ਹਾਂ"},"group_path_join_lead":{"hi":"इस डिवाइससे सामूहिक पाठ चलाएँ","en":"Lead a group paath from this device","pa":"ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਸਾਂਝਾ ਪਾਠ ਚਲਾਓ"},"group_path_join_or":{"hi":"या","en":"or","pa":"ਜਾਂ"},"group_path_join_own_code":{"hi":"यह आपका अपना कोड है। इसे चलानेके लिए नीचे “इस डिवाइससे सामूहिक पाठ चलाएँ” चुनें।","en":"This is your own code. To use it, choose Lead a group paath from this device below.","pa":"ਇਹ ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਹੈ। ਇਸਨੂੰ ਵਰਤਣ ਲਈ ਹੇਠਾਂ “ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਸਾਂਝਾ ਪਾਠ ਚਲਾਓ” ਚੁਣੋ।"},"group_path_join_own_code_link":{"hi":"यह आपका अपना कोड है। इसे चलानेके लिए ☰ › सामूहिक पाठमें “इस डिवाइससे सामूहिक पाठ चलाएँ” चुनें।","en":"This is your own code. To use it, choose Lead a group paath from this device in ☰ › Group paath.","pa":"ਇਹ ਤੁਹਾਡਾ ਆਪਣਾ ਕੋਡ ਹੈ। ਇਸਨੂੰ ਵਰਤਣ ਲਈ ☰ › ਸਾਂਝਾ ਪਾਠ ਵਿੱਚ “ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਸਾਂਝਾ ਪਾਠ ਚਲਾਓ” ਚੁਣੋ।"},"group_path_lead_choose_code":{"hi":"अपना कोड चुनें","en":"Choose your own code","pa":"ਆਪਣਾ ਕੋਡ ਚੁਣੋ"},"group_path_lead_code_deleted":{"hi":"कोड हटाया गया","en":"Code deleted","pa":"ਕੋਡ ਹਟਾ ਦਿੱਤਾ"},"group_path_lead_code_expired":{"hi":"आपका पिछला कोड समाप्त हो गया था। नया कोड: ","en":"Your previous code had expired. New code: ","pa":"ਤੁਹਾਡੇ ਪਿਛਲੇ ਕੋਡ ਦੀ ਮਿਆਦ ਪੁੱਗ ਗਈ ਸੀ। ਨਵਾਂ ਕੋਡ: "},"group_path_lead_code_kept":{"hi":"कोड {code} अगले सामूहिक पाठके लिए रहेगा · ","en":"Code {code} is kept for the next group paath · ","pa":"ਕੋਡ {code} ਅਗਲੇ ਸਾਂਝੇ ਪਾਠ ਲਈ ਰਹੇਗਾ · "},"group_path_lead_code_taken":{"hi":"यह कोड उपयोगमें है। दूसरा कोड चुनें।","en":"This code is in use. Choose another.","pa":"ਇਹ ਕੋਡ ਕੋਈ ਹੋਰ ਵਰਤ ਰਿਹਾ ਹੈ। ਦੂਜਾ ਕੋਡ ਚੁਣੋ।"},"group_path_lead_delete_code":{"hi":"कोड हटाएँ","en":"Delete code","pa":"ਕੋਡ ਹਟਾਓ"},"group_path_lead_delete_code_question":{"hi":"कोड {code} हटाएँ? इसका लिंक और QR कोड काम करना बंद कर देंगे।","en":"Delete code {code}? Its link and QR code will stop working.","pa":"ਕੀ ਕੋਡ {code} ਹਟਾਉਣਾ ਹੈ? ਇਸਦਾ ਲਿੰਕ ਅਤੇ QR ਕੋਡ ਕੰਮ ਕਰਨਾ ਬੰਦ ਕਰ ਦੇਣਗੇ।"},"group_path_lead_device_count":{"hi":"{n} डिवाइस साथ हैं","en":"{n} devices following","pa":"{n} ਡਿਵਾਈਸ ਨਾਲ ਚੱਲ ਰਹੇ ਹਨ"},"group_path_lead_device_count_one":{"hi":"{n} डिवाइस साथ हैं","en":"{n} device following","pa":"{n} ਡਿਵਾਈਸ ਨਾਲ ਚੱਲ ਰਿਹਾ ਹੈ"},"group_path_lead_disconnect":{"hi":"साथ चलनेवालोंको अलग करें","en":"Disconnect followers","pa":"ਨਾਲ ਚੱਲਣ ਵਾਲਿਆਂ ਨੂੰ ਵੱਖ ਕਰੋ"},"group_path_lead_disconnected":{"hi":"साथ चलनेवाले अलग किए गए","en":"Followers disconnected","pa":"ਨਾਲ ਚੱਲਣ ਵਾਲੇ ਵੱਖ ਕਰ ਦਿੱਤੇ"},"group_path_lead_end":{"hi":"सामूहिक पाठ समाप्त करें","en":"End group paath","pa":"ਸਾਂਝਾ ਪਾਠ ਖ਼ਤਮ ਕਰੋ"},"group_path_lead_ended":{"hi":"सामूहिक पाठ समाप्त हुआ","en":"Group paath ended","pa":"ਸਾਂਝਾ ਪਾਠ ਖ਼ਤਮ ਹੋਇਆ"},"group_path_lead_follower_audio":{"hi":"साथ चलनेवाले डिवाइस भी ऑडियो चला सकें","en":"Followers can also play audio","pa":"ਨਾਲ ਚੱਲਣ ਵਾਲੇ ਵੀ ਆਡੀਓ ਚਲਾ ਸਕਣ"},"group_path_lead_hint":{"hi":"बाकी लोग नीचे दिए QR कोड या कोडसे जुड़ें।","en":"Others join with the QR code or code below.","pa":"ਬਾਕੀ ਲੋਕ ਹੇਠਾਂ ਦਿੱਤੇ QR ਕੋਡ ਜਾਂ ਕੋਡ ਨਾਲ ਜੁੜਦੇ ਹਨ।"},"group_path_lead_nobody":{"hi":"अभी कोई नहीं जुड़ा","en":"No one has joined yet","pa":"ਅਜੇ ਕੋਈ ਨਹੀਂ ਜੁੜਿਆ"},"group_path_lead_own_code":{"hi":"अपना 6 अंकोंका कोड","en":"Your own 6-digit code","pa":"ਤੁਹਾਡਾ ਆਪਣਾ 6 ਅੰਕਾਂ ਦਾ ਕੋਡ"},"group_path_lead_qr":{"hi":"जुड़नेका QR कोड","en":"QR code to join","pa":"ਜੁੜਨ ਲਈ QR ਕੋਡ"},"group_path_lead_share":{"hi":"लिंक भेजें","en":"Share the link","pa":"ਲਿੰਕ ਸਾਂਝਾ ਕਰੋ"},"group_path_lead_share_text":{"hi":"सामूहिक पाठसे जुड़ें: ","en":"Join the group paath: ","pa":"ਸਾਂਝੇ ਪਾਠ ਨਾਲ ਜੁੜੋ: "},"group_path_lead_use_code":{"hi":"यह कोड लें","en":"Use this code","pa":"ਇਹ ਕੋਡ ਵਰਤੋ"},"group_path_title":{"hi":"सामूहिक पाठ","en":"Group paath","pa":"ਸਾਂਝਾ ਪਾਠ"},"header_language_english":{"hi":"En","en":"En","pa":"En"},"header_language_hindi":{"hi":"हिं","en":"हिं","pa":"हिं"},"header_language_punjabi":{"hi":"ਪੰ","en":"ਪੰ","pa":"ਪੰ"},"header_letter_larger":{"hi":"बड़ा अक्षर","en":"Larger letters","pa":"ਵੱਡੇ ਅੱਖਰ"},"header_letter_size":{"hi":"अक्षरका आकार","en":"Letter size","pa":"ਅੱਖਰਾਂ ਦਾ ਆਕਾਰ"},"header_letter_smaller":{"hi":"छोटा अक्षर","en":"Smaller letters","pa":"ਛੋਟੇ ਅੱਖਰ"},"header_menu":{"hi":"मेनू","en":"Menu","pa":"ਮੀਨੂ"},"header_search":{"hi":"खोजें","en":"Search","pa":"ਖੋਜੋ"},"header_word":{"hi":"शब्द","en":"शब्द","pa":"ਸ਼ਬਦ"},"library_all":{"hi":"सभी ","en":"All ","pa":"ਸਾਰੇ "},"library_shelf_button":{"hi":"शेल्फ़ दिखाएँ या छिपाएँ","en":"Show or hide shelves","pa":"ਸ਼ੈਲਫ਼ ਦਿਖਾਓ ਜਾਂ ਲੁਕਾਓ"},"library_shelf_choice_hint":{"hi":"पुस्तकालयमें कौन-से शेल्फ़ दिखें, चुनें।","en":"Choose the shelves the library shows.","pa":"ਚੁਣੋ ਕਿ ਲਾਇਬ੍ਰੇਰੀ ਵਿੱਚ ਕਿਹੜੇ ਸ਼ੈਲਫ਼ ਦਿਖਣ।"},"library_shelf_choice_last":{"hi":"कम-से-कम एक शेल्फ़ दिखेगा","en":"At least one shelf stays shown","pa":"ਘੱਟੋ-ਘੱਟ ਇੱਕ ਸ਼ੈਲਫ਼ ਦਿਖਦਾ ਰਹੇਗਾ"},"library_shelf_choice_show_all":{"hi":"सभी दिखाएँ","en":"Show all","pa":"ਸਾਰੇ ਦਿਖਾਓ"},"library_shelf_choice_title":{"hi":"शेल्फ़","en":"Shelves","pa":"ਸ਼ੈਲਫ਼"},"library_title":{"hi":"पुस्तकालय","en":"Library","pa":"ਲਾਇਬ੍ਰੇਰੀ"},"library_work_open_failed":{"hi":"यह ग्रन्थ नहीं खुल सका","en":"Could not open this work","pa":"ਇਹ ਰਚਨਾ ਨਹੀਂ ਖੁੱਲ੍ਹ ਸਕੀ"},"library_work_row_about":{"hi":"इस ग्रन्थके बारेमें","en":"About this work","pa":"ਇਸ ਰਚਨਾ ਬਾਰੇ"},"link_app_bar":{"hi":"ऐप में पढ़ें और सुनें","en":"Read and play in the app","pa":"ਐਪ ਵਿੱਚ ਪੜ੍ਹੋ ਅਤੇ ਸੁਣੋ"},"link_app_bar_close":{"hi":"बंद करें","en":"Close","pa":"ਬੰਦ ਕਰੋ"},"link_app_bar_get":{"hi":"ऐप लें","en":"Get the app","pa":"ਐਪ ਲਓ"},"menu_dark_theme":{"hi":"गहरा रंग","en":"Dark theme","pa":"ਗੂੜ੍ਹਾ ਰੰਗ"},"menu_group_path_leading":{"hi":"चला रहे हैं · ","en":"Leading · ","pa":"ਚਲਾ ਰਹੇ ਹੋ · "},"menu_share_app":{"hi":"ऐप साझा करें","en":"Share the app","pa":"ਐਪ ਸਾਂਝੀ ਕਰੋ"},"menu_share_app_text":{"hi":"शास्त्र — पढ़ें, अर्थ समझें और पाठ सुनें। निःशुल्क, बिना विज्ञापन।","en":"Scriptures — read, understand and play the recordings. Free, no ads.","pa":"ਧਰਮ ਗ੍ਰੰਥ — ਪੜ੍ਹੋ, ਸਮਝੋ ਅਤੇ ਸੁਣੋ। ਮੁਫ਼ਤ, ਇਸ਼ਤਿਹਾਰਾਂ ਤੋਂ ਬਿਨਾਂ।"},"menu_tour":{"hi":"परिचय लें","en":"Take the tour","pa":"ਐਪ ਨਾਲ ਜਾਣ-ਪਛਾਣ"},"offline_load_failed":{"hi":"डेटा नहीं खुल सका। इंटरनेट जाँचकर फिर कोशिश करें।","en":"Could not load the data. Check the internet and try again.","pa":"ਡਾਟਾ ਨਹੀਂ ਖੁੱਲ੍ਹ ਸਕਿਆ। ਇੰਟਰਨੈੱਟ ਦੇਖ ਕੇ ਫਿਰ ਕੋਸ਼ਿਸ਼ ਕਰੋ।"},"offline_work_not_kept":{"hi":"इंटरनेट नहीं है — यह ग्रन्थ इस डिवाइसपर पहले खोला नहीं गया","en":"No internet — this work has not been opened on this device yet","pa":"ਇੰਟਰਨੈੱਟ ਨਹੀਂ ਹੈ — ਇਹ ਰਚਨਾ ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਪਹਿਲਾਂ ਨਹੀਂ ਖੋਲ੍ਹੀ ਗਈ"},"parayan_vidhi_aarti":{"hi":"आरती","en":"Aarti","pa":"ਆਰਤੀ"},"parayan_vidhi_title":{"hi":"पारायण-विधि","en":"Parayan vidhi","pa":"ਪਾਰਾਇਣ ਵਿਧੀ"},"parayan_vidhi_vidhi":{"hi":"विधि","en":"Vidhi","pa":"ਵਿਧੀ"},"parayan_vidhi_visarjan":{"hi":"विसर्जन","en":"Visarjan","pa":"ਵਿਸਰਜਨ"},"player_finished":{"hi":"पूर्ण","en":"Complete","pa":"ਪੂਰਾ ਹੋਇਆ"},"player_go_to_verse":{"hi":"चल रहे पदपर जाएँ","en":"Go to the verse playing","pa":"ਚੱਲ ਰਹੇ ਪਦ ’ਤੇ ਜਾਓ"},"player_group_path":{"hi":"सामूहिक पाठ · ","en":"Group paath · ","pa":"ਸਾਂਝਾ ਪਾਠ · "},"player_group_path_go_to_verse":{"hi":" · पदपर जाएँ ›","en":" · Go to verse ›","pa":" · ਪਦ ’ਤੇ ਜਾਓ ›"},"player_next_verse":{"hi":"अगला पद","en":"Next verse","pa":"ਅਗਲਾ ਪਦ"},"player_part_skipped":{"hi":"अगले भागकी रिकॉर्डिंग नहीं — उसके बादका चल रहा है","en":"Next part has no recording — playing the one after","pa":"ਅਗਲੇ ਭਾਗ ਦੀ ਰਿਕਾਰਡਿੰਗ ਨਹੀਂ ਹੈ — ਉਸ ਤੋਂ ਬਾਅਦ ਵਾਲਾ ਚੱਲ ਰਿਹਾ ਹੈ"},"player_play_on":{"hi":"आगे सुनें ▶","en":"Play on ▶","pa":"ਅੱਗੇ ਸੁਣੋ ▶"},"player_play_pause":{"hi":"सुनें या रोकें","en":"Play or pause","pa":"ਸੁਣੋ ਜਾਂ ਰੋਕੋ"},"player_previous_verse":{"hi":"पिछला पद","en":"Previous verse","pa":"ਪਿਛਲਾ ਪਦ"},"player_queue_added":{"hi":"{name} कतारमें जुड़ा · आगे {n}","en":"{name} added to queue · {n} up next","pa":"{name} ਨੂੰ ਕਤਾਰ ਵਿੱਚ ਜੋੜਿਆ · ਅੱਗੇ {n}"},"player_queue_next":{"hi":"आगे: ","en":"Next: ","pa":"ਅੱਗੇ: "},"player_recitation_complete":{"hi":"पाठ पूर्ण","en":"Recitation complete","pa":"ਪਾਠ ਪੂਰਾ ਹੋਇਆ"},"player_repeat":{"hi":"दोहराव","en":"Repeat","pa":"ਦੁਹਰਾਓ"},"player_repeat_off":{"hi":"दोहराव बंद","en":"Repeat off","pa":"ਦੁਹਰਾਉਣਾ ਬੰਦ"},"player_repeat_on":{"hi":"दोहराव चालू","en":"Repeat on","pa":"ਦੁਹਰਾਉਣਾ ਚਾਲੂ"},"player_speed_button":{"hi":"गति","en":"Speed","pa":"ਰਫ਼ਤਾਰ"},"player_speed_faster":{"hi":"तेज़","en":"Faster","pa":"ਤੇਜ਼"},"player_speed_fastest":{"hi":"सबसे तेज़","en":"Fastest","pa":"ਸਭ ਤੋਂ ਤੇਜ਼"},"player_speed_normal":{"hi":"सामान्य","en":"Normal","pa":"ਆਮ"},"player_speed_note":{"hi":"ऐप खोलनेपर फिर 1×।","en":"Back to 1× when the app opens.","pa":"ਐਪ ਦੁਬਾਰਾ ਖੋਲ੍ਹਣ ’ਤੇ ਫਿਰ 1×।"},"player_speed_slower":{"hi":"धीमी","en":"Slower","pa":"ਹੌਲੀ"},"player_speed_title":{"hi":"चलानेकी गति","en":"Playing speed","pa":"ਚੱਲਣ ਦੀ ਰਫ਼ਤਾਰ"},"player_stop":{"hi":"रोकें","en":"Stop","pa":"ਬੰਦ ਕਰੋ"},"player_youtube_gone":{"hi":"यह रिकॉर्डिंग YouTube पर अब नहीं मिलती।","en":"This recording is no longer on YouTube.","pa":"ਇਹ ਰਿਕਾਰਡਿੰਗ ਹੁਣ YouTube ’ਤੇ ਨਹੀਂ ਹੈ।"},"player_youtube_open":{"hi":"YouTube पर इसी पदसे सुनें ↗","en":"Play on YouTube from this verse ↗","pa":"YouTube ’ਤੇ ਇਸੇ ਪਦ ਤੋਂ ਸੁਣੋ ↗"},"player_youtube_refused":{"hi":"यह रिकॉर्डिंग YouTube के बाहर नहीं चलती।","en":"This recording plays only on YouTube.","pa":"ਇਹ ਰਿਕਾਰਡਿੰਗ ਸਿਰਫ਼ YouTube ’ਤੇ ਚੱਲਦੀ ਹੈ।"},"player_youtube_slow":{"hi":"YouTube शुरू होनेमें समय ले रहा है…","en":"YouTube is taking a while to start…","pa":"YouTube ਨੂੰ ਸ਼ੁਰੂ ਹੋਣ ਵਿੱਚ ਸਮਾਂ ਲੱਗ ਰਿਹਾ ਹੈ…"},"reader_back_to":{"hi":"{name} पर लौटें","en":"Back to {name}","pa":"{name} ’ਤੇ ਵਾਪਸ ਜਾਓ"},"reader_correction_note":{"hi":"आपका सुधार आपकी फ़ाइलमें रहता है और कभी भी हटाया जा सकता है।","en":"Your correction is kept in your file and can be removed any time.","pa":"ਤੁਹਾਡੀ ਸੋਧ ਤੁਹਾਡੀ ਫ਼ਾਈਲ ਵਿੱਚ ਰਹਿੰਦੀ ਹੈ ਅਤੇ ਕਦੇ ਵੀ ਹਟਾਈ ਜਾ ਸਕਦੀ ਹੈ।"},"reader_correction_saved":{"hi":"सुधार सेव हुआ","en":"Correction saved","pa":"ਸੋਧ ਸੇਵ ਹੋ ਗਈ"},"reader_correction_title":{"hi":"सुधार करें","en":"Correct","pa":"ਸੋਧ ਕਰੋ"},"reader_go_to":{"hi":"{name} पर जाएँ","en":"Go to {name}","pa":"{name} ’ਤੇ ਜਾਓ"},"reader_note_delete":{"hi":"हटाएँ","en":"Delete","pa":"ਹਟਾਓ"},"reader_note_edit_title":{"hi":"टिप्पणी बदलें","en":"Edit note","pa":"ਟਿੱਪਣੀ ਬਦਲੋ"},"reader_note_placeholder":{"hi":"आपके विचार, या इस पदकी कथा…","en":"Your thoughts, or the story behind this verse…","pa":"ਤੁਹਾਡੇ ਵਿਚਾਰ, ਜਾਂ ਇਸ ਪਦ ਦੀ ਕਹਾਣੀ…"},"reader_note_saved":{"hi":"टिप्पणी सेव हुई","en":"Note saved","pa":"ਟਿੱਪਣੀ ਸੇਵ ਹੋ ਗਈ"},"reader_recitation_mode":{"hi":"पाठ मोड","en":"Recitation mode","pa":"ਪਾਠ ਮੋਡ"},"reader_recitation_off":{"hi":"अर्थ फिर दिखेंगे","en":"Meanings shown again","pa":"ਅਰਥ ਫਿਰ ਦਿਖਣਗੇ"},"reader_recitation_on":{"hi":"पाठ मोड: केवल पद","en":"Recitation mode: verses only","pa":"ਪਾਠ ਮੋਡ: ਸਿਰਫ਼ ਪਦ"},"reader_section_ang_hint":{"hi":"अंग, संख्या या कोई पंक्ति","en":"Ang, number or a line","pa":"ਅੰਗ, ਨੰਬਰ ਜਾਂ ਕੋਈ ਤੁਕ"},"reader_section_find":{"hi":"इसमें खोजें","en":"Find in this part","pa":"ਇਸ ਭਾਗ ਵਿੱਚ ਖੋਜੋ"},"reader_section_hint":{"hi":"संख्या या कोई पंक्ति","en":"A number or a line","pa":"ਨੰਬਰ ਜਾਂ ਕੋਈ ਤੁਕ"},"reader_verse_bookmark":{"hi":"बुकमार्क","en":"Bookmark","pa":"ਬੁੱਕਮਾਰਕ"},"reader_verse_bookmark_added":{"hi":"बुकमार्क जोड़ा","en":"Bookmarked","pa":"ਬੁੱਕਮਾਰਕ ਲਾਇਆ"},"reader_verse_edited":{"hi":"संशोधित","en":"edited","pa":"ਸੋਧਿਆ ਹੋਇਆ"},"reader_verse_menu_copy":{"hi":"पद और अर्थ कॉपी करें","en":"Copy verse and meaning","pa":"ਪਦ ਅਤੇ ਅਰਥ ਕਾਪੀ ਕਰੋ"},"reader_verse_menu_improve":{"hi":"पद या अर्थ सुधारें","en":"Improve verse or meaning","pa":"ਪਦ ਜਾਂ ਅਰਥ ਸੋਧੋ"},"reader_verse_menu_open":{"hi":"पदका मेनू","en":"Verse menu","pa":"ਪਦ ਦਾ ਮੀਨੂ"},"reader_verse_menu_play":{"hi":"यहाँसे सुनें","en":"Play from here","pa":"ਇੱਥੋਂ ਸੁਣੋ"},"reader_verse_menu_remove_correction":{"hi":"मेरा सुधार हटाएँ","en":"Remove my correction","pa":"ਮੇਰੀ ਸੋਧ ਹਟਾਓ"},"reader_verse_menu_restored":{"hi":"पद लौटाया","en":"Verse restored","pa":"ਪਦ ਪਹਿਲਾਂ ਵਰਗਾ ਹੋ ਗਿਆ"},"reader_verse_menu_share":{"hi":"पद साझा करें","en":"Share verse","pa":"ਪਦ ਸਾਂਝਾ ਕਰੋ"},"reader_verse_note_edit":{"hi":"बदलें","en":"Edit","pa":"ਬਦਲੋ"},"reader_verse_type_chaupai_short":{"hi":"चौ॰","en":"Chau.","pa":"ਚੌ."},"reader_verse_type_chhand_short":{"hi":"छं॰","en":"Cha.","pa":"ਛੰ."},"reader_verse_type_doha_short":{"hi":"दो॰","en":"Do.","pa":"ਦੋ."},"reader_verse_type_shloka_short":{"hi":"श्लो॰","en":"Shl.","pa":"ਸ਼ਲੋ."},"reader_verse_type_soratha_short":{"hi":"सो॰","en":"So.","pa":"ਸੋ."},"reader_vishram_complete":{"hi":"✓ पूर्ण","en":"✓ Complete","pa":"✓ ਪੂਰਾ"},"reader_vishram_mark_complete":{"hi":"{unit} पूर्ण करें","en":"Mark {unit} complete","pa":"{unit} ਪੂਰਾ ਕਰੋ"},"reader_word_hint":{"hi":"किसी शब्दको दबाकर अर्थ देखें","en":"Tap any word for its meaning","pa":"ਅਰਥ ਦੇਖਣ ਲਈ ਕਿਸੇ ਵੀ ਸ਼ਬਦ ਨੂੰ ਦਬਾਓ"},"search_library_hint":{"hi":"ग्रन्थका नाम, रचयिता या शेल्फ़ लिखें।","en":"Type the name of a work, an author or a shelf.","pa":"ਰਚਨਾ, ਲਿਖਣ ਵਾਲੇ ਜਾਂ ਸ਼ੈਲਫ਼ ਦਾ ਨਾਂ ਲਿਖੋ।"},"search_library_placeholder":{"hi":"ग्रन्थ, रचयिता या शेल्फ़ खोजें","en":"Search works, authors or shelves","pa":"ਰਚਨਾ, ਲਿਖਣ ਵਾਲਾ ਜਾਂ ਸ਼ੈਲਫ਼ ਖੋਜੋ"},"search_library_whole":{"hi":"पूरा पुस्तकालय","en":"Whole library","pa":"ਪੂਰੀ ਲਾਇਬ੍ਰੇਰੀ"},"search_work_first_letter":{"hi":"पहले अक्षर","en":"First letters","pa":"ਪਹਿਲੇ ਅੱਖਰ"},"search_work_hint":{"hi":"कोई शब्द या पंक्ति लिखें।","en":"Type a word or a line.","pa":"ਕੋਈ ਸ਼ਬਦ ਜਾਂ ਤੁਕ ਲਿਖੋ।"},"search_work_loading":{"hi":"सभी भागोंके अर्थ खोजे जा रहे हैं…","en":"Searching the meanings of every part…","pa":"ਸਾਰੇ ਭਾਗਾਂ ਦੇ ਅਰਥ ਖੋਜੇ ਜਾ ਰਹੇ ਹਨ…"},"search_work_my_note":{"hi":"मेरी टिप्पणियाँ","en":"My notes","pa":"ਮੇਰੀਆਂ ਟਿੱਪਣੀਆਂ"},"search_work_near_suffix":{"hi":" और, थोड़े अलग वर्तनी में","en":" more, spelt a little differently","pa":" ਹੋਰ, ਥੋੜ੍ਹੇ ਵੱਖਰੇ ਸ਼ਬਦ-ਜੋੜਾਂ ਨਾਲ"},"search_work_note":{"hi":"टिप्पणी","en":"Note","pa":"ਟਿੱਪਣੀ"},"search_work_nothing_found":{"hi":"कुछ नहीं मिला। दूसरा रूप लिखकर देखें।","en":"Nothing found. Try another spelling.","pa":"ਕੁਝ ਨਹੀਂ ਮਿਲਿਆ। ਸ਼ਬਦ-ਜੋੜ ਬਦਲ ਕੇ ਦੇਖੋ।"},"search_work_placeholder":{"hi":"पद या अर्थ खोजें","en":"Search a verse or a meaning","pa":"ਪਦ ਜਾਂ ਅਰਥ ਖੋਜੋ"},"search_work_punjabi_meaning":{"hi":"पंजाबी अर्थ","en":"Punjabi meaning","pa":"ਪੰਜਾਬੀ ਅਰਥ"},"search_work_result_suffix":{"hi":" परिणाम","en":" results","pa":" ਨਤੀਜੇ"},"search_work_too_short":{"hi":"कम-से-कम दो अक्षर लिखें।","en":"Type at least two letters.","pa":"ਘੱਟੋ-ਘੱਟ ਦੋ ਅੱਖਰ ਲਿਖੋ।"},"search_work_verse":{"hi":"पद","en":"Verses","pa":"ਪਦ"},"search_work_whole":{"hi":"पूरा ग्रन्थ","en":"Whole work","pa":"ਪੂਰੀ ਰਚਨਾ"},"settings_audio_timing_confirm_all":{"hi":"सबकी पुष्टि","en":"Confirm all","pa":"ਸਭ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ"},"settings_audio_timing_confirm_all_question":{"hi":"सहायकके सारे समय बिना सुने पुष्टि करें?","en":"Confirm all the helper’s times without hearing them?","pa":"ਕੀ ਸਹਾਇਕ ਦੇ ਸਾਰੇ ਸਮਿਆਂ ਦੀ ਬਿਨਾਂ ਸੁਣੇ ਪੁਸ਼ਟੀ ਕਰਨੀ ਹੈ?"},"settings_audio_timing_confirm_all_yes":{"hi":"हाँ, सबकी पुष्टि","en":"Yes, confirm all","pa":"ਹਾਂ, ਸਭ ਦੀ ਪੁਸ਼ਟੀ ਕਰੋ"},"settings_audio_timing_file_saved":{"hi":"फ़ाइल डाउनलोडमें सेव हुई — इसे मालिकको भेजें","en":"File saved to Downloads — send it to the owner","pa":"ਫ਼ਾਈਲ ਡਾਊਨਲੋਡ ਵਿੱਚ ਸੇਵ ਹੋ ਗਈ — ਇਹ ਮਾਲਕ ਨੂੰ ਭੇਜੋ"},"settings_audio_timing_first_part":{"hi":"भाग १, कुल ","en":"part 1 of ","pa":"ਭਾਗ 1, ਕੁੱਲ "},"settings_audio_timing_helper_note":{"hi":"सहायता कर रहे हैं? सेव करके फ़ाइल मालिकको भेजें।","en":"Helping? Save, and send the file to the owner.","pa":"ਮਦਦ ਕਰ ਰਹੇ ਹੋ? ਸੇਵ ਕਰੋ ਅਤੇ ਫ਼ਾਈਲ ਮਾਲਕ ਨੂੰ ਭੇਜੋ।"},"settings_audio_timing_helper_of":{"hi":" के ","en":": ","pa":"ਦੇ "},"settings_audio_timing_helper_to_hear_suffix":{"hi":" पद सुनने हैं","en":" verses to hear","pa":" ਪਦ ਸੁਣਨੇ ਹਨ"},"settings_audio_timing_hide":{"hi":"इस डिवाइसपर छिपाएँ","en":"Hide on this device","pa":"ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਲੁਕਾਓ"},"settings_audio_timing_issue_body":{"hi":"ऐपसे भेजे गये ऑडियो-समय (पुष्टि किये हुए)। इसे वैसे ही सबमिट करें; वर्कफ़्लो इन्हें पुस्तकालयमें जोड़ देगा।","en":"Audio times confirmed in the app. Submit as it is; a workflow adds them to the library.","pa":"ਐਪ ਵਿੱਚ ਪੁਸ਼ਟੀ ਕੀਤੇ ਆਡੀਓ ਦੇ ਸਮੇਂ। ਇਸਨੂੰ ਇਸੇ ਤਰ੍ਹਾਂ ਸਬਮਿਟ ਕਰੋ; ਵਰਕਫ਼ਲੋ ਇਹਨਾਂ ਨੂੰ ਲਾਇਬ੍ਰੇਰੀ ਵਿੱਚ ਜੋੜ ਦੇਵੇਗਾ।"},"settings_audio_timing_line_pending":{"hi":"{n} पदोंकी पंक्तियाँ प्रकाशित करनी बाकी","en":"lines of {n} verses to publish","pa":"{n} ਪਦਾਂ ਦੀਆਂ ਤੁਕਾਂ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨੀਆਂ ਹਨ"},"settings_audio_timing_mine_none":{"hi":"अभी आपने कोई समय नहीं रखा","en":"none timed by you yet","pa":"ਤੁਸੀਂ ਅਜੇ ਕੋਈ ਸਮਾਂ ਨਹੀਂ ਲਾਇਆ"},"settings_audio_timing_mine_suffix":{"hi":" पदोंका समय आपने रखा","en":" verses timed by you","pa":" ਪਦਾਂ ਦਾ ਸਮਾਂ ਤੁਸੀਂ ਲਾਇਆ"},"settings_audio_timing_on":{"hi":"इस डिवाइसपर ऑडियोका समय चालू","en":"Audio timing is on for this device","pa":"ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਆਡੀਓ ਦਾ ਸਮਾਂ ਚਾਲੂ ਹੈ"},"settings_audio_timing_pending_suffix":{"hi":" प्रकाशित करने बाकी","en":" to publish","pa":" ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨੇ ਹਨ"},"settings_audio_timing_publish":{"hi":"प्रकाशित करें","en":"Publish","pa":"ਪ੍ਰਕਾਸ਼ਿਤ ਕਰੋ"},"settings_audio_timing_publish_last_part":{"hi":"प्रकाशित करनेके अन्तिम भागके साथ","en":"With the last part of your Publish","pa":"ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨ ਦੇ ਆਖ਼ਰੀ ਭਾਗ ਨਾਲ"},"settings_audio_timing_publish_next":{"hi":"अगली बार प्रकाशित करनेपर","en":"With your next Publish","pa":"ਅਗਲੀ ਵਾਰ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰਨ ’ਤੇ"},"settings_audio_timing_publish_recording":{"hi":"यह रिकॉर्डिंग प्रकाशित करें","en":"Publish this recording","pa":"ਇਹ ਰਿਕਾਰਡਿੰਗ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰੋ"},"settings_audio_timing_remove_all":{"hi":"ये सब हटाएँ","en":"Remove these","pa":"ਇਹ ਸਾਰੇ ਹਟਾਓ"},"settings_audio_timing_remove_all_question":{"hi":"सहायकके जो समय आपने अभी पुष्टि नहीं किये, वे हट जाएँगे।","en":"The helper’s times you have not confirmed will be removed.","pa":"ਸਹਾਇਕ ਦੇ ਜਿਨ੍ਹਾਂ ਸਮਿਆਂ ਦੀ ਤੁਸੀਂ ਪੁਸ਼ਟੀ ਨਹੀਂ ਕੀਤੀ, ਉਹ ਹਟ ਜਾਣਗੇ।"},"settings_audio_timing_reset":{"hi":"रीसेट","en":"Reset","pa":"ਰੀਸੈੱਟ"},"settings_audio_timing_reset_question":{"hi":"“{name}” में इस डिवाइसपर रखे आपके समय हटाएँ? प्रकाशित समय रहेंगे।","en":"Remove the times you set on this device for “{name}”? Published times stay.","pa":"“{name}” ਵਿੱਚ ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਲਾਏ ਤੁਹਾਡੇ ਸਮੇਂ ਹਟਾਉਣੇ ਹਨ? ਪ੍ਰਕਾਸ਼ਿਤ ਸਮੇਂ ਰਹਿਣਗੇ।"},"settings_audio_timing_set":{"hi":"पदोंका समय लगाएँ","en":"Set verse times","pa":"ਪਦਾਂ ਦਾ ਸਮਾਂ ਲਾਓ"},"settings_audio_timing_submit":{"hi":"GitHub पर “Submit” दबाएँ","en":"Tap “Submit” on GitHub","pa":"GitHub ’ਤੇ “Submit” ਦਬਾਓ"},"settings_audio_timing_submit_more":{"hi":"GitHub पर “Submit” दबाएँ, फिर बाकी {n} पदोंके लिये फिर प्रकाशित करें","en":"Tap “Submit” on GitHub, then tap Publish again: {n} verses left","pa":"GitHub ’ਤੇ “Submit” ਦਬਾਓ, ਫਿਰ ਦੁਬਾਰਾ ਪ੍ਰਕਾਸ਼ਿਤ ਕਰੋ: {n} ਪਦ ਬਾਕੀ"},"settings_audio_timing_tap_again":{"hi":" — फिर दोबारा दबाएँ","en":" — then tap again","pa":" — ਫਿਰ ਦੁਬਾਰਾ ਦਬਾਓ"},"settings_audio_timing_title":{"hi":"ऑडियोका समय","en":"Audio timing","pa":"ਆਡੀਓ ਦਾ ਸਮਾਂ"},"settings_audio_timing_to_hear":{"hi":"सुनने हैं: ","en":"To hear: ","pa":"ਸੁਣਨੇ ਹਨ: "},"settings_audio_timing_to_hear_none":{"hi":"सुननेको कोई पद नहीं बचा।","en":"Nothing left to hear.","pa":"ਸੁਣਨ ਲਈ ਕੋਈ ਪਦ ਨਹੀਂ ਬਚਿਆ।"},"settings_audio_timing_your_name":{"hi":"आपका नाम","en":"Your name","pa":"ਤੁਹਾਡਾ ਨਾਂ"},"settings_help":{"hi":"सहायता","en":"Help","pa":"ਮਦਦ"},"settings_my_file_add":{"hi":"इन्हें इस डिवाइसमें जोड़ें","en":"Add them to this device","pa":"ਇਹਨਾਂ ਨੂੰ ਇਸ ਡਿਵਾਈਸ ਵਿੱਚ ਜੋੜੋ"},"settings_my_file_add_hint":{"hi":"यहाँकी आपकी चीज़ें भी रहेंगी","en":"Your existing data stays","pa":"ਇੱਥੇ ਪਹਿਲਾਂ ਤੋਂ ਪਿਆ ਤੁਹਾਡਾ ਡਾਟਾ ਰਹੇਗਾ"},"settings_my_file_added":{"hi":"फ़ाइल जोड़ी गई","en":"File added","pa":"ਫ਼ਾਈਲ ਜੋੜੀ ਗਈ"},"settings_my_file_bookmark_suffix":{"hi":" बुकमार्क · ","en":" bookmarks · ","pa":" ਬੁੱਕਮਾਰਕ · "},"settings_my_file_content":{"hi":"इस फ़ाइलमें: ","en":"This file has: ","pa":"ਇਸ ਫ਼ਾਈਲ ਵਿੱਚ: "},"settings_my_file_foreign":{"hi":"यह इस ऐपकी फ़ाइल नहीं है","en":"This is not a file from this app","pa":"ਇਹ ਇਸ ਐਪ ਦੀ ਫ਼ਾਈਲ ਨਹੀਂ ਹੈ"},"settings_my_file_not_kept":{"hi":"यह डिवाइस डेटा नहीं रख पा रहा — हर पाठके बाद “सेव करें” दबाएँ।","en":"This device is not keeping app data — tap Save after each reading.","pa":"ਇਹ ਡਿਵਾਈਸ ਐਪ ਦਾ ਡਾਟਾ ਨਹੀਂ ਸਾਂਭ ਰਿਹਾ — ਹਰ ਪਾਠ ਤੋਂ ਬਾਅਦ “ਸੇਵ ਕਰੋ” ਦਬਾਓ।"},"settings_my_file_note":{"hi":"आपके बुकमार्क, टिप्पणियाँ और प्रगति इसी डिवाइसमें रहते हैं। बैकअप या दूसरे डिवाइसके लिए सेव करें।","en":"Your bookmarks, notes and progress stay on this device. Save them as a backup or for another device.","pa":"ਤੁਹਾਡੇ ਬੁੱਕਮਾਰਕ, ਟਿੱਪਣੀਆਂ ਅਤੇ ਪੜ੍ਹਾਈ ਦਾ ਹਿਸਾਬ ਇਸੇ ਡਿਵਾਈਸ ’ਤੇ ਰਹਿੰਦੇ ਹਨ। ਬੈਕਅੱਪ ਜਾਂ ਦੂਜੇ ਡਿਵਾਈਸ ਲਈ ਇਹਨਾਂ ਨੂੰ ਸੇਵ ਕਰੋ।"},"settings_my_file_note_suffix":{"hi":" टिप्पणियाँ","en":" notes","pa":" ਟਿੱਪਣੀਆਂ"},"settings_my_file_note_suffix_one":{"hi":" टिप्पणी","en":" note","pa":" ਟਿੱਪਣੀ"},"settings_my_file_open_failed":{"hi":"यह फ़ाइल नहीं खुल सकी","en":"Could not open this file","pa":"ਇਹ ਫ਼ਾਈਲ ਨਹੀਂ ਖੁੱਲ੍ਹ ਸਕੀ"},"settings_my_file_open_title":{"hi":"फ़ाइल खोलें","en":"Open a file","pa":"ਫ਼ਾਈਲ ਖੋਲ੍ਹੋ"},"settings_my_file_opened":{"hi":"फ़ाइल खोली गई","en":"File opened","pa":"ਫ਼ਾਈਲ ਖੁੱਲ੍ਹ ਗਈ"},"settings_my_file_replace":{"hi":"इस डिवाइसका सब कुछ इस फ़ाइलसे बदलें","en":"Replace everything on this device","pa":"ਇਸ ਡਿਵਾਈਸ ਦਾ ਸਭ ਕੁਝ ਬਦਲ ਦਿਓ"},"settings_my_file_replace_hint":{"hi":"सेटिंग्स और प्रगति भी फ़ाइल जैसी हो जाएँगी","en":"Settings and progress also come from the file","pa":"ਸੈਟਿੰਗਾਂ ਅਤੇ ਪੜ੍ਹਾਈ ਦਾ ਹਿਸਾਬ ਵੀ ਫ਼ਾਈਲ ਵਿੱਚੋਂ ਆਵੇਗਾ"},"settings_my_file_replace_question":{"hi":"इस डिवाइसका वर्तमान डेटा फ़ाइलके डेटासे बदल जाएगा।","en":"Data on this device will be replaced by the file.","pa":"ਇਸ ਡਿਵਾਈਸ ਦੇ ਡਾਟੇ ਦੀ ਥਾਂ ਫ਼ਾਈਲ ਦਾ ਡਾਟਾ ਆ ਜਾਵੇਗਾ।"},"settings_my_file_replace_yes":{"hi":"हाँ, बदलें","en":"Yes, replace","pa":"ਹਾਂ, ਬਦਲ ਦਿਓ"},"settings_my_file_saved":{"hi":"फ़ाइल सेव हुई","en":"File saved","pa":"ਫ਼ਾਈਲ ਸੇਵ ਹੋ ਗਈ"},"settings_my_file_saved_download":{"hi":"फ़ाइल डाउनलोडमें सेव हुई","en":"File saved to Downloads","pa":"ਫ਼ਾਈਲ ਡਾਊਨਲੋਡ ਵਿੱਚ ਸੇਵ ਹੋ ਗਈ"},"settings_my_file_title":{"hi":"मेरी फ़ाइल","en":"My file","pa":"ਮੇਰੀ ਫ਼ਾਈਲ"},"settings_privacy":{"hi":"गोपनीयता","en":"Privacy","pa":"ਪਰਦੇਦਾਰੀ"},"settings_reading_accent_mark":{"hi":"स्वर-चिह्न","en":"Accent marks","pa":"ਸੁਰ ਦੇ ਨਿਸ਼ਾਨ"},"settings_reading_accent_mark_hint":{"hi":"वैदिक स्वर: उदात्त, अनुदात्त, स्वरित","en":"Vedic svaras: udātta, anudātta, svarita","pa":"ਵੈਦਿਕ ਸੁਰ: ਉਦਾਤ, ਅਨੁਦਾਤ, ਸਵਰਿਤ"},"settings_reading_footnote_hint":{"hi":"सन्दर्भ और अधिक जानकारी","en":"More context and details","pa":"ਹੋਰ ਸੰਦਰਭ ਅਤੇ ਜਾਣਕਾਰੀ"},"settings_reading_meaning_per_line":{"hi":"हर पंक्तिका अर्थ","en":"Meaning per line","pa":"ਹਰ ਤੁਕ ਦਾ ਅਰਥ"},"settings_reading_meaning_per_line_note":{"hi":"पदके अंतमें नहीं, हर पंक्तिके नीचे","en":"Under each line, not after the verse","pa":"ਪਦ ਦੇ ਅੰਤ ਵਿੱਚ ਨਹੀਂ, ਹਰ ਤੁਕ ਦੇ ਹੇਠਾਂ"},"settings_reading_pair":{"hi":"बारमें अर्थ","en":"Meanings in the bar","pa":"ਪੱਟੀ ਵਿੱਚ ਅਰਥ"},"settings_reading_pair_changed":{"hi":"बार बदला","en":"Bar changed","pa":"ਪੱਟੀ ਬਦਲ ਗਈ"},"settings_reading_title":{"hi":"पढ़ना","en":"Reading","pa":"ਪੜ੍ਹਨਾ"},"settings_reading_transliteration":{"hi":"लिप्यन्तरण","en":"Transliteration","pa":"ਰੋਮਨ ਅੱਖਰ"},"settings_reading_transliteration_hint":{"hi":"पदके नीचे, रोमन अक्षरोंमें","en":"Under the verse, in Roman letters","pa":"ਪਦ ਦੇ ਹੇਠਾਂ, ਰੋਮਨ ਅੱਖਰਾਂ ਵਿੱਚ"},"settings_reminder_day":{"hi":"दिन","en":"Days","pa":"ਦਿਨ"},"settings_reminder_day_needed":{"hi":"कम-से-कम एक दिन चुनें","en":"Choose at least one day","pa":"ਘੱਟੋ-ਘੱਟ ਇੱਕ ਦਿਨ ਚੁਣੋ"},"settings_reminder_day_per_week":{"hi":"सप्ताहमें {n} दिन","en":"{n} days a week","pa":"ਹਫ਼ਤੇ ਵਿੱਚ {n} ਦਿਨ"},"settings_reminder_every_day":{"hi":"हर दिन","en":"every day","pa":"ਹਰ ਰੋਜ਼"},"settings_reminder_friday":{"hi":"शुक्रवार","en":"Friday","pa":"ਸ਼ੁੱਕਰਵਾਰ"},"settings_reminder_friday_short":{"hi":"शु","en":"F","pa":"ਸ਼ੁੱ"},"settings_reminder_monday":{"hi":"सोमवार","en":"Monday","pa":"ਸੋਮਵਾਰ"},"settings_reminder_monday_short":{"hi":"सो","en":"M","pa":"ਸੋ"},"settings_reminder_notification_off":{"hi":"सूचनाएँ बंद हैं: iPhone की Settings › Scriptures › Notifications में चालू करें।","en":"Notifications are off: turn them on in the iPhone’s Settings › Scriptures › Notifications.","pa":"ਨੋਟੀਫ਼ਿਕੇਸ਼ਨ ਬੰਦ ਹਨ: iPhone ਦੀ Settings › Scriptures › Notifications ਵਿੱਚ ਚਾਲੂ ਕਰੋ।"},"settings_reminder_on":{"hi":"चालू","en":"On","pa":"ਚਾਲੂ"},"settings_reminder_open":{"hi":"याद दिलानेपर खुले","en":"The reminder opens","pa":"ਯਾਦ ਕਰਵਾਉਣ ’ਤੇ ਖੁੱਲ੍ਹੇ"},"settings_reminder_open_left":{"hi":"जहाँ छोड़ा था","en":"Where I left off","pa":"ਜਿੱਥੇ ਛੱਡਿਆ ਸੀ"},"settings_reminder_open_today":{"hi":"आजका पद","en":"Today's verse","pa":"ਅੱਜ ਦਾ ਪਦ"},"settings_reminder_reading_message":{"hi":"पाठका समय।","en":"Time for your reading.","pa":"ਪਾਠ ਦਾ ਸਮਾਂ ਹੋ ਗਿਆ।"},"settings_reminder_reading_message_work":{"hi":"पाठका समय: ","en":"Time for your reading: ","pa":"ਪਾਠ ਦਾ ਸਮਾਂ: "},"settings_reminder_saturday":{"hi":"शनिवार","en":"Saturday","pa":"ਸ਼ਨਿੱਚਰਵਾਰ"},"settings_reminder_saturday_short":{"hi":"श","en":"S","pa":"ਸ਼"},"settings_reminder_sunday":{"hi":"रविवार","en":"Sunday","pa":"ਐਤਵਾਰ"},"settings_reminder_sunday_short":{"hi":"र","en":"S","pa":"ਐ"},"settings_reminder_switch":{"hi":"याद दिलाएँ","en":"Remind me","pa":"ਮੈਨੂੰ ਯਾਦ ਕਰਵਾਓ"},"settings_reminder_switch_hint":{"hi":"इंटरनेटके बिना भी","en":"Even without the internet","pa":"ਇੰਟਰਨੈੱਟ ਤੋਂ ਬਿਨਾਂ ਵੀ"},"settings_reminder_thursday":{"hi":"गुरुवार","en":"Thursday","pa":"ਵੀਰਵਾਰ"},"settings_reminder_thursday_short":{"hi":"गु","en":"T","pa":"ਵੀ"},"settings_reminder_time":{"hi":"समय","en":"Time","pa":"ਸਮਾਂ"},"settings_reminder_title":{"hi":"दैनिक पाठ","en":"Daily reading","pa":"ਰੋਜ਼ ਦਾ ਪਾਠ"},"settings_reminder_today_verse_message":{"hi":"आजका पद आपकी प्रतीक्षामें है।","en":"Today's verse is waiting for you.","pa":"ਅੱਜ ਦਾ ਪਦ ਤੁਹਾਡੀ ਉਡੀਕ ਕਰ ਰਿਹਾ ਹੈ।"},"settings_reminder_tuesday":{"hi":"मंगलवार","en":"Tuesday","pa":"ਮੰਗਲਵਾਰ"},"settings_reminder_tuesday_short":{"hi":"मं","en":"T","pa":"ਮੰ"},"settings_reminder_wednesday":{"hi":"बुधवार","en":"Wednesday","pa":"ਬੁੱਧਵਾਰ"},"settings_reminder_wednesday_short":{"hi":"बु","en":"W","pa":"ਬੁੱ"},"settings_source_added_suffix":{"hi":" — केवल इस डिवाइसमें जुड़ा","en":" — added on this device only","pa":" — ਸਿਰਫ਼ ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਜੋੜਿਆ"},"settings_source_changed":{"hi":"स्रोत बदला","en":"Source changed","pa":"ਸਰੋਤ ਬਦਲ ਗਿਆ"},"settings_source_commentary":{"hi":"टीका","en":"Commentary","pa":"ਵਿਆਖਿਆ"},"settings_source_draft_suffix":{"hi":" (सुनना बाकी)","en":" (to be heard)","pa":" (ਸੁਣਨਾ ਬਾਕੀ)"},"settings_source_file_invalid":{"hi":"यह स्रोत-फ़ाइल ठीक नहीं है","en":"This source file is not valid","pa":"ਇਹ ਸਰੋਤ ਫ਼ਾਈਲ ਠੀਕ ਨਹੀਂ ਹੈ"},"settings_source_keep_failed":{"hi":"इस डिवाइसमें सहेजा नहीं जा सका","en":"Could not keep it on this device","pa":"ਇਸ ਡਿਵਾਈਸ ’ਤੇ ਸਾਂਭਿਆ ਨਹੀਂ ਜਾ ਸਕਿਆ"},"settings_source_remove":{"hi":"इस डिवाइससे हटाएँ: ","en":"Remove from this device: ","pa":"ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਹਟਾਓ: "},"settings_source_remove_question":{"hi":"यह स्रोत इस डिवाइससे हटेगा।","en":"This source will be removed from this device.","pa":"ਇਹ ਸਰੋਤ ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਹਟ ਜਾਵੇਗਾ।"},"settings_source_removed":{"hi":"इस डिवाइससे हटाया","en":"Removed from this device","pa":"ਇਸ ਡਿਵਾਈਸ ਤੋਂ ਹਟਾ ਦਿੱਤਾ"},"settings_source_title":{"hi":"स्रोत","en":"Sources","pa":"ਸਰੋਤ"},"settings_title":{"hi":"और सेटिंग","en":"More settings","pa":"ਹੋਰ ਸੈਟਿੰਗਾਂ"},"timing_after_next_start":{"hi":"उसके बादका पद इससे पहले शुरू होता है — पहले उसकी शुरुआत आगे करें","en":"The verse after next starts before that — move its start first","pa":"ਅਗਲੇ ਤੋਂ ਅਗਲਾ ਪਦ ਇਸ ਤੋਂ ਪਹਿਲਾਂ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ — ਪਹਿਲਾਂ ਉਸਦੀ ਸ਼ੁਰੂਆਤ ਅੱਗੇ ਕਰੋ"},"timing_confirm":{"hi":"पुष्टि","en":"Confirm","pa":"ਪੁਸ਼ਟੀ ਕਰੋ"},"timing_confirmed":{"hi":"पुष्टि हुई","en":"Confirmed","pa":"ਪੁਸ਼ਟੀ ਹੋ ਗਈ"},"timing_earlier_start_removed":{"hi":" · आपकी पहली शुरुआत हटाई: ","en":" · removed your earlier start for ","pa":" · ਤੁਹਾਡੀ ਪਹਿਲਾਂ ਵਾਲੀ ਸ਼ੁਰੂਆਤ ਹਟਾਈ: "},"timing_end_after_start":{"hi":"अंत शुरुआतके बाद होना चाहिये","en":"The end must come after the start","pa":"ਅੰਤ ਸ਼ੁਰੂਆਤ ਤੋਂ ਬਾਅਦ ਹੋਣਾ ਚਾਹੀਦਾ ਹੈ"},"timing_end_at":{"hi":" · अंत ","en":" · end ","pa":" · ਅੰਤ "},"timing_end_now":{"hi":"अभी समाप्त","en":"Ends now","pa":"ਹੁਣੇ ਖ਼ਤਮ"},"timing_end_toast":{"hi":"अंत: ","en":"Ends at ","pa":"ਅੰਤ: "},"timing_estimated":{"hi":"अनुमान","en":"estimated","pa":"ਅੰਦਾਜ਼ਾ"},"timing_from_end":{"hi":" — {name}के अंतसे","en":", from the end of {name}","pa":", {name} ਦੇ ਅੰਤ ਤੋਂ"},"timing_from_helper":{"hi":"{name} का — सुनें","en":"from {name} — to hear","pa":"{name} ਵੱਲੋਂ — ਸੁਣੋ"},"timing_helper_file_different_suffix":{"hi":" आपके समयसे अलग","en":" different from yours","pa":" ਤੁਹਾਡੇ ਸਮੇਂ ਤੋਂ ਵੱਖਰੇ"},"timing_helper_file_how":{"hi":"ये पदोंके नीचे “{name} का — सुनें” दिखेंगे। ▶ से सुनकर “✓ पुष्टि” दबाएँ, या “अभी शुरू” से ठीक करें। पुष्टि किये हुए ही पुस्तकालयमें जाएँगे।","en":"They show under each verse as “from {name} — to hear”. Play each with ▶ and tap “✓ Confirm”, or fix it with “Starts now”. Only confirmed ones go to the library.","pa":"ਇਹ ਹਰ ਪਦ ਦੇ ਹੇਠਾਂ “{name} ਵੱਲੋਂ — ਸੁਣੋ” ਦਿਖਣਗੇ। ▶ ਨਾਲ ਸੁਣ ਕੇ “✓ ਪੁਸ਼ਟੀ ਕਰੋ” ਦਬਾਓ, ਜਾਂ “ਹੁਣੇ ਸ਼ੁਰੂ” ਨਾਲ ਠੀਕ ਕਰੋ। ਸਿਰਫ਼ ਪੁਸ਼ਟੀ ਕੀਤੇ ਸਮੇਂ ਲਾਇਬ੍ਰੇਰੀ ਵਿੱਚ ਜਾਂਦੇ ਹਨ।"},"timing_helper_file_invalid_suffix":{"hi":" गलत, छोड़ दिये","en":" not valid, skipped","pa":" ਗ਼ਲਤ, ਛੱਡ ਦਿੱਤੇ"},"timing_helper_file_load":{"hi":"ले आएँ","en":"Load them","pa":"ਲੈ ਆਓ"},"timing_helper_file_load_hint":{"hi":"जहाँ अलग हैं वहाँ आपके समयकी जगह","en":"replacing yours where they differ","pa":"ਜਿੱਥੇ ਵੱਖਰੇ ਹਨ, ਉੱਥੇ ਤੁਹਾਡੇ ਸਮੇਂ ਦੀ ਥਾਂ"},"timing_helper_file_load_new":{"hi":"केवल नये","en":"Only the new ones","pa":"ਸਿਰਫ਼ ਨਵੇਂ"},"timing_helper_file_load_new_hint":{"hi":"आपके समय वैसे ही रहेंगे","en":"yours stay as they are","pa":"ਤੁਹਾਡੇ ਸਮੇਂ ਉਵੇਂ ਹੀ ਰਹਿਣਗੇ"},"timing_helper_file_loaded_suffix":{"hi":" पद सुननेके लिये आये","en":" verses loaded to hear","pa":" ਪਦ ਸੁਣਨ ਲਈ ਆਏ"},"timing_helper_file_new_suffix":{"hi":" नये","en":" new","pa":" ਨਵੇਂ"},"timing_helper_file_other_recording":{"hi":"इस फ़ाइलकी रिकॉर्डिंग इस ग्रन्थमें नहीं है","en":"This file’s recording is not in this work","pa":"ਇਸ ਫ਼ਾਈਲ ਦੀ ਰਿਕਾਰਡਿੰਗ ਇਸ ਰਚਨਾ ਵਿੱਚ ਨਹੀਂ ਹੈ"},"timing_helper_file_other_work":{"hi":"यह फ़ाइल “{name}” की है — पहले वह ग्रन्थ खोलें","en":"This file is for “{name}” — open that work first","pa":"ਇਹ ਫ਼ਾਈਲ “{name}” ਦੀ ਹੈ — ਪਹਿਲਾਂ ਉਹ ਰਚਨਾ ਖੋਲ੍ਹੋ"},"timing_helper_file_same_suffix":{"hi":" आपके जैसे","en":" the same as yours","pa":" ਤੁਹਾਡੇ ਵਰਗੇ ਹੀ"},"timing_helper_file_title":{"hi":"सहायककी फ़ाइल","en":"A helper’s file","pa":"ਸਹਾਇਕ ਦੀ ਫ਼ਾਈਲ"},"timing_helper_file_unnamed":{"hi":"सहायक","en":"a helper","pa":"ਸਹਾਇਕ"},"timing_helper_file_verse_suffix":{"hi":" पद: ","en":" verses: ","pa":" ਪਦ: "},"timing_later_start_earlier":{"hi":"आगेका पद इससे पहले शुरू होता है ({time}) — पहले उसकी शुरुआत आगे करें","en":"A verse after this starts before that ({time}) — move its start first","pa":"ਅੱਗੇ ਦਾ ਇੱਕ ਪਦ ਇਸ ਤੋਂ ਪਹਿਲਾਂ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ ({time}) — ਪਹਿਲਾਂ ਉਸਦੀ ਸ਼ੁਰੂਆਤ ਅੱਗੇ ਕਰੋ"},"timing_line_after_verse":{"hi":"यह पदके बाद है — पहले पदका अंत या अगले पदकी शुरुआत ठीक करें","en":"That is after the verse — move its end or the next verse’s start first","pa":"ਇਹ ਪਦ ਤੋਂ ਬਾਅਦ ਹੈ — ਪਹਿਲਾਂ ਪਦ ਦਾ ਅੰਤ ਜਾਂ ਅਗਲੇ ਪਦ ਦੀ ਸ਼ੁਰੂਆਤ ਠੀਕ ਕਰੋ"},"timing_line_before_verse":{"hi":"यह पदकी शुरुआतसे पहले है — पहले पदकी शुरुआत ठीक करें","en":"That is before the verse starts — move the verse’s start first","pa":"ਇਹ ਪਦ ਦੇ ਸ਼ੁਰੂ ਹੋਣ ਤੋਂ ਪਹਿਲਾਂ ਹੈ — ਪਹਿਲਾਂ ਪਦ ਦੀ ਸ਼ੁਰੂਆਤ ਠੀਕ ਕਰੋ"},"timing_line_end_now":{"hi":"पंक्ति {n} अभी समाप्त","en":"Line {n} ends now","pa":"ਤੁਕ {n} ਹੁਣੇ ਖ਼ਤਮ"},"timing_line_start_first":{"hi":"पहले इस पंक्तिकी शुरुआत लगाएँ","en":"Mark this line’s start first","pa":"ਪਹਿਲਾਂ ਇਸ ਤੁਕ ਦੀ ਸ਼ੁਰੂਆਤ ਲਾਓ"},"timing_line_start_now":{"hi":"पंक्ति {n} अभी शुरू","en":"Line {n} starts now","pa":"ਤੁਕ {n} ਹੁਣੇ ਸ਼ੁਰੂ"},"timing_moved":{"hi":"आपके समयके अनुसार खिसकाया","en":"moved to fit your times","pa":"ਤੁਹਾਡੇ ਸਮੇਂ ਅਨੁਸਾਰ ਖਿਸਕਾਇਆ"},"timing_next_end_soon":{"hi":"अगला पद इतनी जल्दी समाप्त होता है — पहले उसका अंत आगे करें","en":"The next verse ends too soon for that — move its end first","pa":"ਅਗਲਾ ਪਦ ਇਸ ਲਈ ਬਹੁਤ ਜਲਦੀ ਖ਼ਤਮ ਹੁੰਦਾ ਹੈ — ਪਹਿਲਾਂ ਉਸਦਾ ਅੰਤ ਅੱਗੇ ਕਰੋ"},"timing_next_start_earlier":{"hi":"अगला पद इससे पहले शुरू होता है ({time}) — पहले उसकी शुरुआत आगे करें","en":"The next verse starts before that ({time}) — move its start first","pa":"ਅਗਲਾ ਪਦ ਇਸ ਤੋਂ ਪਹਿਲਾਂ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ ({time}) — ਪਹਿਲਾਂ ਉਸਦੀ ਸ਼ੁਰੂਆਤ ਅੱਗੇ ਕਰੋ"},"timing_next_to_hear":{"hi":"अगला जो सुनना है","en":"Next to hear","pa":"ਅਗਲਾ ਜੋ ਸੁਣਨਾ ਹੈ"},"timing_next_to_hear_count":{"hi":"अगला ▸ ","en":"Next ▸ ","pa":"ਅਗਲਾ ▸ "},"timing_no_time":{"hi":"ऑडियोमें समय नहीं","en":"No time in the recording","pa":"ਰਿਕਾਰਡਿੰਗ ਵਿੱਚ ਸਮਾਂ ਨਹੀਂ"},"timing_other_recording":{"hi":"यह पद दूसरी रिकॉर्डिंगमें है — उसी रिकॉर्डिंगको चलाकर लगाएँ","en":"This verse is in another recording — play that recording to mark it","pa":"ਇਹ ਪਦ ਦੂਜੀ ਰਿਕਾਰਡਿੰਗ ਵਿੱਚ ਹੈ — ਸਮਾਂ ਲਾਉਣ ਲਈ ਉਹ ਰਿਕਾਰਡਿੰਗ ਚਲਾਓ"},"timing_play_first_line":{"hi":"पहले सुनें — फिर चल रही पंक्तिका बटन दबाएँ","en":"Play first — then tap the line playing","pa":"ਪਹਿਲਾਂ ਚਲਾਓ — ਫਿਰ ਚੱਲ ਰਹੀ ਤੁਕ ਨੂੰ ਦਬਾਓ"},"timing_play_first_verse":{"hi":"पहले सुनें — फिर चल रहे पदका बटन दबाएँ","en":"Play first — then tap the verse playing","pa":"ਪਹਿਲਾਂ ਚਲਾਓ — ਫਿਰ ਚੱਲ ਰਹੇ ਪਦ ਨੂੰ ਦਬਾਓ"},"timing_previous_start_later":{"hi":"पिछला पद इसके बाद शुरू होता है ({time}) — पहले उसकी शुरुआत आगे-पीछे करें","en":"The verse before starts later than that ({time}) — move its start first","pa":"ਪਿਛਲਾ ਪਦ ਇਸ ਤੋਂ ਬਾਅਦ ਸ਼ੁਰੂ ਹੁੰਦਾ ਹੈ ({time}) — ਪਹਿਲਾਂ ਉਸਦੀ ਸ਼ੁਰੂਆਤ ਬਦਲੋ"},"timing_review_flag":{"hi":"ऑडियोका समय जाँचें","en":"Review audio timing","pa":"ਆਡੀਓ ਦਾ ਸਮਾਂ ਜਾਂਚੋ"},"timing_sent":{"hi":"भेजा हुआ","en":"sent","pa":"ਭੇਜਿਆ ਹੋਇਆ"},"timing_start_at":{"hi":"शुरू ","en":"Start ","pa":"ਸ਼ੁਰੂ "},"timing_start_first":{"hi":"पहले “अभी शुरू” से इसकी शुरुआत लगाएँ","en":"Mark its start first (Starts now)","pa":"ਪਹਿਲਾਂ “ਹੁਣੇ ਸ਼ੁਰੂ” ਨਾਲ ਇਸਦੀ ਸ਼ੁਰੂਆਤ ਲਾਓ"},"timing_start_now":{"hi":"अभी शुरू","en":"Starts now","pa":"ਹੁਣੇ ਸ਼ੁਰੂ"},"timing_start_toast":{"hi":"शुरुआत: ","en":"Starts at ","pa":"ਸ਼ੁਰੂਆਤ: "},"timing_step":{"hi":"समयका क़दम","en":"Step","pa":"ਸਮੇਂ ਦਾ ਕਦਮ"},"timing_to_hear_added":{"hi":"सुनने हैं में जोड़ा","en":"Added to the to-hear list","pa":"ਸੁਣਨ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚ ਜੋੜਿਆ"},"timing_to_hear_removed":{"hi":"सुनने हैं से हटाया","en":"Removed from the to-hear list","pa":"ਸੁਣਨ ਵਾਲੀ ਸੂਚੀ ਵਿੱਚੋਂ ਹਟਾਇਆ"},"timing_undo":{"hi":"पहले जैसा","en":"Undo","pa":"ਪਹਿਲਾਂ ਵਰਗਾ ਕਰੋ"},"timing_undone":{"hi":"पहले जैसा किया","en":"Undone","pa":"ਪਹਿਲਾਂ ਵਰਗਾ ਹੋ ਗਿਆ"},"timing_until_next":{"hi":"अगले पद तक","en":"Until next","pa":"ਅਗਲੇ ਪਦ ਤੱਕ"},"timing_yours":{"hi":"आपका","en":"yours","pa":"ਤੁਹਾਡਾ"},"tour_back":{"hi":"‹ वापस","en":"‹ Back","pa":"‹ ਵਾਪਸ"},"tour_complete":{"hi":"परिचय पूरा हुआ — आशा है ऐप आपको अच्छा लगेगा!","en":"Tour complete — we hope you enjoy the app!","pa":"ਜਾਣ-ਪਛਾਣ ਪੂਰੀ ਹੋਈ — ਉਮੀਦ ਹੈ ਐਪ ਤੁਹਾਨੂੰ ਚੰਗੀ ਲੱਗੇਗੀ!"},"tour_skip":{"hi":"छोड़ें","en":"Skip","pa":"ਛੱਡੋ"},"tour_start":{"hi":"शुरू करें","en":"Start","pa":"ਸ਼ੁਰੂ ਕਰੋ"},"tour_step_bookmark":{"hi":"बुकमार्क चिह्न दबाकर यह पद सेव करें — ☰ › बुकमार्क और टिप्पणियाँमें मिलेगा।","en":"Tap the bookmark sign to save this verse — find it in ☰ › Bookmarks & notes.","pa":"ਇਹ ਪਦ ਸੇਵ ਕਰਨ ਲਈ ਬੁੱਕਮਾਰਕ ਦਾ ਨਿਸ਼ਾਨ ਦਬਾਓ — ਇਹ ☰ › ਬੁੱਕਮਾਰਕ ਅਤੇ ਟਿੱਪਣੀਆਂ ਵਿੱਚ ਮਿਲੇਗਾ।"},"tour_step_drawer":{"hi":"इस पट्टीको नीचे खींचकर बंद करें।","en":"Drag the drawer down to close it.","pa":"ਇਸਨੂੰ ਬੰਦ ਕਰਨ ਲਈ ਹੇਠਾਂ ਖਿੱਚੋ।"},"tour_step_larger":{"hi":"A+ दबाकर अक्षर बड़े करें।","en":"Tap A+ to make the letters larger.","pa":"ਅੱਖਰ ਵੱਡੇ ਕਰਨ ਲਈ A+ ਦਬਾਓ।"},"tour_step_layer_english":{"hi":"“En” दबाकर हर पदके नीचे अंग्रेज़ी अर्थ दिखाएँ या छिपाएँ। “शब्द” से शब्दार्थ।","en":"Tap “En” to show or hide the English meaning under every verse. “शब्द” shows word meanings.","pa":"ਹਰ ਪਦ ਹੇਠਾਂ ਅੰਗਰੇਜ਼ੀ ਅਰਥ ਦਿਖਾਉਣ ਜਾਂ ਲੁਕਾਉਣ ਲਈ “En” ਦਬਾਓ। “ਸ਼ਬਦ” ਨਾਲ ਸ਼ਬਦਾਂ ਦੇ ਅਰਥ ਦਿਖਦੇ ਹਨ।"},"tour_step_layer_hindi":{"hi":"“हिं” दबाकर हर पदके नीचे हिंदी अर्थ दिखाएँ। “En” अंग्रेज़ी, “शब्द” शब्दार्थ।","en":"Tap “हिं” to show the Hindi meaning under every verse. “En” is English, “शब्द” word meanings.","pa":"ਹਰ ਪਦ ਹੇਠਾਂ ਹਿੰਦੀ ਅਰਥ ਦਿਖਾਉਣ ਲਈ “हिं” ਦਬਾਓ। “En” ਅੰਗਰੇਜ਼ੀ ਹੈ, “ਸ਼ਬਦ” ਸ਼ਬਦਾਂ ਦੇ ਅਰਥ।"},"tour_step_layer_punjabi":{"hi":"“ਪੰ” दबाकर हर पदके नीचे पंजाबी अर्थ दिखाएँ। “En” अंग्रेज़ी, “शब्द” शब्दार्थ।","en":"Tap “ਪੰ” to show the Punjabi meaning under every verse. “En” is English, “शब्द” word meanings.","pa":"ਹਰ ਪਦ ਹੇਠਾਂ ਪੰਜਾਬੀ ਅਰਥ ਦਿਖਾਉਣ ਲਈ “ਪੰ” ਦਬਾਓ। “En” ਅੰਗਰੇਜ਼ੀ ਹੈ, “ਸ਼ਬਦ” ਸ਼ਬਦਾਂ ਦੇ ਅਰਥ।"},"tour_step_open":{"hi":"पढ़ना शुरू करनेके लिये यहाँ दबाएँ।","en":"Tap here to start reading.","pa":"ਪੜ੍ਹਨਾ ਸ਼ੁਰੂ ਕਰਨ ਲਈ ਇੱਥੇ ਦਬਾਓ।"},"tour_step_play":{"hi":"▶ दबाकर केवल यह पद सुनें — जो गाया जा रहा है वह चमकेगा।","en":"Tap ▶ to play just this verse — it lights up as it is sung.","pa":"ਸਿਰਫ਼ ਇਹ ਪਦ ਸੁਣਨ ਲਈ ▶ ਦਬਾਓ — ਜੋ ਗਾਇਆ ਜਾ ਰਿਹਾ ਹੈ ਉਹ ਚਮਕੇਗਾ।"},"tour_step_recitation":{"hi":"पुस्तक दबाकर पाठ मोड चालू करें — केवल पद। फिर दबानेपर अर्थ लौट आते हैं।","en":"Tap the book for recitation mode — the verses alone. Tap it again to bring the meanings back.","pa":"ਪਾਠ ਮੋਡ ਲਈ ਕਿਤਾਬ ਦਾ ਨਿਸ਼ਾਨ ਦਬਾਓ — ਸਿਰਫ਼ ਪਦ ਦਿਖਣਗੇ। ਅਰਥ ਵਾਪਸ ਲਿਆਉਣ ਲਈ ਫਿਰ ਦਬਾਓ।"},"tour_step_search":{"hi":"खोज दबाएँ: इस भागमें कोई भी शब्द या पंक्ति ढूँढ़ें — ऊपरकी चिपसे पूरा ग्रन्थ।","en":"Tap search to find any word or line in this part — a chip at the top widens it to the whole work.","pa":"ਇਸ ਭਾਗ ਵਿੱਚ ਕੋਈ ਸ਼ਬਦ ਜਾਂ ਤੁਕ ਖੋਜਣ ਲਈ ਖੋਜ ਦਾ ਨਿਸ਼ਾਨ ਦਬਾਓ — ਉੱਪਰਲੇ ਬਟਨ ਨਾਲ ਪੂਰੀ ਰਚਨਾ ਵਿੱਚ ਖੋਜੋ।"},"tour_step_smaller":{"hi":"A− दबाकर अक्षर छोटे करें।","en":"Tap A− to make the letters smaller.","pa":"ਅੱਖਰ ਛੋਟੇ ਕਰਨ ਲਈ A− ਦਬਾਓ।"},"tour_step_word":{"hi":"किसी भी शब्दको दबाएँ — उसका अर्थ दिखेगा।","en":"Tap any word to see its meaning.","pa":"ਅਰਥ ਦੇਖਣ ਲਈ ਕਿਸੇ ਵੀ ਸ਼ਬਦ ਨੂੰ ਦਬਾਓ।"},"tour_welcome":{"hi":"स्वागत है","en":"Welcome","pa":"ਜੀ ਆਇਆਂ ਨੂੰ"},"tour_welcome_text":{"hi":"आइए, एक छोटा परिचय लें।","en":"Let’s take a short tour.","pa":"ਆਓ, ਐਪ ਨਾਲ ਥੋੜ੍ਹੀ ਜਾਣ-ਪਛਾਣ ਕਰੀਏ।"},"word_add_meaning":{"hi":"अर्थ जोड़ें","en":"Add meaning","pa":"ਅਰਥ ਜੋੜੋ"},"word_edit_meaning":{"hi":"अर्थ बदलें / जोड़ें","en":"Edit meaning","pa":"ਅਰਥ ਬਦਲੋ"},"word_edit_title":{"hi":"शब्दार्थ: ","en":"Meaning: ","pa":"ਸ਼ਬਦ ਦਾ ਅਰਥ: "},"word_english":{"hi":"English","en":"English","pa":"ਅੰਗਰੇਜ਼ੀ"},"word_grammar":{"hi":"व्याकरण","en":"Grammar","pa":"ਵਿਆਕਰਣ"},"word_hindi":{"hi":"हिंदी","en":"Hindi","pa":"ਹਿੰਦੀ"},"word_meaning_saved":{"hi":"शब्दार्थ सेव हुआ","en":"Meaning saved","pa":"ਅਰਥ ਸੇਵ ਹੋ ਗਿਆ"},"word_no_meaning":{"hi":"इसका अर्थ अभी नहीं है।","en":"No meaning yet.","pa":"ਇਸਦਾ ਅਰਥ ਅਜੇ ਨਹੀਂ ਹੈ।"},"word_part":{"hi":"शब्द-खण्ड","en":"Word parts","pa":"ਸ਼ਬਦ ਦੇ ਹਿੱਸੇ"},"word_possible_root":{"hi":"मूल शब्द: ","en":"Root: ","pa":"ਮੂਲ ਸ਼ਬਦ: "},"word_punjabi":{"hi":"पंजाबी","en":"Punjabi","pa":"ਪੰਜਾਬੀ"},"word_remove_my_meaning":{"hi":"मेरा अर्थ हटाएँ","en":"Remove my meaning","pa":"ਮੇਰਾ ਅਰਥ ਹਟਾਓ"},"word_root":{"hi":"मूल","en":"Root","pa":"ਮੂਲ"},"word_saved_as":{"hi":"यह आपकी फ़ाइलमें “{name}” के नामसे सेव होगा।","en":"Saved in your file as “{name}”.","pa":"ਇਹ ਤੁਹਾਡੀ ਫ਼ਾਈਲ ਵਿੱਚ “{name}” ਦੇ ਨਾਂ ਨਾਲ ਸੇਵ ਹੋਵੇਗਾ।"},"work_page_about":{"hi":"इस ग्रन्थके बारेमें ›","en":"About this work ›","pa":"ਇਸ ਰਚਨਾ ਬਾਰੇ ›"},"work_page_plan_done":{"hi":"{n} / {total} {unit} पूर्ण","en":"{n} / {total} {unit}s completed","pa":"{n} / {total} {unit} ਪੂਰੇ"},"work_page_play_all":{"hi":"सम्पूर्ण पाठ सुनें","en":"Play all","pa":"ਪੂਰਾ ਪਾਠ ਸੁਣੋ"},"work_page_resume":{"hi":"आगे पढ़ें","en":"Resume","pa":"ਅੱਗੇ ਪੜ੍ਹੋ"},"work_part_menu_queue":{"hi":"कतारमें जोड़ें","en":"Add to queue","pa":"ਕਤਾਰ ਵਿੱਚ ਜੋੜੋ"},"work_part_row_after":{"hi":"पाठके बाद","en":"After the reading","pa":"ਪਾਠ ਤੋਂ ਬਾਅਦ"},"work_part_row_before":{"hi":"पाठसे पहले","en":"Before the reading","pa":"ਪਾਠ ਤੋਂ ਪਹਿਲਾਂ"},"work_part_row_last_day":{"hi":"पारायणके अन्तिम दिन","en":"On the last day of the parayan","pa":"ਪਾਰਾਇਣ ਦੇ ਆਖ਼ਰੀ ਦਿਨ"},"work_part_row_mahala":{"hi":"महला {n}","en":"Mahala {n}","pa":"ਮਹਲਾ {n}"},"work_part_row_mark":{"hi":": पूर्ण करें","en":": mark complete","pa":": ਪੂਰਾ ਕਰੋ"},"work_part_row_more":{"hi":"और","en":"more","pa":"ਹੋਰ"},"work_part_row_unmark":{"hi":": पूर्ण — अपूर्ण करें","en":": complete — mark not complete","pa":": ਪੂਰਾ — ਅਧੂਰਾ ਕਰੋ"},"work_part_row_unmarked_suffix":{"hi":" अपूर्ण किया","en":" marked not complete","pa":" ਅਧੂਰਾ ਕੀਤਾ"},"work_part_row_verse":{"hi":"पद","en":"Verse","pa":"ਪਦ"},"work_part_row_verse_count":{"hi":"{n} पद","en":"{n} verses","pa":"{n} ਪਦ"},"work_part_row_verse_count_one":{"hi":"{n} पद","en":"{n} verse","pa":"{n} ਪਦ"}};
function ST(key, vars){ const s = STR[key]; if (!s) return key; let t = s[LANG()]; if (t == null) t = s.en;
  return vars ? t.replace(/\{(\w+)\}/g, (m, k) => vars[k] == null ? m : typeof vars[k] === 'object' ? TT(vars[k]) : String(vars[k])) : t; }
function STN(key, n, vars){ return ST(n === 1 && STR[key + '_one'] ? key + '_one' : key, Object.assign({n}, vars)); }
const SP = key => [STR[key].hi, STR[key].en, STR[key].pa];
// every number is shown as 1 2 3, in Hindi too (the owner: few read १ २ ३ today); the texts keep their own digits and are
// shown so: each Devanagari or Gurmukhi number on the page is written in Latin digits as it appears (a digit inside a word,
// the pluta ३ of ओ३म्, stays); a textarea keeps what it holds, so a correction or a note is saved as written
const DEV = n => String(n);
const LATD = /(^|[^\u0900-\u0963\u0966-\u097F\u0A00-\u0A7F])([०-९੦-੯]+)/g;   // a run of digits after a letter stays whole (Chandogya 2.24.12: आ३३ had shown आ३3)
const LAT = s => s.replace(LATD, (m, a, d) => a + d.replace(/[०-९੦-੯]/g, c => { const k = c.charCodeAt(0); return String(k >= 0x0A66 ? k - 0x0A66 : k - 0x0966); }));
function latNode(root){
  if (root.nodeType === 3){ if (!root.parentNode || root.parentNode.closest('textarea,script,style')) return;
    // a work whose digits are marks to be sung (work.json "marks": the Chāndogya's हु ३ म्, आ ३२१११): in its verses only the verse number turns
    const v = root.parentNode.closest('.vtext') && W && W.marks ? root.data.replace(/॥[^॥]*॥/g, LAT) : LAT(root.data); if (v !== root.data) root.data = v; return; }
  if (root.nodeType !== 1 || root.closest('textarea,script,style')) return;
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), ns = []; while (tw.nextNode()) if (/[०-९੦-੯]/.test(tw.currentNode.data)) ns.push(tw.currentNode);
  ns.forEach(latNode);
}
new MutationObserver(ms => ms.forEach(m => m.type === 'characterData' ? latNode(m.target) : m.addedNodes.forEach(latNode))).observe(document.documentElement, {childList: true, subtree: true, characterData: true});
latNode(document.body);
const ORDH = ['', 'पहला', 'दूसरा', 'तीसरा', 'चौथा', 'पाँचवाँ', 'छठा', 'सातवाँ', 'आठवाँ', 'नवाँ', 'दसवाँ', 'ग्यारहवाँ', 'बारहवाँ', 'तेरहवाँ', 'चौदहवाँ', 'पंद्रहवाँ', 'सोलहवाँ', 'सत्रहवाँ', 'अठारहवाँ', 'उन्नीसवाँ', 'बीसवाँ', 'इक्कीसवाँ', 'बाईसवाँ', 'तेईसवाँ', 'चौबीसवाँ', 'पचीसवाँ', 'छब्बीसवाँ', 'सत्ताईसवाँ', 'अट्ठाईसवाँ', 'उनतीसवाँ', 'तीसवाँ'];
const TYPEN = {do: SP('common_verse_type_doha'), so: SP('common_verse_type_soratha'), cha: SP('common_verse_type_chhand'), shloka: SP('common_verse_type_shloka'), cau: SP('common_verse_type_chaupai')};
const TYPE = new Proxy({}, {get: (o, k) => TYPEN[k] ? T(...TYPEN[k]) : ''});
const TT = o => o ? (typeof o === 'string' ? o : T(o.hi, o.en || o.hi, o.pa)) : '';

/* ---------------- loading ---------------- */
const BUNDLE = window.__BUNDLE || null;            // offline file / claude.ai link carry everything inside
// the iPhone app's bridge (apps/ios; what it carries: nativeSend below); null on the website and on Android
const NATIVE = (() => { try { return window.webkit.messageHandlers.scriptures || null; } catch (e) { return null; } })();
async function getJSON(path){
  if (BUNDLE){ const v = BUNDLE.files[path]; if (v) return v; throw new Error('missing ' + path); }
  const r = await fetch('library/' + path + '.json', {cache: 'no-cache'}); if (!r.ok) throw new Error(path); return r.json();
}
let LIB = [], LANGS = {}, GL = {}, WG = {}, ALT = {hi: [], en: []}, W = null, IT = [], ID = {}, SRC = {hi: null, en: null, au: null, cm: null};
// meaning languages: every language with a "meaning" block in glossary/languages.json (हिं, En, ਪੰ),
// in its order. A layer's switch is S.settings.layers[LK(kind)]: h and e for Hindi and English (so older saved settings read unchanged), else the code.
const MK = () => { const k = Object.keys(LANGS).filter(c => LANGS[c].meaning).sort((a, b) => (LANGS[a].meaning.order || 100) - (LANGS[b].meaning.order || 100)); return k.length ? k : ['hi', 'en']; };
const LK = kind => kind === 'hi' ? 'h' : kind === 'en' ? 'e' : kind;
const LCLS = kind => kind === 'hi' ? 'h' : kind === 'en' ? 'e' : 'x ' + kind;   // a meaning layer's class in the reader
// the work's meaning languages (those it has a source in); the two in the header capsule (always four places: two meaning
// switches, शब्द, 📖): हिं · En, or with a third language the reader's chosen pair, by default ਪੰ · En in
// an English app and ਪੰ · हिं in a Hindi one
function workKinds(){ return W ? MK().filter(k => ((W.sources || {})[k] || []).length) : []; }
function pairOptions(){ const ks = workKinds(), extra = ks.filter(k => k !== 'hi' && k !== 'en'), out = [];
  extra.forEach(x => { out.push([x, 'en'], [x, 'hi']); }); out.push(['hi', 'en']); for (let a = 0; a < extra.length; a++) for (let b = a + 1; b < extra.length; b++) out.push([extra[a], extra[b]]);
  return out.filter(p => p.every(k => ks.includes(k))); }   // only pairs of languages this work has (Sri Guru Granth Sahib: ਪੰ · En, never a pair with हिं)
// only the languages the work has a meaning in: none for a work without meanings yet (Sri Guru Granth Sahib), one for a work
// with one (its other switch is hidden), two otherwise
function capKinds(){ const ks = workKinds(); if (W && ks.length < 2) return ks; if (ks.filter(k => k !== 'hi' && k !== 'en').length === 0) return ['hi', 'en'];
  const opts = pairOptions(), sel = (S.settings.pair || '').split(','), ok = opts.find(p => p.join(',') === sel.join(','));
  return ok || opts.find(p => p[1] === (langOrder().find(l => l !== 'pa'))) || opts[0]; }
const LBM = kind => kind === 'hi' ? ST('common_hindi_meaning') : kind === 'en' ? ST('common_english_meaning') : TT((LANGS[kind] && LANGS[kind].meaning || {}).name || {hi: kind, en: kind}) + ST('common_meaning_suffix');

/* ---------------- personal store ---------------- */
const LS = 'manas.personal.v1';
let canStore = true;
function newProfile(name){ return {id: 'p' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), name, notes: {}, bm: {}, done: {}, gloss: {}, fix: {}}; }
// a new reader starts in English: English interface and English meaning; हिं adds the Hindi meaning
function defaults(){ const p = newProfile('Me'); return {v: 2, settings: {ui: 'en', layers: {h: false, e: true, w: false, pa: true}, tr: false, size: 21, theme: 'light', lightDefault: 1}, src: {}, w: {}, work: null, profiles: [p], active: p.id, show: [p.id]}; }
let S;
try { S = JSON.parse(localStorage.getItem(LS)); } catch (e) { canStore = false; }
if (!S || !S.profiles) S = defaults();
// timing review (☰ › More settings › Audio timing): on/off, and the starts confirmed, by "<work>:<audio source>" → {item id: [track, seconds]};
// "from": marks loaded from a helper's file and not yet checked by you, "<work>:<source>" → {item id: helper's name} (they are
// heard and shown like yours, but go to the library only after you tap ✓ under the verse); "flags": timing flags a reader set
// while listening, by "<work>:<audio source>". Filled in for every state: this phone's, a file's (older ones have none) and the cloud's.
function fillTiming(){ S.timing = S.timing || {on: false}; ['fix', 'sent', 'from', 'flags', 'lines', 'lsent', 'lundo'].forEach(k => { if (!S.timing[k]) S.timing[k] = {}; }); }
fillTiming();
// Audio timing is a tool for the person checking timings, never left on by chance: it turns itself off when the site is
// opened 12 hours after it was last used, and it never travels in a saved file
if (S.timing.on && Date.now() - (S.timing.used || 0) > 12 * 3600e3) S.timing.on = false;
// Audio timing and the listeners' timing flags are for the admins only (docs/PLAYBOOK.md §8): a phone becomes an admin's when it
// opens the site with ?admin=<pass phrase> (its SHA-256 below; the owner has the phrase), and stays so until turned off in
// ☰ › More settings. A phone that has already sent times to the library is an admin's. The real gate is the timing workflow,
// which takes times only from the admins' GitHub accounts; this keeps the tools out of every other reader's way.
const ADMIN_SHA = 'a4d3fbea4de1915fa89e75d627af5e5936c5012c33fcec376f9aad33fa7fadc4';
if (S.admin == null && Object.keys(S.timing.sent || {}).length) S.admin = 1;
const ADMIN = () => !!S.admin;
if (!ADMIN()) S.timing.on = false;
async function adminFromLink(){
  const q = new URLSearchParams(location.search), pass = q.get('admin'); if (pass == null) return;
  q.delete('admin'); history.replaceState(history.state, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash);   // the phrase never stays in the address bar
  try { const h = [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(pass)))].map(b => b.toString(16).padStart(2, '0')).join('');
    if (h === ADMIN_SHA){ S.admin = 1; save(); toast(ST('settings_audio_timing_on')); } } catch (e) {}
}
function migrate(){
  if ((S.v || 1) < 2) migrate2();
  if (S.settings && !S.settings.ui) S.settings.ui = S.settings.layers && S.settings.layers.e ? 'en' : 'hi';   // an older saved file has no ui: it follows the English meaning
  if (S.v < 3){ // v2 → v3: a reader's own word meanings are filed by language (“awa:राम”); older ones are all Awadhi
    S.profiles.forEach(p => { const n = {}; for (const k in p.gloss || {}) n[k.includes(':') ? k : 'awa:' + k] = p.gloss[k]; p.gloss = n; });
    S.v = 3;
  }
  if (S.settings && S.settings.layers && S.settings.layers.pa === undefined) S.settings.layers.pa = true;   // the Punjabi meaning is on until the reader turns it off (the owner: Gurbani opens with ਪੰ chosen)
  if (S.settings) delete S.settings.rate;   // the playing speed is never kept: every opening starts at 1× (the owner, for elders)
  oneReader(); fillTiming();
}
// One reader per device: there is no list of readers. Older saved data that has several keeps
// everything — their notes, bookmarks, progress, own meanings and corrections are joined into the first one, nothing dropped.
function mergeInto(a, b){
  for (const k in b.notes || {}){ const arr = a.notes[k] = a.notes[k] || []; b.notes[k].forEach(n => { if (!arr.some(m => m.ts === n.ts && m.t === n.t)) arr.push(n); }); }
  for (const k in b.bm || {}) if (!a.bm[k]) a.bm[k] = b.bm[k];
  for (const w in b.done || {}){ const aw = a.done[w] = a.done[w] || {}; for (const pl in b.done[w]){ const ap = aw[pl] = aw[pl] || {}; for (const n in b.done[w][pl]) if (!ap[n]) ap[n] = b.done[w][pl][n]; } }
  for (const k in b.gloss || {}) if (!a.gloss[k]) a.gloss[k] = b.gloss[k];
  for (const k in b.fix || {}) if (!a.fix[k]) a.fix[k] = b.fix[k];
}
function oneReader(){
  if (!S.profiles || !S.profiles.length) return;
  const me = S.profiles.find(p => p.id === S.active) || S.profiles[0];
  ['notes', 'bm', 'done', 'gloss', 'fix'].forEach(k => me[k] = me[k] || {});
  S.profiles.filter(p => p !== me).forEach(p => mergeInto(me, p));
  S.profiles = [me]; S.active = me.id; S.show = [me.id];
}
function migrate2(){
  // v1 → v2: keys gain the work id, per-work positions and plan progress
  const pre = 'manas:';
  S.profiles.forEach(p => {
    const re = o => { const n = {}; for (const k in o || {}) n[k.includes(':') ? k : pre + k] = o[k]; return n; };
    p.bm = re(p.bm); p.notes = re(p.notes);
    const fx = {}; for (const k in p.fix || {}){ const f = p.fix[k]; if (k.startsWith('g')) continue; if (f.v) fx[pre + k] = {v: f.v}; if (f.h != null) fx[pre + 'hi-gitapress:' + k] = {m: f.h}; } p.fix = fx;
    if (p.done && (p.done.M || p.done.N)) p.done = {manas: {M: p.done.M || {}, N: p.done.N || {}}};
  });
  S.w = S.w || {}; S.w.manas = {pos: {}, last: null, org: S.settings.org || 'k'};
  S.src = S.src || {}; S.work = 'manas'; S.v = 2; delete S.pos; delete S.last;
}
migrate();
let CLOUD = null, cloudT = null, cloudBusy = false, cloudAgain = false;
function save(){ S.ts = Date.now(); if (S.timing && S.timing.on) S.timing.used = S.ts; if (canStore){ try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) { canStore = false; } } if (CLOUD){ clearTimeout(cloudT); cloudT = setTimeout(cloudPush, 1500); } }
async function cloudPush(){ if (!CLOUD) return; if (cloudBusy){ cloudAgain = true; return; } cloudBusy = true; try { await CLOUD.set({s: JSON.stringify(S), ts: S.ts || Date.now()}); } catch (e) { if (e && e.code === 'unavailable') setTimeout(cloudPush, 3000 + Math.random() * 2000); } cloudBusy = false; if (cloudAgain){ cloudAgain = false; cloudPush(); } }
async function cloudInit(){
  try {
    if (!window.claude || !window.claude.use) return;
    const [db, user] = await Promise.all([window.claude.use('db'), window.claude.use('user')]);
    if (!db || !user) return; const uid = await user.id(); if (!uid) return;
    const ref = db.doc('data/users/' + uid + '/state'); const snap = await ref.get(); CLOUD = ref;
    if (snap.exists){ const d = snap.data(); if (d && d.s && (d.ts || 0) > (S.ts || 0)){ const X = JSON.parse(d.s); if (X && X.profiles){ S = Object.assign(defaults(), X); migrate(); try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) {} applyState(); } } else if ((S.ts || 0) > (d.ts || 0)) cloudPush(); }
    else if (S.ts) cloudPush();
    canStore = true;
  } catch (e) {}
}
// the language of the app: its own setting (S.settings.ui), chosen with हिं · En on the library, work and vidhi pages;
// turning the English or the Hindi meaning on in the reader sets it too (the layer switch below)
// Inside a work's text (the reader) the words around the verses follow the meanings chosen there:
// English meaning on → English; only the Hindi meaning → Hindi; neither → the app's language.
let CURVIEW = 'library';
// hiOn, paOn: a meaning counts only where the work has one in its capsule
const hiOn = () => !!S.settings.layers.h && (!W || capKinds().includes('hi')), paOn = () => !!S.settings.layers.pa && !!W && capKinds().includes('pa');
// The app speaks Punjabi, Hindi and English (docs/PLAYBOOK.md §7). The reader's languages are kept in the order they were last chosen
// (S.settings.langs; S.settings.ui is the first), and each page speaks the first of them it has: the library has all three, a work
// the languages of its meanings (Gurbani ਪੰ · En, the others हिं · En). So ਪੰ chosen once holds everywhere it can, with no other setting
const UILANGS = ['pa', 'hi', 'en'], LANGNEXT = {pa: ['pa', 'hi', 'en'], hi: ['hi', 'pa', 'en'], en: ['en', 'hi', 'pa']};
const langOrder = () => { const u = LANGNEXT[S.settings.ui] ? S.settings.ui : 'en'; return [...new Set([u].concat((S.settings.langs || []).filter(l => UILANGS.includes(l)), LANGNEXT[u]))]; };
const workLangs = () => { const k = workKinds(); return k.includes('pa') ? UILANGS.filter(l => k.includes(l)) : ['hi', 'en']; };
const pageLangs = () => !W || CURVIEW === 'library' || (['settings', 'bookmarks', 'search', 'downloads'].includes(CURVIEW) && FROMV === 'library') ? UILANGS : workLangs();
const pageLang = () => langOrder().find(l => pageLangs().includes(l));
const LANG = () => CURVIEW === 'reader' ? (S.settings.layers.e ? 'en' : hiOn() ? 'hi' : paOn() ? 'pa' : pageLang()) : pageLang();
const LOCALE = () => ({pa: 'pa-IN', hi: 'hi-IN', en: 'en-IN'})[LANG()];
// only for text made from data (a title's hi/en/pa); fixed words come from ST (strings.json). A name not yet written in Punjabi shows in the reader's next language
function T(hi, en, pa){ const l = LANG(); return l === 'en' ? en : l === 'hi' ? hi : pa || (langOrder().find(x => x !== 'pa') === 'en' ? en : hi); }
// the meanings on are remembered for Gurbani and for the other works apart (S.settings.lay), so that Punjabi in one never leaves the other without
// a meaning: the open work's are S.settings.layers; layerSwap changes them when a work of the other kind opens
const layFam = () => workLangs().includes('pa') ? 'pa' : 'hi';
function layFor(f, cur){ const l = langOrder().find(x => x !== (f === 'pa' ? 'hi' : 'pa')), o = {h: false, e: l === 'en', w: !!cur.w}; if (f === 'hi') o.h = l === 'hi'; o.pa = f === 'pa' ? l === 'pa' || cur.pa !== false : cur.pa !== false; return o; }
function layerSwap(){ const s = S.settings, f = layFam(), k = s.recite && s.preRecite ? 'preRecite' : 'layers'; if (!s.layOf) s.layOf = f; if (s.layOf === f) return;
  s.lay = s.lay || {}; s.lay[s.layOf] = Object.assign({}, s[k]); const n = Object.assign(s.lay[f] || layFor(f, s[k]), {w: !!s[k].w}); s.layOf = f; s[k] = Object.assign({}, n); }
// a language chosen: first in the order; its meaning shows, in this kind of work and (kept for when one opens) in the other. reader: chosen by a meaning switch, which has set this work's own
function chooseLang(l, reader){ const s = S.settings; s.langs = [l].concat(langOrder().filter(x => x !== l)); s.ui = l; s.lay = s.lay || {};
  const here = W ? layFam() : s.layOf || 'hi'; s.layOf = here; for (const f of ['pa', 'hi']){ if (f === here){ if (!reader) Object.assign(s.layers, layFor(f, s.layers)); } else s.lay[f] = layFor(f, s.lay[f] || s.layers); } }
const ME = () => S.profiles.find(p => p.id === S.active) || S.profiles[0];
const SHOWN = () => S.profiles.filter(p => S.show.includes(p.id));
const WS = () => (S.w[W.id] = S.w[W.id] || {pos: {}, last: null, org: 'k'});
const KEY = id => W.id + ':' + id;
const DONE = (p, plan) => ((p.done[W.id] = p.done[W.id] || {})[plan] = p.done[W.id][plan] || {});


/* ---------------- ui helpers ---------------- */
let toastT;
// a toast with one action (e.g. “Continue ▶” after a verse has been played); it stays a little longer and can be tapped
function toastAct(msg, label, fn){ const t = $('#toast'); t.innerHTML = esc(msg) + ' <button class="tact">' + esc(label) + '</button>'; t.classList.add('on', 'act'); t.querySelector('.tact').onclick = () => { t.classList.remove('on', 'act'); fn(); }; clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on', 'act'), 8000); }
// The two capsules (docs/PLAYBOOK.md §7): the dark one (toast) answers a tap — what was just done, or why it could not be —
// and goes by itself; the white one is the reading speaking: where playing ended or the reader is (Finished · Play on ▶,
// Recitation complete, Tour complete, ↑ Go to …, ↓ Back to …), with a way on where there is one.
// a message in the white capsule of "Finished · Play on ▶", without a button
function toastLight(msg, ms){ const t = $('#toast'); t.textContent = msg; t.classList.add('on', 'act'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on', 'act'), ms || 4000); }
function toast(msg){ $('#toast').classList.remove('act'); const t = $('#toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 2600); }
function applyLang(){ applyLang.l = LANG(); document.documentElement.lang = LANG(); if (NATIVE && applyLang.ui !== S.settings.ui){ applyLang.ui = S.settings.ui; nativeSend({type: 'widget', lang: langOrder().find(l => l !== 'pa')}); }   // the iPhone widget follows हिं · En
  // the template's fixed words come from strings.json too: data-s (text), data-s-ph (placeholder), data-s-aria (a screen
  // reader's label, and a tooltip with it; one interface language at a time)
  $$('[data-s]').forEach(el => { el.textContent = ST(el.dataset.s); });
  $$('[data-s-ph]').forEach(el => { el.placeholder = ST(el.dataset.sPh); });
  $$('[data-s-aria]').forEach(el => { const v = ST(el.dataset.sAria); el.setAttribute('aria-label', v); if (el.hasAttribute('title')) el.title = v; }); }
function applyTheme(){ const r = document.documentElement; if (S.settings.theme === 'auto') r.removeAttribute('data-theme'); else r.setAttribute('data-theme', S.settings.theme); r.style.setProperty('--verse-size', S.settings.size + 'px'); r.style.setProperty('--mean-size', Math.round(S.settings.size * 0.78 * 10) / 10 + 'px'); r.style.setProperty('--ui-zoom', (1 + (S.settings.size - 21) * 0.025).toFixed(3));
  const m = document.querySelector('meta[name=theme-color]'); if (m) m.setAttribute('content', S.settings.theme === 'dark' ? '#14130F' : '#2B3A8C'); }   // the phone's own bar dark too at night   // A−/A+ also scale the library and work pages
let FROMV = 'library';   // the page a page was opened from: More settings opened from the library searches the library
function show(id, push = true, from){ { if (from) FROMV = from; else if (id !== CURVIEW && !['settings', 'bookmarks', 'vidhi', 'search', 'downloads'].includes(CURVIEW)) FROMV = CURVIEW; CURVIEW = id; if (LANG() !== applyLang.l) applyLang(); syncLayers(); }   // the page may be in another language than the one left (pageLangs), and so may the work just opened
  if (push && history.state) history.replaceState(Object.assign({}, history.state, {y: scrollY}), '');   // the height of the page left, for Back (not the reader: it returns to its verse)
  $$('.view').forEach(v => v.classList.toggle('on', v.id === id)); if (push) pushNav(snap(id), ''); else history.replaceState(snap(id), ''); if (id !== 'reader') window.scrollTo(0, 0); onView(id); }
// Every page is an entry in the browser's history that carries where you are: the page, the open work and the library
// shelf. Back (the button or the phone's gesture) returns to exactly the previous one — a shelf
// included — and a refresh reopens the same page, because the browser keeps these entries across a reload.
// d: how many pages of this app lie behind this one in the history (0: the page the app was opened on, by a link or a
// refresh of the first page), so ‹ on a work goes back where there is a page to go back to, else to the library
function pushNav(st){ st.d = ((history.state && history.state.d) || 0) + 1; history.pushState(st, ''); }
function snap(v){ return {d: (history.state && history.state.d) || 0, v, w: W ? W.id : null, from: FROMV, lib: libPath.slice(), scope: v === 'search' ? SCOPE : undefined, r: v === 'reader' && R.at ? Object.assign({}, R.at) : undefined}; }
// Back lands where the app puts it (the reader: the verse you left), never at the browser's remembered height: the page is
// drawn again on the way back, often with other heights (another meaning source), so that height is another verse
if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
let popping = Promise.resolve();
async function restore(st){
  closeSheet();
  if (!st || !st.v) st = {v: 'library', w: null, lib: []};
  libPath = Array.isArray(st.lib) ? st.lib.slice() : [];
  if (st.v !== 'library' && st.w && (!W || W.id !== st.w)) await openWork(st.w, true);
  const v = document.getElementById(st.v) && (W || !['home', 'reader', 'bookmarks', 'vidhi'].includes(st.v)) ? st.v : 'library';
  if (v === 'search') setScope(st.scope === 'lib' || !W ? 'lib' : 'text');   // Back to a search: the same kind of search, the query kept
  show(v, false, st.from);   // the page it was opened from too: More settings reopened by Back stays the library's or the work's
  if (v !== 'reader' && st.y > 0) requestAnimationFrame(() => window.scrollTo(0, st.y));   // Back to a list: where it was left
  if (v === 'reader'){ const r = st.r, i = r && W && ID[r.id]; if (i != null && isOrg(r.org)) openReader(r.org, i, false, 0, r.page); else reopenReader(); }   // the reader's own place: a plan day stays that day
}
function back(){ history.back(); }
// Back with a drawer open closes the drawer and stays on the page (its entry is put back)
window.addEventListener('popstate', e => { if ($('#sheet').classList.contains('on')){ closeSheet(); pushNav(snap(CURVIEW), ''); return; } const st = e.state; popping = popping.then(() => restore(st)); });
function onView(id){ if (PL.on) pSub(); backPill();   /* “Back to …” belongs to the reader of the work open: drawn again (or hidden) on every screen */ if (id === 'library') renderLibrary(); if (id === 'home') renderHome(); if (id === 'bookmarks') renderBookmarks(); if (id === 'settings'){ SETSEC = 'dr'; renderSettings(); } if (id === 'downloads') renderDownloads(); if (id === 'vidhi') renderVidhi(); wake(id === 'reader'); if (id === 'search') setTimeout(() => $('#q').focus(), 50); }
$$('[data-back]').forEach(b => b.onclick = back);
$$('[data-go]').forEach(b => b.onclick = () => show(b.dataset.go));
function openSheet(html){ $('#sheetBody').innerHTML = html;
  $$('#sheetBody [data-tour]').forEach(b => b.onclick = () => { closeSheet(); startTour(); }); $('#sheet').classList.add('on'); $('#scrim').classList.add('on'); $('#sheet').scrollTop = 0; }
// the drawer closes by dragging it down (from its handle, or anywhere once it is scrolled to the top), as its handle suggests
(function(){ const sh = $('#sheet'); let y0 = null, dy = 0;
  sh.addEventListener('touchstart', e => { const fromGrab = !!e.target.closest('.grab'); if (!fromGrab && sh.scrollTop > 0) { y0 = null; return; } y0 = e.touches[0].clientY; dy = 0; }, {passive: true});
  sh.addEventListener('touchmove', e => { if (y0 == null) return; dy = e.touches[0].clientY - y0; if (dy > 0){ sh.style.transition = 'none'; sh.style.transform = 'translateY(' + dy + 'px)'; } }, {passive: true});
  sh.addEventListener('touchend', () => { if (y0 == null) return; sh.style.transition = ''; sh.style.transform = ''; if (dy > 80) closeSheet(); y0 = null; dy = 0; });
  sh.querySelector('.grab').addEventListener('click', () => closeSheet());
})();
function closeSheet(){ $('#sheet').classList.remove('on'); $('#scrim').classList.remove('on'); $$('.w.sel, .mw.sel').forEach(w => w.classList.remove('sel')); }
$('#scrim').onclick = () => closeSheet();
function sw(id, label, sub, on, icon){ return '<label class="sw">' + (icon ? '<svg class="swic"><use href="#i-' + icon + '"/></svg>' : '') + '<span' + (icon ? ' style="flex:1"' : '') + '>' + label + (sub ? '<small>' + sub + '</small>' : '') + '</span><span class="tg"><input type="checkbox" id="' + id + '"' + (on ? ' checked' : '') + '><span></span></span></label>'; }

/* The iPhone app (apps/ios, docs/APPS.md) shows this website in its own web view and adds what only an installed app can do.
   Its bridge is window.webkit.messageHandlers.scriptures; NATIVE is null on the website and on Android, so everything below
   marked "iPhone app" is shown only there. To the app: {type: 'reminder', …} (schedule or cancel the daily reminder),
   {type: 'share', text} (the phone's share sheet), {type: 'widget', lang} (the widget's language). From the app:
   window.__native({type: 'reminder-denied'}) when the phone does not allow notifications. */
function nativeSend(msg){ if (NATIVE) try { NATIVE.postMessage(msg); } catch (e) {} }
// what belongs to this phone only (never synced with the reader's other devices): the works downloaded, the daily reminder
const DEVK = 'scriptures-device';
const DEVS = (() => { try { return Object.assign({dl: {}, rem: null}, JSON.parse(localStorage.getItem(DEVK) || '{}')); } catch (e) { return {dl: {}, rem: null}; } })();
function devSave(){ try { localStorage.setItem(DEVK, JSON.stringify(DEVS)); } catch (e) {} }
// inside the store app, whatever address it opened (a shared link has no ?app=): its start address carries ?app=, Android's app
// opens the site with an android-app:// referrer, and an installed app runs standalone. Kept on the phone once seen (the
// Android app and Chrome share the site's storage: a phone with the app needs no "Get the app" in Chrome either)
const IN_APP = (() => { let a = false; try { a = new URLSearchParams(location.search).has('app') || /^android-app:\/\//.test(document.referrer) || matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches; } catch (e) {}
  if (a && !DEVS.app){ DEVS.app = 1; devSave(); } return a || !!DEVS.app || !!NATIVE; })();
const mb = b => ST('downloads_size', {n: b < 1e6 ? Math.max(0.1, Math.round(b / 1e5) / 10) : Math.round(b / 1e6)});
// today's verse (app/verses-<app>.json, made by build.py): day d, local days since 2000-01-01, shows verse d mod the list's length;
// the widget (apps/ios/Widget) counts the same way, so the widget, the reminder and the app agree
const APPID = () => { const a = new URLSearchParams(location.search).get('app') || ''; return /^[a-z0-9-]+$/.test(a) ? a : 'hinduism'; };
const dayNo = (d = new Date()) => Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) - Date.UTC(2000, 0, 1)) / 864e5);
async function todayVerse(){ try { const L = await (await fetch('app/verses-' + APPID() + '.json', {cache: 'no-cache'})).json(); return L.length ? L[dayNo() % L.length] : null; } catch (e) { return null; } }
function findWork(id){ let f = null; (function walk(ns){ (ns || []).forEach(n => { if (n.work === id) f = n; else if (!f) walk(n.children); }); })(LIB); return f; }
/* ☰ › Downloads (iPhone app): a work downloaded is every library file it reads (app/downloads.json), fetched once so the service
   worker keeps them (its LIB cache); it then opens without the internet and takes corrections when the phone is next online.
   Works opened recently are listed under it: what was opened is already readable offline, Download keeps the whole work. */
let DLMAP = null, DLBUSY = {};
async function dlMap(){ if (!DLMAP) try { DLMAP = await (await fetch('app/downloads.json', {cache: 'no-cache'})).json(); } catch (e) { DLMAP = null; } return DLMAP; }
async function downloadWork(id){
  const m = await dlMap(); if (!m || !m.works[id] || DLBUSY[id] != null) return;
  const files = m.shared.concat(m.works[id][1]); let done = 0, bad = 0; DLBUSY[id] = 0; renderDownloads();
  for (let k = 0; k < files.length; k += 6){
    await Promise.all(files.slice(k, k + 6).map(f => fetch('library/' + f + '.json', {cache: 'no-cache'}).then(r => { if (!r.ok) bad++; return r.ok && caches.open('lib-v1').then(c => c.put('library/' + f + '.json', r)); }).catch(() => { bad++; })));
    done = Math.min(files.length, k + 6); DLBUSY[id] = done / files.length; const bar = document.querySelector('[data-dlbar="' + id + '"]'); if (bar) bar.style.width = Math.round(DLBUSY[id] * 100) + '%';
  }
  delete DLBUSY[id];
  if (bad){ toast(ST('downloads_failed')); }
  else { DEVS.dl[id] = {b: m.works[id][0], at: Date.now()}; devSave(); }
  if (CURVIEW === 'downloads') renderDownloads();
}
async function removeDownload(id){
  const m = await dlMap(); delete DEVS.dl[id]; devSave();
  if (m && m.works[id]) try { const c = await caches.open('lib-v1'); await Promise.all(m.works[id][1].map(f => c.delete('library/' + f + '.json'))); } catch (e) {}
  renderDownloads();
}
/* A work opened once stays on the phone for reading offline (the service worker's LIB cache). So that this never fills a phone, works
   are cleared by themselves, on the website and in both apps (docs/PLAYBOOK.md §10, the owner's rules): only when the works saved take
   more than SAVED_MAX; the one unopened the longest first, until they fit; never the open work, one opened in the last SAVED_DAYS
   days, or one the reader downloaded; only online, so nothing goes that cannot come back at once. Only library files go: bookmarks,
   notes, the reading place and settings are kept elsewhere and never touched. Opened again, a work is fetched as the first time. */
const SAVED_MAX = 150e6, SAVED_DAYS = 30;
async function clearOldWorks(max = SAVED_MAX){
  try {
    if (navigator.onLine === false || !window.caches) return [];
    const est = navigator.storage && navigator.storage.estimate ? await navigator.storage.estimate() : {};
    if (est.usage != null && est.usage <= max) return [];   // everything the app keeps is under the limit: nothing to measure
    const at = []; (function walk(ns){ (ns || []).forEach(n => { if (n.work && n.path) at.push([n.path + '/', n.work]); walk(n.children); }); })(LIB); at.sort((a, b) => b[0].length - a[0].length);
    const c = await caches.open('lib-v1'), K = {}, now = Date.now(); let total = 0;
    for (const q of await c.keys()){
      const p = decodeURIComponent(new URL(q.url).pathname).split('/library/')[1] || '', w = at.find(x => p.startsWith(x[0])); if (!w) continue;   // the dictionaries and the shelf are every work's
      const r = await c.match(q), n = r ? (await r.blob()).size : 0, k = K[w[1]] = K[w[1]] || {n: 0, q: []}; k.n += n; k.q.push(q); total += n; }
    if (total <= max) return [];
    const seen = DEVS.seen = DEVS.seen || {}; for (const id in seen) if (!K[id]) delete seen[id];
    for (const id in K) if (!(S.w[id] || {}).at && !seen[id]) seen[id] = now;   // saved, and nothing says when it was opened: its days count from now
    devSave();
    const last = id => Math.max((S.w[id] || {}).at || 0, seen[id] || 0);
    const old = Object.keys(K).filter(id => !(W && W.id === id) && !DEVS.dl[id] && !DLBUSY[id] && now - last(id) > SAVED_DAYS * 864e5).sort((a, b) => last(a) - last(b));
    if (!old.length || !await fetch('library/.ping?' + now, {cache: 'no-store'}).then(() => true, () => false)) return [];   // really online, as openWork asks
    const gone = [];
    for (const id of old){ if (total <= max) break; if (W && W.id === id) continue; for (const q of K[id].q) await c.delete(q); total -= K[id].n; delete seen[id]; gone.push(id); }
    devSave(); return gone;
  } catch (e) { return []; }
}
async function renderDownloads(){
  const m = await dlMap(), body = $('#dlBody'); if (!body) return;
  const title = id => { const n = findWork(id); return n ? TT(n.title) : id; };
  const kept = Object.keys(DEVS.dl).filter(id => findWork(id)), busy = Object.keys(DLBUSY).filter(id => !kept.includes(id));
  const total = kept.reduce((a, id) => a + (DEVS.dl[id].b || 0), 0);
  const recent = Object.keys(S.w || {}).filter(id => findWork(id) && !kept.includes(id) && !busy.includes(id) && S.w[id].at).sort((a, b) => S.w[b].at - S.w[a].at).slice(0, 5);
  const row = (id, meta, end) => '<div class="lrow dlrow"><span class="dlw"><span>' + esc(title(id)) + '</span><small>' + meta + '</small></span>' + end + '</div>';
  const bin = id => '<button class="lbk" data-dlrm="' + esc(id) + '" aria-label="' + esc(ST('downloads_remove') + title(id)) + '"><svg><use href="#i-bin"/></svg></button>';
  let h = '<p class="dlnote">' + ST('downloads_offline_note') + '</p>';
  if (kept.length || busy.length){
    h += '<h2>' + ST('downloads_kept_title') + ' <span class="cnt">' + DEV(kept.length) + (total ? ' · ' + mb(total) : '') + '</span></h2><div class="lcard">' +
      kept.map(id => row(id, mb(DEVS.dl[id].b), '<svg class="dlok" role="img" aria-label="' + ST('downloads_kept_mark') + '"><use href="#i-ok"/></svg>' + bin(id))).join('') +
      busy.map(id => row(id, (m && m.works[id] ? mb(m.works[id][0]) + ' · ' : '') + ST('downloads_busy'), '<span class="dlbar"><span data-dlbar="' + esc(id) + '" style="width:' + Math.round(DLBUSY[id] * 100) + '%"></span></span>')).join('') + '</div>';
  }
  if (recent.length) h += '<h2>' + ST('common_recently_opened') + '</h2><div class="lcard">' +
    recent.map(id => row(id, m && m.works[id] ? mb(m.works[id][0]) : '', '<button class="btn ghost dlget" data-dlget="' + esc(id) + '">' + ST('downloads_get') + '</button>')).join('') + '</div>';
  if (!kept.length && !busy.length && !recent.length) h += '<p class="dlnote">' + ST('downloads_empty') + '</p>';
  h += '<p class="dlnote">' + ST('common_playing_need_internet') + '</p><div style="height:50px"></div>';
  body.innerHTML = h;
  $$('#dlBody [data-dlget]').forEach(b => b.onclick = () => downloadWork(b.dataset.dlget));
  $$('#dlBody [data-dlrm]').forEach(b => b.onclick = () => askYes(ST('downloads_remove_question'), ST('common_yes_remove'), () => removeDownload(b.dataset.dlrm)));
}
/* Daily reading (iPhone app; the library's ☰ › More settings, open when the page opens): the phone itself reminds at the time and on the days chosen,
   with or without the internet. Tapping it opens the work last read where it was left (?resume=1), or today's verse (?today=1). */
const REM0 = {on: false, h: 6, m: 30, days: [1, 1, 1, 1, 1, 1, 1], opens: 'left'};
const rem = () => Object.assign({}, REM0, DEVS.rem || {});
function remSend(){
  const r = rem(), n = S.work && findWork(S.work);
  nativeSend({type: 'reminder', on: r.on, hour: r.h, minute: r.m, days: r.days, title: ST('common_app_name'),
    body: r.opens === 'today' ? ST('settings_reminder_today_verse_message') : n ? ST('settings_reminder_reading_message_work') + TT(n.title) : ST('settings_reminder_reading_message'),
    path: '/?app=' + encodeURIComponent(APPID()) + (r.opens === 'today' ? '&today=1' : '&resume=1')});
}
window.__native = ev => {
  if (ev && ev.type === 'reminder-denied'){ DEVS.rem = Object.assign(rem(), {on: false}); devSave(); if (CURVIEW === 'settings') renderSettings();
    toast(ST('settings_reminder_notification_off')); }
};
// a section of More settings that opens and closes (one open at a time, Shelves open when the page opens): its name and a line
// saying how it is set, so every setting is a tap away rather than a scroll (foldSec)
let SETSEC = 'dr';
const foldSec = (key, name, sum, inner, badge) => '<div class="fold' + (SETSEC === key ? ' open' : '') + '"><button class="foldh" data-fold="' + key + '" aria-expanded="' + (SETSEC === key) + '"><svg class="chev"><use href="#i-chev"/></svg><span class="grow"><span class="fn">' + name + (badge || '') + '</span><small>' + sum + '</small></span></button>' + (SETSEC === key ? '<div class="foldb">' + inner + '</div>' : '') + '</div>';
const iosBadge = () => ' <span class="iosb">' + ST('common_iphone_app') + '</span>';

/* ---------------- wake lock ---------------- */
let wl = null;
// the screen stays on while reading or playing — always, no setting
async function wake(on){ try { if (on && 'wakeLock' in navigator){ if (!wl){ wl = await navigator.wakeLock.request('screen'); wl.addEventListener('release', () => wl = null); } } else if (wl && !PL.on){ await wl.release(); wl = null; } } catch (e) {} }
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && ($('#reader').classList.contains('on') || PL.on)) wake(true); });

/* ---------------- word meanings: one dictionary per language (library/glossary/<lang>.json) ----------------
   A word is looked up in the language of the verse it is in, then in that language's fallbacks
   (languages.json). A work may refine a sense in <work>/glossary.json; a reader's own meaning wins.
   A word with several meanings has them numbered ("senses"); the work's marks (<work>/senses.json: verse → word → number) say
   which the word has in that verse, and only that one is shown (the owner). A word not marked yet shows them all. */
const PUNCT = /[\s।॥|,.;:!?\-—‘’“”'"()\[\]०-९੦-੯0-9½¼¾]/g;   // Devanagari and Gurmukhi digits (and a half, ½, as in ॥१६½॥) are verse numbers, not words
const SVARA = /[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1]/g;   // Vedic accent marks: shown in the text, ignored when looking a word up
function cleanWord(w){ return w.replace(PUNCT, '').replace(SVARA, '').normalize('NFC'); }   // PUNCT takes spaces too: ॥ is kept with its word by a no-break space
function langOf(i){ return (i != null && IT[i] && IT[i].l) || W.lang; }
function langChain(lang){ return [lang].concat((LANGS[lang] || {}).fallback || []); }
async function loadGlossaries(){
  if (!Object.keys(LANGS).length) LANGS = await getJSON('glossary/languages');
  const need = new Set(['hi', 'en']); [W.lang].concat(IT.map(x => x.l).filter(Boolean)).forEach(l => langChain(l).forEach(c => need.add(c)));   // hi, en: the hard words of the meanings
  await Promise.all([...need].filter(c => !GL[c]).map(async c => { try { GL[c] = await getJSON('glossary/' + c); } catch (e) { GL[c] = {}; } }));
  WG = {}; if (W.glossary && !BYPART()){ try { WG = await getJSON(W.path + '/glossary'); } catch (e) {} }
  MARKS = {}; if (W.senses && !BYPART()){ try { MARKS = await getJSON(W.path + '/senses'); } catch (e) {} }   // a work loaded by part: glossary/<part> (loadPart)
}
// a word's lookup form (fold() in tools/text/standard.py): a class nasal before its stop, ꣳ (also as typed, ग्ं) and a
// word-final म् are ं, so गङ्गा finds गंगा and इदम् finds इदं
function fold(w){ return w.replace(/ग्ं/g, 'ं').replace(/ꣳ/g, 'ं').replace(/[ङञणनम]्(?=[कखगघचछजझटठडढतथदधपफबभ])/g, 'ं').replace(/म्$/, 'ं'); }
function foldIndex(d){ if (!d) return null; if (!d.__fold){ const f = {}; for (const k in d){ const g = fold(k); if (!(g in f)) f[g] = d[k]; } Object.defineProperty(d, '__fold', {value: f}); } return d.__fold; }
function dictEntry(lang, w){
  const e = (WG[lang] && WG[lang][w]) || (GL[lang] && GL[lang][w]); if (e) return e;
  const f = fold(w); return (foldIndex(WG[lang]) || {})[f] || (foldIndex(GL[lang]) || {})[f] || null;
}
// the numbers marked for word w of verse i: its n-th time there (a word said twice may mean two things), or every time (n not given)
let MARKS = {};
function marked(i, w, n){
  const m = i != null && IT[i] && MARKS[IT[i].id]; if (!m) return null; const a = k => [].concat(m[k] || []);
  if (n) return a(w + '@' + n).concat(m[w + '@' + n] ? [] : a(w));
  return m[w] ? Object.keys(m).filter(k => k === w || k.startsWith(w + '@')).flatMap(a) : null;   // a word whose first time is not marked shows them all
}
function inVerse(e, ids){
  if (!e || !e.senses) return e; const S = ids && ids.length ? e.senses.filter(s => ids.includes(s.id)) : e.senses, o = Object.assign({}, e); delete o.senses;
  for (const k of ['hi', 'en', 'pa', 'g', 'r']) if (S.length && S.every(s => s[k])) o[k] = S.map(s => s[k]).join(' / ');
  if (S.length < e.senses.length && (e.r || '').includes(' / ')) delete o.r;   // roots of several meanings, not told apart: none is said of one
  return o;
}
function lookup(w, lang, i, n){
  w = cleanWord(w); if (!w) return null; lang = lang || W.lang; const ids = marked(i, w, n);
  const chain = langChain(lang);
  for (const c of chain){
    for (const p of SHOWN()) if (p.gloss[c + ':' + w]) return Object.assign({w, lang: c, mine: p.name}, inVerse(dictEntry(c, w), ids) || {}, p.gloss[c + ':' + w]);
    const e = inVerse(dictEntry(c, w), ids); if (e) return Object.assign({w, lang: c}, e);
  }
  for (const c of chain){ const L = LANGS[c] || {};
    for (const sfx of L.suffixes || []){ if (w.length > sfx.length + 1 && w.endsWith(sfx)){ const b = w.slice(0, -sfx.length); for (const st of L.stems || ['']){ const e = inVerse(dictEntry(c, b + st)); if (e) return Object.assign({w, lang: c, possible: b + st}, e); } } } }
  return {w, lang, none: true};
}
function wordsHTML(line){
  line = line.replace(/\s+(।|॥)/g, ' $1');
  const halves = line.split(/(?<=[।॥])\s+(?=[^\s।॥०-९੦-੯(])/).reduce((a, h) => { if (a.length && /^[।॥\s]+$/.test(a[a.length - 1])) a[a.length - 1] += ' ' + h; else a.push(h); return a; }, []);
  return halves.map(hf => '<span class="half">' + hf.split(/( +)/).map(tok => { if (/^ +$/.test(tok) || !cleanWord(tok)) return esc(tok); const m = tok.match(/^(.*?)( .*)?$/); return '<span class="w">' + esc(m[1]) + '</span>' + esc(m[2] || ''); }).join('') + '</span>').join(' ');
}
/* the hard words of our meanings: a word of a Hindi or English meaning whose entry in that language's dictionary
   (the work's own glossary first, then glossary/hi.json or en.json) has "hard": true is faintly underlined and opens its meaning like a verse word. A joined
   ending (मनमें, विषयोंसे, आसक्तियोंको), a name's जी (विभीषणजीने) or an English plural, tense or 's is looked through to the entry. */
const HARD_RE = {hi: /[\u0900-\u0963\u0966-\u097F\u200C\u200D]+/g, en: /[A-Za-zÀ-ɏḀ-ỿ]+(?:[’'][A-Za-zÀ-ɏḀ-ỿ]+)*/g};
const HI_POST = ['वाला', 'वाली', 'वाले', 'में', 'से', 'को', 'का', 'की', 'के', 'ने', 'पर', 'तक'];
// The word itself, or without its postposition or a name's जी, comes first: when one of them is in the dictionary, it decides
// (a hard entry is underlined; a plain one is a plain word: परे "beyond" is never taken for परा "supreme"). Only a word
// with no entry of its own is looked through as a plural (देवियों → देवी before शक्तियों → शक्ति), the first form found deciding.
function hardBase(w){
  w = w.replace(/[\u200C\u200D]/g, '');   // a joiner (जाम्बवान्‌ने) is not part of the word
  const base = [w].concat(HI_POST.filter(p => w.length > p.length + 1 && w.endsWith(p)).map(p => w.slice(0, -p.length)));
  return base.concat(base.filter(x => x.length > 3 && x.endsWith('जी')).map(x => x.slice(0, -2)));   // विभीषणजीने → विभीषण
}
const hardPlural = x => [x.replace(/ियों$/, 'ी'), x.replace(/ियों$/, 'ि'), x.replace(/ियाँ$/, 'ी'), x.replace(/ियाँ$/, 'ि'), x.replace(/एँ$/, ''), x.replace(/ओं$/, ''), x.replace(/ों$/, ''), x.replace(/ों$/, 'ा'), x.replace(/ें$/, ''), x.replace(/ें$/, 'ा'), x.replace(/े$/, 'ा')].filter(y => y !== x);
function hardForms(w, lang){
  if (lang === 'en'){ const x = w.toLowerCase().replace(/[’']s$/, ''); return [x, x.replace(/ies$/, 'y'), x.replace(/es$/, ''), x.replace(/s$/, ''), x.replace(/ed$/, ''), x.replace(/ed$/, 'e'), x.replace(/ing$/, ''), x.replace(/ing$/, 'e'), x.replace(/ly$/, '')]; }
  const base = hardBase(w); return base.concat(base.flatMap(hardPlural));
}
function hardKey(w, lang){
  const Ds = [WG[lang], GL[lang]].filter(Boolean), ent = k => { for (const D of Ds) if (D[k]) return D[k]; return null; };
  if (lang === 'en'){ for (const k of hardForms(w, lang)){ const e = ent(k); if (e) return e.hard ? k : null; } return null; }
  const base = hardBase(w);
  for (const k of base){ const e = ent(k); if (e && e.hard) return k; }
  if (base.some(ent)) return null;   // a word with an entry of its own is a plain word
  for (const x of base) for (const k of hardPlural(x)){ const e = ent(k); if (e) return e.hard ? k : null; }
  return null;
}
function hardWords(html, lang){   // html is already escaped; only whole words outside the tags are wrapped
  const re = HARD_RE[lang]; if (!re || !(GL[lang] || WG[lang])) return html;
  return html.split(/(<[^>]*>|&[a-z#0-9]+;)/).map((s, k) => k % 2 ? s : s.replace(re, w => { const key = hardKey(w, lang); return key ? '<span class="mw" data-mw="' + esc(key) + '" data-ml="' + lang + '">' + w + '</span>' : w; })).join('');
}
function wordList(lines){ const seen = new Set(), out = []; lines.forEach(l => l.split(/\s+/).forEach(t => { const w = cleanWord(t); if (w && !seen.has(w)){ seen.add(w); out.push(w); } })); return out; }
function wbHTML(lines, lang, i){
  return '<div class="wb">' + wordList(lines).map(w => { const g = lookup(w, lang, i); if (!g || g.none) return ''; const m = (g.pa && layerOn('pa') ? '<span class="gur">' + esc(g.pa) + '</span> · ' : '') + esc(g.hi || '') + (g.en ? ' <span class="en">' + (g.hi ? '· ' : '') + esc(g.en) + '</span>' : '') + (g.possible ? ' <span class="q">(' + esc(g.possible) + ')</span>' : ''); return '<span class="ww w" data-w="' + esc(w) + '">' + esc(w) + '</span><span class="wm">' + m + '</span>'; }).join('') + '</div>';
}
// Editing a meaning (glossEdit, editSheet) stays in the code, but no button offers it (the owner: no one edits, and taking
// readers' edits into the library is cumbersome); a reader's earlier edits still show and can still be removed
const EDITS = false;
// The word's sheet: the word with its language beside it, then what a reader looks for first (its parts, then its meaning in
// Punjabi, Hindi, English), and last, for the advanced reader, its root. The grammar (g) stays in the data and the checks,
// but the sheet does not show it (the owner)
const GRAMMAR = false;
function wordSheet(raw, alt, lang, i, n){
  const w = cleanWord(raw); if (!w) return; const g = (alt && alt[w]) || lookup(raw, lang, i, n);
  const ln = g && !g.none && g.lang && LANGS[g.lang] ? ' <span class="wlang">(' + esc(TT(LANGS[g.lang].name).replace(/ \(.*\)$/, '')) + ')</span>' : '';
  let h = '<div class="shead"><h2>' + esc(w) + ln + '</h2></div>';   // the word and its language stay on top, the details scroll (the owner)
  if (g && !g.none){
    if (g.possible) h += '<p class="small muted">' + ST('word_possible_root') + '<b>' + esc(g.possible) + '</b></p>';
    const row = (k, v, c) => '<dt>' + k + '</dt><dd' + (c ? ' class="' + c + '"' : '') + '>' + v + '</dd>';
    // a word's meaning only in the languages the work has meanings in (the owner: no Hindi in the Granth, whose meanings are Punjabi and English)
    const roots = (g.r || '').split(' / '), root = roots.every(x => x === roots[0]) ? roots[0] : g.r;   // a root per sense; the same one for every sense is said once
    const mk = l => !W || !W.sources || ((W.sources[l] || []).length > 0);
    h += '<dl class="kv">' + (g.p && g.p.length ? row(ST('word_part'), g.p.map(x => '<b>' + esc(x[0]) + '</b> (' + esc(x[1]) + ')').join(' + ')) : '')
      + (g.pa && mk('pa') ? row(ST('word_punjabi'), esc(g.pa), 'gur') : '') + (g.hi && mk('hi') ? row(ST('word_hindi'), esc(g.hi)) : '') + (g.en ? row(ST('word_english'), esc(g.en), 'lat') : '')
      + (root && root !== w ? row(ST('word_root'), esc(root)) : '') + (GRAMMAR && g.g ? row(ST('word_grammar'), esc(g.g)) : '') + '</dl>';
  }
  else h += '<p class="small muted">' + ST('word_no_meaning') + '</p>';
  if (EDITS) h += '<div class="acts"><button class="btn small ghost" id="gEdit">' + (g && !g.none ? ST('word_edit_meaning') : ST('word_add_meaning')) + '</button></div>';
  openSheet(h); if ($('#gEdit')) $('#gEdit').onclick = () => glossEdit(w, lang || W.lang);
}
function glossEdit(w, lang){
  const me = ME(), key = lang + ':' + w, cur = me.gloss[key] || {}, base = inVerse(dictEntry(lang, w)) || {};
  openSheet('<h2>' + ST('word_edit_title') + esc(w) + '</h2><div class="field"><label>' + ST('common_hindi_meaning') + '</label><input id="gh" value="' + esc(cur.hi || base.hi || '') + '"></div><div class="field"><label>' + ST('common_english_meaning') + '</label><input id="ge" class="lat" value="' + esc(cur.en || base.en || '') + '"></div><p class="small muted">' + ST('word_saved_as', {name: esc(me.name)}) + '</p><div class="acts"><button class="btn" id="gSave">' + ST('common_save') + '</button>' + (me.gloss[key] ? '<button class="btn ghost" id="gDel">' + ST('word_remove_my_meaning') + '</button>' : '') + '</div>');
  $('#gSave').onclick = () => { me.gloss[key] = {hi: $('#gh').value.trim(), en: $('#ge').value.trim()}; save(); closeSheet(); toast(ST('word_meaning_saved')); refreshReader(); };
  if ($('#gDel')) $('#gDel').onclick = () => { delete me.gloss[key]; save(); closeSheet(); refreshReader(); };
}

/* ---------------- work structure ---------------- */
// the numbered pages (the Angs) that begin inside a verse: verse index → [[line, page number], …] (work.json views → at,
// line); a page begins at a line of its verse, and the footer names the page of the line at the top of the screen
let PGL = null;
function pageLines(){
  if (PGL) return PGL; PGL = new Map();
  const v = GROUPINGS.find(x => x.at && x.line); if (!v) return PGL;
  v.at.forEach((id, n) => { const i = ID[id]; if (i != null && v.line[n] > 0){ if (!PGL.has(i)) PGL.set(i, []); PGL.get(i).push([v.line[n], n + 1]); } });
  return PGL;
}
function lineEl(i, k){ const el = document.getElementById('v' + i); return el && el.querySelectorAll('.vtext p')[k]; }
// scroll so that line k of verse i is just below the top bar (a page that begins inside a verse)
function scrollToLine(i, k){ const p = lineEl(i, k); if (!p) return; window.scrollTo({top: Math.max(0, p.getBoundingClientRect().top + scrollY - $('#reader .bar').getBoundingClientRect().bottom - 6), behavior: 'auto'}); }
// the page the line at the top of the screen is on, in a work whose pages begin inside verses; else null
// the page (Ang) a verse begins on, from the work's page index (views → "at": each page's first verse), for a verse whose
// section is not its page: the Japji's and the Sukhmani's verses inside the Granth keep their own sections (a19.salok)
function atPage(i){
  const v = W.partitions.find(x => Array.isArray(x.at)); if (!v) return 0;
  let lo = 0, hi = v.at.length - 1, r = 0; while (lo <= hi){ const m = (lo + hi) >> 1; if ((ID[v.at[m]] ?? Infinity) <= i){ r = m + 1; lo = m + 1; } else hi = m - 1; }
  return r;
}
// the stretch of numbered page n (an Ang): from line x of verse a to before line y of verse b (a page begins and ends inside verses)
function pageSpan(n){
  const v = GROUPINGS.find(x => x.at && x.line); if (!v || !(n >= 1 && n <= v.at.length)) return null;
  const a = ID[v.at[n - 1]], z = n < v.at.length ? ID[v.at[n]] : IT.length, y = n < v.at.length ? v.line[n] : 0; if (a == null || z == null) return null;
  return y > 0 ? {a, x: v.line[n - 1], b: z, y} : {a, x: v.line[n - 1], b: z - 1, y: IT[z - 1].v.length};
}
function pageAtTop(i){
  const L = pageLines().get(i); if (!pageLines().size) return null;
  let n = +SNUM(IT[i].s) || atPage(i); if (!L) return n;
  const top = $('#reader .bar').getBoundingClientRect().bottom + 12;
  for (const [k, pg] of L){ const p = lineEl(i, k); if (p && p.getBoundingClientRect().top <= top) n = pg; }
  return n;
}
let PAGES = [], itemPage = null, PARTS = [], TOPICS = [], topicAt = new Map(), PLANS = [], PLAN = {}, pauseAfter = {}, GROUPINGS = [], GROUPING = {}, GROUP = {};
function buildWork(){
  applyTypes();
  IT = W.items; ID = {}; IT.forEach((x, i) => ID[x.id] = i);
  PAGES = []; itemPage = new Int32Array(IT.length); let cur = null;
  IT.forEach((it, i) => { if (!cur || cur.k !== it.p || cur.s !== it.s){ cur = {k: it.p, s: it.s, from: i, to: i}; PAGES.push(cur); } cur.to = i; itemPage[i] = PAGES.length - 1; });
  PARTS = BOOK().list.map((p, k) => { let a = -1, b = -1; IT.forEach((x, i) => { if (x.p === k){ if (a < 0) a = i; b = i; } }); return Object.assign({k, a, b}, p); });
  // the blue titles in reading order: the work's topics, and each verse's own title (a shabad's first line); where a topic
  // begins at a titled verse, the topic's name is the blue title
  TOPICS = (W.topics || []).map(t => Object.assign({}, t, {i: ID[t.id]})).filter(t => t.i != null); const topicIds = new Set(TOPICS.map(t => t.id));
  TOPICS = TOPICS.concat(IT.map((x, i) => x.vt && !topicIds.has(x.id) && Object.assign({id: x.id, i}, x.vt)).filter(Boolean)).sort((x, y) => x.i - y.i);
  TOPICS.forEach((t, n) => { const nx = TOPICS[n + 1]; const pe = PARTS[IT[t.i].p].b; t.end = nx && nx.i - 1 <= pe ? nx.i - 1 : pe; });
  topicAt = new Map(TOPICS.map(t => [t.i, t]));
  PLANS = W.partitions.filter(p => p.kind === 'plan').map(p => Object.assign({}, p, {ends: p.end.map(id => ID[id])}));
  PLAN = {}; PLANS.forEach(p => PLAN[p.id] = p);
  pauseAfter = {}; PLANS.forEach(p => p.ends.forEach((e, n) => (pauseAfter[e] = pauseAfter[e] || []).push([p.id, n + 1])));
  // a work's other classifications beside its parts (work.json → partitions of kind grouping; docs/LIBRARY.md §2): named groups of verses, each read
  // on its own (the Granth's writers: the reader "writer.bhagat-kabir" shows only Bhagat Kabir Ji's verses, in the Granth's
  // order), and numbered pages that open where they begin (its Angs, read in their part)
  GROUPINGS = W.partitions.filter(p => p.kind === 'grouping'); GROUPING = {}; GROUP = {}; PGL = null;
  GROUPINGS.forEach(v => { GROUPING[v.id] = v; (v.groups || []).forEach(g => g.list.forEach(m => {
    const key = v.id + '.' + m.id, list = m.items.map(id => ID[id]).filter(i => i != null), pgs = [...new Set(list.map(i => itemPage[i]))];
    GROUP[key] = {key, m, list, set: new Set(list), ix: new Map(list.map((i, n) => [i, n])), pgs, pos: new Map(pgs.map((p, n) => [p, n]))}; })); });
  bmGroup();
}
// the bookmarked verses as a reading of their own (GROUP.bm, read like a writer's verses): every verse as the reader shows it,
// with its meanings, words and ▶, in the work's order, each part and section title the verses in it. Made again each
// time it is opened from Bookmarks & notes, so a bookmark set or removed meanwhile is in it (or not)
// part: one part's bookmarks only (Bookmarks & notes › a part's Read ›); none: every bookmark
function bmGroup(part){
  const pre = W.id + ':', set = new Set();
  for (const p of SHOWN()) for (const k in p.bm) if (k.startsWith(pre) && ID[k.slice(pre.length)] != null && (part == null || IT[ID[k.slice(pre.length)]].p === part)) set.add(ID[k.slice(pre.length)]);
  const list = [...set].sort((a, b) => a - b), pgs = [...new Set(list.map(i => itemPage[i]))];
  delete GROUP.bm; if (!list.length) return null;
  return GROUP.bm = {key: 'bm', m: {hi: 'बुकमार्क', en: 'Bookmarks', pa: 'ਬੁੱਕਮਾਰਕ'}, list, set, ix: new Map(list.map((i, n) => [i, n])), pgs, pos: new Map(pgs.map((p, n) => [p, n]))};
}
const RG = () => GROUP[R.org] || null;   // the group the reader shows (a writer), or none
const GNAME = o => TT(GROUP[o].m);
const isOrg = o => o === 'k' || !!PLAN[o] || !!GROUP[o];
// what the reader shows, by name: the part, the plan's day, or the group (a writer)
const RNAME = () => R.org === 'k' ? KNAME(R.n) : GROUP[R.org] ? GNAME(R.org) : VN(R.n);
// a group's first verse from a on, up to b (none: -1)
function gFirst(g, a, b){ let lo = 0, hi = g.list.length; while (lo < hi){ const m = (lo + hi) >> 1; if (g.list[m] < a) lo = m + 1; else hi = m; } return lo < g.list.length && g.list[lo] <= b ? g.list[lo] : -1; }
function topicOf(i){ let lo = 0, hi = TOPICS.length - 1, r = null; while (lo <= hi){ const m = (lo + hi) >> 1; if (TOPICS[m].i <= i){ r = TOPICS[m]; lo = m + 1; } else hi = m - 1; } return r && IT[r.i].p === IT[i].p ? r : null; }
function dayRange(plan, n){ const P = PLAN[plan]; return [n === 1 ? 0 : P.ends[n - 2] + 1, P.ends[n - 1]]; }
function dayOf(plan, i){ const P = PLAN[plan]; for (let n = 1; n <= P.n; n++){ if (i <= P.ends[n - 1]) return n; } return P.n; }
const BOOK = () => W.partitions[0];   // the book's own partition (kind "book"); the reading plans and groupings follow it
const KNAME = k => TT(BOOK().list[k]);
const TNAME = t => TT(t);
// a plan's day by the plan's own word for it (a plan partition's unit: the Mānas's विश्राम / Vishram, a Saptāha's दिन / Day):
// "Vishram 3", "तीसरा विश्राम", "Day 3", "तीसरा दिन"; o is the plan (the one open in the reader when not given)
const UNIT = o => (PLAN[o || R.org] || {}).unit || {hi: 'विश्राम', en: 'Vishram'};
const VN = (n, o) => { const u = UNIT(o); return T((ORDH[n] || DEV(n)) + ' ' + u.hi, u.en + ' ' + n); };
const PNAME = id => TT(PLAN[id].long);

/* ---------------- labels ---------------- */
// A verse's number is its citation `c` (work.json → cite; tools/text/cite.py): "106.3", "2.1.1", "1.15", "3क". The exporter
// writes it into every verse, so the reader, the player, Resume, the footer and the number search show and find one number.
const CIT = it => it.c != null ? it.c : (it.n || '');
function vNum(n){ return n && !/^u/.test(n) ? DEV(n) : ''; }
function vLabel(it){ const n = vNum(CIT(it)); return TYPE[it.y] + (n ? ' ' + n : ''); }
// a section counted by number has a name only where the work gives one (the Mānas: work.json → cite.sec, "Doha")
const SECW = () => W && W.cite && W.cite.sec ? TT(W.cite.sec) : '';
// a numbered section's number: the number its id ends with ("106"; the Valmiki's "sundara.15" → 15), none for a named section
const SNUM = s => { const m = /(\d+)$/.exec(s || ''); return m && +m[1] && !SECN(s) ? String(+m[1]) : ''; };
const isNum = s => !!SECW() && !!SNUM(s);
// a work may name its sections (work.json → "sections": {section id: {hi, en}}, e.g. bala.1 → सर्ग १ / Sarga 1)
const SECN = s => W && W.sections && W.sections[s] ? TT(W.sections[s]) : '';
const hasSec = p => isNum(p.s) || !!SECN(p.s);
// two section labels as one range: the same words before a number are written once (Sarga 1–3, सर्ग १–३)
function secSpan(la, lb){ if (la === lb) return la; const x = /^(.*?)([0-9०-९੦-੯]+)$/.exec(la), y = /^(.*?)([0-9०-९੦-੯]+)$/.exec(lb); return x && y && x[1] === y[1] ? la + '–' + y[2] : la + ' – ' + lb; }
function secLabel(p){ if (SECN(p.s)) return SECN(p.s); if (isNum(p.s)) return SECW() + ' ' + DEV(SNUM(p.s)); const a = IT[p.from], z = IT[p.to]; if (a.y === z.y && vNum(CIT(a)) && vNum(CIT(z))) return TYPE[a.y] + ' ' + vNum(CIT(a)) + (CIT(z) !== CIT(a) ? '–' + vNum(CIT(z)) : ''); // a section that ends as it began (the Śiva Āratī: its refrain, the stanzas, the refrain again) runs to the last verse of
  // another label, so it reads like every other ("Refrain (tek) – Stanza 7"), never as its first verse alone
  let k = p.to; while (k > p.from && vLabel(IT[k]) === vLabel(a)) k--;
  return k === p.from ? vLabel(a) : vLabel(a) + ' – ' + vLabel(IT[k]); }
// names joined with " · ", a name said once where a part and its one section share it (the Gītā Dhyānam, the Argalā Stotram)
const joinPlace = xs => xs.filter((x, k) => x && x !== xs[k - 1]).join(' · ');
// a verse's place (bookmarks, notes, search results, the verse menu, the to-hear list): its part, a named section, and the
// player's label, the citation (“Bal Kand · Verse 106.3”, “Dhoop Aarti · Namaskarashtak · Stanza 1”), as Resume says it, so a
// verse is called by one number everywhere; a section named as its verse (the Japji's Pauri 12) is said once
function itemLabel(i){ return joinPlace([KNAME(IT[i].p), SECN(PAGES[itemPage[i]].s), playLabel(i)]); }
function spanLabel(a, b){
  const pa = PAGES[itemPage[a]], pb = PAGES[itemPage[b]];
  if (SECN(pa.s) && SECN(pb.s)) return secSpan(secLabel(pa), secLabel(pb));
  if (isNum(pa.s) && isNum(pb.s)) return SECW() + ' ' + DEV(SNUM(pa.s)) + (pb.s !== pa.s ? '–' + DEV(SNUM(pb.s)) : '');
  const la = hasSec(pa) ? secLabel(pa) : vLabel(IT[a]), lb = hasSec(pb) ? secLabel(pb) : vLabel(IT[b]);
  if (la === lb) return la;
  if (IT[a].y === IT[b].y && !hasSec(pa) && !hasSec(pb) && vNum(CIT(IT[a])) && vNum(CIT(IT[b]))) return TYPE[IT[a].y] + ' ' + vNum(CIT(IT[a])) + '–' + vNum(CIT(IT[b]));
  return la + ' – ' + lb;
}
// a part and what of it is read ("Bal Kand: Doha 1–30"); a part read whole under its own name (the Durgā Saptaśatī's Argala Stotram) is named once
const partSpan = (k, x, y) => { const l = spanLabel(x, y); return k === l ? k : k + ': ' + l; };
function rangeDesc(a, b){ const ka = KNAME(IT[a].p), kb = KNAME(IT[b].p); if (ka === kb) return esc(partSpan(ka, a, b)); let h = '', p = IT[a].p; while (p <= IT[b].p){ const x = Math.max(a, PARTS[p].a), y = Math.min(b, PARTS[p].b); h += (h ? '<br>' : '') + esc(partSpan(KNAME(p), x, y)); p++; } return h; }

/* ---------------- personal sources: a meaning or commentary file kept on this phone only ----------------
   The owner's own copy of a source that is not ours to publish (e.g. a commentary still under copyright) is made into a file
   {kind: "scriptures-source", work, source: {id, lang, title, cm?}, m, p?} outside the library and opened here
   (☰ › Bookmarks & notes › My file › Open). It is kept in this browser's IndexedDB, never sent anywhere, and joins the work's
   sources first, so it is the default meaning of its language (or a commentary to choose); Sources can remove it. */
const PERS = {db: null, src: {}};
function persDB(){ if (PERS.db) return PERS.db; return PERS.db = new Promise((ok, no) => { try { const r = indexedDB.open('scriptures-personal', 1); r.onupgradeneeded = () => r.result.createObjectStore('src'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); } catch (e) { no(e); } }); }
async function persTx(mode, fn){ const db = await persDB(); return new Promise((ok, no) => { const t = db.transaction('src', mode), st = t.objectStore('src'), r = fn(st); t.oncomplete = () => ok(r && r.result); t.onerror = () => no(t.error); }); }
async function persOf(work){ try { const all = await persTx('readonly', st => st.getAll()); return (all || []).filter(x => x && x.work === work); } catch (e) { return []; } }
// the work's personal sources join its own, first in their language (the default there) or among its commentaries
async function persJoin(){ if (!W) return; const w = W, list = await persOf(w.id); if (W !== w) return;
  w.sources = w.sources || {}; PERS.src = {};
  list.forEach(x => { const s = x.source, kind = s.cm ? 'cm' : s.lang; PERS.src[s.id] = x;
    const meta = {id: s.id, lang: s.lang, title: s.title, personal: true, footnotes: !!(x.footnotes && Object.keys(x.footnotes).length) || Object.values(x.m || {}).some(v => Array.isArray(v) && v[1] && v[1].length)};
    const l = (w.sources[kind] = (w.sources[kind] || []).filter(o => o.id !== s.id)); l.unshift(meta); }); }
function persValid(X){ return X && X.kind === 'scriptures-source' && typeof X.work === 'string' && X.source && /^[a-z]{2,3}-[a-z0-9-]+$/.test(X.source.id || '') && X.source.lang && X.source.title && X.m && typeof X.m === 'object'; }
async function persAdd(X){
  if (!persValid(X)){ toast(ST('settings_source_file_invalid')); return; }
  try { await persTx('readwrite', st => st.put(X, X.work + '/' + X.source.id)); } catch (e) { toast(ST('settings_source_keep_failed')); return; }
  toast(TT(X.source.title) + ST('settings_source_added_suffix'));
  if (!X.source.cm){ S.settings.layers[LK(X.source.lang)] = true; S.settings.recite = false; save(); }   // its meaning shows at once
  if (W && W.id === X.work){ await persJoin(); await loadSources('meanings'); IDX = null; syncLayers(); if (CURVIEW === 'reader') refreshReader(); }
}
async function persRemove(id){ if (!W) return; try { await persTx('readwrite', st => st.delete(W.id + '/' + id)); } catch (e) {}
  for (const k in W.sources) W.sources[k] = W.sources[k].filter(o => !(o.personal && o.id === id)); delete PERS.src[id];
  await loadSources('meanings'); IDX = null; syncLayers(); toast(ST('settings_source_removed')); }

/* ---------------- sources: meanings, commentaries and audio ---------------- */
function srcList(kind){ return ((W.sources || {})[kind] || []).filter(s => s.status !== 'draft' || S.timing.on); }   // a draft recording is heard only while reviewing timings
// the commentaries ("cm") are chosen apart (cmOn below); the other kinds start on their first source
// a single recording is never Off: its menu is not offered, so Off could not be undone
function srcChoice(kind){ const list = srcList(kind); const sel = ((S.src[W.id] || {})[kind]); if (sel === 'off' && !(kind === 'au' && list.length < 2)) return null; return (list.find(s => s.id === sel) || list[0] || null); }
// one commentary written in two languages or more (hi-scriptures, en-scriptures) is one choice, and the reader shows it in
// the languages lit in the capsule (the owner: the language is the capsule's to choose); a commentary in one language shows in it
const cmName = s => s.personal ? s.id : s.id.slice(s.id.indexOf('-') + 1);
const cmSet = s => srcList('cm').filter(o => cmName(o) === cmName(s));
// the commentaries turned on (☰ › More settings › Sources, a switch each; all off at first), each by its first source, in the work's
// order; kept in S.src[work].cm as source ids in the order they were turned on (an older file has one id, or 'off')
const cmIds = () => { const x = (S.src[W.id] || {}).cm; return Array.isArray(x) ? x : x && x !== 'off' ? [x] : []; };
const cmAll = () => srcList('cm').filter(s => cmSet(s)[0] === s);
const cmIs = s => cmIds().some(id => cmSet(s).some(o => o.id === id));
const cmOn = () => cmAll().filter(cmIs);
const cmTitle = s => TT(s.title).replace(/ \([^()]*\)$/, '');   // its language is said beside its switch, not in its name
function cmSwitch(s, on){ const c = S.src[W.id] = S.src[W.id] || {}, l = cmIds().filter(id => !cmSet(s).some(o => o.id === id)); if (on) l.push(s.id);
  if (l.length) c.cm = l; else delete c.cm; if (c.cmo) delete c.cmo[cmName(s)]; save(); }
// with two or more on, each is a row under the verse with its name, opened and closed by a tap (the owner); what is open is kept for the
// whole work, so it is opened once, not at every verse. Until tapped, the first one turned on is open and the others closed
const cmOpen = s => { const o = ((S.src[W.id] || {}).cmo || {})[cmName(s)], f = cmIds()[0]; return o != null ? o : cmSet(s).some(x => x.id === f); };
function cmFold(btn){ const k = btn.dataset.k, s = cmOn().find(x => cmName(x) === k); if (!s) return; const open = !cmOpen(s), c = S.src[W.id], y = btn.getBoundingClientRect().top;
  (c.cmo = c.cmo || {})[k] = open; save();
  $$('#reader .cmh').forEach(b => { if (b.dataset.k === k) b.setAttribute('aria-expanded', open); }); $$('#reader .cmb').forEach(d => { if (d.dataset.k === k) d.hidden = !open; });
  window.scrollBy(0, btn.getBoundingClientRect().top - y); }   // the same row in every verse above opened too: the row tapped stays under the finger
// only: 'au' the recording alone (all the work's page needs), 'meanings' the meaning sources alone; nothing: both. The
// sources are fetched together, not one after another; ALT keeps each kind's sources in their listed order.
let PREAU = null;   // the recording fetched alongside the work (openWork), taken by loadSources if it is still the one chosen
async function loadSources(only){
  if (!Object.keys(LANGS).length) LANGS = await getJSON('glossary/languages');   // the meaning languages are listed there
  if (!BOOKS.books && (W.sources || {}).pa) try { BOOKS = await getJSON('books'); } catch (e) {}
  // a work loaded by part starts each meaning source empty; loadPart fills in each part it opens
  const get = async c => c.personal ? (PERS.src[c.id] ? {meta: c, id: c.id, title: c.title, m: PERS.src[c.id].m, p: PERS.src[c.id].p || {}} : null) : BYPART() ? {meta: c, id: c.id, title: c.title, m: {}, p: {}, got: new Set()} : Object.assign({meta: c}, await getJSON(W.path + '/' + c.file));
  if (only !== 'meanings'){ const c = srcChoice('au'), pre = PREAU; PREAU = null; SRC.au = null;
    if (c){ try { SRC.au = Object.assign({meta: c}, (pre && pre.file === c.file && await pre.got) || await getJSON(W.path + '/' + c.file)); WS().au = c.file; } catch (e) {} } buildAudio(); }
  if (only === 'au') return;
  await Promise.all(MK().map(async kind => { const c = srcChoice(kind); SRC[kind] = null; if (c){ try { SRC[kind] = await get(c); } catch (e) {} } }));
  // the other meaning sources of a kind fill in verses the chosen one doesn't cover (e.g. a stotra appended to a kāṇḍa)
  await Promise.all(MK().map(async kind => { const c = SRC[kind] && SRC[kind].meta;
    const got = await Promise.all(((W.sources || {})[kind] || []).filter(s => c && s.id !== c.id).map(s => get(s).catch(() => null)));
    ALT[kind] = got.filter(Boolean); }));
  SRC.cm = (await Promise.all(cmOn().flatMap(cmSet).map(s => get(s).catch(() => null)))).filter(Boolean);   // each commentary on, in all its languages
  for (let n = 0; n < 2 && BYPART(); n++) await Promise.all([...PWANT].map(loadPart));   // the parts already open, from the sources now chosen
  syncLayers();
}
/* A big work is loaded by part (work.json "load": "parts"): each meaning source is meanings/<source>/<part>.json and its own
   word senses glossary/<part>.json, its marks senses/<part>.json. A part is fetched when a verse of it is shown (pageHTML) or touched (a word, ⋮, copy,
   a correction), and kept in memory; search fetches every part, one at a time. The service worker keeps each part fetched,
   so a part opened once is readable offline. Other works load whole, as before. */
const BYPART = () => !!W && W.load === 'parts';
let PWANT = new Set(), PLOAD = {}, WGOT = new Set(), MGOT = new Set(), SLOADING = false, SFAIL = 0;   // the parts opened in this work; the loads under way; the parts of WG and MARKS in
function partReset(){ PWANT = new Set(); PLOAD = {}; WGOT = new Set(); MGOT = new Set(); }
function partObjs(){ return MK().flatMap(k => [SRC[k]].concat(ALT[k] || [])).concat(SRC.cm || []).filter(Boolean); }
function partReady(k){ return !BYPART() || k == null || (partObjs().every(o => !o.got || o.got.has(k)) && (!W.glossary || WGOT.has(k)) && (!W.senses || MGOT.has(k))); }
// resolves true when something new came in (then the page is drawn again); false when nothing was needed or nothing could be fetched
function loadPart(k){
  if (partReady(k)) return Promise.resolve(false);
  if (PLOAD[k]) return PLOAD[k];
  const w = W, objs = partObjs().filter(o => o.got && !o.got.has(k)), gl = W.glossary && !WGOT.has(k), mk = W.senses && !MGOT.has(k), get = f => getJSON(W.path + '/' + f).catch(() => null);
  return PLOAD[k] = Promise.all([Promise.all(objs.map(o => get(o.meta.file + '/' + k))), gl ? get('glossary/' + k) : null, mk ? get('senses/' + k) : null]).then(([ms, g, sm]) => {
    if (W !== w) return false; delete PLOAD[k]; let got = false;
    objs.forEach((o, n) => { const x = ms[n]; if (!x) return; Object.assign(o.m, x.m || {}); if (x.p) Object.assign(o.p, x.p); o.got.add(k); got = true; });
    if (g){ for (const lg in g) WG[lg] = Object.assign({}, WG[lg] || {}, g[lg]); WGOT.add(k); got = true; }
    if (sm){ Object.assign(MARKS, sm); MGOT.add(k); got = true; }   // a new object: its fold index is made again
    if (got){ PWANT.add(k); if (!IDX || IDX.w !== idxKey()) IDX = null; else IT.forEach((it, i) => { if (it.p === k) idxMean(IDX[i], it); }); }   // the search list: this part's meanings join it, the verses stay as they are
    return got;
  });
}
// a page drawn before its part is in shows the verses at once; the meanings and word meanings follow, without moving the page
function needPart(k){ if (!partReady(k)) loadPart(k).then(got => { if (got && CURVIEW === 'reader') refreshReader(); }); }
// search: every part's meanings, one part at a time; the verses (work.json) are searched at once, the meanings as each part comes
async function searchParts(){
  if (!BYPART() || SLOADING || Date.now() - SFAIL < 30000) return; SLOADING = true; const w = W;   // after a part could not be fetched (offline), tried again 30 s later
  // the results are drawn again as the parts come, but never so often that a long work (the Mahābhārata's 93,000 verses) is
  // always busy searching: at least five times a search's own time apart, and once more when all are in
  let left = false, t0 = performance.now(), due = 0, last = true; const again = () => { const t = performance.now(); runSearch(); t0 = performance.now(); due = (t0 - t) * 5; };
  try { for (const P of PARTS){ if (W !== w || CURVIEW !== 'search' || SCOPE === 'lib'){ left = true; break; } if (await loadPart(P.k)){ last = false; if (W === w && CURVIEW === 'search' && SCOPE !== 'lib' && performance.now() - t0 >= due){ again(); last = true; } } } }
  finally { SLOADING = false; }
  if (W !== w) return; if (!left && PARTS.some(P => !partReady(P.k))) SFAIL = Date.now();
  if (CURVIEW === 'search' && SCOPE !== 'lib' && (!last || $('#sRes .sload'))) runSearch();   // the note goes: every part is searched, or what could be fetched
}
function verseOf(i){ const id = IT[i].id; for (const p of S.profiles){ const f = p.fix[KEY(id)]; if (f && f.v) return {v: f.v, edited: true}; } return {v: IT[i].v, edited: false}; }
function mean(kind, i){
  const src = SRC[kind]; if (!src) return null; const id = IT[i].id; const k = KEY(src.id + ':' + id);
  for (const p of S.profiles){ const f = p.fix[k]; if (f && f.m != null) return {x: f.m, edited: true, f: (src.m[id] || [])[1]}; }
  // p: the meaning line by line, one piece per verse line (meaning file "p")
  const e = src.m[id]; if (e) return {x: e[0], f: e[1], edited: false, p: (src.p || {})[id]};
  for (const a of ALT[kind] || []){ const x = a.m[id]; if (x) return {x: x[0], f: x[1], edited: false, from: TT(a.meta.title), p: (a.p || {})[id]}; }
  return null;
}
const layerOn = l => !!S.settings.layers[l];
// footnotes: on unless turned off (☰ › More settings › Footnotes, shown for a work that has any)
const fnOn = () => S.settings.fn !== false;
const fnHTML = (f, lang, i) => f.map(x => '<p>' + bookHTML(quoteHTML(x, lang, i).replace(/\n/g, '<br>'), lang) + '</p>').join('');
// the verse's own words in a footnote are dark in its grey, and a tap gives the meaning the same word gives in the verse (the owner's choice
// on the canvas). Only words really quoted are marked, not every small word the verse happens to have too: those the note explains (what stands
// before its colon, before “means” or “ਦਾ ਅਰਥ”), those in quotation marks or brackets, two or more together as in the verse, and a Gurbani
// spelling today's Punjabi does not have (ਨੀਸਾਣੁ, ਕਰਮਿ). An English note writes them in Roman letters: they are matched by the verse's own
// transliteration, its marks and the silent a left out
const QROM = s => s.toLowerCase().normalize('NFC').replace(/[ṁṃñṅṇ]/g, 'n').replace(/[śṣ]/g, 'sh').normalize('NFD').replace(/[\u0300-\u036f’'ʼ]/g, '').replace(/ee/g, 'i').replace(/oo/g, 'u').replace(/aa/g, 'a').replace(/chh?/g, 'c').replace(/w/g, 'v').replace(/m(?=[pb])/g, 'n').replace(/^(..+)a$/, '$1');
const QSTOP = {pa: 'ਦਾ ਦੇ ਦੀ ਦੀਆਂ ਨੂੰ ਅਤੇ ਤੇ ਵਿੱਚ ਵਿਚ ਉਸ ਇਸ ਹੈ ਹਨ ਜੋ ਇਹ ਉਹ ਕਿ ਨਾਲ ਤੋਂ ਨੇ ਕੇ ਕੀ ਕਾ ਜਾਂ ਨਾ ਸੋ ਹੀ ਵੀ ਭੀ ਪਰ ਹੋ ਕਰ ਇਕ ਇੱਕ ਦੋ ਜੇ ਜਿਸ ਕੋ ਸਭ ਹੇ ਆਪ ਜੀ ਗੁਰੂ ਨਾਨਕ ਦੇਵ ਕੁਝ ਕੋਈ ਕਈ ਹੋਰ ਮੈਂ ਤੂੰ ਨਹੀਂ ਫਿਰ ਤਾਂ ਲਈ ਵਾਲਾ ਵਾਲੇ ਵਾਲੀ ਚਾਰ ਪੰਜ ਛੇ ਨੌ ਦਸ ਤਿੰਨ ਸੱਤ ਅੱਠ', hi: 'का के की को में से है हैं और जो यह वह कि ने पर या न सो ही भी हो कर एक दो यदि जिस सब हे इस उस तो जी कोई कुछ मैं तू नहीं फिर चार पाँच छह नौ दस तीन सात आठ बड़ा बड़ी बड़े अपने अपना अपनी', en: 'a an the is are in of on or to so no not he his her him she it its this that these those as at be by do go if me my we us man men sun son one two ten and all for but who have has had here there then than them they our you your out up had too use sat pal pun par hand bad sad mat pat pot put set kill till mar hue die lie tan pan bin bar car far dear are were was will shall can may from with into guru gurus nanak ji dev hindu hindus urdu hindi punjabi yogi yogis rishi rishis love name rain day raw such'};
const QSTOPS = {}; for (const k in QSTOP) QSTOPS[k] = new Set(QSTOP[k].split(' '));
let QW = {w: null, m: {}};
function verseWords(i){ if (QW.w !== W) QW = {w: W, m: {}}; if (QW.m[i]) return QW.m[i];
  const it = IT[i], own = [], rom = []; (it.v || []).forEach((l, y) => { const a = l.split(/\s+/).map(cleanWord).filter(x => /\p{L}/u.test(x)), b = ((it.t || [])[y] || '').split(/\s+/).map(x => QROM(x.replace(/[^\p{L}\p{M}]/gu, ''))).filter(x => x); own.push(a); rom.push(a.length === b.length ? a.map((x, k) => [b[k], x]) : []); });
  return QW.m[i] = {own, rom}; }
function quoteHTML(x, lang, i){
  const html = esc(x); if (i == null || !IT[i] || !QSTOP[lang]) return html; const q = verseWords(i), en = lang === 'en', lines = en ? q.rom : q.own.map(l => l.map(w => [w, w])); const V = new Map(); lines.forEach(l => l.forEach(([k, w]) => { if (k && !V.has(k)) V.set(k, w); })); if (en) lines.forEach(l => l.forEach(([k, w]) => { const s = k.replace(/[ui]$/, ''); if (s !== k && s.length > 2 && !V.has(s)) V.set(s, w); }));   // a Gurbani word's light last vowel is often left out: Kaal, Surat
  const same = (a, b) => a === b || (en && a && a === b.replace(/[ui]$/, ''));
  if (!V.size) return html;
  const T = [...x.matchAll(/[\p{L}\p{M}\u200c\u200d]+(?:’[\p{L}\p{M}]+)*/gu)].map(m => ({a: m.index, b: m.index + m[0].length, t: m[0]})), SUF = lang === 'hi' ? /(का|के|की|को|में|से|ने|पर)$/ : null;
  T.forEach(t => { let k = en ? QROM(t.t) : cleanWord(t.t); t.k = V.has(k) ? k : null; if (!t.k && SUF){ const c = k.replace(SUF, ''); if (c !== k && c.length > 1 && V.has(c)){ t.k = c; t.b -= k.length - c.length; t.suf = k.slice(c.length); } } t.stop = QSTOPS[lang].has(en ? t.t.toLowerCase() : t.k); t.on = false; });
  const on = (a, b, all) => T.forEach(t => { if (t.k && t.a >= a && t.b <= b && (all || !t.stop)) t.on = true; });
  for (const m of x.matchAll(lang === 'hi' ? /‘([^’]{1,60})’|“([^”]{1,60})”/g : /‘([^’]{1,60})’|“([^”]{1,60})”|\(([^()]{1,60})\)/g)){ const a = m.index, b = a + m[0].length, t = T.filter(t => t.a >= a && t.b <= b); if (t.length && t.every(t => t.k)) on(a, b, false); }   // in quotation marks or brackets, if all of it is the verse's
  let p = 0; for (const s of x.match(/[^।;.]+(?:[।;.](?!\s)[^।;.]*)*[।;.]?/g) || []){ const at0 = x.indexOf(s, p), at = at0 + s.length - s.trimStart().length; p = at0 + s.length; const h = s.trimStart().match(en ? /^((?:\S+ ){0,7}?\S+?)(?=:)|^((?:\S+ ){0,3}?\S+)(?= (?:is|are|means|mean) )/ : /^([^:]{1,60}?)(?::| —)/); if (h) on(at, at + (h[1] || h[2]).length, false); }   // what the note explains
  T.forEach((t, n) => { const r = x.slice(t.b, t.b + 12); if (t.k && (lang === 'pa' ? /^ ਦਾ (ਅਰਥ|ਮਤਲਬ|ਭਾਵ)/.test(r) || (/[ੁਿ]$/.test(t.k) && t.k !== 'ਕਿ') : lang === 'hi' ? /^(का| का) अर्थ/.test(r) : !t.stop && (/^ means?\b/.test(r) || /^.{3,}[ui]$/.test(t.k)))) t.on = true; });
  for (let n = 0; n < T.length; n++) for (const l of lines) for (let k = 0; k < l.length; k++){ let c = 0; while (T[n + c] && l[k + c] && T[n + c].k && same(T[n + c].k, l[k + c][0]) && (!c || /^ +$/.test(x.slice(T[n + c - 1].b, T[n + c].a)))) c++; if (c > 1 && T.slice(n, n + c).filter(t => !t.stop).length > (c > 2 ? 0 : 1)) T.slice(n, n + c).forEach(t => { t.on = true; }); }   // together, as in the verse
  let out = '', e = 0; T.filter(t => t.on).forEach(t => { const w = V.get(t.k), g = lookup(w, IT[i].l || W.lang); if (!g || g.none) return; out += esc(x.slice(e, t.a)) + '<span class="qw" data-w="' + esc(w) + '">' + esc(x.slice(t.a, t.b)) + '</span>'; e = t.b; });
  return out + esc(x.slice(e));
}
// the books our notes and commentaries name (library/books.json: the Darpan, the Faridkot Teeka …): a small book before the name;
// a tap says what the book is, who wrote it and when, in the language of the note
let BOOKS = {};
function bookHTML(html, lang){
  const l = Object.entries(BOOKS.books || {}).filter(([, b]) => b.match[lang]); if (!l.length || !W || !(W.sources || {}).pa) return html;
  const re = new RegExp(l.map(([, b]) => '(' + b.match[lang] + ')').join('|'), 'g');
  return html.replace(re, (m, ...g) => '<button class="bk" data-bk="' + l[g.slice(0, l.length).findIndex(x => x)][0] + '" data-ml="' + lang + '"><svg><use href="#i-book"/></svg>' + m + '</button>');
}
function bookSheet(id, lang){ const b = (BOOKS.books || {})[id], L = (BOOKS.labels || {})[lang]; if (!b || !L) return;
  openSheet('<div class="bksh ' + (lang === 'en' ? 'lat' : 'gur') + '" lang="' + lang + '"><div class="shead"><h2>' + esc(b.title[lang]) + '</h2></div><p>' + esc(b.about[lang]) + '</p><dl class="kv"><dt>' + L.by + '</dt><dd>' + esc(b.by[lang]) + '</dd><dt>' + L.when + '</dt><dd>' + esc(b.when[lang]) + '</dd></dl></div>'); }
const hasNotes = () => !!W && Object.values(W.sources || {}).some(l => l.some(s => s.footnotes));
// a meaning given line by line ("p"; work.json → sources → lines): only then has "Meaning per line" anything to do
const hasLines = () => !!W && Object.entries(W.sources || {}).some(([k, l]) => k !== 'cm' && l.some(s => s.lines));   // a commentary line by line is always shown so
// a commentary as it is shown on a verse: itself, or in each language lit in the capsule where it is written in more than one
function cmShown(s, id){ const set = cmSet(s); return set.filter(o => set.length < 2 || layerOn(LK(o.lang))).map(o => (SRC.cm || []).find(c => c.id === o.id)).filter(c => c && c.m[id]); }
// a commentary written line by line (its "p": one piece per verse line, as the Faridkot Teeka) shows each line's piece as
// its own paragraph, and a paragraph break inside a piece as a line break; any other, its text whole
function cmBody(i, c){ const cm = c.m[IT[i].id], pc = c.p && c.p[IT[i].id], br = x => esc(x).replace(/\n/g, '<br>'); return pc ? pc.filter(x => x).map(br).join('<br>') : br(cm[0]); }
const shownKinds = () => capKinds().filter(k => layerOn(LK(k)));   // the meaning layers on, in the capsule's order

/* ---------------- reader: continuous scroll over a kāṇḍa or a day's pāṭh ---------------- */
let R = {org: 'k', a: 0, b: 0, n: 0, pf: -1, pt: -1};
const VSHORT = {cau: SP('reader_verse_type_chaupai_short'), do: SP('reader_verse_type_doha_short'), so: SP('reader_verse_type_soratha_short'), cha: SP('reader_verse_type_chhand_short'), shloka: SP('reader_verse_type_shloka_short')};
// A work may name its own verse types (work.json → "types": {type: {name, short}}); they add to or replace the built-in ones while it is open.
const TYPES0 = [[TYPEN, Object.assign({}, TYPEN)], [VSHORT, Object.assign({}, VSHORT)]];
function applyTypes(){
  TYPES0.forEach(([o, b]) => { for (const k in o) delete o[k]; Object.assign(o, b); });
  for (const [k, t] of Object.entries(W.types || {})){
    const nm = t.name || {hi: k, en: k};
    TYPEN[k] = nm.pa ? [nm.hi, nm.en, nm.pa] : [nm.hi, nm.en];
    if (t.short) VSHORT[k] = t.short.pa ? [t.short.hi, t.short.en, t.short.pa] : [t.short.hi, t.short.en];
  }
}
function verseHTML(i){
  const it = IT[i], id = it.id, me = ME(), vv0 = verseOf(i), vv = {v: vv0.v.map(sv), edited: vv0.edited};
  const bm = SHOWN().some(p => p.bm[KEY(id)]);
  const sh = VSHORT[it.y];
  const LT = lineButtons(i);   // a long verse in timing mode: the clock and the stop square on each of its lines
  const vcls = '<div class="vtext' + (VEDIC.test(vv0.v.join('')) ? ' vedic' : '') + '">';
  const pl = vv.v.map((l, y) => {
    const last = y === vv.v.length - 1;
    let ln = last && (it.y === 'cau' || it.y === 'cha') && it.n && /॥\s*$/.test(l) && !/॥[^॥]+॥\s*$/.test(l) ? l.replace(/\s*॥\s*$/, ' ॥' + it.n + '॥') : l;
    const w = wordsHTML(ln).replace(/॥\s*([0-9०-९੦-੯][^\s॥<]*)\s*॥/, '<span style="white-space:nowrap">॥$1॥</span>');
    // corners, each inside the gutter so they never touch the text: ▶ (top left), ⋮ (top right, the owner: beside ▶ at the
    // verse's start, where Play from here is chosen), bookmark (bottom right, the owner: at the verse's end, where a verse
    // liked is kept once it has been read or heard). A one-line verse is given a second line's height so the corners stay apart.
    // A verse flagged for its timing has the blue dot on ▶ (the owner: the flag and the dot, nothing in ⋮)
    const top = y === 0 ? (hasAu(i) ? '<button class="vb vplay" data-a="play" aria-label="' + ST('common_play') + '"><svg><use href="#i-play"/></svg>' + (SRC.au && flagsNow()[id] ? REVB : '') + '</button>' : '') + '<button class="vb vmore" data-a="menu" aria-label="' + ST('reader_verse_menu_open') + '"><svg><use href="#i-more"/></svg></button>' : '';
    // the bottom-left corner in timing mode (the owner: Undo and Correct never make sense together, so they share it):
    // ✓ Confirm on a verse still to hear (a helper's mark, one the library lists, one flagged), ↶ Undo on a start you set
    const by = S.timing.on && SRC.au ? fromOf(id) : undefined, mine = S.timing.on && SRC.au && (myStarts()[id] || lineUndoable(id));
    const okB = '<span class="vundo"><button class="vb" data-a="tok" aria-label="' + ST('timing_confirm') + '" title="' + ST('timing_confirm') + '"><svg><use href="#i-ok"/></svg></button></span>';
    const undo = !last || !S.timing.on || !SRC.au ? '' : by ? okB : mine ? '<span class="vundo"><button class="vb" data-a="tundo" aria-label="' + ST('timing_undo') + '" title="' + ST('timing_undo') + '"><svg><use href="#i-undo"/></svg></button></span>' : toHear(i) && SRC.au.at[id] ? okB : '';
    // ⚑ (bottom left) on an admin’s device (no switch: the owner), outside timing
    // mode (where ↶ has that corner): shown while playing on the verse being recited and the verses just before and after it
    // (the light may already have moved on), and always once marked (filled blue, the blue dot on ▶ too)
    const flagOn = ADMIN() && !S.timing.on, flag = last && flagOn && hasAu(i) ? '<span class="vflag"><button class="vb' + (SRC.au && flagsNow()[id] ? ' on' : '') + '" data-a="tflag" aria-label="' + ST('timing_review_flag') + '"><svg><use href="#i-flag"/></svg></button></span>' : '';
    const tail = last ? '<span class="vend"><button class="vb vbm' + (bm ? ' bm-on' : '') + '" data-a="bm" aria-label="' + ST('reader_verse_bookmark') + '"><svg><use href="#i-bm"/></svg></button></span>' + undo + flag : '';
    const lt = LT[y] || ['', ''];
    const pc = [vv.v.length === 1 ? 'one' : '', LT[y] ? 'lt' : ''].filter(Boolean).join(' ');
    return '<p' + (pc ? ' class="' + pc + '"' : '') + '>' + top + lt[0] + w + lt[1] + tail + '</p>'; });
  // lit as it is drawn when it is the verse being recited: playing may start before the reader is open (▶ on the work's page)
  // or the page may be drawn again around it, and the light must not wait for the next verse
  let h = '<div class="verse' + (toHear(i) ? ' tohear' : '') + (PL.on && PL.cur === i ? ' now' : '') + '" id="v' + i + '" data-i="' + i + '">';
  const trl = l => '<div>' + svT(l).split(/(?<=,)\s+/).map(x => '<span class="half">' + esc(x).replace(/\s*॥\s*([^॥]*?)\s*॥((?:[^॥\s]+॥)*)/g, ' <span class="dd">॥$1॥$2</span>') + '</span>').join(' ') + '</div>';
  const num = x => esc(x).replace(/\s*(॥[^॥]*॥)\s*$/, '<span style="white-space:nowrap"> $1</span>');
  // one meaning layer: Hindi and Punjabi keep the verse number on its line; English only when line by line
  const lay = (kind, m, x) => '<div class="layer ' + LCLS(kind) + '">' + hardWords(kind !== 'en' || m.p ? num(x) : esc(x), kind).replace(/\n/g, '<br>') + (m.edited ? '<span class="tag">' + ST('reader_verse_edited') + '</span>' : '') + '</div>';
  const ks = shownKinds(), MS = {}; ks.forEach(k => { const m = mean(k, i); if (m) MS[k] = m; });
  const on = ks.filter(k => MS[k]);
  // line by line (☰ › More settings › "Meaning per line", off by default): a source that gives one piece per verse line
  // shows each piece under its line; otherwise, and for a source without pieces (or a reader's own correction of the verse or
  // the meaning), the meaning is shown whole after the verse
  const lines = m => S.settings.lines && m && !m.edited && !vv.edited && Array.isArray(m.p) && m.p.length === vv.v.length ? m.p : null;
  const PS = {}; on.forEach(k => { PS[k] = lines(MS[k]); });
  const trOk = S.settings.tr && it.t && it.t.length === vv.v.length;
  // whole meanings: English after the word meanings, the others before them (as with हिं · En)
  const whole = (late) => on.filter(k => !PS[k] && (k === 'en') === late).map(k => lay(k, Object.assign({}, MS[k], {p: null}), MS[k].x)).join('');
  if (on.some(k => PS[k])){
    pl.forEach((p, y) => {
      h += vcls.replace('vtext', 'vtext vline') + p + '</div>';
      if (trOk) h += '<div class="tr">' + trl(it.t[y]) + '</div>';
      on.forEach(k => { if (PS[k] && PS[k][y].trim()) h += lay(k, MS[k], PS[k][y]); });
    });
    if (S.timing.on && SRC.au) h += markBar(i);
    if (S.settings.tr && it.t && it.t.length && !trOk) h += '<div class="tr">' + it.t.map(trl).join('') + '</div>';
  } else {
    h += vcls + pl.join('') + '</div>';
    if (S.timing.on && SRC.au) h += markBar(i);
    if (S.settings.tr && it.t && it.t.length) h += '<div class="tr">' + it.t.map(trl).join('') + '</div>';
  }
  h += whole(false);
  if (layerOn('w')) h += '<div class="layer wl">' + wbHTML(vv.v, langOf(i), i) + '</div>';
  h += whole(true);
  // the footnotes: after every meaning, under their name once, each a paragraph, in the order of the meanings (the owner: they never stand between
  // two meanings, and read as a commentary does)
  const fns = fnOn() ? on.filter(k => (MS[k].f || []).length) : [];
  if (fns.length) h += '<div class="layer fns"><span class="lbl">' + ST('common_footnote') + '</span>' + fns.map(k => '<div class="fn ' + LCLS(k) + '" lang="' + k + '">' + fnHTML(MS[k].f, k, i) + '</div>').join('') + '</div>';
  // the commentaries turned on, after the footnotes, each under its name (in two languages, the name once, over the first) and in its own
  // language's letters; one is simply shown, two or more are rows that open and close
  const cms = cmOn().map(s => [s, cmShown(s, id)]).filter(x => x[1].length), rows = cmOn().length > 1;
  cms.forEach(([s, cs]) => { const k = esc(cmName(s)), open = !rows || cmOpen(s);
    if (rows) h += '<button class="cmh" data-a="cmf" data-k="' + k + '" aria-expanded="' + open + '"><span>' + esc(cmTitle(s)) + '</span><svg class="chev"><use href="#i-chev"/></svg></button>';
    cs.forEach((c, n) => { const cm = c.m[id]; h += '<div class="layer cm' + (rows ? ' cmb' : '') + (c.meta.lang === 'en' ? ' lat' : '') + '"' + (rows ? ' data-k="' + k + '"' : '') + (open ? '' : ' hidden') + ' lang="' + esc(c.meta.lang) + '">' +
      (n || rows ? '' : '<span class="lbl">' + esc(cmTitle(s)) + '</span>') + bookHTML(cmBody(i, c), c.meta.lang) + (cm[1] && fnOn() ? '<div class="fn">' + fnHTML(cm[1], c.meta.lang, i) + '</div>' : '') + '</div>'; }); });
  for (const p of SHOWN()) (p.notes[KEY(id)] || []).forEach((n, k) => { h += '<div class="note"><div class="who">' + new Date(n.ts).toLocaleDateString(LOCALE()) + (p.id === me.id ? '<button data-a="enote" data-k="' + k + '">' + ST('reader_verse_note_edit') + '</button>' : '') + '</div>' + esc(n.t).replace(/\n/g, '<br>') + '</div>'; });
  return h + '</div>';
}
function pauseHTML(i){
  const list = pauseAfter[i]; if (!list) return '';
  return list.filter(([o]) => R.org === 'k' || R.org === o).map(([o, n]) => { const done = DONE(ME(), o)[n]; return '<div class="pause" data-pause="' + o + n + '"><b>' + PNAME(o) + ' · ' + VN(n, o) + '</b><button class="btn small' + (done ? ' ghost' : '') + '" data-a="done" data-o="' + o + '" data-n="' + n + '" data-i="' + i + '">' + (done ? ST('reader_vishram_complete') : ST('reader_vishram_mark_complete', {unit: {hi: UNIT(o).hi, en: UNIT(o).en.toLowerCase()}})) + '</button></div>'; }).join('');
}
// the verse type as a title above the verse, “॥ चौपाई ॥”, shown only where the type changes:
// before the first chaupāī of a run, then before the dohā that follows, and so on — and at the start of what is read
function typeHead(i, pv){
  const y = IT[i].y, nm = TYPEN[y]; if (!nm) return '';
  const q = pv !== undefined ? pv : i !== R.a && i > 0 ? i - 1 : null;   // the verse before it in what is read (in a group: its own)
  if (q != null && IT[q].y === y && IT[q].p === IT[i].p) return '';
  return '<div class="vtype">॥ ' + esc(T(...nm)) + ' ॥</div>';
}
function pageHTML(pg){
  const g = RG(); if (g && !g.pos.has(pg)) return '';   // a group's reading: a page without its verses is not drawn
  const p = PAGES[pg], a = Math.max(p.from, R.a), b = Math.min(p.to, R.b); let h = '<div class="pg" data-pg="' + pg + '">';
  needPart(p.k);   // a work loaded by part: this page's part (a page never spans two)
  for (let i = a; i <= b; i++){
    if (g && !g.set.has(i)) continue;
    // in a group's reading, the part and the composition a verse is in head it where they change (a salok in another writer's vaar)
    const pv = g ? g.list[g.ix.get(i) - 1] : undefined;   // undefined: not a group's reading, so typeHead looks at the verse before
    if (g ? pv == null || IT[pv].p !== IT[i].p : i === PARTS[IT[i].p].a) h += '<div class="part-h"><b>' + esc(KNAME(IT[i].p)) + '</b></div>';
    const t = g ? topicOf(i) : topicAt.get(i);
    if (t && (!g || t.i === i || pv == null || topicOf(pv) !== t)) h += '<div class="topic-h" id="t' + i + '"><b>' + esc(TNAME(t)) + '</b></div>';
    h += typeHead(i, pv) + verseHTML(i) + pauseHTML(i);
  }
  return h + '</div>';
}
function rangeFor(org, i){ if (GROUP[org]) return [0, IT.length - 1, org]; if (org === 'k'){ const P = PARTS[IT[i].p]; return [P.a, P.b, P.k]; } const n = dayOf(org, i); const [a, b] = dayRange(org, n); return [a, b, n]; }
// the page after or before p in what is read: the next page, or in a group's reading the next page with its verses
const nextPg = p => { const g = RG(); if (!g) return p + 1; const n = g.pos.get(p); return n != null && n + 1 < g.pgs.length ? g.pgs[n + 1] : PAGES.length; };
const prevPg = p => { const g = RG(); if (!g) return p - 1; const n = g.pos.get(p); return n ? g.pgs[n - 1] : -1; };
const canNext = () => { const p = nextPg(R.pt); return p < PAGES.length && PAGES[p].from <= R.b; };
const canPrev = () => { const p = prevPg(R.pf); return p >= 0 && PAGES[p].to >= R.a; };
function endHTML(){
  if (canNext()) return '';
  let h = '<div class="endb">';
  if (R.b === IT.length - 1 && !RG()) h += '<div class="colo">' + esc(TT(W.closing) || '') + '</div>';
  // the button to what comes next (the next part, or the next vishram of a plan), and under it how long that plays: the same in every work
  const next = (a, b, name) => { const d = durLabel(spanSecs(a, b)); h += '<button class="btn" data-next="' + a + '">' + esc(name) + ' ›</button>' + (d ? '<div class="ndur">▶ ' + d + '</div>' : ''); };
  if (RG()) h += '<div class="colo">' + esc(RNAME()) + '</div>';   // a writer's verses end here: no next part
  else if (R.org === 'k'){ const nx = PARTS[R.n + 1]; if (nx) next(nx.a, nx.b, KNAME(nx.k)); }
  else { const P = PLAN[R.org]; if (R.n < P.n){ const [na, nb] = dayRange(R.org, R.n + 1); next(na, nb, VN(R.n + 1)); }
    else if ((P.after || []).length){ const pg = P.after[0]; h += '<button class="btn" data-after="' + pg + '">' + esc(pageTitle(pg)) + ' ›</button>' + (PAGEWORK(pg) ? '<div class="ndur" data-pdur="' + pg + '"></div>' : ''); setTimeout(fillPageDurs, 0); } }   // after the last day: what is read after it (the āratī), as the next day is
  return h + '</div>';
}
function renderAround(i, focus){
  const pg = itemPage[i]; R.pf = R.pt = pg;
  $('#rBody').innerHTML = '<div id="topS"></div><div id="pages">' + pageHTML(pg) + '</div><div id="botS"></div><div id="endB">' + endHTML() + '</div>';
  fill();
  if (focus !== false) scrollToItem(i, false);
  updateHeader();
}
function fill(){ let n = 0; while (canNext() && document.body.scrollHeight < scrollY + innerHeight * 3 && n++ < 6) appendNext(); }
function appendNext(){ if (!canNext()) return; R.pt = nextPg(R.pt); $('#pages').insertAdjacentHTML('beforeend', pageHTML(R.pt)); $('#endB').innerHTML = endHTML(); }
function prependPrev(){ if (!canPrev()) return; const h0 = document.body.scrollHeight, y0 = scrollY; R.pf = prevPg(R.pf); $('#pages').insertAdjacentHTML('afterbegin', pageHTML(R.pf)); window.scrollTo(0, y0 + document.body.scrollHeight - h0); }
function ensure(){
  if (!$('#reader').classList.contains('on')) return; const b = $('#botS'), t = $('#topS'); let n = 0;
  while (b && canNext() && b.getBoundingClientRect().top < innerHeight + 1800 && n++ < 4) appendNext();
  n = 0; while (t && canPrev() && scrollY > 0 && t.getBoundingClientRect().bottom > -1200 && n++ < 3) prependPrev();
}
const IO = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) ensure(); }, {rootMargin: '1500px 0px'});
const MO = new MutationObserver(() => { const t = $('#topS'), b = $('#botS'); if (t && !t.dataset.o){ t.dataset.o = 1; IO.observe(t); } if (b && !b.dataset.o){ b.dataset.o = 1; IO.observe(b); } });
MO.observe($('#rBody'), {childList: true});
function scrollToItem(i, smooth){
  const t = topicAt.get(i); const el = document.getElementById('v' + i) || (t && document.getElementById('t' + i));
  if (!el) return;
  const y = titledTop(el) + scrollY - $('#reader .bar').getBoundingClientRect().bottom - 6; window.scrollTo({top: Math.max(0, y), behavior: smooth ? 'smooth' : 'auto'});
}
// Where the page should begin so a verse shows with the titles just above it (the part, the topic, ॥ चौपाई ॥): all of
// them where they fit with the verse's words; else the verse's words whole, under as much of the titles as fits (the owner:
// a long topic left only its title on the screen, the verse below it); a verse taller than the screen, from its start.
// A screen position (getBoundingClientRect).
function titledTop(v){
  const top = $('#reader .bar').getBoundingClientRect().bottom, bot = $('#player').hidden ? innerHeight : $('#player').getBoundingClientRect().top, room = bot - top - 12;
  let h = v; while (h.previousElementSibling && h.previousElementSibling.matches('.part-h, .topic-h, .vtype')) h = h.previousElementSibling;
  if (!v.classList.contains('verse')) return h.getBoundingClientRect().top;
  const words = v.querySelector('.vtext') || v, wb = words.getBoundingClientRect().bottom, vt = v.getBoundingClientRect().top, ht = h.getBoundingClientRect().top;
  if (wb - ht <= room) return ht;
  if (wb - vt <= room) return wb - room;
  return vt;
}
function topVisibleItem(){
  for (const y of [96, 140, 200, 280]){ const el = document.elementFromPoint(innerWidth / 2, y); const v = el && el.closest && el.closest('.verse'); if (v) return +v.dataset.i; const nxt = el && el.closest && (el.closest('.topic-h, .part-h, .pause')); if (nxt){ let s = nxt.nextElementSibling; while (s && !s.classList.contains('verse')) s = s.nextElementSibling; if (s) return +s.dataset.i; } }
  const vs = $$('#rBody .verse'); for (const v of vs){ if (v.getBoundingClientRect().bottom > 80) return +v.dataset.i; } return R.a;
}
function curSection(i){ const t = topicOf(i); return t && t.i <= R.b && t.end >= R.a ? t : null; }
// where you are, on one line: a name too long for its place is drawn smaller (to 80%), and only then ends in …
function fitWhere(){ const e = $('#rMid .ml > span'); if (!e) return; e.style.fontSize = ''; const k = e.clientWidth / e.scrollWidth; if (k < 1) e.style.fontSize = (Math.max(.8, Math.floor(k * 98) / 100) * 15) + 'px'; }
function updateHeader(){
  if (!IT.length) return; const i = topVisibleItem(), t = topicOf(i);
  const s = curSection(i), where = R.org === 'k' ? (PARTS.length > 1 ? KNAME(R.n) : '') : RNAME(), topic = s ? TNAME(s) : '';
  const pg = pageAtTop(i);   // a work whose pages begin inside verses (the Angs): the page of the line at the top
  $('#rMid').innerHTML = '<span class="ml"><span>' + (pg != null ? SECW() + ' ' + DEV(pg) : s ? spanLabel(Math.max(s.i, R.a), Math.min(s.end, R.b)) : spanLabel(R.a, R.b)) + '</span> ▾</span><small>' + esc(where || TT(W.title)) + '</small>'; navSibs(); fitWhere();   // only the part (or reading day): a small footer; the topic heads the page
}
let scT;
// a timer set while reading acts only if the reader is still open on the same work and reading (Back, then another work
// opened within the delay, would otherwise read the new work's verses with the old reading's range)
const readingNow = () => [W, R.org, R.a, R.b].join('|');
const stillReading = (w, r) => W === w && readingNow() === r && $('#reader').classList.contains('on');
window.addEventListener('scroll', () => { if (!$('#reader').classList.contains('on')) return; ensure(); clearTimeout(scT); const w = W, r = readingNow(); scT = setTimeout(() => { if (stillReading(w, r)) { updateHeader(); savePos(); } }, 200); }, {passive: true});
function savePos(i){ if (i == null) i = topVisibleItem(); const ws = WS(); ws.pos[R.org] = i; ws.last = {org: R.org, i, id: IT[i].id}; save();
  R.at = {org: R.org, id: IT[i].id, page: R.page || undefined}; if (CURVIEW === 'reader' && history.state && history.state.v === 'reader') history.replaceState(snap('reader'), ''); }   // Back and a refresh return here
/* ---------------- the reading anchor: Resume and “Back to” ----------------
   Where you were reading, not merely where the screen is. Each second while the reader is open and seen, the verse at the top
   of the screen is looked at. Calm movement (under half a screen in a second) is reading: after 3 calm seconds the anchor
   follows the top verse. A big move (more than 1.5 screens in a second, a fling) or a navigation (another section or day,
   search, a bookmark, the plan switch, Back) is a jump: the anchor stays where the reading was, and the new place is only a
   candidate. It becomes the anchor once it is read there: 20 calm seconds with two verses read forward, or 45 calm seconds
   (a page that fits on the screen), or as soon as a recording plays there: pressing play is reading, and while it plays the
   verse being recited is the anchor. Resume (on the work's page) goes to it; in the reader, “Back to …” (laid out like the
   recording's “Go to …”) shows when it is off the screen, was read in the last 15 minutes, no recording plays and Audio
   timing is off (marking timings jumps about by design). ws.anchor = {org, id, t}; ws.prev: anchors left for a new place, latest first, three kept. */
const AN = {cand: null, calm: 0, lastY: 0, going: false, playT0: 0, manual: false};
function anchorOf(){ const a = W && WS().anchor; return a && ID[a.id] != null && isOrg(a.org) ? Object.assign({}, a, {i: ID[a.id]}) : null; }
function setAnchor(org, i, moved){
  const ws = WS(), a = ws.anchor; if (!IT[i]) return;
  if (a && a.id === IT[i].id && a.org === org){ a.t = Date.now(); return; }
  if (moved && a && a.id) ws.prev = [a].concat((ws.prev || []).filter(p => p.id !== a.id && p.id !== IT[i].id)).slice(0, 3);   // the place left behind
  ws.anchor = {org, id: IT[i].id, t: Date.now()}; save();
}
// a navigation to verse i: the reading may be elsewhere, so the anchor waits (with no anchor yet, this is where reading starts)
function anchorJump(i){
  if (AN.going){ AN.going = false; AN.cand = null; AN.calm = 0; return; }   // going back to the anchor itself
  if (!anchorOf()){ setAnchor(R.org, i); return; }
  AN.cand = {calm: 0, fwd: 0, top: i}; AN.calm = 0; AN.lastY = scrollY;
}
function anchorTick(force){
  if (AN.manual && !force) return;
  if (!W || CURVIEW !== 'reader' || document.hidden || S.timing.on){ if (CURVIEW !== 'reader') $('#rAnchor').hidden = true; return; }
  const y = scrollY, dy = Math.abs(y - AN.lastY), top = topVisibleItem(); AN.lastY = y;
  if (PL.on && playing()){ backPill(); return; }   // a recording: setCur keeps the anchor
  if (dy > 1.5 * innerHeight){ anchorJump(top); backPill(); return; }   // a fling
  if (dy >= 0.5 * innerHeight){ AN.calm = 0; if (AN.cand){ AN.cand.calm = 0; AN.cand.top = top; } backPill(); return; }   // moving fast: looking, not reading
  AN.calm++;
  const c = AN.cand;
  if (c){ c.calm++; if (top > c.top) c.fwd += top - c.top; c.top = top;
    if ((c.calm >= 20 && c.fwd >= 2) || c.calm >= 45){ AN.cand = null; setAnchor(R.org, top, true); } }
  else if (AN.calm >= 3) setAnchor(R.org, top);
  backPill();
}
setInterval(anchorTick, 1000);
// the recording: the verse being recited is the anchor (not while marking timings)
function anchorPlay(i){ if (!W || !PL.on || S.timing.on) return; const org = CURVIEW === 'reader' ? R.org : ((WS().anchor || {}).org || 'k');
  const moved = !!AN.cand || !anchorOf() || Math.abs(anchorOf().i - i) > 3; AN.cand = null; setAnchor(org, i, moved); }
// “↩ Back to …”: in the reader, when the anchor is off the screen (and no recording plays: then ▸ jumps to the recited verse)
function backPill(){
  const b = $('#rAnchor'), a = anchorOf(); let show = false;
  if (a && CURVIEW === 'reader' && !(PL.on && playing()) && !S.timing.on && Date.now() - (a.t || 0) < 15 * 60e3){
    const el = document.getElementById('v' + a.i), r = el && el.getBoundingClientRect();
    show = !(r && r.bottom > 70 && r.top < innerHeight - 90);
  }
  if (show){ const where = a.org === 'k' ? placeOf(a.i) : [VN(rangeFor(a.org, a.i)[2], a.org), SECN(PAGES[itemPage[a.i]].s)].filter(Boolean).join(' · ');
    const h = '<b><span class="arr">' + (a.i >= topVisibleItem() ? '↓' : '↑') + '</span>' + ST('reader_back_to', {name: esc(playLabel(a.i))}) + '</b>' + (where ? '<small>' + esc(where) + '</small>' : '');   // as “Go to …”: an arrow pointing the way, the place, the part or day
    if (b.innerHTML !== h) b.innerHTML = h;
    // above the reader's bottom bar (the sections) and the player, never over them
    const nb = $('#reader .navbar'), pl = $('#player'), tops = [innerHeight];
    if (nb && nb.offsetHeight) tops.push(nb.getBoundingClientRect().top); if (!pl.hidden) tops.push(pl.getBoundingClientRect().top);
    b.style.bottom = (innerHeight - Math.min(...tops) + 10) + 'px'; }
  b.hidden = !show;
}
function goAnchor(){ const a = anchorOf(); if (!a) return; AN.going = true; openReader(a.org, a.i, true); backPill(); }
$('#rAnchor').onclick = goAnchor;
// a verse opened from search or a bookmark opens in the reading plan chosen on the work's home, on the day that holds it
function readOrg(){ const o = homeOrg(); return o !== 'k' && PLAN[o] ? o : 'k'; }
// A place is found again by its item id. Places saved before ids were kept are item positions; when a work later had
// verses put before its text (work.json "prepended": how many), such a place moves forward by that many, once.
// work.json "renamed" (old item id → new): a joint caupāī split into one item each. A reader's notes,
// bookmarks and place on the old id move to its first part; a meaning correction moves to the last part (where the
// joint meaning is); timing marks to the first part. A verse-text correction of the old joint verse is left as it was.
function moveRenamed(){
  const ren = W.renamed; if (!ren) return; let changed = false;
  const lastOf = old => { const m = /^(.+\.cau)\d+-(\d+)$/.exec(old); return m && ID[m[1] + m[2]] != null ? m[1] + m[2] : ren[old]; };
  for (const p of S.profiles) for (const store of ['notes', 'bm', 'fix']){
    const o = p[store] || {};
    for (const k of Object.keys(o)){
      if (!k.startsWith(W.id + ':')) continue;
      const old = Object.keys(ren).find(x => k.endsWith(':' + x)); if (!old || ID[old] != null) continue;
      const isMeaning = store === 'fix' && k.split(':').length > 2;
      if (store === 'fix' && !isMeaning) continue;   // a correction of the joint verse's text: kept under the old id
      const nk = k.slice(0, k.length - old.length) + (isMeaning ? lastOf(old) : ren[old]);
      if (store === 'notes') o[nk] = (o[nk] || []).concat(o[k]); else if (!(nk in o)) o[nk] = o[k];
      delete o[k]; changed = true;
    }
  }
  for (const box of ['fix', 'from', 'sent']){ const T0 = (S.timing || {})[box] || {};
    for (const tk in T0){ if (!tk.startsWith(W.id + ':')) continue; const m = T0[tk];
      for (const old in ren) if (old in m && ID[old] == null){ if (!(ren[old] in m)) m[ren[old]] = m[old]; delete m[old]; changed = true; } } }
  const l = (S.w[W.id] || {}).last; if (l && l.id && ren[l.id] && ID[l.id] == null){ l.id = ren[l.id]; changed = true; }
  if (changed) save();
}
function fixLast(){
  const ws = S.w[W.id], l = ws && ws.last; if (!l) return;
  if (l.id != null){ if (ID[l.id] != null) l.i = ID[l.id]; else { ws.last = null; delete ws.pos[l.org]; }   // a place at a verse no longer in the text is dropped
    for (const o in ws.pos) if (!IT[ws.pos[o]]) delete ws.pos[o]; return; }
  const sh = i => (W.prepended || 0) + (W.split || []).reduce((n, [at, add]) => n + (at < i ? add : 0), 0);   // items added before it since then ("split": joint caupāīs made separate)
  l.i += sh(l.i);
  if (IT[l.i]) l.id = IT[l.i].id; else ws.last = null;
  for (const o in ws.pos) ws.pos[o] += sh(ws.pos[o]);
}
function openReader(org, i, flash, line, page){   // page: opened as a numbered page (an Ang), so a search from here looks in that page first (readerRanges)
  if (!wReady){ whenReady().then(() => openReader(org, i, flash, line, page)); return; }   // the meanings are still on their way (openWork)
  if (!S.hinted && !TOUR){ S.hinted = 1; save(); setTimeout(() => toast(ST('reader_word_hint')), 900); }
  if (!isOrg(org)) org = 'k';
  const g0 = GROUP[org]; if (g0 && !g0.set.has(i)){ const f = gFirst(g0, i, IT.length - 1); i = f >= 0 ? f : g0.list[g0.list.length - 1]; }
  R.org = org; R.page = !!page; [R.a, R.b, R.n] = rangeFor(org, i);
  if (!$('#reader').classList.contains('on')) show('reader');
  renderAround(i); if (flash){ const el = document.getElementById('v' + i); if (el) el.classList.add('flash'); }
  if (line > 0){ scrollToLine(i, line); updateHeader(); }   // a page that begins inside the verse: at its first line
  savePos(i); anchorJump(i); setTimeout(backPill, 80);
}
function reopenReader(){ fixLast(); const l = WS().last; if (l && IT[l.i]) openReader(l.org, l.i); else show('home', false); }
function jumpTo(i, page){
  if (i < R.a || i > R.b || (RG() && !RG().set.has(i))){ openReader(R.org, i, false, 0, page); return; }
  R.page = !!page;
  const pg = itemPage[i];
  if (pg >= R.pf && pg <= R.pt) scrollToItem(i, false); else renderAround(i);
  const w = W, r = readingNow(); setTimeout(() => { if (stillReading(w, r)) { updateHeader(); savePos(i); anchorJump(i); backPill(); } }, 60);
}
function refreshReader(){
  if (!$('#reader').classList.contains('on')) return;
  // keep the line at the top where it is, not only its verse: meanings that arrive with a part (needPart) grow the lines above it
  const bar = $('#reader .bar').getBoundingClientRect().bottom, top = [...document.querySelectorAll('#pages .verse .vtext p')].find(p => p.getBoundingClientRect().top >= bar - 2);
  // inside a long meaning, footnote or commentary: that one stays where it is, if the new page still has it
  const ly = [...document.querySelectorAll('#pages .verse > .layer')].find(p => p.getBoundingClientRect().bottom > bar + 40), lk = ly && ly.getBoundingClientRect().top < bar - 2 && [ly.closest('.verse').id, ly.className, ly.lang, ly.dataset.k || ''], ly0 = lk && ly.getBoundingClientRect().top;
  const tv = top && top.closest('.verse'), i = tv ? +tv.dataset.i : topVisibleItem(), k = tv ? [...tv.querySelectorAll('.vtext p')].indexOf(top) : -1;
  const at = () => (k >= 0 && lineEl(i, k)) || document.getElementById('v' + i), off = document.getElementById('v' + i) ? at().getBoundingClientRect().top : 80;
  const pf = R.pf, pt = R.pt; let h = ''; for (let p = pf; p <= pt; p++) h += pageHTML(p);
  $('#pages').innerHTML = h; $('#endB').innerHTML = endHTML();
  const same = lk && document.getElementById(lk[0]) && [...document.querySelectorAll('#' + lk[0] + ' > .layer')].find(p => p.className === lk[1] && p.lang === lk[2] && (p.dataset.k || '') === lk[3]);
  if (same) window.scrollBy(0, same.getBoundingClientRect().top - ly0); else if (document.getElementById('v' + i)) window.scrollBy(0, at().getBoundingClientRect().top - off);
  if (PL.on && PL.cur >= 0){ const c = document.getElementById('v' + PL.cur); if (c) c.classList.add('now'); }
  markNear();
  updateHeader();
}
function rerenderItem(i){ const el = document.getElementById('v' + i); if (!el) return; const tmp = document.createElement('div'); tmp.innerHTML = verseHTML(i); el.replaceWith(tmp.firstChild); if (PL.on && PL.cur === i) document.getElementById('v' + i).classList.add('now'); if (PL.on && Math.abs(PL.cur - i) === 1) document.getElementById('v' + i).classList.add('near'); }
// The footer (the owner's design "Footer and Go to, simpler" on the canvas, one way in every work): the previous and the
// next part, or day of a plan, beside where you are (a writer's reading: the parts that hold the writer's verses); a tap
// on where you are lists the sections of what is open, with a box to find an Ang, a number or a line in it.
function sibs(){ const g = RG(), here = topVisibleItem();
  if (R.org === 'k' || g){ const ks = PARTS.filter(p => !g || gFirst(g, p.a, p.b) >= 0).map(p => p.k), at = ks.indexOf(g ? IT[here].p : R.n);
    const to = k => k == null ? null : {name: KNAME(k), i: g ? gFirst(g, PARTS[k].a, PARTS[k].b) : PARTS[k].a};
    return [to(ks[at - 1]), to(ks[at + 1])]; }
  const P = PLAN[R.org]; if (!P) return [null, null];
  const to = n => n < 1 || n > P.n ? null : {name: VN(n), i: dayRange(R.org, n)[0]};
  return [to(R.n - 1), to(R.n + 1)]; }
function navSibs(){ const [a, b] = sibs(); $('#rMid').parentNode.classList.toggle('solo', !a && !b);   // a work in one part: no room kept for a part before or after
  const set = (el, x, svg, first) => { el.hidden = !x; el.innerHTML = x ? (first ? svg : '') + '<span>' + esc(x.name) + '</span>' + (first ? '' : svg) : '';
    el.setAttribute('aria-label', x ? x.name : ''); el.onclick = x ? () => openReader(R.org, x.i) : null; };
  set($('#rPrev'), a, '<svg aria-hidden="true"><use href="#i-back"/></svg>', true); set($('#rNext'), b, '<svg aria-hidden="true"><use href="#i-fwd"/></svg>', false); }
// a stretch's sections as rows {i, end, name, t}: its topics, else its named sections; in a group's reading (a writer) only
// where the group's verses are, from its first there
function partRows(A, B, name, g){
  let secs = TOPICS.filter(t => t.i <= B && t.end >= A);
  if (!secs.length && W.sections) secs = PAGES.filter(p => p.to >= A && p.from <= B && SECN(p.s)).map(p => ({i: p.from, end: p.to, hi: '', en: '', sec: true}));   // its named sections (Sarga 1 …)
  let rows = []; if (!secs.length || secs[0].i > A) rows.push({i: A, end: (secs[0] ? secs[0].i - 1 : B), name});
  secs.forEach(t => rows.push({i: Math.max(t.i, A), end: Math.min(t.end, B), name: TNAME(t), t}));
  if (g) rows = rows.map(r => Object.assign(r, {i: gFirst(g, r.i, r.end)})).filter(r => r.i >= 0);
  return rows;
}
function sectionSheet(){
  const ti = topVisibleItem(), cur = curSection(ti), g = RG(), [A, B] = g ? [PARTS[IT[ti].p].a, PARTS[IT[ti].p].b] : [R.a, R.b];
  const rows = partRows(A, B, R.org === 'k' || g ? KNAME(g ? IT[ti].p : R.n) : VN(R.n), g), on = r => cur && r.t === cur || r.t && r.t.sec && ti >= r.i && ti <= r.end;
  const row = (r, ln) => '<button data-to="' + r.i + '"' + (ln ? ' data-ln="' + ln + '"' : '') + (r.label ? '' : ' data-sec') + ' class="' + (on(r) ? 'on' : '') + '"><span class="sr">' + esc(r.label || spanLabel(r.i, r.end)) + '</span><span class="sn">' + esc(r.name) + '</span></button>';
  openSheet('<label class="goq"><svg aria-hidden="true"><use href="#i-search"/></svg><input id="goQ" type="search" enterkeyhint="search" autocomplete="off" placeholder="' + esc(W.cite && W.cite.sec || GROUPINGS.some(v => v.at) ? ST('reader_section_ang_hint') : ST('reader_section_hint')) + '" aria-label="' + esc(ST('reader_section_find')) + '"></label><div class="secs" id="goList">' + rows.map(r => row(r)).join('') + '</div>');
  const wire = () => $$('#goList [data-to]').forEach(b => b.onclick = () => { closeSheet(); const ln = +(b.dataset.ln || 0); if (ln) openReader(R.org, +b.dataset.to, true, ln); else jumpTo(+b.dataset.to, 'sec' in b.dataset && pageLines().size > 0); });   // a section in a work with numbered pages is listed by its page (Ang 1350)
  // what the box finds, in what is open only: the sections whose label or name holds it (an Ang or a number is in the label),
  // then its lines that hold it, each opening at its line
  $('#goQ').oninput = () => { const q = $('#goQ').value.trim(), latin = /[a-zA-Z]/.test(q), f = x => latin ? normL(x || '') : normD(x || ''), nq = f(q);
    if (!q){ $('#goList').innerHTML = rows.map(r => row(r)).join(''); wire(); return; }
    const hit = rows.filter(r => f(r.label || spanLabel(r.i, r.end)).includes(nq) || f(r.name).includes(nq)), out = hit.map(r => row(r));
    if (nq.length >= 2) for (let i = A; i <= B && out.length < 60; i++){ if (g && !g.set.has(i)) continue; const t = IT[i].t || [];
      IT[i].v.forEach((l, n) => { if (out.length < 60 && (f(l).includes(nq) || latin && f(t[n]).includes(nq))) out.push(row({i, name: l, label: itemLabel(i)}, n)); }); }
    $('#goList').innerHTML = out.join('') || '<div class="empty">' + ST('common_nothing_found') + '</div>'; wire(); };
  wire(); const o = $('#goList .on'); if (o) setTimeout(() => o.scrollIntoView({block: 'center'}), 60);
}
$('#rMid').onclick = () => sectionSheet();
$('#rBack').onclick = back;
// the same हिं · En · शब्द switch in every header (library, work, reader): one setting, shown and changed anywhere
$$('.lyr.layers button').forEach(b => b.onclick = () => { if (b.dataset.l === 'r'){ toggleRecite(); return; }
  if (S.settings.recite){ S.settings.recite = false; delete S.settings.preRecite; applyRecite(); }   // a meaning turned on ends recitation mode: only that meaning shows
  const was = LANG(), l = b.dataset.l; S.settings.layers[l] = !S.settings.layers[l];
  // the meanings and the app's language are coupled: English meaning on → English; only Hindi → Hindi; neither → unchanged
  if (S.settings.layers.e) chooseLang('en', true); else if (hiOn()) chooseLang('hi', true); else if (paOn()) chooseLang('pa', true);
  save(); syncLayers(); if (LANG() !== was) applyLang();
  const v = CURVIEW; if (v === 'reader') refreshReader(); });
// हिं · En on the library and work pages sets the language and the meaning with it: Hindi → the Hindi meaning only, English → the English meaning only
$$('.lyr.uilang button').forEach(b => b.onclick = () => { if (LANG() === b.dataset.u && S.settings.ui === b.dataset.u) return; chooseLang(b.dataset.u); if (S.settings.recite){ S.settings.recite = false; delete S.settings.preRecite; applyRecite(); } save(); applyLang(); syncLayers(); onView(CURVIEW); });
function syncLayers(){
  // the capsule's first two places are the two meaning switches shown for this work (capKinds)
  const cb = $$('#rLayers button'), ck = capKinds(); if (cb.length >= 2) [0, 1].forEach(n => { cb[n].hidden = !!W && n >= ck.length; });   // a meaning switch only for a meaning the work has
  if (cb.length >= 2 && Object.keys(LANGS).length) ck.forEach((k, n) => { const b = cb[n], M = LANGS[k] && LANGS[k].meaning; b.dataset.l = LK(k); b.textContent = M ? M.short : k; b.classList.toggle('lat', k === 'en'); b.classList.toggle('gur', k === 'pa'); });
  $$('.lyr.layers button').forEach(b => b.classList.toggle('on', b.dataset.l === 'r' ? !!S.settings.recite : layerOn(b.dataset.l))); const pl = pageLangs(); $$('.lyr.uilang button').forEach(b => { b.hidden = !pl.includes(b.dataset.u); b.classList.toggle('on', pageLang() === b.dataset.u); }); }   // only the languages this page has
// a whole new state (a file opened with "Replace everything", or the cloud's): theme, language, meanings and the page all follow it
function applyState(){ applyTheme(); applyLang(); applyRecite(); applyTiming(); if (CURVIEW === 'reader' && W) refreshReader(); else onView(CURVIEW); }
function applyRecite(){ document.body.classList.toggle('recite', !!S.settings.recite); syncLayers(); }
// recitation mode is the fourth button of the reader's हिं · En · शब्द · 📖 capsule: turning it on hides
// the meanings (the layers that were on are remembered); turning it off — or turning any meaning on — brings them back
function toggleRecite(){
  const on = !S.settings.recite; S.settings.recite = on;
  if (on){ S.settings.preRecite = Object.assign({}, S.settings.layers); for (const k in S.settings.layers) S.settings.layers[k] = false; }
  else if (S.settings.preRecite){ Object.assign(S.settings.layers, S.settings.preRecite); delete S.settings.preRecite; }
  save(); applyRecite(); applyLang(); if (CURVIEW === 'reader') refreshReader();
  toast(on ? ST('reader_recitation_on') : ST('reader_recitation_off'));
}
// One ☰ sheet on every page: Bookmarks & notes (inside a work), the dark theme, the tour, and "More" — a
// page with the rare things (transliteration, sources, audio timing, privacy). Nothing here repeats the header:
// the meanings, recitation mode, the text size and the language are the header's capsules; sections are the reader's
// footer; the playing speed is in the player.
function mainMenu(){
  const inWork = !!W && CURVIEW !== 'library', th = S.settings.theme;
  openSheet('<div class="menu">' + (inWork ? '<button data-m="bm"><svg><use href="#i-bm"/></svg>' + ST('bookmarks_title') + '</button>' : '') +
    '<div class="menusw">' + sw('mth', ST('menu_dark_theme'), '', th === 'dark', 'theme') + '</div>' +
    (gpOn() ? '<button data-m="group"><svg><use href="#i-group"/></svg>' + ST('group_path_title') + (GP.role === 'lead' ? ' <span class="gplive">' + ST('menu_group_path_leading') + gpFmt(GP.code) + '</span>' : GP.role ? ' <span class="gpdot"></span>' : '') + '</button>' : '') +
    '<button data-m="share"><svg><use href="#i-share"/></svg>' + ST('menu_share_app') + '</button>' +
    (NATIVE ? '<button data-m="dl"><svg><use href="#i-dl"/></svg><span class="grow">' + ST('downloads_title') + '</span>' + iosBadge() + '</button>' : '') +
    '<button data-tour><svg><use href="#i-tour"/></svg>' + ST('menu_tour') + '</button>' +
    '<button data-m="set"><svg><use href="#i-set"/></svg>' + ST('settings_title') + '</button></div>');
  $('#mth').onchange = e => { S.settings.theme = e.target.checked ? 'dark' : 'light'; applyTheme(); save(); };   // light or dark, nothing else
}
$('#rMore').onclick = mainMenu;
$('#sheetBody').addEventListener('click', ev => {
  const b = ev.target.closest('[data-m]'); if (!b) return;
  const m = b.dataset.m; closeSheet();
  if (m === 'bm') show('bookmarks'); if (m === 'set') show('settings'); if (m === 'share') shareApp(); if (m === 'group') gpSheet(); if (m === 'dl') show('downloads');
});
// ☰ › Share the app: one short line and one link, <site>/get, which sends an Android phone to the store app
// (library/apps.json → "store") and anything else to the website; chat apps show the site's card under it (title, the
// library's contents, the picture app/share-card.png). Through the phone's share sheet, or copied where there is none
async function shareApp(){
  // ?app=<id> only for a store app other than the first (library/apps.json): with one app the link stays short
  const app = new URLSearchParams(location.search).get('app'); let first = '';
  try { first = Object.keys(await getJSON('apps')).find(k => !k.startsWith('_')) || ''; } catch (e) {}
  const link = location.origin + '/get' + (app && app !== first ? '?app=' + encodeURIComponent(app) : '');
  const text = ST('menu_share_app_text') + '\n' + link;   // the card under the link says what is inside
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the phone's own share sheet
  try { if (navigator.share){ await navigator.share({title: ST('common_app_name'), text}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(text); toast(ST('common_copied')); } catch (e) { toast(link); }
}
// the words at the top of the reader's page (a text node and a place in it), so that a change of letter size can keep them there: a verse
// with its footnotes and commentary is longer than the screen, so keeping only its verse would throw the reader back to its start
function topWords(){ const b = $('#reader .bar').getBoundingClientRect().bottom;
  for (let y = b + 6; y < innerHeight - 60; y += 12) for (const x of [.5, .3, .7]){
    let n, o; if (document.caretPositionFromPoint){ const c = document.caretPositionFromPoint(innerWidth * x, y); n = c && c.offsetNode; o = c && c.offset; } else { const c = document.caretRangeFromPoint(innerWidth * x, y); n = c && c.startContainer; o = c && c.startOffset; }
    if (!n || n.nodeType !== 3 || !n.data.trim() || !n.parentElement.closest('#pages')) continue;
    const r = document.createRange(), k = Math.min(o, n.data.length - 1), top = () => { r.setStart(n, k); r.setEnd(n, k + 1); return r.getBoundingClientRect().top; };
    if (top() >= b - 2 && Math.abs(top() - y) < 60) return top; }
  return null; }
function setSize(d){
  const on = $('#reader').classList.contains('on'), top = on ? topWords() : null, y = top && top(), i = on && !top ? topVisibleItem() : null;
  S.settings.size = Math.max(16, Math.min(34, S.settings.size + d)); applyTheme(); save(); fitPlace();
  if (top) window.scrollBy(0, top() - y); else if (i != null) scrollToItem(i);
  toast(ST('header_letter_size') + ' ' + DEV(S.settings.size));
}
$$('.szm').forEach(b => b.onclick = () => setSize(-2)); $$('.szp').forEach(b => b.onclick = () => setSize(2));
$('#rBody').addEventListener('click', ev => {
  // a work loaded by part: a tap on a verse whose part is not in yet (a word, ⋮, copy, a correction) waits for it
  const v0 = ev.target.closest('.verse'), k0 = v0 ? IT[+v0.dataset.i].p : null;
  if (!partReady(k0)){ loadPart(k0).then(() => readerTap(ev)); return; }
  readerTap(ev);
});
function readerTap(ev){
  const nx = ev.target.closest('[data-next]'); if (nx){ openReader(R.org, +nx.dataset.next); return; }
  const af = ev.target.closest('[data-after]'); if (af){ openPage(af.dataset.after); return; }
  const mw = ev.target.closest('.mw'); if (mw){ mw.classList.add('sel'); wordSheet(mw.dataset.mw, null, mw.dataset.ml); return; }   // a hard word of a meaning
  const qw = ev.target.closest('.qw'); if (qw){ const it = IT[+qw.closest('.verse').dataset.i]; wordSheet(qw.dataset.w, null, it.l || W.lang, +qw.closest('.verse').dataset.i); return; }
  const bk = ev.target.closest('.bk'); if (bk){ bookSheet(bk.dataset.bk, bk.dataset.ml); return; }
  const v = ev.target.closest('.verse'), i = v ? +v.dataset.i : null;
  const a = ev.target.closest('[data-a]');
  if (a){
    const act = a.dataset.a;
    if (act === 'play'){ qClear(); playFrom(i, i); }   // ▶ beside a verse plays that verse; “Listen from here” keeps going
    else if (act === 'tstart' || act === 'tend'){
      if (!PL.on || !ytOK){ toast(ST('timing_play_first_verse')); return; }
      setTime(i, act === 'tstart' ? 1 : 2, nowAt()); if (act === 'tstart'){ flagDone(IT[i].id); save(); } rerenderItem(i);
    }
    else if (act === 'tn'){ const x = SRC.au.at[IT[i].id], k = +a.dataset.k; if (setTime(i, k, Math.max(0, x[k] + a.dataset.d * step())) === false) return; if (k === 1){ flagDone(IT[i].id); save(); } rerenderItem(i); if (!livePlay()) snippet(i, k); }
    else if (act === 'tflag') toggleFlag(i);
    else if (act === 'tok'){
      // ✓ Confirm: a helper's time becomes yours; a start the library lists to check (or a flagged one) is kept as it is,
      // as a start confirmed, so it leaves the to-hear list and goes with your next Publish
      if (confirmVerse(i) !== false) toast(ST('timing_confirmed'));
    }
    else if (act === 'tundo'){ if (!undoLine(i)) clearStart(i); toast(ST('timing_undone')); }
    else if (act === 'lstart' || act === 'lend'){
      if (!PL.on || !ytOK){ toast(ST('timing_play_first_line')); return; }
      markLine(i, +a.dataset.k, act === 'lend');
    }
    else if (act === 'tnone'){ setTime(i, 2, null); rerenderItem(i); }
    else if (act === 'bm'){ const me = ME(), k = KEY(IT[i].id); const had = !!me.bm[k]; if (had) delete me.bm[k]; else { me.bm[k] = Date.now(); if (TOUR) TOUR.bmAdded = true; } save(); rerenderItem(i); toast(!had ? ST('reader_verse_bookmark_added') : ST('common_bookmark_removed')); }
    else if (act === 'enote') noteSheet(i, +a.dataset.k);
    else if (act === 'cmf') cmFold(a);
    else if (act === 'menu') itemMenu(i);
    else if (act === 'done'){ const o = a.dataset.o, n = +a.dataset.n, d = DONE(ME(), o); if (d[n]) delete d[n]; else d[n] = Date.now(); save(); const box = a.closest('.pause'); const tmp = document.createElement('div'); tmp.innerHTML = pauseHTML(+a.dataset.i); const nb = Array.from(tmp.children).find(x => x.dataset.pause === o + n); if (box && nb) box.replaceWith(nb); if (d[n]) toast(VN(n, o) + ST('common_complete_suffix')); }
    return;
  }
  const w = ev.target.closest('.w'); if (w){ w.classList.add('sel');
    const n = v && !w.dataset.w ? [...v.querySelectorAll('.vtext .w')].filter(x => cleanWord(x.textContent) === cleanWord(w.textContent)).indexOf(w) + 1 : 0;   // which time in the verse (a word of the word list: every time)
    wordSheet(w.dataset.w || w.textContent, null, v ? langOf(i) : W.lang, i, n || null); }
}
function noteSheet(i, k){
  const me = ME(), key = KEY(IT[i].id), arr = me.notes[key] || [], cur = k != null ? arr[k] : null;
  openSheet('<h2>' + (cur ? ST('reader_note_edit_title') : ST('common_write_note')) + '</h2><p class="small muted">' + esc(itemLabel(i)) + '</p><textarea id="nt" placeholder="' + ST('reader_note_placeholder') + '">' + esc(cur ? cur.t : '') + '</textarea><div class="acts"><button class="btn" id="nSave">' + ST('common_save') + '</button>' + (cur ? '<button class="btn ghost" id="nDel">' + ST('reader_note_delete') + '</button>' : '') + '</div>');
  setTimeout(() => $('#nt').focus(), 250);
  $('#nSave').onclick = () => { const t = $('#nt').value.trim(); if (!t){ closeSheet(); return; } if (cur){ cur.t = t; cur.ts = Date.now(); } else { (me.notes[key] = arr).push({t, ts: Date.now()}); } save(); closeSheet(); rerenderItem(i); toast(ST('reader_note_saved')); };
  if ($('#nDel')) $('#nDel').onclick = () => { arr.splice(k, 1); if (!arr.length) delete me.notes[key]; save(); closeSheet(); rerenderItem(i); };
}
function itemMenu(i){
  const id = IT[i].id, edited = verseOf(i).edited || MK().some(k => { const m = mean(k, i); return m && m.edited; });
  openSheet('<p class="small muted">' + esc(itemLabel(i)) + '</p><div class="menu">' + (hasAu(i) ? '<button data-x="play"><svg><use href="#i-play"/></svg>' + ST('reader_verse_menu_play') + '</button>' : '') + '<button data-x="note"><svg><use href="#i-note"/></svg>' + ST('common_write_note') + '</button>' + '<button data-x="copy"><svg><use href="#i-copy"/></svg>' + ST('reader_verse_menu_copy') + '</button>' + '<button data-x="sv"><svg><use href="#i-share"/></svg>' + ST('reader_verse_menu_share') + '</button>' + (EDITS ? '<button data-x="edit"><svg><use href="#i-edit"/></svg>' + ST('reader_verse_menu_improve') + '</button>' : '') + (edited ? '<button data-x="revert"><svg><use href="#i-undo"/></svg>' + ST('reader_verse_menu_remove_correction') + '</button>' : '') + '</div>');
  $$('#sheetBody [data-x]').forEach(b => b.onclick = () => {
    const x = b.dataset.x; closeSheet();
    if (x === 'play'){ qClear(); playFrom(i, R.b); PL.whole = false; PL.endMsg = RNAME() + ST('common_complete_suffix'); }   // to the end of what is open: the kāṇḍa, or the vishram
    if (x === 'copy'){ const ks = shownKinds().length ? shownKinds() : capKinds(); const txt = verseOf(i).v.map(sv).join('\n') + ks.map(k => mean(k, i)).filter(Boolean).map(m => '\n\n' + m.x).join(''); (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast(ST('common_copied'))).catch(() => toast(ST('common_copy_failed'))); }
    if (x === 'sv') shareLink('v', i);
    if (x === 'note') noteSheet(i, null);
    if (x === 'edit') editSheet(i);
    if (x === 'revert'){ S.profiles.forEach(p => { delete p.fix[KEY(id)]; MK().forEach(k => { if (SRC[k]) delete p.fix[KEY(SRC[k].id + ':' + id)]; }); }); save(); rerenderItem(i); toast(ST('reader_verse_menu_restored')); }
  });
}
function editSheet(i){
  const id = IT[i].id, vv = verseOf(i), EK = MK().filter(k => SRC[k] && mean(k, i));
  openSheet('<h2>' + ST('reader_correction_title') + '</h2><p class="small muted">' + ST('reader_correction_note') + '</p><div class="field"><label>' + esc(itemLabel(i)) + '</label><textarea id="ev" style="font-weight:700">' + esc(vv.v.join('\n')) + '</textarea></div>' + EK.map(k => '<div class="field"><label>' + LBM(k) + ' · ' + esc(TT(SRC[k].meta.title)) + '</label><textarea id="em-' + k + '"' + (k === 'en' ? ' class="lat"' : '') + '>' + esc(mean(k, i).x) + '</textarea></div>').join('') + '<div class="acts"><button class="btn" id="eSave">' + ST('common_save') + '</button></div>');
  $('#eSave').onclick = () => {
    const me = ME(); const v = $('#ev').value.split('\n').map(s => s.trim()).filter(Boolean);
    if (v.join('\n') !== IT[i].v.join('\n')) me.fix[KEY(id)] = {v}; else delete me.fix[KEY(id)];
    EK.map(k => [k, '#em-' + k]).forEach(([k, sel]) => { if (!$(sel) || !SRC[k]) return; const x = $(sel).value.trim(), orig = (SRC[k].m[id] || [])[0], key = KEY(SRC[k].id + ':' + id); if (x !== orig) me.fix[key] = {m: x}; else delete me.fix[key]; });
    save(); closeSheet(); rerenderItem(i); toast(ST('reader_correction_saved'));
  };
}

/* ---------------- shared links (docs/PLAYBOOK.md §6, "A shared link"; docs/LIBRARY.md §6) ----------------
   A link names a verse, a section or a part by its link number (tools/works/links.py), never by its id: ids are ours to
   change, a link sent on a phone lives for ever. ?w=<work>&l=v<n> | s<n> | p<n>; through the preview service
   (apps/app.json → "share") <share>/<work>/v<n>, which shows the verse in the chat's preview and then opens the same. */
const SHARE_URL = window.__SHARE_URL || "https://s.craadle.org".replace(/^%.*%$/, '');
let LINKS = null;   // the open work's links/index.json
async function linkIndex(){ if (!LINKS || LINKS.w !== W.id){ const x = await getJSON(W.path + '/links/index'); x.w = W.id; x.c = {}; LINKS = x; } return LINKS; }
async function linkChunk(L, k){ if (!L.c[k]) L.c[k] = await getJSON(W.path + '/links/' + k).catch(() => ({})); return L.c[k]; }
// a verse's link number: its chunk is near its place in the work (the register began in reading order), else any other
async function verseNumber(id, i){
  const L = await linkIndex(), n = Math.ceil(L.v / L.chunk), g = Math.min(n - 1, Math.floor(i / L.chunk));
  const order = [g].concat([...Array(n).keys()].filter(k => k !== g).sort((a, b) => Math.abs(a - g) - Math.abs(b - g)));
  for (const k of order){ const C = await linkChunk(L, k); for (const m in C) if (C[m][0] === id) return +m; }
  return null;
}
const secName = i => SECN(PAGES[itemPage[i]].s) || itemLabel(i);
async function linkOf(kind, i, local){   // local: the site's own ?w=&l= link, never the preview service's
  const L = await linkIndex(); let n = null;
  if (kind === 'v') n = await verseNumber(IT[i].id, i);
  else if (kind === 's'){ for (const m in L.s) if (L.s[m][0] === IT[i].p && L.s[m][1] === String(IT[i].s)){ n = +m; break; } }
  else for (const m in L.p) if (L.p[m][0] === IT[i].p){ n = +m; break; }
  if (n == null) return null;
  if (SHARE_URL && !local && kind !== 's'){   // the library-wide number (library/links.json): s.craadle.org/5170, /p49
    try { const G = await getJSON('links'); let off = 0;
      for (const [w, lo, hi] of G[kind]){ if (w === W.id && n >= lo && n <= hi) return SHARE_URL + '/' + (kind === 'p' ? 'p' : '') + (off + n - lo + 1); off += hi - lo + 1; } } catch (e) {}
  }
  return SHARE_URL && !local ? SHARE_URL + '/' + W.id + '/' + kind + n : location.origin + location.pathname + '?w=' + encodeURIComponent(W.id) + '&l=' + kind + n;
}
async function shareLink(kind, i, name){
  let url; try { url = await linkOf(kind, i); } catch (e) {}
  if (!url && kind === 's') try { url = await linkOf('v', i); } catch (e) {}   // a section without a link of its own: its first verse's
  if (!url){ toast(ST('common_link_failed')); return; }
  // the message (the owner): a verse's first four lines, a part's name and work; the link on a line of its own. The chat's
  // card says where it is from and carries the meaning, so the message does not repeat it
  const tl = new Set(IT[i].tl || []), lines = verseOf(i).v.filter((l, k) => !tl.has(k)).slice(0, 4).map(sv);
  const text = (name ? name + ' · ' + TT(W.title) : kind === 'v' ? lines.join('\n') : KNAME(IT[i].p) + ' · ' + TT(W.title)) + '\n' + url;   // a part, a section or a topic: its name and work
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the device's own share sheet
  if (navigator.share) navigator.share({text}).catch(() => {});   // the link inside the text: a url apart would be joined to it on one line
  else (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => toast(ST('common_link_copied'))).catch(() => toast(ST('common_copy_failed')));
}
// Share <work> (the owner: as a verse and a part are shared), at the end of About this work: the work's name, then its link
// on a line of its own, s.craadle.org/w12 (its place in library/links.json "w", which never changes), else the site's ?w=
async function shareWork(id){
  let url = null; try { const G = await getJSON('links'), n = (G.w || []).indexOf(id); if (SHARE_URL && n >= 0) url = SHARE_URL + '/w' + (n + 1); } catch (e) {}
  if (!url) url = location.origin + location.pathname + '?w=' + encodeURIComponent(id);
  const nd = workNode(id), text = TT(nd.title || (W && W.id === id ? W.title : {hi: id, en: id})) + '\n' + url;
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the device's own share sheet
  if (navigator.share) navigator.share({text}).catch(() => {});
  else (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => toast(ST('common_link_copied'))).catch(() => toast(ST('common_copy_failed')));
}
// a part's or a section's row: its ⋮ (or a long press on the row) opens a sheet with its name, how much and how long, then
// ▶ Play, Add to queue and Share <name> (the owner, in that order); Play and Add to queue only where it has a recording.
// share: [kind, verse] of its link — a part 'p', a section 's', or a stretch that is neither (a topic) by its first verse 'v'
function rowSheet(name, a, b, share, li){
  const ds = li && li.querySelector('.ds') ? li.querySelector('.ds').textContent : '', dur = li && li.querySelector('.ldur') ? li.querySelector('.ldur').textContent : '', au = firstAu(a, b) != null;
  openSheet('<h2>' + esc(name) + '</h2>' + (ds || dur ? '<p class="small muted">' + esc([ds, dur].filter(Boolean).join(' · ')) + '</p>' : '') + '<div class="menu">' +
    (au ? '<button data-x="rplay"><svg><use href="#i-play"/></svg>' + ST('common_play') + '</button><button data-x="rqueue"><svg><use href="#i-queue"/></svg>' + ST('work_part_menu_queue') + '</button>' : '') +
    '<button data-x="rshare"><svg><use href="#i-share"/></svg>' + ST('common_share') + '</button></div>');
  $$('#sheetBody [data-x]').forEach(x => x.onclick = () => { closeSheet(); const d = x.dataset.x;
    if (d === 'rplay') playRange('k', a, b); else if (d === 'rqueue') queueAdd(a, b, name); else shareLink(share[0], share[1], name); });
}
// the queue (the owner: queue up parts before a walk, and keep the phone in the pocket): what is queued plays, in order, after
// what is playing ends (Repeat first: with Repeat on, the queue waits); any ▶ the reader taps — Play all, a row's ▶, a verse's ▶,
// Play from here, Play here — plays at once and empties it, and so does stopping (✕, another work); a step (⏮ ⏭) keeps it.
// Only the open work's parts and sections: another work would be loaded mid-play. Nothing playing: it plays now.
// what a row's menu is about: a part (its link 'p'), else a section that starts there ('s'), else a topic, by its first verse
function rowMenu(a, el){
  const li = el.closest('li');
  if (el.dataset.part != null){ const k = +el.dataset.part; rowSheet(KNAME(k), a, +el.dataset.pb, ['p', a], li); return; }
  const b = +el.dataset.sb, name = el.dataset.name, pg = PAGES[itemPage[a]];
  rowSheet(name, a, b, pg && pg.from === a && hasSec(pg) ? ['s', a] : ['v', a], li);
}
function qClear(){ PL.q = []; }
function queueAdd(a, b, name){
  if (!PL.on || GP.role === 'follow'){ playRange('k', a, b); return; }
  PL.q.push({a, b, name}); pSub();
  toastLight(ST('player_queue_added', {name, n: PL.q.length}));
}
function qNext(){ while (PL.q.length){ const x = PL.q.shift(); if (playRange('k', x.a, x.b, true)) return true; } return false; }
// opening a link: the verse lit, the section at its first verse, the part at its start with "Play ▶"
async function openLink(l){
  const m = /^([vsp])([0-9]+)$/.exec(l || ''); if (!m) return false;
  let L; try { L = await linkIndex(); } catch (e) { return false; }
  const n = +m[2]; let i = null;
  if (m[1] === 'v'){ const C = await linkChunk(L, Math.floor((n - 1) / L.chunk)); if (C[n] && ID[C[n][0]] != null) i = ID[C[n][0]]; }
  else if (m[1] === 's'){ const e = L.s[n]; if (e) i = IT.findIndex(x => x.p === e[0] && String(x.s) === e[1]); }
  else { const e = L.p[n]; if (e) i = IT.findIndex(x => x.p === e[0]); }
  if (i == null || i < 0) return false;   // a verse no longer in the work: the work's own page
  openReader('k', i, m[1] === 'v');
  if (m[1] === 'p' && hasAu(i)){ const p = IT[i].p; let b = i; while (b + 1 < IT.length && IT[b + 1].p === p) b++; setTimeout(() => toastAct(KNAME(p), ST('common_play') + ' ▶', () => playRange('k', i, b)), 600); }
  return true;
}
// "Get the app": a phone with Android that came by a link, on the website (not in the app); ✕ hides it for good
async function appBar(){
  if (S.settings.noAppBar || IN_APP || !/Android/i.test(navigator.userAgent) || BUNDLE) return;
  let store = ''; try { const A = await getJSON('apps'), wp = (W && W.path) || ''; for (const k in A){ const a = A[k]; if (a && a.store && (a.shelves || []).some(x => wp === x || wp.startsWith(x + '/'))){ store = a.store; break; } } } catch (e) {}
  if (!store) return;
  const b = document.createElement('div'); b.id = 'appBar'; b.className = 'appbar';
  b.innerHTML = '<span>' + ST('link_app_bar') + '</span><a class="btn small" href="' + esc(store + (store.includes('?') ? '&' : '?') + 'referrer=utm_source%3Dshare') + '" target="_blank" rel="noopener">' + ST('link_app_bar_get') + '</a><button class="vb" aria-label="' + ST('link_app_bar_close') + '">✕</button>';
  b.querySelector('button').onclick = () => { S.settings.noAppBar = 1; save(); b.remove(); };
  document.body.appendChild(b);
}

/* ---------------- audio from YouTube: hands-free recitation ---------------- */
let AUT = [], ytVid = '', ytOK = false, ytInfo = {t: 0, st: -1, d: 0}, ytWait = null;
let PL = {on: false, t: -1, end: null, cur: -1, loop: false, from: null, q: []};   // loop: Repeat (🔁 in the player); from: the first verse of what was asked; q: the queue, [{a, b, name}]
// group paath (its section is before boot): the relay's address (apps/app.json → "group", written in by build.py) and this device's part in one
const GROUP_URL = window.__GROUP_URL || "wss://group.craadle.org".replace(/^%.*%$/, '');
const GPK = 'scriptures.group.v1';        // this device's sitting (role, code, key, mode, sound), so a refresh stays in it
const GPM = 'scriptures.group.mine.v1';   // the leader's own code and key, kept for the next sitting until the leader ends the code
const GPJ = 'scriptures.group.last.v1';   // the code this device last joined ("Join 123 456 again")
// m: the sitting's mode ("room": only the leader's device plays; "apart": a follower may play too); hear: this follower plays
const GP = {role: null, code: '', key: '', m: 'room', hear: false, ws: null, live: false, n: 0, s: null, base: null, lat: 0.08, sent: null, sentAt: 0, wait: 1000, opened: false, prevAu: {}, lastAt: 0, away: false, none: false, pongDue: 0, rtts: []};
function tkey(){ return W.id + ':' + SRC.au.meta.id; }
// timing review: under every verse, the verse's own buttons. You mark the verse you are looking at, never a guess:
// "Starts now" when you hear its first word, "Ends now" when it is over (a refrain or music follows), ▶ to hear it.
// the signs of Starts now / Ends now, and of each line's start and end: icons, never emoji in text (docs/PLAYBOOK.md §7)
const ICS = '<svg class="tic" aria-hidden="true"><use href="#i-clock"/></svg>', ICE = '<svg class="tic" aria-hidden="true"><use href="#i-stop"/></svg>';
function markBar(i){
  const x = SRC.au.at[IT[i].id], mine = myStarts()[IT[i].id], own = ownAt(IT[i].id), est = toHear(i), by = fromOf(IT[i].id);
  // a start set by the verse before's Ends now says so (the owner: ↶ came on a verse he had not touched, with no ✓)
  const pm = i > 0 && myStarts()[IT[i - 1].id], fromEnd = mine && x && pm && pm[0] === x[0] && pm[2] != null && Math.abs(pm[2] - x[1]) < 0.001;
  const when = x ? ST('timing_start_at') + fmtT(x[1]) + (x[2] != null ? ST('timing_end_at') + fmtT(x[2]) : '') : ST('timing_no_time');
  // − / + sit on either side of "Starts now" / "Ends now", in the same line: for a start you set, and for an end that is set
  const grp = (k, act, label, on) => '<span class="tgrp">' + (on ? '<button class="tn" data-a="tn" data-k="' + k + '" data-d="-1" aria-label="−">−</button>' : '') + '<button data-a="' + act + '">' + label + '</button>' + (on ? '<button class="tn" data-a="tn" data-k="' + k + '" data-d="1" aria-label="+">+</button>' : '') + '</span>';
  // a time confirmed — on this phone ("yours") or by the owner and already in the library ("sent") — has − / + for fine-tuning
  // under the times: "Until next" when an end is set; ↶ Undo is the verse's bottom-left corner; the step is in the player bar; the ⋮ menu holds nothing about timing
  const chips = own && x && x[2] != null ? '<button class="tchip" data-a="tnone">' + ST('timing_until_next') + '</button>' : '';
  return '<div class="tmark">' + grp(1, 'tstart', ICS + ST('timing_start_now'), !!(own && x)) + grp(2, 'tend', ICE + ST('timing_end_now'), !!(own && x && x[2] != null)) + 
    '<span class="tinfo">' + when + (by ? ' · <b class="test">' + ST('timing_from_helper', {name: esc(by)}) + '</b>' : mine ? ' · <b>' + ST('timing_yours') + (fromEnd ? ST('timing_from_end', {name: playLabel(i - 1)}) : '') + '</b>' : own ? ' · <b>' + ST('timing_sent') + '</b>' : est && SRC.au.toHearSet.has(IT[i].id) ? ' · <b class="test">' + ST('timing_estimated') + '</b>' : est ? ' · <b class="test">' + ST('timing_moved') + '</b>' : '') + '</span>' + (chips ? '<span class="tchips">' + chips + '</span>' : '') + '</div>';
}
// how far each − / + moves a time: the saffron ±… s chip in the player bar, beside ✕, shown while timing is on
const STEPS = [0.1, 0.25, 0.5, 1];
function syncStep(){ const b = $('#pStep'); b.hidden = !S.timing.on; b.textContent = '±' + step() + ' s'; syncToHear(); }
// Next ▸ (saffron, beside the step while Audio timing is on): the next verse still to hear after the one playing (or in view),
// round to the first; one tap goes there and plays it. It shows how many are left and hides when none is.
function toHearIds(){ const A = SRC.au; if (!S.timing.on || !A || !A.toHearSet) return []; return IT.map((x, i) => i).filter(toHear); }
function syncToHear(){ const b = $('#pToHear'), n = toHearIds().length; b.hidden = !n; b.textContent = ST('timing_next_to_hear_count') + DEV(n); }
$('#pToHear').onclick = () => {
  const ids = toHearIds(); if (!ids.length){ syncToHear(); return; }
  const cur = PL.on && PL.cur >= 0 ? PL.cur : topVisibleItem(), i = ids.find(k => k > cur) ?? ids[0];
  jumpTo(i); const el = document.getElementById('v' + i); if (el){ el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash'); }
  qClear(); playFrom(i);
};
$('#pStep').onclick = () => { S.timing.step = STEPS[(STEPS.indexOf(step()) + 1) % STEPS.length]; save(); syncStep(); toast('− / + = ' + step() + ' s'); };
function step(){ return S.timing.step || 0.5; }
// a start that is only a guess — listed to be checked by the library, or placed again by text length to fit the set times — and not confirmed on this phone
// a verse to check: listed by the library, or placed again around set times (moved) — except for a source whose list is a
// fixed sample ("to_hear_only": the owner scores the timings on it, and setting a verse's neighbours must not add to it) — or flagged
// a verse's time confirmed as it stands: a helper's time becomes the owner's, a stage's start is kept as a start confirmed
function confirmVerse(i){ const id = IT[i].id, x = SRC.au.at[id];
  if (!fromOf(id) && !ownAt(id) && x && setTime(i, 1, x[1]) === false) return false;
  unfrom(id); flagDone(id); save(); if (document.getElementById('v' + i)) rerenderItem(i); syncToHear(); }
function toHear(i){ const id = IT[i].id, A = SRC.au; return !!(S.timing.on && A && A.toHearSet && (((A.toHearSet.has(id) || (A.ordered && !A.to_hear_only && A.ordered.has(id))) && !myStarts()[id]) || FLAGGED.has(id))); }
// a timing flag (the owner: a listener hears where the recording and the verse part), set with the verse's ⚑ ("Review audio
// timing"; nothing in ⋮); once set, the blue dot (REVB) on the verse's ▶ shows it (timing belongs to playing): only a
// verse flagged joins the to-hear list (also one whose start was set), and leaves it once its start is set (or ✓ Confirm).
// {flagged id: when}
let FLAGGED = new Set();
const REVB = '<span class="revd"></span>';
function flagsNow(){ return (SRC.au && S.timing.flags[tkey()]) || {}; }
function syncFlags(){ FLAGGED = new Set(Object.keys(flagsNow())); }
function toggleFlag(i){
  const k = tkey(), F = S.timing.flags[k] = S.timing.flags[k] || {}, id = IT[i].id, had = !!F[id];
  if (had) delete F[id]; else F[id] = Date.now();
  if (!Object.keys(F).length) delete S.timing.flags[k]; save(); syncFlags(); rerenderItem(i); if (S.timing.on) syncToHear();
  toast(had ? ST('timing_to_hear_removed') : ST('timing_to_hear_added'));   // one name for the list, the pair matching
}
// the verses next to the one being recited carry ⚑ too
function markNear(){ $$('#rBody .verse.near').forEach(v => v.classList.remove('near')); if (!PL.on || PL.cur < 0) return; [PL.cur - 1, PL.cur + 1].forEach(j => { const el = document.getElementById('v' + j); if (el) el.classList.add('near'); }); }
function flagDone(id){ const k = tkey(), F = S.timing.flags[k]; if (!F || !F[id]) return; delete F[id]; if (!Object.keys(F).length) delete S.timing.flags[k]; syncFlags(); }   // its start was set (or checked)
function myStarts(){ return (SRC.au && S.timing.fix[tkey()]) || {}; }
// a verse confirmed: on this phone (myStarts), or by the owner and published (the audio JSON's "confirmed" list) — kept exactly as given
function ownAt(id){ const A = SRC.au; return myStarts()[id] || (A && A.confirmedSet && A.confirmedSet.has(id) ? A.at0[id] : undefined); }
function fromOf(id){ return SRC.au ? (S.timing.from[tkey()] || {})[id] : undefined; }
function unfrom(id){ const f = S.timing.from[tkey()]; if (f){ delete f[id]; if (!Object.keys(f).length) delete S.timing.from[tkey()]; } }
/* confirmed line starts and ends (the owner: inside a long verse the page turned to a line before or after it was sung, and
   nothing could correct it). Only in a verse of more than 5 lines, in timing mode: the clock at a line's left, "this line starts
   now"; the stop square at its right, "it ends now" (music or a refrain follows), which also starts the next line when you have not set
   its start, as a verse's Ends now does. No times are shown: a button you set has a saffron circle behind its sign, blue once sent. Each mark
   is a singing of that line ([track, start, line, end]); a tap within 4 s of your mark of the same line is that singing
   again (the new tap wins), a later one another singing (a rahao sung again). ↶ takes back the last line mark of the verse.
   They go with Publish ("lines" in the Timing: issue; tools/audio/apply_confirmed_times.py → confirmed-alignment-lines.json) and
   win over MMS's (tools/audio/METHOD.md step 6). */
const LINE_MIN = 6;   // more than 5 lines (the owner)
function myLines(){ return (SRC.au && S.timing.lines[tkey()]) || {}; }
// the owner's lines of a verse already in the library ("lines" entries marked 1)
function pubLines(id){ const A = SRC.au; return ((A && A.lines && A.lines[id]) || []).filter(o => o[4] === 1).map(o => [o[0], o[1], o[2], o[3] == null ? null : o[3]]); }
function ownLines(id){ const m = myLines()[id]; return m ? m : pubLines(id); }
function lineUndoable(id){ return ((S.timing.lundo || {})[tkey()] || []).some(u => u[0] === id); }
function linesOn(i){ return !!(S.timing.on && SRC.au && IT[i].v.length >= LINE_MIN && hasAu(i)); }
function lineButtons(i){
  if (!linesOn(i)) return [];
  const id = IT[i].id, L = ownLines(id), sentL = (S.timing.lsent[tkey()] || {})[id], done = new Set(pubLines(id).map(o => JSON.stringify(o)).concat(sentL ? JSON.parse(sentL).map(o => JSON.stringify(o)) : []));
  const st = (ms) => !ms.length ? '' : ms.every(o => done.has(JSON.stringify(o))) ? ' sent' : ' mine';
  const ic = {s: ICS, e: ICE};   // the very signs of the verse's Starts now / Ends now (the owner: nothing new to learn)
  return IT[i].v.map((_, k) => {
    const ms = L.filter(o => o[2] === k), es = ms.filter(o => o[3] != null), n = DEV(k + 1);
    return ['<button class="vb lt ls' + st(ms) + '" data-a="lstart" data-k="' + k + '" aria-label="' + ST('timing_line_start_now', {n}) + '">' + ic.s + '</button>',
      '<button class="vb lt le' + st(es) + '" data-a="lend" data-k="' + k + '" aria-label="' + ST('timing_line_end_now', {n}) + '">' + ic.e + '</button>'];
  });
}
function markLine(i, k, isEnd){
  const A = SRC.au, id = IT[i].id, t = PL.t, a = AUT[t] || [], m = a.findIndex(x => x[0] === i);
  if (m < 0){ toast(ST('timing_other_recording')); return; }
  const sec = Math.round(nowAt() * 10) / 10, vs = a[m][1], ve = endOf(i) ?? (m + 1 < a.length ? a[m + 1][1] : null);
  if (sec < vs - 0.05){ toast(ST('timing_line_before_verse')); return; }
  if (ve != null && sec > ve + 0.05){ toast(ST('timing_line_after_verse')); return; }
  const prev = ownLines(id).map(o => o.slice()), L = prev.map(o => o.slice());
  const kirtan = !A.once && ((A.lines && A.lines[id]) || []).some(o => o[4] !== 1);   // timed line by line by MMS: lines are sung again and again
  if (!isEnd){
    for (let j = L.length - 1; j >= 0; j--) if (L[j][0] === t && L[j][2] === k && Math.abs(L[j][1] - sec) < 4) L.splice(j, 1);   // the same singing again: the new tap wins
    // a recording not timed line by line sings each line once, in order: what you hear now wins over a line of yours out of order with it
    if (!kirtan) for (let j = L.length - 1; j >= 0; j--) if (L[j][0] === t && ((L[j][2] > k && L[j][1] <= sec) || (L[j][2] < k && L[j][1] >= sec))) L.splice(j, 1);
    L.push([t, sec, k, null]);
  } else {
    let o = L.filter(x => x[0] === t && x[2] === k && x[1] < sec).sort((x, y) => y[1] - x[1])[0];
    if (!o){ const sl = lineStarts(i, t), s0 = sl ? sl[k] : (k === 0 ? vs : null);   // its start as the page has it becomes yours
      if (s0 == null || s0 >= sec){ toast(ST('timing_line_start_first')); return; }
      o = [t, Math.round(s0 * 10) / 10, k, null]; L.push(o); }
    const was = o[3]; o[3] = sec;
    // the stop square also starts the next line; tapped again it moves the start it gave the next line with the end (the owner, Shabad 13.1:
    // the end was corrected, but the next line kept starting at the first stop, so the line went on being left at its old end)
    const nx = was != null && L.find(x => x !== o && x[0] === t && x[2] === k + 1 && Math.abs(x[1] - was) < 0.05);
    if (nx){ if (nx[3] == null || nx[3] > sec) nx[1] = sec; }
    else if (k + 1 < IT[i].v.length && !L.some(x => x[0] === t && x[2] === k + 1 && x[1] >= o[1])) L.push([t, sec, k + 1, null]);
  }
  L.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  const LS = S.timing.lines[tkey()] = S.timing.lines[tkey()] || {}; LS[id] = L;
  const U = S.timing.lundo[tkey()] = S.timing.lundo[tkey()] || []; U.push([id, prev]); if (U.length > 200) U.shift();
  save(); buildAudio(); rerenderItem(i);
  toast(ST(isEnd ? 'timing_line_end_now' : 'timing_line_start_now', {n: k + 1}));
}
// ↶ on a long verse: its last line mark is taken back (then, with none left, its start as before)
function undoLine(i){
  const id = IT[i].id, U = (S.timing.lundo || {})[tkey()] || []; let j = U.length - 1; while (j >= 0 && U[j][0] !== id) j--;
  if (j < 0) return false;
  const prev = U.splice(j, 1)[0][1], LS = S.timing.lines[tkey()] = S.timing.lines[tkey()] || {};
  if (JSON.stringify(prev) === JSON.stringify(pubLines(id))) delete LS[id]; else LS[id] = prev;
  if (!Object.keys(LS).length) delete S.timing.lines[tkey()]; if (!U.length) delete S.timing.lundo[tkey()];
  save(); buildAudio(); rerenderItem(i); return true;
}
// the verses whose lines you changed and have not sent: {id: [[track, start, line, end], …]}
function pendingLines(){ if (!SRC.au) return {}; const out = {}, sent = S.timing.lsent[tkey()] || {}, L = myLines(); for (const id in L){ if (ID[id] == null) continue; const cur = JSON.stringify(L[id]); if (cur !== (sent[id] != null ? sent[id] : JSON.stringify(pubLines(id)))) out[id] = L[id]; } return out; }
function buildAudio(){
  AUT = []; syncFlags(); const A = SRC.au; if (!A) return;
  if (!A.at0){   // the published times; A.at = those plus the starts confirmed on this phone, after the order rule below
    A.at0 = A.at; A.toHearSet = new Set(A.to_hear || []); A.filledSet = new Set(A.filled || []); A.confirmedSet = new Set(A.confirmed || []); A.before_ordering = A.before_ordering || {};
  }
  A.at = Object.assign({}, A.at0, myStarts());
  A.tracks.forEach(t => { t.fi = ID[t.first]; t.li = ID[t.last]; }); AUT = A.tracks.map(() => []);
  // the rule starts from the start each verse had before any re-placing ("raw", kept by make_timings.py for the verses it
  // moved), so the app and the library, given the same set times, arrive at exactly the same figures
  for (const id in A.at){ const i = ID[id]; if (i == null) continue; const [t, s, e] = A.at[id]; AUT[t].push([i, A.before_ordering[id] != null && !myStarts()[id] ? A.before_ordering[id] : s, e == null ? null : e]); }
  // a recording covers every verse timed on it, also one confirmed after its last matched verse (else, at the recording's
  // end, "go on with the next verse" would find that verse and play it again: a loop)
  A.tracks.forEach((t, k) => AUT[k].forEach(([i]) => { if (i < t.fi) t.fi = i; if (i > t.li) t.li = i; }));
  // keep the times in the order of the text around the times confirmed (the same rule as tools/audio/ordering_forward_only.py, used by
  // make_timings.py): a verse confirmed (on this phone, or by the owner and published) is kept as given; a verse not
  // confirmed cannot start before the one before it has started, or before its set end, or at or after the next set start —
  // such a verse is placed again, by its length, between the nearest good times on either side (at the next good start
  // when there is no room). A set end later than the next set start is cut back to it.
  A.ordered = new Set();
  AUT.forEach((a, ti) => {
    a.sort((x, y) => x[0] - y[0]);
    const own = k => !!ownAt(IT[a[k][0]].id), len = k => Math.max(8, IT[a[k][0]].v.join('').length);
    const nextOwn = k => { for (let j = k + 1; j < a.length; j++) if (own(j)) return a[j][1]; return Infinity; };
    for (let k = 0; k < a.length; k++) if (a[k][2] != null && a[k][2] > nextOwn(k)) a[k] = [a[k][0], a[k][1], nextOwn(k)];
    const good = a.map(() => true); let lo = -1;
    for (let k = 0; k < a.length; k++){
      if (!own(k) && (a[k][1] <= lo || a[k][1] >= nextOwn(k))) { good[k] = false; continue; }
      lo = Math.max(a[k][1], a[k][2] != null ? a[k][2] - 0.01 : -1);
    }
    for (let k = 0; k < a.length; k++){
      if (good[k]) continue;
      let e = k; while (e + 1 < a.length && !good[e + 1]) e++;
      const p = k - 1, n = e + 1;
      let L = p >= 0 ? Math.max(a[p][1] + 0.5, a[p][2] != null ? a[p][2] : 0) : 0; const U = n < a.length ? a[n][1] : L + 4 * (e - k + 2);
      if (U < L) L = U;
      let tot = 0; for (let j = k; j <= e; j++) tot += len(j); let acc = 0;
      for (let j = k; j <= e; j++){ a[j] = [a[j][0], Math.round((L + (U - L) * acc / (tot + (n < a.length ? 0 : len(e)))) * 10) / 10, a[j][2]]; acc += len(j); A.ordered.add(IT[a[j][0]].id); }
      k = e;
    }
    // starts only guessed by text length (never heard) next to a time confirmed are guessed again between that time and
    // the next good one (or the recording's end), so they move with it; a heard start is never re-guessed
    const gs = k => A.filledSet.has(IT[a[k][0]].id) && !own(k);
    for (let k = 0; k < a.length; k++){
      if (!gs(k)) continue;
      let e = k; while (e + 1 < a.length && gs(e + 1)) e++;
      const p = k - 1, n = e + 1;
      if ((p >= 0 && own(p)) || (n < a.length && own(n))){
        const pre = p >= 0 && a[p][2] == null ? len(p) : 0, L0 = p >= 0 ? (a[p][2] != null ? a[p][2] : a[p][1]) : a[k][1];
        const U = n < a.length ? a[n][1] : A.tracks[ti].end != null ? A.tracks[ti].end : A.tracks[ti].dur * 0.98;
        let tot = pre; for (let j = k; j <= e; j++) tot += len(j); let acc = pre;
        if (U - L0 > 0.3 * (e - k + 1 + (pre ? 1 : 0))) for (let j = k; j <= e; j++){ const st = Math.round((L0 + (U - L0) * acc / tot) * 10) / 10; acc += len(j); if (st !== a[j][1]){ a[j] = [a[j][0], st, a[j][2]]; A.ordered.add(IT[a[j][0]].id); } }
      }
      k = e;
    }
    a.forEach(([i, s, e]) => { const id = IT[i].id, t = A.at[id][0]; A.at[id] = e != null ? [t, s, e] : [t, s]; });   // the menus and buttons show these
    a.sort((x, y) => x[1] - y[1]);
  });
  // a verse timed line by line ("lines") that is sung on further tracks too (a chhant's stanzas, one video each): each such
  // track lights it from its first singing there, so the recording is played as the verse's
  // A.lm: the published lines with the lines set on this phone in place of the owner's published ones for that verse, and
  // MMS's singings of a line he set on that track left out (as make_timings.py does with confirmed-alignment-lines.json)
  A.lineSet = {}; A.fwd = {}; A.lm = Object.assign({}, A.lines || {});
  const ML = myLines();
  for (const id in ML){ const mine = ML[id], keys = new Set(mine.map(o => o[0] + ':' + o[2]));
    const all = ((A.lines || {})[id] || []).filter(o => o[4] !== 1 && !keys.has(o[0] + ':' + o[2])).concat(mine.map(o => [o[0], o[1], o[2], o[3], 1])).sort((x, y) => x[0] - y[0] || x[1] - y[1]);
    if (all.length) A.lm[id] = all; else delete A.lm[id]; }
  for (const id in A.lm){ const i = ID[id]; if (i == null) continue; A.lineSet[id] = true;
    const seen = new Set(AUT.map((a, t) => a.some(x => x[0] === i) ? t : -1));
    A.lm[id].forEach(o => { if (!seen.has(o[0]) && AUT[o[0]]){ seen.add(o[0]); AUT[o[0]].push([i, o[1], null]); AUT[o[0]].sort((x, y) => x[1] - y[1]); } }); }
}
// Where a recording begins for this work: at 0, so the opening music is heard, when the first verse follows a short
// opening; at the first verse when the work is a part of a longer video (the Hanumān āratī at the end of a Sundarakāṇḍa video)
// A track that is a stretch of a longer video ("start" / "end": a song in a jukebox) begins at its first verse and ends at its "end".
const INTRO_MAX = 90;
function trStart(tr){ const k = SRC.au ? SRC.au.tracks.indexOf(tr) : -1, a = SRC.au && SRC.au.at[(IT[tr.fi] || {}).id];
  const s = a && a[0] === k ? a[1] : AUT[k] && AUT[k].length ? AUT[k][0][1] : a ? a[1] : 0;   // a verse whose start is on another track (sung there too): this track's first singing
  return tr.start == null && s <= INTRO_MAX ? 0 : s; }
function trEnd(tr){ return tr.end != null ? tr.end : tr.dur; }   // where a track ends: its own end inside the video, else the video's
function hasAu(i){ return !!(SRC.au && SRC.au.at[IT[i].id]); }
function firstAu(a, b){ for (let i = a; i <= b; i++) if (hasAu(i)) return i; return null; }
// the next verse to play from a on, up to b: in a group's reading (a writer's verses in the Granth, the bookmarked verses) only
// its own verses, whichever recording holds each (the owner: the player went on with the verses the recording sings next,
// which are not the writer's); elsewhere every verse in order
function nextAu(a, b, org){ const g = GROUP[org]; if (!g) return firstAu(a, b);
  for (let n = g.list.findIndex(i => i >= a); n >= 0 && n < g.list.length && g.list[n] <= b; n++) if (hasAu(g.list[n])) return g.list[n]; return null; }
/* YouTube embed driven by postMessage (no external script needed) */
function ytFrame(){ return $('#ytf'); }
function ytPost(func, args){ const f = ytFrame(); if (f && f.contentWindow) f.contentWindow.postMessage(JSON.stringify({event: 'command', func, args: args || []}), 'https://www.youtube.com'); }
function ytLoad(vid, start){
  ytVid = vid; ytOK = false; ytInfo = {t: start, st: -1, d: 0};
  // the page's address goes with the request (YouTube refuses an embed that comes without one: its error 153)
  $('#ytBox').innerHTML = '<iframe id="ytf" width="200" height="200" src="https://www.youtube.com/embed/' + vid + '?enablejsapi=1&autoplay=1&playsinline=1&rel=0&modestbranding=1&start=' + Math.floor(start) + (location.origin && location.origin !== 'null' ? '&origin=' + encodeURIComponent(location.origin) : '') + '" title="YouTube" frameborder="0" referrerpolicy="strict-origin-when-cross-origin" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
  const f = ytFrame(); let n = 0;
  // knock until the player answers: every 0.5 s, then every second, for up to two minutes (a slow phone network)
  const hello = () => { if (ytOK || f !== ytFrame() || n++ > 130) return; try { f.contentWindow.postMessage(JSON.stringify({event: 'listening', id: 'manas', channel: 'widget'}), 'https://www.youtube.com'); } catch (e) {} setTimeout(hello, n < 20 ? 500 : 1000); };
  f.addEventListener('load', hello);
  ytWatch(10000);
}
// YouTube has not answered yet: it may still be loading on a slow network, or the phone was locked as it started. The player
// is never taken away for that: a note with "Play on YouTube" is laid over it, and goes as soon as the player answers. Only
// YouTube's own refusal (onError) says a recording may not be played here.
function ytWatch(ms){
  clearTimeout(ytWait);
  ytWait = setTimeout(() => {
    if (ytOK || !PL.on) return;
    if (document.hidden){ document.addEventListener('visibilitychange', () => ytWatch(6000), {once: true}); return; }   // in the background: wait until the app is seen again
    ytBlocked();
  }, ms);
}
function ytNote(html){ ytNoteOff(); const d = document.createElement('div'); d.className = 'ytno'; d.innerHTML = html; $('#ytBox').appendChild(d); }
function ytNoteOff(){ $$('#ytBox .ytno').forEach(x => x.remove()); }
// Playing speed: 0.75× to 1.5× — YouTube's own speed, so the verse times (in the recording's time) stay right; the light
// follows the recording. Chosen in a small sheet opened by the speed button in the player bar. Fault tolerant (the owner: an
// elder who changes it by mistake must not be stuck with it): a stray tap only opens the sheet, a speed other than 1× is
// shown filled and named under the verse, and every opening of the app starts at 1× (the speed is never saved).
const RATES = [0.75, 1, 1.25, 1.5];
let RATE_NOW = 1;
function RATE(){ return RATE_NOW; }
const wantRate = () => GP.role === 'follow' ? (GP.base ? GP.base.r : 1) : RATE();   // a follower that plays: the leader's speed
// how long a stretch takes with the recording chosen, at the speed set: on each recording, from the start of its first verse
// to the end of its last (its set end, else the next verse's start, else the recording's end), pauses between verses included
function spanSecs(a, b){
  if (!SRC.au) return null; let s = 0;
  AUT.forEach((L, t) => { let k0 = -1, k1 = -1; L.forEach(([i], k) => { if (i >= a && i <= b){ if (k0 < 0) k0 = k; k1 = k; } }); if (k0 < 0) return;
    const e = L[k1][2] != null ? L[k1][2] : k1 + 1 < L.length ? L[k1 + 1][1] : trEnd(SRC.au.tracks[t]); if (e > L[k0][1]) s += e - L[k0][1]; });
  return s ? s / RATE() : null;
}
// 48 m · 4 h 58 m (४ घं ५८ मि), to the nearest minute: a listening time, so it is shown with ▶, never as the time to read
function durLabel(sec){ if (!sec) return ''; const m = Math.max(1, Math.round(sec / 60)), h = Math.floor(m / 60), r = m % 60;
  return h ? DEV(h) + ST('common_hour_short') + (r ? ' ' + DEV(r) + ST('common_minute_short') : '') : DEV(m) + ST('common_minute_short'); }
function applyRate(){ if (ytOK) ytPost('setPlaybackRate', [RATE()]); if (PL.on) pSub(); syncRate(); }
function syncRate(){ const b = $('#pRate'); b.textContent = RATE() + '×'; b.classList.toggle('on', RATE() !== 1); }
function setRate(r){ RATE_NOW = RATES.includes(r) ? r : 1; applyRate(); }   // a group paath's leader sends it with its next state (gpLead)
// the speed button opens the speed sheet: Normal first and largest, then slower and faster; a tap chooses and closes it
const RATEN = {0.75: 'player_speed_slower', 1: 'player_speed_normal', 1.25: 'player_speed_faster', 1.5: 'player_speed_fastest'};
function openRate(){
  const b = r => '<button class="btn' + (r === RATE() ? '' : ' ghost') + '" data-rate="' + r + '">' + (r === 1 ? '1× · ' + ST(RATEN[1]) : '<b>' + r + '×</b><small>' + ST(RATEN[r]) + '</small>') + '</button>';
  openSheet('<h2>' + ST('player_speed_title') + '</h2><div class="rates">' + b(1) + '<div class="acts">' + RATES.filter(r => r !== 1).map(b).join('') + '</div></div>' +
    '<p class="small muted">' + ST('player_speed_note') + '</p>');
  $$('#sheetBody [data-rate]').forEach(x => x.onclick = () => { setRate(+x.dataset.rate); closeSheet(); });
}
$('#pRate').onclick = openRate;
// 🔁 Repeat: a tap turns it on (filled saffron, "Repeat" under the verse) or off; the stretch playing starts again at its end
$('#pLoop').onclick = () => { PL.loop = !PL.loop; syncLoop(); pSub(); toastLight(PL.loop ? ST('player_repeat_on') : ST('player_repeat_off')); };
/* outside the website (e.g. a claude.ai artifact) YouTube cannot be embedded: open YouTube's own player page, which can stop at the end of what was asked */
function ytWatchURL(){
  const A = SRC.au, st = Math.floor(ytInfo.t || 0); let end = '';
  if (PL.end != null){ const nx = A.at[(IT[PL.end + 1] || {}).id]; if (nx && nx[0] === PL.t) end = '&end=' + Math.ceil(nx[1]); }
  if (!end && A.tracks[PL.t] && A.tracks[PL.t].end != null) end = '&end=' + Math.ceil(A.tracks[PL.t].end);
  return 'https://www.youtube.com/embed/' + ytVid + '?autoplay=1&start=' + st + end;
}
// why: 'refused' (YouTube error 101 / 150 / 153: the recording may not be played outside YouTube), 'gone' (100: removed or
// private), otherwise slow to start. Offline: it needs the internet.
function ytBlocked(why){
  if (navigator.onLine === false){ ytNote('<p>' + ST('common_playing_need_internet') + '</p>'); return; }   // offline: not a blocked page
  const msg = why === 'refused' ? ST('player_youtube_refused')
    : why === 'gone' ? ST('player_youtube_gone')
    : ST('player_youtube_slow');
  ytNote('<p>' + msg + '</p>' + (why === 'gone' ? '' : '<a class="btn" target="_blank" rel="noopener" href="' + ytWatchURL() + '">' + ST('player_youtube_open') + '</a>'));
}
window.addEventListener('message', e => {
  if (!/^https:\/\/(www\.)?youtube(-nocookie)?\.com$/.test(e.origin || '')) return;
  // only the player now on the page: a message the last recording's player sent just before it was replaced (another
  // recording loaded) carried that recording's time (80 min into the Bhāgavata's 11th skandha), which lit and scrolled to the
  // new recording's last verse, and marked the new player answered, so it was never asked to report: ▶ stayed ▶ while it played
  const f = ytFrame(); if (!f || e.source !== f.contentWindow) return;
  let d; try { d = typeof e.data === 'string' ? JSON.parse(e.data) : e.data; } catch (x) { return; }
  if (!d) return;
  if (d.event === 'onError'){ const c = +d.info; clearTimeout(ytWait); if (PL.on) ytBlocked(c === 101 || c === 150 || c === 153 ? 'refused' : c === 100 ? 'gone' : ''); return; }
  if (d.event === 'onReady' || d.event === 'initialDelivery' || d.event === 'infoDelivery'){ if (!ytOK){ ytOK = true; ytNoteOff(); clearTimeout(ytWait);if (wantRate() !== 1) ytPost('setPlaybackRate', [wantRate()]); if (PL.on) pSub(); if (PL.on && PL.snip != null && PL.seekT != null) ytPost('seekTo', [PL.seekT, true]); } }   // a preview in a freshly loaded player: the page can only start it at a whole second, so seek to the exact time
  const info = d.info || {};
  if (typeof info.currentTime === 'number'){ ytInfo.t = info.currentTime; ytInfo.at = performance.now(); }
  if (typeof info.playbackRate === 'number' && info.playbackRate !== wantRate() && ytOK && PL.on) ytPost('setPlaybackRate', [wantRate()]);
  if (typeof info.duration === 'number' && info.duration) ytInfo.d = info.duration;
  if (typeof info.playerState === 'number'){ ytInfo.st = info.playerState; syncPlayer(); if (info.playerState === 0) onEnded(); }
  if (d.event === 'onStateChange' && typeof d.info === 'number'){ ytInfo.st = d.info; syncPlayer(); if (d.info === 0) onEnded(); }
});
/* what is playing, in the app's own words: the reading (kāṇḍa or plan day) and the reciter — never the recording's title */
// the player's label: in a work counted by dohas, a verse under a doha is “Verse 106.3” (Doha 106, its third verse) and the
// doha itself “Doha 106”; elsewhere the verse's own short label (Shloka 1, Mantra 2.1)
// the player's label (and Resume's, Go to's and Back to's): the citation, with the word the work gives a type where its name
// would not fit ("Verse 106.3": the third verse under Doha 106; "Mantra 2.1.1"; "Chhand 10.1"). Like the part, a named section
// is not in it (the narrow player); placeOf names them where there is room
function playLabel(i){ const it = IT[i], c = CIT(it), wd = W.cite && W.cite.word && W.cite.word[it.y];
  if (!vNum(c)) return vLabel(it);
  return (wd ? TT(wd) : TYPE[it.y]) + ' ' + vNum(c); }
// where a verse is, around its label: the part (in a work of several) and a named section ("Uttar Kand · Closing", "Namaskarashtak")
function placeOf(i){ const p = PAGES[itemPage[i]]; return joinPlace([PARTS.length > 1 ? KNAME(IT[i].p) : '', SECN(p.s)]); }
// the player's small line: outside the reader it says the label can be tapped (“Go to verse ›”); in the reader, nothing
function pSub(){ const out = CURVIEW !== 'reader', g = GP.role ? gpSub() : '', sp = RATE() !== 1 && GP.role !== 'follow' ? ST('player_speed_button') + ' ' + RATE() + '×' : '', lp = PL.loop && GP.role !== 'follow' ? ST('player_repeat') : '', nq = PL.q.length && GP.role !== 'follow' ? ST('player_queue_next') + PL.q[0].name + (PL.q.length > 1 ? ' +' + DEV(PL.q.length - 1) : '') : '';   // a speed other than 1× is named (the owner: seen, so never a mystery)
  $('#pTrack').textContent = g || [lp, sp, nq, out ? ST('common_go_to_verse') : ''].filter(Boolean).join(' · '); $('#pInfo').classList.toggle('go', out);
  $('#pInfo').setAttribute('aria-label', ST('player_go_to_verse')); }
function playingName(){ return (R.org === 'k' ? KNAME(R.n) : GROUP[R.org] ? GNAME(R.org) : TT(PLAN[R.org].name) + ' · ' + VN(R.n)) + ' · ' + TT(SRC.au.meta.title); }   // the speed has its own button in the bar
// Fine-tuning preview: after − / + on a start, the first 2 s of the verse play from the new start; on an
// end, the last 2 s up to the new end. Then the player pauses, so the next tap can follow at once.
let snipT = null;
// the preview plays only when nothing is playing live: while the recitation runs on, − / + just move the
// time, so marking can go on from what is heard; a preview that is itself playing is replaced by the next one
function livePlay(){ return PL.on && playing() && PL.snip == null; }
function snippet(i, k){
  if (GP.role === 'follow'){ gpNoPlay(); return; }
  const x = SRC.au.at[IT[i].id]; if (!x) return; const tr = SRC.au.tracks[x[0]];
  const t0 = k === 1 ? x[1] : Math.max(x[1], x[2] - 2), t1 = k === 1 ? (x[2] != null ? Math.min(x[2], x[1] + 2) : x[1] + 2) : x[2];
  PL.on = true; PL.t = x[0]; PL.org = R.org; PL.end = null; PL.one = false; PL.snip = t1; PL.whole = false; PL.endMsg = '';
  $('#player').hidden = false; document.body.classList.add('playing');
  seekGuard(t0);
  if (ytVid !== tr.yt || !ytFrame()) ytLoad(tr.yt, t0); else { ytPost('seekTo', [t0, true]); ytPost('playVideo'); ytInfo.t = t0; ytInfo.at = performance.now(); }
  setCur(i); pSub(); syncPlayer();
  clearInterval(snipT); snipT = setInterval(() => {   // checked often, from the player's last report and the time since
    if (PL.snip == null){ clearInterval(snipT); return; }
    const now = playTime() + (playing() && ytInfo.at && PL.seekT == null ? RATE() * (performance.now() - ytInfo.at) / 1000 : 0);
    if (now >= PL.snip - 0.05){ ytPost('pauseVideo'); PL.snip = null; clearInterval(snipT); setTimeout(syncPlayer, 300); }
  }, 50);
}
function playFrom(i, end, tk){
  if (!SRC.au) return;
  if (GP.role === 'follow'){ if (GP.on){ gpNoPlay(); return; } gpStop(); toast(ST('group_path_following_left')); }   // in a group paath only the leader's device plays (two would echo); waiting for one not yet started, ▶ leaves it and plays here
  PL.snip = null;
  if (!hasAu(i)){ const j = GROUP[R.org] ? nextAu(i, IT.length - 1, R.org) : firstAu(i, Math.min(IT.length - 1, i + 80)); if (j == null) return; i = j; }
  const t = tk != null ? tk : SRC.au.at[IT[i].id][0], st0 = SRC.au.at[IT[i].id][1], tr = SRC.au.tracks[t];
  const st = tk != null ? trStart(tr) : (end != null && end !== i && i === tr.fi) ? trStart(tr) : st0;   // tk: a further track of the same verse, from its start; a reading from a track's first verse, from the track's start (its opening music); a verse played alone (▶ beside it), from its own start
  // what Repeat starts again from: the verse asked for, kept while the same stretch plays on (its next verse or recording,
  // a step forward within it), set anew by a new start or a step back before it
  if (!(PL.on && end === PL.end && PL.from != null && i >= PL.from)) PL.from = i;
  PL.on = true; PL.t = t; PL.org = R.org; PL.end = end; PL.one = end === i; PL.cur = -1; PL.whole = false; PL.endMsg = ''; AN.playT0 = Date.now();   // PL.one: a single verse
  $('#player').hidden = false; document.body.classList.add('playing'); wake(true);
  seekGuard(st);
  if (ytVid !== tr.yt || !ytFrame()) ytLoad(tr.yt, st); else { ytPost('seekTo', [st, true]); ytPost('playVideo'); ytInfo.t = st; ytInfo.at = performance.now(); }
  setCur(i); pSub(); syncPlayer();
}
// Right after a seek the player still reports its old time (or a moment before the asked-for one), which would light the
// previous verse for a beat. Until it reports a time at the asked-for start (at most 4 s), use that start.
// seekFrom: where the player was when the seek was asked — a report of that time afterwards is the old one, not the new
function seekGuard(t){ PL.seekFrom = PL.seekT == null ? ytInfo.t : PL.seekFrom; PL.seekT = t; PL.seekAt = performance.now(); }
function playTime(){
  const t = ytInfo.t;
  if (PL.seekT == null) return t;
  const stale = PL.seekFrom != null && Math.abs(t - PL.seekFrom) < 0.3 && Math.abs(PL.seekFrom - PL.seekT) >= 1;   // still the time from before the seek
  // a player that comes to rest a little before the asked-for start (the frame it can start from, or still buffering on a
  // slow network) is not yet at the verse: the one before was lit, the page turned to it and stayed there (the owner, Next ▸
  // in the Vālmīki Rāmāyaṇa); it is held at the asked-for start until it gets there, for up to 15 s
  const short = !stale && t < PL.seekT - 0.05 && PL.seekT - t <= 2, waited = performance.now() - PL.seekAt;
  if ((!stale && t >= PL.seekT - 0.05 && t <= PL.seekT + 3) || (waited > 4000 && !(short && waited < 15000))){ PL.seekT = null; return t; }
  return PL.seekT;
}
function onEnded(){
  if (!PL.on || GP.role === 'follow') return;   // a follower's recording moves on with the leader's
  // go on with the next recording; where a stretch has no recording yet, skip ahead to the next verse that has one (said in the
  // white capsule: the reading speaking, not an answer to a tap)
  const tr = SRC.au.tracks[PL.t], last = PL.end == null ? IT.length - 1 : PL.end, g = GROUP[PL.org], nx = nextAu(tr.li + 1, last, PL.org);
  // a verse sung on several tracks (a chhant's stanzas, one video each): its next track first
  const LN = PL.cur >= 0 && SRC.au.lines && SRC.au.lines[IT[PL.cur].id], more = LN && LN.map(o => o[0]).filter(t => t > PL.t).sort((a, b) => a - b)[0];
  if (more != null && !PL.one){ const whole = PL.whole, msg = PL.endMsg, cur = PL.cur; playFrom(cur, PL.end, more); PL.whole = whole; PL.endMsg = msg; return; }
  if (nx == null && PL.loop){ loopAgain(); return; }
  if (nx != null){ if (!g && nx > tr.li + 1) toastLight(ST('player_part_skipped')); const whole = PL.whole, msg = PL.endMsg; playFrom(nx, PL.end); PL.whole = whole; PL.endMsg = msg; return; }   // the reading goes on in the next recording: what was asked for (the whole work, a part, a day) is kept
  if (qNext()) return;
  stopAudio();
}
// Repeat (the owner): what was asked plays again from its start — the verse played alone, the part played from its row or
// its page, or from a verse to the end of what is open; the speed and the recording stay as they are
function loopAgain(){ const whole = PL.whole, msg = PL.endMsg; PL.stepAt = performance.now(); playFrom(PL.from, PL.end); PL.whole = whole; PL.endMsg = msg; }
function syncLoop(){ const b = $('#pLoop'); b.classList.toggle('on', PL.loop); b.setAttribute('aria-pressed', PL.loop ? 'true' : 'false'); }
function endOf(i){ const x = SRC.au && SRC.au.at[IT[i].id]; return x && x[2] != null ? x[2] : null; }   // a verse's end, when one is set (otherwise it runs until the next verse starts)
function curAt(time){ const a = AUT[PL.t]; let lo = 0, hi = a.length - 1, r = a[0][0]; while (lo <= hi){ const m = (lo + hi) >> 1; if (a[m][1] <= time){ r = a[m][0]; lo = m + 1; } else hi = m - 1; } return r; }
// every 300 ms while playing: light the verse being recited, stop at the end of what was asked, move the progress bar
function tick(anchor){
  if (GP.role === 'follow'){ gpTick(); return; }   // a following phone: the leader's time, not a player of its own
  if (!PL.on || !ytOK || !SRC.au || !AUT[PL.t]) return; if (typeof anchor !== 'number') anchor = PL.cur;   // a recording still on its way
  const time = playTime(); const i = curAt(time);
  const e = endOf(i), tr0 = SRC.au.tracks[PL.t];
  // a track inside a longer video ends at its own end: the reading goes on with the next recording, or stops there
  const trOver = tr0.end != null && time >= tr0.end && PL.snip == null;
  if (trOver && nextAu(tr0.li + 1, PL.end == null ? IT.length - 1 : PL.end, PL.org) != null){ onEnded(); return; }
  if (trOver || (PL.end != null && (i > PL.end || (i === PL.end && e != null && time >= e)))){
    // the verse or stretch asked for has ended: with Repeat on, it starts again; otherwise stop, and offer to go on from the next verse
    if (PL.loop){ loopAgain(); return; }
    if (qNext()) return;   // the queue: what was queued plays next, Repeat first
    const last = PL.end != null ? PL.end : tr0.li, whole = PL.whole, msg = whole ? ST('player_recitation_complete') : PL.endMsg || ST('player_finished');
    stopAudio(); const nx = whole ? null : GROUP[PL.org] ? nextAu(last + 1, IT.length - 1, PL.org) : firstAu(last + 1, Math.min(IT.length - 1, last + 80));
    if (TOUR && TOUR.waiting) return;   // the tour's verse has been heard: the tour finishes (no "Play on")
    const P = PLAN[R.org], af = P && R.n === P.n && last === P.ends[P.n - 1] && (P.after || [])[0];
    if (nx == null && af && PAGEWORK(af)) toastAct(msg, pageTitle(af) + ' ▶', () => openPage(af, true));
    else if (nx == null) toastLight(msg); else toastAct(msg, ST('player_play_on'), () => { if (!$('#reader').classList.contains('on')) openReader(R.org, nx); qClear(); playFrom(nx); });
    return;
  }
  // the lighting rule (lighting-algo-start-to-start, docs/GLOSSARY.md): a verse is lit from its own start until the next verse's
  // start, in every work; a verse's end only stops the playing (above: one verse, or the last verse of a reading)
  let show = i; const a = AUT[PL.t], at = id => a.findIndex(x => x[0] === id);
  // the light behaves the same with Audio timing on or off (the owner: a different light confuses); while timing, the page
  // stays still so the verse before can be marked (setCur)
  // a group's reading (a writer's verses, the bookmarked verses): when the recording reaches a verse not in it, go on to the
  // group's next verse, in whatever recording holds it, or stop where the group ends
  const g = GROUP[PL.org];
  if (g && !g.set.has(show) && PL.snip == null && PL.seekT == null && show > PL.cur){   // forward only: a report a hair before the verse's start is not a step
    const last = PL.end == null ? IT.length - 1 : PL.end, nx = nextAu(show + 1, last, PL.org), whole = PL.whole, msg = PL.endMsg;
    if (nx != null){ playFrom(nx, PL.end); PL.whole = whole; PL.endMsg = msg; return; }
    if (PL.loop){ loopAgain(); return; }   // a group's reading (a writer's verses, the bookmarked verses) repeats as any other
    if (qNext()) return;
    stopAudio(); toastLight(msg || ST('player_finished')); return;
  }
  setCur(show);
  if (stepping() && $('#reader').classList.contains('on')){ const el = document.getElementById('v' + show), r = el && el.getBoundingClientRect();   // off the screen altogether (a tall verse turning its lines is not touched)
    if (r && (r.bottom < $('#reader .bar').getBoundingClientRect().bottom || r.top > $('#player').getBoundingClientRect().top)) keepInView(el); }
  followLines(show, time, SRC.au.lineSet[IT[show].id] ? lineAt(show, time) : null);   // the same scrolling for every verse; a verse timed line by line (kirtan) says which line is sung
  partBar(show, time, ytInfo.d);
}
// The progress bar runs over the reading being heard (the owner): what the reader has open — a part the work's page lists (a
// kāṇḍa, a chapter, the Granth's Salok Mahala 9), a day of a pārāyaṇ (Vishram 3, which may end inside a kāṇḍa or hold two), a
// writer's verses in the Granth — from 0% at its start to 100% at its end, however the recording is cut: a reading sung over
// several videos (the Mānas's Bal Kand) runs once over all of them; a video holding several (the Gita's chapters) starts again
// at 0% at each. Its stretch of a video: from its first verse's start (from 0 when the video opens with it after a short
// opening, trStart) to the next verse's start there that is not in it, else the video's end. The leader's phone and a
// following phone in a group paath show this one bar: the reading is the one playing began in (PL.org; the leader's s.org).
function barUnit(i){
  const o = PL.org && isOrg(PL.org) ? PL.org : 'k', g = GROUP[o]; if (g && g.set.has(i)) return {key: 'g:' + o, has: j => g.set.has(j)};
  const org = g ? 'k' : o, [a, b] = rangeFor(org, i); return {key: org + ':' + a + '-' + b, has: j => j >= a && j <= b};
}
let PSPAN = null;
function unitSpans(u){
  if (PSPAN && PSPAN.aut === AUT && PSPAN.key === u.key) return PSPAN.segs;
  const segs = [];
  AUT.forEach((a, k) => {
    const mine = a.filter(x => u.has(x[0])); if (!mine.length) return;
    const tr = SRC.au.tracks[k], st = mine.map(x => x[1]), last = Math.max(...st);
    const s0 = u.has(a[0][0]) ? Math.min(trStart(tr), ...st) : Math.min(...st);
    const nx = a.filter(x => x[1] > last && !u.has(x[0])).map(x => x[1]);
    segs.push({k, s0, e: nx.length ? Math.min(...nx) : null, first: Math.min(...mine.map(x => x[0]))});
  });
  segs.sort((x, y) => x.first - y.first || x.k - y.k);
  PSPAN = {aut: AUT, key: u.key, segs}; return segs;
}
function partBar(i, time, vd){
  // the player's own length of the video, unless it is still another video's (just after a switch): then the track's known one
  const tr = SRC.au.tracks[PL.t], d = tr.end != null ? tr.end : vd && tr.dur && Math.abs(vd - tr.dur) <= 0.05 * tr.dur ? vd : tr.dur || vd || 0;
  const segs = unitSpans(barUnit(i)), end = g => g.e != null ? g.e : g.k === PL.t ? d : trEnd(SRC.au.tracks[g.k]);
  let done = 0, tot = 0, here = null;
  for (const g of segs){ const len = Math.max(0, end(g) - g.s0); if (g.k === PL.t && here == null){ here = done + Math.max(0, Math.min(len, time - g.s0)); } done += len; tot += len; }
  if (here == null){ const s0 = trStart(tr); here = time - s0; tot = d - s0; }   // the verse is not on this video (never expected): the video
  $('#pProg').style.width = Math.max(0, Math.min(100, 100 * here / Math.max(1, tot))) + '%';
}
setInterval(tick, 300);
/* place the verse being recited in the space between the top bar and the player:
   centred if it fits, otherwise with its first line just below the top bar (never hidden under it) */
// The verse being recited is kept at the top, just below the bar, and the text moves up under it, so the next verses are
// always in view — even when the recording runs a little ahead of the timings. The titles right above it (the section's
// blue title, the part's, ॥ चौपाई ॥) stay with it while its first verse is recited, so there is time to read them — unless
// they would push the verse's start under the player; then only the verse-type title stays.
function keepInView(el){
  const top = $('#reader .bar').getBoundingClientRect().bottom;
  window.scrollTo({top: Math.max(0, scrollY + titledTop(el) - (top + 6)), behavior: stepping() ? 'instant' : 'smooth'});
}
// a verse taller than the space between the bar and the player: the page turns inside it while it is recited. The line being
// recited is guessed from the time spent in the verse (its lines share the verse's time by their length); when that line —
// line by line, with its meaning — runs under the player, it is brought up to just below the bar
function followLines(i, time, sung){   // sung: the line being sung, known from the line times (kirtan); else guessed by length
  // the same with Audio timing on (the owner): inside a tall verse the verse before is already off screen, so nothing to mark is lost
  if (!$('#reader').classList.contains('on')) return; const el = document.getElementById('v' + i); if (!el) return;
  // for 2 s after ⏮ ⏭ the page stays at the verse stepped to, from its first line (the owner, Gurbani: ⏭ pressed quickly in
  // tall shabads timed line by line, a smooth scroll to a line sung started at each press and fought the next press's jump)
  if (stepping()) return;
  const top = $('#reader .bar').getBoundingClientRect().bottom, bot = $('#player').getBoundingClientRect().top;
  if (el.offsetHeight <= bot - top - 12) return;
  const a = AUT[PL.t], m = a.findIndex(x => x[0] === i); if (m < 0) return;
  const s = a[m][1], e = endOf(i) ?? (m + 1 < a.length ? a[m + 1][1] : SRC.au.tracks[PL.t].end ?? (ytInfo.d || SRC.au.tracks[PL.t].dur));
  const vl = [...el.querySelectorAll('.vline')], ls = vl.length ? vl : [...el.querySelectorAll('.vtext p')];
  if (!(e > s) || ls.length < 2) return;
  const w = ls.map(l => l.textContent.length || 1), f = (time - s) / (e - s) * w.reduce((x, y) => x + y);
  let k = 0, acc = w[0]; while (k < ls.length - 1 && acc <= f){ k++; acc += w[k]; }
  if (sung != null) k = Math.min(sung, ls.length - 1);
  if (k === 0 || PL.line === i + ':' + k) return;   // once for each line, so the reader can still scroll by hand within the verse
  const r = ls[k].getBoundingClientRect(), end = !vl.length ? r.bottom : k + 1 < ls.length ? ls[k + 1].getBoundingClientRect().top : el.getBoundingClientRect().bottom;
  // in place (in view, or at the top when it is taller than the space): this line is done; otherwise each tick moves it up
  // until it is (a smooth scroll can be cut short when verses are added above)
  if (r.top >= top && (end <= bot - 4 || r.top <= top + 24)) PL.line = i + ':' + k;
  else window.scrollTo({top: Math.max(0, scrollY + r.top - (top + 6)), behavior: 'smooth'});
}
// the line being sung in a verse timed line by line (the audio file's "lines": kirtan, where lines and the rahao are sung
// again and again), for the page to follow: moving forward only, each line from its first singing after the line before (a
// line sung again keeps the page where it is); a line without a time is placed by its length between the timed lines around
// it, and after the last timed line at the singer's pace. Nothing is marked on the page (the owner)
function lineStarts(i, t){
  const A = SRC.au, key = IT[i].id + ':' + t; A.fwd = A.fwd || {};
  if (A.fwd[key]) return A.fwd[key];
  const L = (A.lm[IT[i].id] || []).filter(o => o[0] === t), n = IT[i].v.length, len = k => Math.max(4, IT[i].v[k].length), st = new Array(n).fill(null);
  // the owner's lines confirmed (marked 1) win: a line he set takes his singing; another line takes MMS's, but never one
  // after a later line he set (a late singing MMS took for it would drag the lines after it)
  // mms: timed line by line by MMS (kirtan: a line may be sung many times); a source timed verse by verse ("once") sings each
  // line once in order, so its verse's start and end close the lines as for lines only confirmed
  const own = L.filter(o => o[4] === 1), mms = !A.once && L.some(o => o[4] !== 1), v = A.at[IT[i].id];
  let last = -Infinity;
  for (let k = 0; k < n; k++){
    let o = own.find(o => o[2] === k && o[1] > last);
    if (!o){ let cap = Infinity; for (const x of own) if (x[2] > k && x[1] > last && x[1] < cap) cap = x[1]; o = L.find(x => x[4] !== 1 && x[2] === k && x[1] > last && x[1] < cap); }
    if (!o && k === 0 && !mms && v && v[0] === t && (!own.length || own.every(x => x[1] > v[1]))) o = [t, v[1]];   // a recording not timed line by line: the verse's start is its first line's
    if (o){ st[k] = o[1]; last = o[1]; }
  }
  const known = st.map((x, k) => x == null ? -1 : k).filter(k => k >= 0);
  if (!known.length) return A.fwd[key] = null;
  const pace = [];   // seconds per letter between neighbouring timed lines
  for (let j = 0; j + 1 < known.length; j++){ const a = known[j], b = known[j + 1]; let c = 0; for (let k = a; k < b; k++) c += len(k); pace.push((st[b] - st[a]) / c); }
  pace.sort((x, y) => x - y); const sp = pace.length ? pace[pace.length >> 1] : 0.3;
  for (let j = 0; j + 1 < known.length; j++){ const a = known[j], b = known[j + 1]; let c = 0, tot = 0; for (let k = a; k < b; k++) tot += len(k); for (let k = a + 1; k < b; k++){ c += len(k - 1); st[k] = st[a] + (st[b] - st[a]) * c / tot; } }
  // after the last timed line: in a recording not timed line by line, spread by length up to the verse's end (or the next
  // verse's start); otherwise at the singer's pace
  const lk = known[known.length - 1], a = AUT[t] || [], m = a.findIndex(x => x[0] === i);
  const ve = !mms && m >= 0 ? (endOf(i) ?? (m + 1 < a.length ? a[m + 1][1] : null)) : null;
  if (ve != null && ve > st[lk] && lk < n - 1){ let tot = 0, c = 0; for (let k = lk; k < n; k++) tot += len(k); for (let k = lk + 1; k < n; k++){ c += len(k - 1); st[k] = st[lk] + (ve - st[lk]) * c / tot; } }
  else for (let k = lk + 1; k < n; k++) st[k] = st[k - 1] + sp * len(k - 1);
  for (let k = known[0] - 1; k >= 0; k--) st[k] = st[k + 1] - sp * len(k);
  return A.fwd[key] = st;
}
function lineAt(i, time){ const st = lineStarts(i, PL.t); if (!st) return null; let k = 0; for (let j = 0; j < st.length; j++) if (st[j] <= time) k = j; return k; }
function setCur(i){
  if (PL.cur === i) return; PL.cur = i; PL.line = null;
  $$('#rBody .verse.now').forEach(v => v.classList.remove('now'));
  $('#pVerse').textContent = playLabel(i); pSub();   // only the place in the text, short enough for the narrow player, so it is seen to move verse by verse
  anchorPlay(i);
  if (!$('#reader').classList.contains('on')) return;
  if (i < R.a || i > R.b){ R.org = R.org; [R.a, R.b, R.n] = rangeFor(R.org, i); renderAround(i); }
  else if (!document.getElementById('v' + i)) renderAround(i, false);
  const el = document.getElementById('v' + i);
  // while timings are being marked the page is not moved under your finger: it only follows when the lit verse leaves the screen
  // the player's timing wins: the page follows the light every time a new verse starts, whatever was
  // touched or scrolled meanwhile — no pause after a touch
  if (el){ el.classList.add('now'); if (!(S.timing.on && inView(el))) keepInView(el); }
  markNear();
}
function stopAudio(){ ytPost('pauseVideo'); PL.on = false; PL.q = []; PL.snip = null; $('#player').hidden = GP.role !== 'follow'; $('#pJump').hidden = true; document.body.classList.remove('playing'); $$('#rBody .verse.now').forEach(v => v.classList.remove('now')); }
function playing(){ return ytInfo.st === 1 || ytInfo.st === 3; }
function syncPlayer(){ $('#pPlay').innerHTML = '<svg><use href="#i-' + (playing() ? 'pause' : 'play') + '"/></svg>'; syncRate(); syncStep(); }
$('#pPlay').onclick = () => { if (playing()) ytPost('pauseVideo'); else ytPost('playVideo'); setTimeout(syncPlayer, 400); };
$('#pClose').onclick = () => { if (GP.role === 'follow') gpLeave(); else { stopAudio(); PL.loop = false; syncLoop(); } };   // ✕ ends Repeat too: the next ▶ plays once
// ⏮ ⏭: one verse back or on. After a single verse was played (▶ beside it), that verse alone is played and stops, as each
// further press plays one more; past the end of a section being played, the same. Within it, playing goes on.
function stepVerse(d){ PL.snip = null;
  // in a group's reading (a writer's verses, the bookmarked verses) ⏮ ⏭ go to the group's verse before or after, in whatever recording holds it
  const g = GROUP[PL.org]; if (g && PL.cur >= 0){ let to = null;
    const one = PL.one;   // after a single verse, the next or previous verse of the group plays alone too
    if (d > 0) to = nextAu(PL.cur + 1, one || PL.end == null ? IT.length - 1 : PL.end, PL.org); else for (let i = PL.cur - 1; i >= 0; i--) if (g.set.has(i) && hasAu(i)){ to = i; break; }
    if (to != null){ const whole = PL.whole, msg = PL.endMsg; PL.stepAt = performance.now(); playFrom(to, one ? to : PL.end); PL.whole = whole; PL.endMsg = msg; }
    return; }
  const a = AUT[PL.t]; const k = a.findIndex(x => x[0] === PL.cur); const n = k + d; if (k >= 0 && n >= 0 && n < a.length){
    const to = a[n][0]; if (PL.one || (PL.end != null && to > PL.end)){ playFrom(to, to); return; }
    PL.stepAt = performance.now(); seekGuard(a[n][1]); ytPost('seekTo', [a[n][1], true]); ytInfo.t = a[n][1]; ytInfo.at = performance.now(); PL.cur = -1; tick(); return; }
  // a recording's first or last verse (the owner: ⏭ on the last śloka of a sarga of the Vālmīki Rāmāyaṇa did nothing, each
  // sarga its own recording): ⏮ ⏭ go on to the verse before or after in the recording that holds it
  if (k < 0) return;
  let to = null;
  if (d > 0){ const lim = PL.one || PL.end == null ? IT.length - 1 : PL.end; for (let i = PL.cur + 1; i <= lim; i++) if (hasAu(i)){ to = i; break; } }
  else for (let i = PL.cur - 1; i >= 0; i--) if (hasAu(i)){ to = i; break; }
  if (to == null) return;
  const whole = PL.whole, msg = PL.endMsg; PL.stepAt = performance.now(); playFrom(to, PL.one ? to : PL.end); PL.whole = whole; PL.endMsg = msg; }
// ⏮ ⏭ pressed quickly: each press scrolled smoothly from where the last one's scroll had got to, and verses drawn above
// meanwhile (renderAround) moved the page under a scroll still going, so it stopped somewhere else and nothing put it right
// until the next verse. For 2 s after a press the page jumps (no smooth scroll), and each tick puts the lit verse back in view
const stepping = () => PL.stepAt != null && performance.now() - PL.stepAt < 2000;
/* timing review: confirm a verse's start. The player reports its time a few times a second, so the moment of the tap is
   worked out from the last report; 0.3 s is taken off for the time it takes to hear the word and tap. */
function nowAt(){ const t = playTime(), since = PL.seekT != null ? PL.seekAt : ytInfo.at; return Math.max(0, t + (playing() && since ? RATE() * (performance.now() - since) / 1000 : 0) - 0.3 * RATE()); }   // right after a seek, the player may still report its old time: the asked-for time is used (playTime)
// k = 1: the verse's start; k = 2: its end (null = it runs until the next verse starts). Returns false when refused (with the reason shown).
function setTime(i, k, sec){
  const id = IT[i].id, fx = S.timing.fix[tkey()] = S.timing.fix[tkey()] || {}, cur = SRC.au.at[id] || [PL.on ? PL.t : 0, 0, null];
  if (PL.on && SRC.au.at[id] && cur[0] !== PL.t && sec != null){ toast(ST('timing_other_recording')); return false; }
  if (k === 2 && sec == null && cur[2] == null) return false;   // "Until next" on a verse that has no end: nothing to remove
  const v = [cur[0], cur[1], cur[2] == null ? null : cur[2]]; v[k] = sec == null ? null : Math.round(sec * 10) / 10;
  // the verses confirmed nearest to this one, before and after, in the order of the text (estimates in between are placed
  // again by the order rule, so they never block a move)
  const a = AUT[v[0]] || [], j = a.findIndex(x => x[0] === i);
  const rows = a.slice().sort((x, y) => x[0] - y[0]), jj = rows.findIndex(x => x[0] === i);
  // what you hear now wins over a start you set earlier on this phone and have not sent (the owner: "Starts now" was refused
  // because a later verse, often started by an earlier "Ends now", already started before now): a start not yet sent that is
  // out of order with this one — a later verse starting at or before it, an earlier verse at or after it — is removed, and
  // named; a sent start still has to be moved first
  const dropped = [];
  if (k === 1 && sec != null){
    const A = SRC.au, mine = myStarts();
    for (const r of rows){
      const rid = IT[r[0]].id; if (rid === id || !mine[rid] || (A.confirmedSet && A.confirmedSet.has(rid)) || mine[rid][0] !== v[0]) continue;
      if ((r[0] > i && mine[rid][1] <= v[1] + 0.1) || (r[0] < i && mine[rid][1] >= v[1] - 0.1)){ delete fx[rid]; unfrom(rid); dropped.push(r[0]); }
    }
  }
  let pid = null, nid = null;
  // a verse the recording has no time for yet (jj < 0: its first start set now) finds its neighbours by its place in the text
  if (jj >= 0){
    for (let q = jj - 1; q >= 0; q--) if (ownAt(IT[rows[q][0]].id)){ pid = IT[rows[q][0]].id; break; }
    for (let q = jj + 1; q < rows.length; q++) if (ownAt(IT[rows[q][0]].id)){ nid = IT[rows[q][0]].id; break; }
  }
  if (jj < 0) for (const r of rows){ const oid = IT[r[0]].id; if (ownAt(oid)){ if (r[0] < i) pid = oid; else if (nid == null) nid = oid; } }
  const p = pid && ownAt(pid), n = nid && ownAt(nid);
  if (k === 2 && v[2] != null && v[2] <= v[1]){
    // "Ends now" on a verse whose start is only an estimate that lies after now: the estimate was late. The light came to
    // this verse when the verse before it ended, so that end is its start; otherwise ask for the start.
    const pe = j > 0 ? endOf(a[j - 1][0]) : null, mine = !!ownAt(id);   // a start confirmed (here or sent) is never moved by this rule
    if (!mine && pe != null && pe < v[2]) v[1] = pe;
    else { toast(mine ? ST('timing_end_after_start') : ST('timing_start_first')); return false; }
  }
  if (k === 1 && v[2] != null && v[2] <= v[1]) v[2] = null;
  // Order is kept between the verses confirmed: a start cannot go before the previous set start, or at or past the
  // next set start — say which verse is in the way, so it can be moved first
  if (k === 1 && p && v[1] <= p[1] + 0.1){ toast(ST('timing_previous_start_later', {time: fmtT(p[1])})); return false; }
  if (k === 1 && n && v[1] >= n[1] - 0.1){ toast(ST('timing_next_start_earlier', {time: fmtT(n[1])})); return false; }
  // Neighbours move together: an end moved past the next set start carries that start with it; a start
  // moved before the previous verse's set end pulls that end back. Nothing is silently cut; refused only when a neighbour
  // would be squeezed to nothing (its start reaching its end, or the set start after it).
  const link = [];
  if (k === 2 && v[2] != null && n && v[2] > n[1] + 0.001){
    let nn = null; for (let q = rows.findIndex(x => IT[x[0]].id === nid) + 1; q < rows.length; q++) if (ownAt(IT[rows[q][0]].id)){ nn = ownAt(IT[rows[q][0]].id); break; }
    const room = n[2] != null ? n[2] : nn ? nn[1] : Infinity;
    if (room <= v[2] + 0.1){ toast(n[2] != null ? ST('timing_next_end_soon') : ST('timing_after_next_start')); return false; }
    link.push([nid, [n[0], v[2], n[2] == null ? null : n[2]]]);
  }
  if (k === 1 && p && p[2] != null && v[1] < p[2] - 0.001) link.push([pid, [p[0], p[1], v[1]]]);
  // "Ends now" also starts the next verse: an end on this verse gives the verse after it, when its start
  // is not confirmed, that end as its start — it is yours from then on, and while the two are equal the start follows the
  // end (− / + on the end move both), so no second tap is needed at the very moment the next verse begins.
  const nx = jj >= 0 ? rows[jj + 1] : null, nxid = nx ? IT[nx[0]].id : null;
  if (k === 2 && v[2] != null && nx){
    if (!ownAt(nxid)){
      if (n && v[2] >= n[1] - 0.1){ toast(ST('timing_later_start_earlier', {time: fmtT(n[1])})); return false; }
      link.push([nxid, [v[0], v[2], null]]);
    }
    else if (nid === nxid && cur[2] != null && Math.abs(n[1] - cur[2]) < 0.001 && !link.some(([lid]) => lid === nid)) link.push([nid, [n[0], v[2], n[2] == null ? null : n[2]]]);   // glued to the old end: moves back with it
  }
  const was = marksNow();
  // a verse whose start this sets (the next one, by an end) has its start set: its ⚑ is done, as for its own Starts now
  // (the owner: Japji Sahib, Pauri 36 kept its blue dot after Pauri 35's Ends now gave it its start)
  fx[id] = v; unfrom(id); link.forEach(([lid, lv]) => { fx[lid] = lv; unfrom(lid); flagDone(lid); }); save(); buildAudio();
  refreshMarks(was, i);
  if (PL.on){ PL.cur = -1; tick(i); }   // the light moves at once, from this verse (after an end: to the next verse); the page stays where you are
  toast((k === 1 ? ST('timing_start_toast') : ST('timing_end_toast')) + (sec == null ? '—' : fmtT(sec)) + (dropped.length ? ST('timing_earlier_start_removed') + dropped.map(playLabel).join(', ') : ''));
}
// after a time was written or removed: every verse on screen whose time, label or buttons changed is drawn again
function refreshMarks(was, i){ Object.keys(was).forEach(q => { q = +q; if (q === i || was[q] !== JSON.stringify(SRC.au.at[IT[q].id]) + toHear(q) + !!myStarts()[IT[q].id]) rerenderItem(q); }); syncToHear(); }
// (a verse index the work doesn't have is skipped: the reader may still hold a longer work's verses)
function marksNow(){ const was = {}; $$('#rBody .verse').forEach(el => { const q = +el.dataset.i; if (!IT[q]) return; was[q] = JSON.stringify(SRC.au.at[IT[q].id]) + toHear(q) + !!myStarts()[IT[q].id]; }); return was; }
function clearStart(i){ const fx = S.timing.fix[tkey()] || {}, was = marksNow(); delete fx[IT[i].id]; unfrom(IT[i].id); if (!Object.keys(fx).length) delete S.timing.fix[tkey()]; save(); buildAudio(); refreshMarks(was, i); if (PL.on){ PL.cur = -1; tick(i); } }
function fmtT(sec){ const m = Math.floor(sec / 60), s = sec - m * 60; return m + ':' + (s < 10 ? '0' : '') + s.toFixed(1); }
// Audio timing turned on or off: the recording playing goes on playing (the owner: it stopped, and had to be started again).
// Only when the recording chosen changes is it stopped: a draft plays only while timing is on, so turning timing off leaves
// it for the recording readers have; otherwise the times are only built again and the light set from where it is.
async function timingSwitched(){
  const was = SRC.au && SRC.au.meta.id, c = srcChoice('au');
  if ((c ? c.id : undefined) !== was){ stopAudio(); await loadSources(); return; }
  buildAudio(); if (PL.on){ PL.cur = -1; tick(); }
}
function applyTiming(){ document.body.classList.toggle('timing', !!S.timing.on); syncStep(); }
$('#pPrev').onclick = () => stepVerse(-1);
$('#pNext').onclick = () => stepVerse(1);
function toPlaying(){ if (PL.cur < 0) return; if (!$('#reader').classList.contains('on')) openReader(R.org, PL.cur); const c = PL.cur; PL.cur = -1; setCur(c); }
$('#pInfo').onclick = toPlaying;
// “↓ now playing”: while the lit verse is off the screen, a pill above the player names it (as the footer
// would); a tap brings it back into view. It goes as soon as the verse is on the screen again, or at the next verse's start.
$('#pJump').onclick = toPlaying;
function jumpPill(){
  const b = $('#pJump'); if (!PL.on || PL.cur < 0 || CURVIEW !== 'reader' || $('#sheet').classList.contains('on')){ b.hidden = true; return; }
  const el = document.getElementById('v' + PL.cur), r = el && el.getBoundingClientRect(), top = $('#reader .bar').getBoundingClientRect().bottom, pl = $('#player').hidden ? {top: innerHeight} : $('#player').getBoundingClientRect();
  const seen = r && r.bottom > top + 24 && r.top < pl.top - 24;   // some of the verse is on the screen
  if (seen){ b.hidden = true; return; }
  const i = PL.cur, where = R.org === 'k' ? placeOf(i) : GROUP[R.org] ? [GNAME(R.org), placeOf(i)].join(' · ') : [VN(R.n), SECN(PAGES[itemPage[i]].s)].filter(Boolean).join(' · ');
  const h = '<b><span class="arr">' + (i >= topVisibleItem() ? '↓' : '↑') + '</span>' + ST('reader_go_to', {name: esc(playLabel(i))}) + '</b>' + (where ? '<small>' + esc(where) + '</small>' : '');   // "Go to <verse>", a big arrow pointing the way
  if (b.innerHTML !== h) b.innerHTML = h; b.style.bottom = (innerHeight - pl.top + 10) + 'px'; b.hidden = false;
}
setInterval(jumpPill, 300);
// a group's reading (a writer's verses, a bani) plays only its own verses, from its first that has a recording
function playRange(org, a, b, queued){ const g = GROUP[org], st = g ? nextAu(a, b, org) : firstAu(a, b); if (st == null) return false; if (!queued) qClear(); openReader(org, st); playFrom(st, b); PL.whole = !g && a === 0 && b === IT.length - 1; PL.endMsg = PL.whole ? '' : (g ? GNAME(org) : spanLabel(a, b)) + ST('common_complete_suffix'); return true; }
// a group's listening time: its own verses only (a writer's verses lie between others' in the same recordings)
function groupSecs(G){ if (!SRC.au) return null; let s = 0;
  AUT.forEach((L, t) => L.forEach(([i, st, e], k) => { if (!G.set.has(i)) return; const en = e != null ? e : k + 1 < L.length ? L[k + 1][1] : trEnd(SRC.au.tracks[t]); if (en > st) s += en - st; }));
  return s ? s / RATE() : null; }

/* ---------------- library (any depth: genre › group … › work) ---------------- */
// The library shows no tradition: index.json's top shelves (hinduism, sikhism) keep the paths, and the reader sees their
// genres as the top shelves. A genre with "shelf" is shown inside that genre (none is now: Gurbani is its own shelf), and
// shelves with the same id are one shelf. Work nodes are kept as they are, so their path and work id still find the files.
function libView(traditions){
  const out = [], copy = n => Object.assign({}, n, {children: []});
  const add = (into, n) => { if (n.work){ into.push(n); return; }
    let s = into.find(x => !x.work && x.id === n.id); if (!s){ s = copy(n); delete s.shelf; into.push(s); }
    n.children.forEach(c => add(s.children, c)); };
  const genres = traditions.flatMap(t => t.children || []);
  genres.filter(g => !g.shelf).forEach(g => add(out, g));
  genres.filter(g => g.shelf).forEach(g => { const to = out.find(x => x.id === g.shelf); if (to) g.children.forEach(c => add(to.children, c)); else add(out, g); });
  return out;
}
let libPath = [];
function libNode(){ let n = {children: LIB}; for (const id of libPath){ const c = (n.children || []).find(x => x.id === id); if (!c) { libPath = []; return {children: LIB}; } n = c; } return n; }
function renderLibrary(){
  const node = libNode(), kids = node.children || [];
  // the way back up, in the header: Library › Vedas › Yajurveda › … (the shelf you are on is the last, not a link)
  let crumbs = '<button data-lp="-1">' + ST('library_title') + '</button>'; let n = {children: LIB};
  libPath.forEach((id, k) => { n = n.children.find(x => x.id === id); crumbs += '<span class="sep">›</span>' + (k === libPath.length - 1 ? '<span class="cur">' + esc(TT(n.title)) + '</span>' : '<button data-lp="' + k + '">' + esc(TT(n.title)) + '</button>'); });
  // on the library itself, where there is no way back, the header's left is the Shelves button: a switch per shelf (docs/PLAYBOOK.md §6)
  const cr = $('#libCrumbs'); cr.innerHTML = libPath.length ? crumbs : '<button class="ib" id="shelvesBtn" aria-label="' + esc(ST('library_shelf_button')) + '"><svg><use href="#i-shelves"/></svg></button>';
  if ($('#shelvesBtn')) $('#shelvesBtn').onclick = shelvesSheet;
  // too long for the header: shorten to Library › … › parent › this shelf, then Library › … › this shelf, then … › this shelf;
  // “…” lists every level; last, ‹ (the shelf above) and this shelf
  if (libPath.length && cr.scrollWidth > cr.clientWidth + 1){
    const names = []; let m = {children: LIB}; libPath.forEach(id => { m = m.children.find(x => x.id === id); names.push(TT(m.title)); });
    const L = libPath.length, lib = '<button data-lp="-1">' + ST('library_title') + '</button><span class="sep">›</span>', more = '<button class="crMore">…</button><span class="sep">›</span>', cur = '<span class="cur">' + esc(names[L - 1]) + '</span>';
    const par = L > 1 ? '<button data-lp="' + (L - 2) + '">' + esc(names[L - 2]) + '</button><span class="sep">›</span>' : '';
    const up = '<button data-lp="' + (L - 2) + '" aria-label="' + esc(L > 1 ? names[L - 2] : ST('library_title')) + '">‹</button>' + cur;
    for (const v of (L > 1 ? [lib + (L > 2 ? more : '') + par + cur, lib + more + cur, more + cur] : []).concat(up)){ cr.innerHTML = v; if (cr.scrollWidth <= cr.clientWidth + 1) break; }
    $$('#libCrumbs .crMore').forEach(b => b.onclick = () => { openSheet('<div class="menu"><button data-lpj="-1">' + ST('library_title') + '</button>' + names.slice(0, -1).map((nm, j) => '<button data-lpj="' + j + '">' + '&nbsp;'.repeat((j + 1) * 3) + esc(nm) + '</button>').join('') + '</div>'); $$('#sheetBody [data-lpj]').forEach(x => x.onclick = () => { closeSheet(); libPath = libPath.slice(0, +x.dataset.lpj + 1); pushNav(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); }); });
  }
  cr.scrollLeft = 1e5;   // if it still does not fit, the end (the shelf you are on) shows
  $('#libTitle').textContent = libPath.length ? TT(node.title) : ST('library_title');
  const worksIn = c => { const r = []; (function w(n){ (n.children || []).forEach(x => x.work ? r.push(x) : w(x)); })(c); return r; };
  const at = w => (S.w[w.work] || {}).at || 0;
  const recent = list => list.map((w, k) => [w, k]).sort((x, y) => at(y[0]) - at(x[0]) || x[1] - y[1]).map(x => x[0]);
  const works = c => STN('common_work_count', c);   // one way to say how many, everywhere
  // a work is one row: its title in the language chosen (the owner: never the other language under it), the row opening it, and
  // at its end a small open book that opens About this work (the owner: a sign for "read about this", not ⓘ, which reads as an
  // alert); a long press on the row opens About too
  const wrow = (w, big) => '<div class="lrow' + (big ? ' big' : '') + '"><button class="lw1" data-open-work="' + esc(w.work) + '">' + esc(TT(w.title)) + '</button>' +
    '<button class="lbk" data-about="' + esc(w.work) + '" aria-label="' + ST('library_work_row_about') + '"><svg><use href="#i-book"/></svg></button></div>';
  // the library: one card per genre (the owner: the medium look), its name in the language chosen only,
  // "All N ›", and its first three works, the ones used most recently on this phone first; the name or "All N" opens the shelf
  const shelfCard = c => { const ws = recent(worksIn(c));
    return '<li class="lcli"><div class="lcard"><div class="lchw"><button class="lch" data-node="' + esc(c.id) + '"><span class="lhi">' + esc(TT(c.title)) + '</span></button>' +
      '<button class="lall" data-node="' + esc(c.id) + '">' + ST('library_all') + DEV(ws.length) + ' ›</button></div>' +
      ws.slice(0, 3).map(w => wrow(w)).join('') + '</div></li>'; };
  // a shelf's page: every shelf of works is a title (its name and how many) over a card of its works; a shelf that holds
  // shelves is a saffron title over them; a shelf whose shelves all hold shelves gives way to them, each its own title
  // (Vedas: Rigveda, Krishna Yajurveda, Shukla Yajurveda, Samaveda, Atharvaveda), so every card holds works; a work that stands
  // beside shelves (Sri Guru Granth Sahib beside the Gurus) is a card of one under its author
  const group = (c, key, head) => { const ws = c.work ? [c] : worksIn(c);
    return '<li class="lcli">' + (head ? '<button class="lgh" data-node="' + esc(key) + '"><span>' + esc(TT(head)) + '</span><span class="cnt">' + DEV(ws.length) + '</span></button>' : '') +
      '<div class="lcard">' + ws.map(w => wrow(w, true)).join('') + '</div></li>'; };
  const holdsShelves = c => !c.work && (c.children || []).some(g => !g.work);
  const section = (c, key) => (c.children || []).length && c.children.every(holdsShelves) ? c.children.map(g => section(g, key + '/' + g.id)).join('') :
    '<li class="lhead">' + esc(TT(c.title)) + '</li>' + c.children.map(g => g.work ? group(g, key + '/' + g.id, g.by || g.title) : group(g, key + '/' + g.id, g.title)).join('');
  const mixed = kids.some(c => !c.work) && kids.some(c => c.work);
  // a shelf of many shelves that each hold only works (Aarti, Chalisa: one per deity) is an index (the owner: no title over it,
  // the deities being the only classification there): the three works opened most recently on it, then every deity in a tidy
  // grid, named with its salutation (docs/PLAYBOOK.md §6) and sorted by the name itself (Shri Ram under R, Durga Mata under D)
  const isIndex = libPath.length && kids.length > 12 && kids.every(c => c.children && !c.children.some(g => g.children));
  const sortName = t => t.replace(/^(Shri |Bhagwan |Baba |Guru )/, '').replace(/^(श्री |भगवान |बाबा |गुरु )/, '').replace(/^(ਸ੍ਰੀ |ਭਗਵਾਨ |ਬਾਬਾ |ਗੁਰੂ )/, '');
  const index = node => {
    const used = recent(worksIn(node)).filter(w => at(w)).slice(0, 3);
    return (used.length ? '<li class="lhead">' + ST('common_recently_opened') + '</li><li class="lcli"><div class="lcard">' + used.map(w => wrow(w, true)).join('') + '</div></li>' : '') +
      '<li class="lcli"><div class="lindex">' + kids.map(c => [c, sortName(TT(c.title))]).sort((x, y) => x[1].localeCompare(y[1], LANG())).map(([c]) =>
        '<button data-node="' + esc(c.id) + '"><span>' + esc(TT(c.title)) + '</span><span class="cnt">' + DEV(worksIn(c).length) + '</span></button>').join('') + '</div></li>';
  };
  const sub = $('#libSub'); sub.textContent = libPath.length ? works(worksIn(node).length) : '';   // the count alone: the name is the title (one interface language at a time)
  $('#libList').innerHTML = !libPath.length ? kids.filter(c => !shelfHidden(c.id)).map(shelfCard).join('') : isIndex ? index(node) :
    kids.every(c => c.work) ? group(node, '', null) :
    kids.map(c => holdsShelves(c) ? section(c, c.id) : c.work ? group(c, c.id, mixed ? (c.by || c.title) : null) : group(c, c.id, c.title)).join('');
  $$('#libList [data-node]').forEach(b => b.onclick = () => {
    const ids = b.dataset.node.split('/'); let n = node, c = null; ids.forEach(id => { c = (n.children || []).find(x => x.id === id); n = c; });
    if (c.work) openWork(c.work); else { libPath.push(...ids); pushNav(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); }
  });
  $$('#libList [data-about]').forEach(b => b.onclick = () => aboutWork(b.dataset.about));
  $$('#libList [data-open-work]').forEach(b => { b.onclick = () => { if (b.dataset.held){ delete b.dataset.held; return; } openWork(b.dataset.openWork); }; holdFor(b, () => aboutWork(b.dataset.openWork)); });
  $$('#libCrumbs [data-lp]').forEach(b => b.onclick = () => { libPath = libPath.slice(0, +b.dataset.lp + 1); pushNav(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); });
}
// a long press (half a second, the finger kept still) on a work in the library opens About this work instead of the work;
// the click that follows the press is then ignored (data-held). Right-click (contextmenu) does the same on a computer.
function holdFor(el, fn){
  let t = null, x = 0, y = 0;
  const go = () => { t = null; el.dataset.held = 1; if (navigator.vibrate) try { navigator.vibrate(15); } catch (e) {} fn(); };
  el.addEventListener('pointerdown', e => { if (e.button > 0) return; delete el.dataset.held; x = e.clientX; y = e.clientY; clearTimeout(t); t = setTimeout(go, 500); });
  const stop = () => { clearTimeout(t); t = null; };
  el.addEventListener('pointermove', e => { if (t && Math.hypot(e.clientX - x, e.clientY - y) > 10) stop(); });   // a scroll is not a press
  ['pointerup', 'pointercancel', 'pointerleave'].forEach(k => el.addEventListener(k, stop));
  el.addEventListener('contextmenu', e => { e.preventDefault(); if (t){ stop(); go(); } else if (!el.dataset.held){ el.dataset.held = 1; fn(); } });
}
/* library search: finds works and shelves by title, author, edition, description or id, in either script, never the verses
   inside them (a work's own search does). Opened from a shelf (Aarti) it looks only on that shelf; two
   chips, the shelf and “Whole library”, say which, and one tap widens it (LSIN: the shelf's path; LALL: the whole library). */
const normQ = x => (x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[़]/g, '').normalize('NFC');
let LSIN = null, LALL = false;
function libScopeNode(){ let n = {children: LIB}; if (LSIN && !LALL) for (const id of LSIN) n = (n.children || []).find(x => x.id === id) || n; return n; }
function libSearch(q){
  // as in verse search, both sides are folded to a sound key (fD, fL); a longer word may also differ by a letter or two
  // (none under 5 letters, one up to 7, then one in four): सुंदरकांड finds सुन्दरकाण्ड, Sunderkand finds Sundarakāṇḍa
  const nq = normQ(q.trim()), latin = /[a-zA-Z]/.test(q), fq = (latin ? fL(q) : fD(q)).join(''), k = fq.length < 5 ? 0 : fq.length < 8 ? 1 : Math.floor(fq.length / 4);
  let out = [];
  const qw = nq.split(/\s+/).filter(Boolean), root = libScopeNode(), base = LSIN && !LALL ? LSIN.map((id, j) => { let n = {children: LIB}; LSIN.slice(0, j + 1).forEach(x => n = n.children.find(c => c.id === x)); return n; }) : [];
  (function walk(nodes, trail){ (nodes || []).forEach(n => {
    const raw = [n.id, n.path, n.work, ...['title', 'by', 'edition', 'desc'].map(k => n[k] ? (n[k].hi || '') + ' ' + (n[k].en || '') + ' ' + (n[k].pa || '') : '')].join(' ');
    const nr = normQ(raw), typed = nr.includes(nq) || (qw.length > 1 && qw.every(w => nr.includes(w)));   // as typed, or every word typed, in any order
    if (typed || (fq.length >= 2 && near(fq, (latin ? fL(raw) : fD(raw)).join(''), k) <= k)) out.push({n, trail, typed});
    if (n.children) walk(n.children, trail.concat([n]));
  }); })(root.children, base);
  // the best match first (the owner: Lakshmi finds Lakshmi Mata before an aarti of Vishnu's that names her): a shelf whose own
  // name holds what is typed, then works whose title holds it, then works holding every word, then the rest of a matched
  // shelf, then near spellings, then what matched elsewhere (its author, its description); in each, the shelf's order
  // a near spelling is there to forgive a slip: when what was typed is found, near spellings are not listed (the owner: “Sai
  // aarti” listed every aarti a letter or two from it and not Aarti Shri Sai Guruvar Ki, whose words come in another order)
  if (out.some(r => r.typed)) out = out.filter(r => r.typed);
  // what is typed as it stands comes before a spelling a letter or two away (the owner: “Sai chalisa” finds Shri Sai Chalisa
  // first, not every chālīsā one letter from it); then every word typed, then the nearest spelling, the closest first
  const ttl = n => n.title ? (n.title.hi || '') + ' ' + (n.title.en || '') + ' ' + (n.title.pa || '') : '', words = nq.split(/\s+/).filter(Boolean);
  const dist = n => fq.length >= 2 ? near(fq, (latin ? fL(ttl(n)) : fD(ttl(n))).join(''), k) : k + 1;
  const fit = n => { const t = normQ(ttl(n)); return t.includes(nq) ? 0 : words.length > 1 && words.every(w => t.includes(w)) ? 1 : dist(n) <= k ? 2 : 3; };
  const named = out.filter(r => !r.n.work && fit(r.n) < 2).map(r => r.n);
  const rank = r => { const f = fit(r.n), on = r.n.work && r.trail.some(x => named.includes(x)); return !r.n.work && f < 2 ? 0 : f === 0 ? (on ? 1 : 2) : f === 1 ? (on ? 3 : 4) : on ? 5 : f === 2 ? 6 : 7; };   // in each, the works on a matched shelf first
  out.forEach((r, j) => { r.o = j; r.r = rank(r); r.d = r.r === 6 ? dist(r.n) : 0; }); out.sort((x, y) => x.r - y.r || x.d - y.d || x.o - y.o);
  // the library's search finds works and shelves only, never the verses inside them (the owner: a verse is found in its work)
  const where = r => esc(r.trail.slice(base.length ? 1 : 0).map(x => TT(x.title)).join(' › ') || (root.title ? TT(root.title) : ST('library_title')));   // every row says where it is (inside Aarti: Aarti)
  $('#sRes').innerHTML = out.length ? out.map((r, j) => '<button class="res" data-hit="' + j + '"><div class="where">' + where(r) + '</div><div class="snip" style="font-weight:700">' + esc(TT(r.n.title)) + '</div></button>').join('')
    : '<div class="empty">' + ST('common_nothing_found') + '</div>';
  $$('#sRes [data-hit]').forEach(b => b.onclick = () => { const r = out[+b.dataset.hit]; if (r.n.work) openWork(r.n.work); else { libPath = r.trail.map(x => x.id).concat([r.n.id]); show('library'); } });
}
// one search page for the whole app: opened from the library it finds works and shelves; from a work, its verses
let SCOPE = 'text';
// Searched from the reader, a work's search looks only in what the reader shows: its part (Bal Kand) or its day (Vishram 3),
// or in a work read as one part, the section on screen (Namaskarashtak); a chip widens it to the whole work. In a work with
// numbered pages the page the footer names (Ang 1350) is a chip too, before the part's, and is the one chosen where the reader
// was opened as a page (R.page). From the work's home it searches the whole work. SINS: the chips; SIN: the one chosen
let SINS = [], SIN = null, SALL = false;
function readerRanges(){
  const n = pageAtTop(topVisibleItem()), s = n ? pageSpan(n) : null, p = readerRange();
  return [s && Object.assign(s, {page: true, set: RG() ? RG().set : null, name: SECW() + ' ' + DEV(n)}), p].filter(Boolean);
}
function readerRange(){
  if (RG()) return {a: 0, b: IT.length - 1, set: RG().set, name: RNAME()};
  if (R.a > 0 || R.b < IT.length - 1) return {a: R.a, b: R.b, name: R.org === 'k' ? KNAME(R.n) : VN(R.n)};
  const t = TOPICS.length > 1 && curSection(topVisibleItem()); return t ? {a: t.i, b: t.end, name: TT(t)} : null;
}
function renderSIn(){ const el = $('#sIn');
  if (SCOPE === 'lib'){ el.hidden = !LSIN; if (el.hidden) return;   // from a shelf: that shelf, or the whole library
    let n = {children: LIB}; LSIN.forEach(id => n = (n.children || []).find(x => x.id === id) || n);
    el.innerHTML = '<button class="chip' + (LALL ? '' : ' on') + '" data-in="part">' + esc(TT(n.title)) + '</button><button class="chip' + (LALL ? ' on' : '') + '" data-in="all">' + ST('search_library_whole') + '</button>';
    $$('#sIn .chip').forEach(c => c.onclick = () => { LALL = c.dataset.in === 'all'; renderSIn(); const q = $('#q').value; if (q.trim()) libSearch(q); }); return; }
  el.hidden = !SINS.length; if (el.hidden) return;
  el.innerHTML = SINS.map((s, n) => '<button class="chip' + (!SALL && s === SIN ? ' on' : '') + '" data-in="' + n + '">' + esc(s.name) + '</button>').join('') + '<button class="chip' + (SALL ? ' on' : '') + '" data-in="all">' + ST('search_work_whole') + '</button>';
  $$('#sIn .chip').forEach(c => c.onclick = () => { SALL = c.dataset.in === 'all'; if (!SALL) SIN = SINS[+c.dataset.in]; renderSIn(); if ($('#q').value.trim()) runSearch(); }); }
const inSearch = i => !SIN || SALL || (i >= SIN.a && i <= SIN.b && (!SIN.set || SIN.set.has(i)));
// the lines of verse i that are in the page searched, [from, to), where the page begins or ends inside it; else null (all of them)
const pageCut = i => { if (!SIN || SALL || !SIN.page || (i !== SIN.a && i !== SIN.b)) return null;
  const x = i === SIN.a ? SIN.x : 0, y = i === SIN.b ? SIN.y : IT[i].v.length; return x > 0 || y < IT[i].v.length ? [x, y] : null; };
function setScope(scope){ SCOPE = scope; const lib = scope === 'lib'; $('#scope').hidden = lib;
  $$('#scope .chip').forEach(c => { const l = c.dataset.scope; if (!['v', 'n'].includes(l)) c.hidden = !workKinds().includes({h: 'hi', e: 'en'}[l] || l); });   // a meaning's chip only where the work has that meaning (Gurbani has no Hindi)
  $('#q').placeholder = lib ? ST('search_library_placeholder') : ST('search_work_placeholder'); }
function openSearch(scope, stay, fromReader){   // stay: only reset the page (the box was cleared), without another history entry
  setScope(scope); const lib = scope === 'lib';
  if (!stay){ SINS = fromReader && !lib ? readerRanges() : []; SIN = (R.page ? SINS[0] : SINS.find(s => !s.page) || SINS[0]) || null; SALL = false; LSIN = lib && libPath.length ? libPath.slice() : null; LALL = false; } renderSIn();
  $('#q').value = '';
  $('#sRes').innerHTML = '<div class="empty">' + (lib ? ST('search_library_hint') : ST('search_work_hint')) + '</div>';
  if (!stay) show('search');
}
$('#libSearchBtn').onclick = () => openSearch('lib');
$('#hSearch').onclick = () => openSearch('text');
$('#rSearch').onclick = () => openSearch('text', false, true);
$('#libMenu').onclick = mainMenu;
// the same search and ☰ in the header of every other page (bookmarks, More settings, the vidhi, search itself)
$$('[data-hmenu]').forEach(b => b.onclick = mainMenu);
$$('[data-hsearch]').forEach(b => b.onclick = () => openSearch(W && FROMV !== 'library' ? 'text' : 'lib'));
// a plan's page (vidhi, aarti, visarjan): its page, or, when it is a work of its own (vidhi.open: the Mānas's āratī, with its
// meanings and recording), that work's reading, played from its start with play; Back returns to where it was opened
const PAGEWORK = pg => W && ((W.vidhi || {}).open || {})[pg];
async function openPage(pg, play){ const wk = PAGEWORK(pg);
  if (!wk){ vidTab = pg === 'vidhi' ? 'v' : pg; show('vidhi'); return; }
  if (PL.on) stopAudio(); await openWork(wk, true);
  if (CURVIEW === 'reader') $('#reader').classList.remove('on');   // from the reader (the end of the last day): a page of its own, so Back returns there
  if (play && firstAu(0, IT.length - 1) != null) playRange('k', 0, IT.length - 1); else openReader('k', 0); }
// its listening time, as every ▶ shows one: from that work's first recording, from its first verse's start to its last
// verse's end (its set end, else the recording's end); fetched once, then shown on every ▶ of the page
const PAGESECS = {};
function pageSecs(wk){
  if (!(wk in PAGESECS)) PAGESECS[wk] = (async () => { try { const p = workPath(wk), w = await getJSON(p + '/work'), c = ((w.sources || {}).au || [])[0]; if (!c) return null;
    const A = await getJSON(p + '/' + c.file), at = Object.values(A.at || {}); let sec = 0;
    (A.tracks || []).forEach((tr, t) => { const L = at.filter(x => x[0] === t).sort((x, y) => x[1] - y[1]); if (L.length){ const z = L[L.length - 1]; sec += (z[2] != null ? z[2] : trEnd(tr)) - L[0][1]; } });
    return sec > 0 ? sec : null; } catch (e) { return null; } })();
  return PAGESECS[wk]; }
const pagePlay = pg => PAGEWORK(pg) ? '<button class="lplay timed" data-ppg="' + pg + '" aria-label="' + ST('common_play') + '"><svg><use href="#i-play"/></svg></button><span class="ldur" data-pdur="' + pg + '"></span>' : '';
function fillPageDurs(){ $$('[data-pdur]').forEach(el => { const wk = PAGEWORK(el.dataset.pdur); if (wk) pageSecs(wk).then(s => { el.textContent = s ? (el.classList.contains('ndur') ? '▶ ' : '') + durLabel(s / RATE()) : ''; }); }); }
function workPath(id){ let r = null; (function walk(n){ (n || []).forEach(c => { if (c.work === id) r = c.path; else walk(c.children); }); })(LIB); return r || id; }
// the salutation on the opening screen: the work's own (library/index.json "salute": जय श्रीराम for the
// Mānas and Sundarakāṇḍa, ॐ श्री साईं राम for the Dhūpa Āratī, ੴ for the Sukhmani Sahib …), otherwise ॐ श्री परमात्मने नमः.
// The phone remembers each work's, so the screen shown before anything has loaded already greets the work being opened.
const SALUTE = '॥ ॐ श्री परमात्मने नमः ॥';
function saluteOf(id){ let r = null; (function walk(n){ (n || []).forEach(c => { if (c.work === id) r = c.salute; else walk(c.children); }); })(LIB); return r || SALUTE; }
function showSalute(text){ $('#loading').textContent = text; }
// The greeting (the work's salutation) shows only when opening a work takes more than 0.2 s, so a quick open goes straight
// to the work's page; once shown it stays 0.3 s, so it does not flicker. Only for stepping into a work from the library (or
// the tour): never when the app starts, on a refresh, on Back, or for the work already open, when the screen just waits, blank.
const SALUTE_AFTER = typeof window.__SALUTE_MS === 'number' ? window.__SALUTE_MS : 200, SALUTE_HOLD = SALUTE_AFTER ? 300 : 0;
let saluteAt = 0, saluteT = null, greeted = false;
function coverOn(text, after){ clearTimeout(saluteT); showSalute(text); const on = () => { $('#loading').hidden = false; saluteAt = performance.now(); };
  if (after > 0) saluteT = setTimeout(on, after); else on(); }
async function coverOff(){ clearTimeout(saluteT); saluteT = null; if (!$('#loading').hidden && greeted){ const left = SALUTE_HOLD - (performance.now() - saluteAt); if (left > 0) await new Promise(r => setTimeout(r, left)); }
  $('#loading').hidden = true; greeted = false; }
const hideSalute = coverOff;
// The work's page needs only the work and its recording: it shows as soon as they are here. The meanings and the
// dictionaries (megabytes for the Manas) load behind it; the reader and search wait for them (WREADY) when opened sooner.
let WREADY = Promise.resolve(), wReady = true;
async function whenReady(){ if (wReady) return; coverOn('', 200); await WREADY; await coverOff(); }
async function openWork(id, noShow){
  greeted = !noShow && !(W && W.id === id);
  if (greeted) coverOn(saluteOf(id), SALUTE_AFTER);
  else if (W === null || W.id !== id) coverOn('', $('#loading').hidden ? 200 : 0);   // a quiet open: blank, and only if it is slow
  try {
    if (!W || W.id !== id){ if (PL.on) stopAudio();   // a recording belongs to its work: another work's verses never light by its clock
      $('#rAnchor').hidden = true; $('#rAnchor').innerHTML = ''; AN.cand = null; AN.calm = 0; const path = workPath(id), auf = (S.w[id] || {}).au;   /* fetched together, not one after another: the work, the meaning languages (once) and, on a phone that has opened it before, the recording it played */
      const pre = auf ? getJSON(path + '/' + auf).catch(() => null) : null;
      const [w0] = await Promise.all([getJSON(path + '/work'), Object.keys(LANGS).length ? null : getJSON('glossary/languages').then(l => { LANGS = l; })]);
      W = w0; W.path = path; PREAU = pre && {file: auf, got: pre};   /* another work: nothing of the last one's reading stays */ layerSwap(); partReset(); buildWork(); moveRenamed(); fixLast();
      await loadSources('au'); await persJoin();
      wReady = false; const w = W;
      WREADY = Promise.all([loadSources('meanings'), loadGlossaries()]).then(() => { if (W !== w) return; if (BYPART()){ const l = WS().last; loadPart(l && IT[l.i] ? IT[l.i].p : 0); } })   // the part “Continue” opens
        .finally(() => { if (W === w) wReady = true; setTimeout(() => clearOldWorks(), 8000); });   // once the work is in, old ones make room if need be
    }
    if (S.work !== id && rem().on && rem().opens === 'left'){ S.work = id; remSend(); }   // the reminder names the work last read
    S.work = id; WS().at = Date.now(); save();   // when it was last used: the shelf lists recent works first
  } catch (e) { const off = navigator.onLine === false || await fetch('library/.ping?' + Date.now(), {cache: 'no-store'}).then(() => false, () => true);   // offline: not even a probe gets through
    toast(off ? ST('offline_work_not_kept') : ST('library_work_open_failed')); await coverOff(); return; }
  // from the library: the page shows now and the rest loads behind it. A quiet open (start, refresh, Back) keeps the cover until
  // the whole work is here, so the screen underneath (the library) never shows in between
  if (noShow){ await WREADY; await coverOff(); return; }
  await coverOff(); show('home');
  await WREADY;   // a caller that awaits openWork gets the whole work
}

/* ---------------- work home ---------------- */
function homeOrg(){ const o = WS().org; return o && (PLAN[o] || GROUPING[o]) ? o : 'k'; }   // the parts, a plan, or another view (the Granth's writers, its Angs)
// the work's title must fit the screen on one word per line even with the phone's text zoom: shrink it until it does
function fitTitle() {
  const h = $('#hTitle'); h.style.fontSize = ''; h.style.overflowWrap = 'normal';
  let fs = parseFloat(getComputedStyle(h).fontSize);
  while (h.scrollWidth > h.clientWidth + 1 && fs > 18) { fs -= 2; h.style.fontSize = fs + 'px'; }
  h.style.overflowWrap = '';
}
addEventListener('resize', () => { if ($('#hTitle') && $('#hTitle').offsetParent) fitTitle(); });
const VEDIC = /[\u0951\u0952\u1CD0-\u1CFF\uA8E0-\uA8FF]/;   // verses with svara marks are set in the Vedic font
// the accent marks (☰ › More settings › "Accent marks", on by default, offered for a work whose verses carry them): off,
// the verse is shown without them, in the reader, in copy and share, in search and bookmarks; the text itself keeps them
// (word meanings ignore them either way: cleanWord). In the Devanagari ॑ ॒ ᳚ and the other tone signs (not ꣳ or ꣱);
// in the transliteration a̍ (svarita), a̎ (dīrgha svarita), a̠ (anudātta), not the ring of r̥
const ACC = /[\u0951-\u0954\u1CD0-\u1CF9\uA8E0-\uA8F0]/g, ACCT = /[\u030D\u030E\u0320]/g;
const svOn = () => S.settings.svara !== false;
const hasSvara = () => !!W && IT.some(x => x.v.some(l => /[\u0951\u0952\u1CDA]/.test(l)));
function sv(l){ return svOn() ? l : l.replace(ACC, ''); }
function svT(l){ return svOn() ? l : l.replace(ACCT, ''); }
// a plan's page before or after the reading, titled by the work (work.json → vidhi.titles; the visarjana by its own title)
function pageTitle(pg){ const V = W.vidhi || {}, t = pg === 'visarjan' ? V.visarjan && V.visarjan.title : (V.titles || {})[pg]; return t ? TT(t) : pg === 'vidhi' ? ST('parayan_vidhi_title') : pg; }
// how many verses a stretch of a work holds, in the work's own word (the owner: one rule on every row of every work): a work
// cited by sections counts its sections (the Manas's dohas, the Valmiki Ramayan's sargas); otherwise its verses by type
// (47 shlokas; 2 dohas; 40 chaupais), the plural made the language's way (दोहा → दोहे); closing words, peace mantras,
// titles and refrains are not counted, and a dhyana shloka is a shloka
const NOCOUNT = new Set(['iti', 'shanti', 'title', 'mool', 'tek', 'gadya']);
function verseCount(a, b, k){
  const word = (nm, n) => LANG() === 'pa' && nm[2] ? DEV(n) + ' ' + (n > 1 ? nm[2].replace(/ਾ$/, 'ੇ').replace(/ੀ$/, 'ੀਆਂ') : nm[2]) : LANG() !== 'en' ? DEV(n) + ' ' + (n > 1 ? nm[0].replace(/ा$/, 'े') : nm[0]) : n + ' ' + (n === 1 ? nm[1].toLowerCase() : nm[1].toLowerCase().replace(/([^s])$/, '$1s'));
  const sec = W.cite && W.cite.sec;
  if (sec && k != null){ const n = PAGES.filter(g => g.k === k && +String(g.s).split('.').pop() > 0).length; if (n) return word([sec.hi, sec.en, sec.pa], n); }
  const c = new Map();
  for (let i = a; i <= b; i++){ const y = IT[i].y === 'dhyana' ? 'shloka' : IT[i].y; if (!y || NOCOUNT.has(y)) continue; c.set(y, (c.get(y) || 0) + 1); }
  return [...c].map(([y, n]) => { const nm = TYPEN[y] || [ST('work_part_row_verse'), 'Verse']; return /\(/.test(nm[1]) ? word([ST('work_part_row_verse'), 'Verse'], n) : word(nm, n); }).join(' · ');
}
// Resume's place on one line (the owner: in English it took two, and both buttons grew), drawn a little smaller when nearly
// there; with large letters, where it cannot be, on two whole lines, the part and then the verse: never cut to "R…"
function fitPlace(){ const e = $('#cGo small'); if (!e || !e.clientWidth || !e.querySelector('.sp')) return; e.style.fontSize = ''; e.classList.remove('two');
  const b = e.parentNode, cs = getComputedStyle(b), room = b.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), need = [...e.children].reduce((n, x) => n + x.offsetWidth, 0) + 1, k = room / need;
  if (k < .88) e.classList.add('two'); else if (k < 1) e.style.fontSize = Math.floor(125 * k) / 10 + 'px'; }
if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitPlace);
window.addEventListener('resize', fitPlace);
function renderHome(){
  if (!W) return;
  $('#hTitle').textContent = TT(W.title); fitTitle(); $('#hSub').textContent = [TT(W.by), TT(W.from)].filter(Boolean).join(' · ');   // the author and, where there is one, the parent text — never the publisher or source
  { const nd = workNode(W.id), it = nd && nd.intro ? [].concat(TT(nd.intro) || []) : []; $('#hIntro').textContent = it[0] || ''; }   // two lines of its introduction; "About this work ›" opens the rest
  // ▶ the whole work, start to end, across every part and recording
  const pa = $('#hPlayAll'), fa = firstAu(0, IT.length - 1); pa.hidden = fa == null; pa.onclick = () => playRange('k', 0, IT.length - 1);
  $('#hPlayT').textContent = fa != null ? durLabel(spanSecs(0, IT.length - 1)) : '';   // the whole recording's time, under it
  fixLast(); const L = WS().last, A = anchorOf() || (L && IT[L.i] ? {org: L.org, i: L.i} : null);
  // Resume: where you were reading (the reading anchor), named inside it in the player's short form, as large as Play all
  const shortAt = i => { const p = placeOf(i), v = playLabel(i); return p && v ? '<span>' + esc(p) + '</span><span class="sp"> · </span><span>' + esc(v) + '</span>' : '<span>' + esc(p || v) + '</span>'; };
  $('#contCard').innerHTML = A ? '<button class="btn ghost cont" id="cGo"><span>' + '<span>' + ST('work_page_resume') + '</span><svg aria-hidden="true"><use href="#i-resume"/></svg></span><small>' + shortAt(A.i) + '</small></button>' : ''; fitPlace();
  if ($('#cGo')) $('#cGo').onclick = () => { AN.going = true; openReader(A.org, A.i, true); };
  const org = homeOrg();
  $('#orgSeg').innerHTML = '<button data-org="k">' + esc(TT(BOOK().name)) + '</button>' + PLANS.map(p => '<button data-org="' + p.id + '">' + esc(TT(p.name)) + '</button>').join('') + GROUPINGS.map(v => '<button data-org="' + v.id + '">' + esc(TT(v.name)) + '</button>').join('');
  $$('#orgSeg button').forEach(b => { b.classList.toggle('on', b.dataset.org === org); b.onclick = () => { WS().org = b.dataset.org; save(); renderHome(); }; });
  // ▶ with its time under it, on every row that has a recording (parts, sections, reading days alike)
  // a group's row (a writer, a bani) plays and times only its own verses
  const play = (o, a, b) => { const G = GROUP[o]; if ((G ? nextAu(a, b, o) : firstAu(a, b)) == null) return '';
    return '<button class="lplay timed" data-po="' + esc(o) + '" data-pa="' + a + '" data-pb="' + b + '" aria-label="' + ST('common_play') + '"><svg><use href="#i-play"/></svg></button><span class="ldur">' + durLabel(G ? groupSecs(G) : spanSecs(a, b)) + '</span>'; };
  let h = '';
  $('#orgSeg').hidden = !PLANS.length && !GROUPINGS.length;   // a work without reading plans or other views needs no switch
  if (org === 'k' && PARTS.length === 1){   // a single-part work (an āratī, a stotra): list its sections straight away
    const P = PARTS[0], ts = TOPICS.length || !W.sections ? TOPICS.slice() : PAGES.filter(p => SECN(p.s)).map(p => ({i: p.from, end: p.to})); if (!ts.length || ts[0].i > P.a) ts.unshift({i: P.a, end: ts.length ? ts[0].i - 1 : P.b});
    ts.forEach((t, n) => { const name = t.hi || t.en ? TNAME(t) : KNAME(P.k); h += '<li class="rowp rm">' + play('k', t.i, t.end) + '<button class="lmore" data-ma="' + t.i + '" data-mb="' + t.end + '" aria-label="' + ST('work_part_row_more') + '"><svg><use href="#i-more"/></svg></button>' + '<button class="it" data-open="' + t.i + '" data-sb="' + t.end + '" data-name="' + esc(name) + '"><span class="no">' + DEV(n + 1) + '</span><span class="grow"><span class="ti">' + esc(name) + '</span><br><span class="ds">' + esc(verseCount(t.i, t.end)) + '</span></span></button></li>'; });
  }
  else if (GROUPING[org] && GROUPING[org].groups) GROUPING[org].groups.forEach(gr => {   // the writers, under their titles (Gurus, Bhagats …)
    h += '<li class="lhead">' + esc(TT(gr)) + '</li>';
    gr.list.forEach((m, n) => { const G = GROUP[org + '.' + m.id]; if (!G.list.length) return; const parts = new Set(G.list.map(i => IT[i].p)).size;
      const ds = [m.mahala ? ST('work_part_row_mahala', {n: m.mahala}) : '', STN('work_part_row_verse_count', G.list.length), DEV(parts) + ' ' + (LANG() !== 'en' ? TT(BOOK().name) : TT(BOOK().name).toLowerCase() + (parts === 1 ? '' : 's'))].filter(Boolean).join(' · ');
      h += '<li class="rowp">' + play(G.key, Math.min(...G.list), Math.max(...G.list)) + '<button class="it" data-group="' + G.key + '"><span class="no">' + DEV(n + 1) + '</span><span class="grow"><span class="ti">' + esc(GNAME(G.key)) + '</span><br><span class="ds">' + esc(ds) + '</span></span><span class="chev">›</span></button></li>'; }); });
  else if (GROUPING[org] && GROUPING[org].at){   // numbered pages (the Angs) by the hundred; a hundred opens to its numbers, a number opens its page
    const at = GROUPING[org].at.map(id => ID[id]), nm = TT(GROUPING[org].name), open = (S.settings.atOpen || {})[W.id];
    for (let a = 1; a <= at.length; a += 100){ const b = Math.min(at.length, a + 99), on = open === a, pa = IT[at[a - 1]].p, pb = IT[at[b - 1]].p;
      const ln = GROUPING[org].line || [], ia = at[a - 1], ib = b < at.length ? at[b] - (ln[b] ? 0 : 1) : IT.length - 1;   // a hundred's verses: to the last that holds a line of its last Ang
      h += '<li class="rowp">' + play('k', ia, ib) + '<button class="it" data-hund="' + a + '"><span class="no">' + DEV(Math.ceil(a / 100)) + '</span><span class="grow"><span class="ti">' + esc(nm + ' ' + DEV(a) + '–' + DEV(b)) + '</span><br><span class="ds">' + esc(KNAME(pa) + (pb !== pa ? ' – ' + KNAME(pb) : '')) + '</span></span><span class="chev">' + (on ? '⌄' : '›') + '</span></button></li>';
      if (on) h += '<li class="angs"><div class="pick days">' + Array.from({length: b - a + 1}, (_, x) => '<button data-at="' + at[a + x - 1] + '" data-ln="' + ((GROUPING[org].line || [])[a + x - 1] || 0) + '" aria-label="' + esc(nm + ' ' + (a + x)) + '">' + DEV(a + x) + '</button>').join('') + '</div></li>'; } }
  else if (org === 'k') PARTS.forEach(p => { const tps = TOPICS.filter(t => IT[t.i].p === p.k).length;
    // its line: how many verses, in the work's own word (361 dohas, 47 shlokas), and in a story work (work.json → topicWord: the
    // Puranas, the Manas, the Sundarkand, the Valmiki Ramayan, the Mahabharat) its prasangs; a part
    // outside the numbered ones (the Gita Dhyanam) has the diya, as a plan's pages do
    const tw = W.topicWord, nsec = W.cite && W.cite.sec ? PAGES.filter(g => g.k === p.k && +String(g.s).split('.').pop() > 0).length : 0;
    const line = [verseCount(p.a, p.b, p.k), tw && tps > 1 && tps < nsec ? DEV(tps) + ' ' + (LANG() !== 'en' ? TT(tw) : (tw.en + 's').toLowerCase()) : ''].filter(Boolean).join(' · ');   // prasangs that gather dohas; where each sarga or adhyay is its own, the count says it once
    const no = p.no != null && !/^[0-9०-९]+$/.test(String(p.no)) ? '<span class="no pg"><svg><use href="#i-lamp"/></svg></span>' : '<span class="no">' + DEV(p.no != null ? p.no : p.k + 1) + '</span>';
    h += '<li class="rowp rm">' + play('k', p.a, p.b) + '<button class="lmore" data-ma="' + p.a + '" data-mb="' + p.b + '" aria-label="' + ST('work_part_row_more') + '"><svg><use href="#i-more"/></svg></button>' + '<button class="it" data-open="' + p.a + '" data-part="' + p.k + '" data-pb="' + p.b + '">' + no + '<span class="grow"><span class="ti">' + esc(KNAME(p.k)) + '</span><br><span class="ds">' + esc(line) + '</span></span></button></li>'; });
  else { const P = PLAN[org]; const dn = Object.keys(DONE(ME(), org)).length; h += '<li class="pdone" aria-label="' + ST('work_page_plan_done', {n: dn, total: P.n, unit: {hi: UNIT(org).hi, en: UNIT(org).en.toLowerCase()}}) + '"><span class="pdbar"><span style="width:' + Math.round(100 * dn / P.n) + '%"></span></span><span class="pdn">' + DEV(dn) + ' / ' + DEV(P.n) + '</span></li>';   // how much of the plan is done; a vishram's number marks it done
    // pages read before the first day and after the reading (pūrvāṅga / uttarāṅga), when the plan names them
    const page = (pg, when) => { const t = pageTitle(pg); if (pg === 'visarjan') when = ST('work_part_row_last_day'); return '<li class="rowp">' + pagePlay(pg) + '<button class="it" data-page="' + pg + '"><span class="no pg"><svg><use href="#i-lamp"/></svg></span><span class="grow"><span class="ti">' + t + '</span><br><span class="ds">' + when + '</span></span><span class="chev">›</span></button></li>'; };
    (P.before || []).forEach(pg => h += page(pg, ST('work_part_row_before')));
    for (let n = 1; n <= P.n; n++){ const [a, b] = dayRange(org, n), d = DONE(ME(), org)[n], t = firstAu(a, b) != null ? durLabel(spanSecs(a, b)) : ''; h += '<li class="rowp"><button class="lmark" data-mark="' + n + '" aria-label="' + VN(n, org) + (d ? ST('work_part_row_unmark') : ST('work_part_row_mark')) + '"></button>' + play(org, a, b) + '<button class="it" data-open="' + a + '"><span class="no' + (d ? ' done' : '') + '">' + (d ? '✓' : DEV(n)) + '</span><span class="grow"><span class="ti">' + VN(n, org) + '</span><br><span class="ds">' + rangeDesc(a, b) + '</span></span><span class="chev">›</span></button></li>'; }
    (P.after || []).forEach(pg => h += page(pg, ST('work_part_row_after'))); }
  $('#orgList').innerHTML = h;
  $$('#orgList [data-open]').forEach(b => { b.onclick = () => { if (b.dataset.held){ delete b.dataset.held; return; } openReader(org, +b.dataset.open); };
    const m = b.closest('li').querySelector('.lmore'); if (m){ const sheet = () => rowMenu(+b.dataset.open, b); holdFor(b, sheet); m.onclick = ev => { ev.stopPropagation(); sheet(); }; } });
  $$('#orgList [data-group]').forEach(b => b.onclick = () => { const G = GROUP[b.dataset.group]; openReader(G.key, G.list[0]); });
  $$('#orgList [data-hund]').forEach(b => b.onclick = () => { const a = +b.dataset.hund, o = S.settings.atOpen = S.settings.atOpen || {}; if (o[W.id] === a) delete o[W.id]; else o[W.id] = a; save(); renderHome();
    const at = $('#orgList .angs'); if (at) at.scrollIntoView({block: 'nearest'}); });
  $$('#orgList [data-at]').forEach(b => b.onclick = () => openReader('k', +b.dataset.at, true, +b.dataset.ln, true));   // an Ang opens in its part, at its first line (inside a verse that began on the page before)
  // a page that is also a work of its own (the Mānas's āratī, with its meanings and recording: vidhi.open) opens that work's reading
  $$('#orgList [data-page]').forEach(b => b.onclick = () => openPage(b.dataset.page));
  $$('#orgList [data-ppg]').forEach(b => b.onclick = ev => { ev.stopPropagation(); openPage(b.dataset.ppg, true); });
  fillPageDurs();
  $$('#orgList [data-pa]').forEach(b => b.onclick = ev => { ev.stopPropagation(); playRange(b.dataset.po, +b.dataset.pa, +b.dataset.pb); });
  // a vishram's number: tap to mark it complete, tap again to mark it not complete (as “Mark vishram complete” at its end does)
  $$('#orgList [data-mark]').forEach(b => b.onclick = ev => { ev.stopPropagation(); const n = +b.dataset.mark, d = DONE(ME(), org); if (d[n]) delete d[n]; else d[n] = Date.now(); save(); renderHome();
    toast(VN(n, org) + (d[n] ? ST('common_complete_suffix') : ST('work_part_row_unmarked_suffix'))); });
}
/* ⓘ About this work, under the title on the work's page: what the work is, so a reader
   can decide to read it. The shelf entry's introduction (library/index.json "intro": {hi: [paragraphs], en: [paragraphs]},
   written from the work's sources) comes first, else its one line ("desc"). On the work's page, the facts the library holds
   follow: language, length, listening time and reciter, the edition (from the library, the edition the shelf entry holds); from the
   library, the name and › open the work. */
function workNode(id){ let r = null; (function walk(n){ (n || []).forEach(c => { if (c.work === id) r = c; else walk(c.children); }); })(LIB); return r || {}; }
function aboutWork(id){
  id = id || (W && W.id); if (!id) return; const nd = workNode(id), here = !!W && W.id === id && CURVIEW !== 'library';
  const intro = nd.intro ? [].concat(TT(nd.intro) || []) : nd.desc ? [TT(nd.desc)] : [];
  const by = here ? [TT(W.by), TT(W.from)] : [TT(nd.by)];
  let facts = '';
  const row = (k, v) => v ? '<dt>' + k + '</dt><dd>' + esc(v) + '</dd>' : '';
  if (!here && nd.edition) facts = '<dl>' + row(ST('about_edition'), TT(nd.edition)) + '</dl>';   // from the library: what the shelf entry holds
  if (here){
    const n = BYPART() ? 0 : IT.length, len = n ? DEV(n) + ST('common_verse_suffix') : '';
    const au = SRC.au && firstAu(0, IT.length - 1) != null ? durLabel(spanSecs(0, IT.length - 1)) + ' · ' + TT(SRC.au.meta.title) : '';
    facts = '<dl>' + row(ST('about_language'), LANGS[W.lang] ? TT(LANGS[W.lang].name) : '') + row(ST('about_length'), len) + row(ST('common_recording'), au) + row(ST('about_edition'), TT(W.edition)) + '</dl>';
  }
  // the name, its line and the actions stay on top while only the text scrolls (the owner, option F): the name and › open the
  // work (from the library), the share icon shares it; both icons in the soft circle of a part row's ▶; its line never wraps
  const name = esc(TT(nd.title || (W && W.title))), line = by.filter(Boolean).join(' · ');
  openSheet('<div class="about"><div class="shead abhead"><div class="abrow">' + (here ? '<h2>' + name + '</h2>' : '<h2><button class="abname" id="abName">' + name + '</button></h2>') +
      '<button class="abic" id="abShare" aria-label="' + ST('common_share') + '"><svg><use href="#i-share"/></svg></button>' +
      (here ? '' : '<button class="abic" id="abOpen" aria-label="' + ST('common_open') + '"><svg><use href="#i-fwd"/></svg></button>') + '</div>' +
      (line ? '<p class="muted small abline">' + esc(line) + '</p>' : '') + '</div>'
    + intro.map(p => '<p>' + esc(p) + '</p>').join('') + facts + '</div>');
  const open = () => { closeSheet(); openWork(id); };
  if ($('#abOpen')) $('#abOpen').onclick = open; if ($('#abName')) $('#abName').onclick = open;
  $('#abShare').onclick = () => shareWork(id);
}
$('#hAbout').onclick = () => aboutWork();
$('#hLib').onclick = () => { if (history.state && history.state.d > 0) back(); else { libPath = []; show('library'); } };   // ‹ on a work is Back, as on every page (the owner): to the shelf, search or bookmark it was opened from; on the page the app was opened on, to the library
$('#hMenu').onclick = mainMenu;

/* ---------------- search ---------------- */
let IDX = null;
const normD = s => (s || '').normalize('NFC').replace(/[ँं़‌‍ऽ]/g, '').replace(/\s+/g, ' ');
const normL = s => (s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/r̥/g, 'r');
// Search forgives spelling: both the text and what is typed are folded to a sound key, so letters people use for one
// another count as one. Devanagari (and Gurmukhi, read as Devanagari): ि/ी, ु/ू, ब/व, श/ष/स, ण/न, ृ/रि, ै/अइ, ौ/अउ, a nasal
// before a consonant, ँ ं ़ ् and Vedic accents. Roman: long vowels, aspiration (bh = b), sh/s, ch/c, v/w/b, f/p, z/j, a nasal
// before a consonant, a word's final a. Both: a word's final u (Tulsīdās's तनु धनु धामु, काजु for तन धन धाम, काज). Then a verse is found by the words typed, with spaces ignored and about one letter in six
// allowed to differ, anywhere in it; or, failing that, by most of the words typed, in any order.
// In Gurbani (a work in Punjabi) a word's last sihari or aunkar is grammar, not sound (ਹਰਿ ਨਾਮੁ, said and typed ਹਰ ਨਾਮ),
// so both are folded away there, as the aunkar is everywhere; and in Roman letters e and o are typed for its i and u
// (waheguru for ਵਾਹਿਗੁਰੂ, raho for ਰਹੁ), so they are one there. Everywhere: ੴ is found as ik onkar, ek onkar, ikoankar
// (ਇਕ ਓਅੰਕਾਰ), and जय as जै (jai, jay, jaya), as it is sung
let FOLDPA = false;
const GUR = s => s.replace(/[਀-੿]/g, c => c === 'ੰ' ? 'ं' : c === 'ੱ' ? '' : c === 'ੵ' ? '्य' : String.fromCharCode(c.charCodeAt(0) - 0x100));
const fD = s => GUR((s || '').normalize('NFC')).replace(/इक\s*ओअं?कार(?![ािीुूेैोौ])/g, 'ॴ').normalize('NFD').replace(/[ङञणनम]्(?=[क-ह])/g, '').replace(/[॑-॔᳐-᳿꣠-ꣿँं़‌‍ऽ्]/g, '')
  .replace(/[ीूईऊवशषणृऋैौऐऔॉळ]/g, c => ({'ी': 'ि', 'ू': 'ु', 'ई': 'इ', 'ऊ': 'उ', 'व': 'ब', 'श': 'स', 'ष': 'स', 'ण': 'न', 'ृ': 'रि', 'ऋ': 'रि', 'ै': 'इ', 'ौ': 'उ', 'ऐ': 'अइ', 'औ': 'अउ', 'ॉ': 'ो', 'ळ': 'ल'})[c])
  .replace(/[^ऀ-ॿ]+/g, ' ').replace(/[।॥०-९]/g, ' ').trim().split(/\s+/).filter(Boolean).map(w => w.length > 2 ? w.replace(FOLDPA ? /[ुि]$/ : /ु$/, '') : w).map(w => w === 'जइ' ? 'जय' : w);
const fL = s => normL((s || '').normalize('NFD').replace(/m[̇̐]/g, 'n')).replace(/[^a-z]+/g, ' ').replace(/\b[ie]kk?\s?[ou]a?[nm]?\s?kaa?r\b/g, 'ikoankar')
  .replace(/[eo]/g, c => FOLDPA ? (c === 'e' ? 'i' : 'u') : c)
  .replace(/(aa|ee|ii|oo|uu)/g, m => ({aa: 'a', ee: 'i', ii: 'i', oo: 'u', uu: 'u'})[m]).replace(/([bcdgjkptsr])h/g, '$1').replace(/[vw]/g, 'b').replace(/f/g, 'p').replace(/z/g, 'j').replace(/q/g, 'k')
  .replace(/ri/g, 'r').replace(/[nm](?=[bcdgjklpqrstxyz])/g, '').trim().split(/\s+/).filter(Boolean).map(w => w.length > 2 ? w.replace(FOLDPA ? /[aui]$/ : /[au]$/, '') : w).map(w => w === 'jai' ? 'jay' : w);
// Gurbani typed in Roman letters is spelt every which way in its vowels (rho, rahu, raho for ਰਹੁ; mere, meria for ਮੇਰਿਆ):
// its consonants alone, doubles made single, are what a reader types the same (mnmrtsdrh for ਏ ਮਨ ਮੇਰਿਆ ਤੂ ਸਦਾ ਰਹੁ)
const skel = ws => ws.map(w => w.replace(/[aeiou]/g, '')).join('').replace(/(.)\1+/g, '$1');
let ROW0 = new Int32Array(256), ROW1 = new Int32Array(256);
// the fewest letters to change, add or drop for p to appear somewhere in t (more than k: k + 1)
function near(p, t, k){
  if (t.includes(p)) return 0; if (!k) return 1;
  const n = t.length; if (ROW0.length <= n){ ROW0 = new Int32Array(n + 1); ROW1 = new Int32Array(n + 1); }
  let prev = ROW0, cur = ROW1; prev.fill(0, 0, n + 1);
  for (let i = 1; i <= p.length; i++){
    const c = p.charCodeAt(i - 1); cur[0] = i; let lo = i;
    for (let j = 1; j <= n; j++){ let v = prev[j - 1] + (c === t.charCodeAt(j - 1) ? 0 : 1); if (prev[j] + 1 < v) v = prev[j] + 1; if (cur[j - 1] + 1 < v) v = cur[j - 1] + 1; cur[j] = v; if (v < lo) lo = v; }
    if (lo > k) return k + 1; const x = prev; prev = cur; cur = x;
  }
  let m = k + 1; for (let j = 0; j <= n; j++) if (prev[j] < m) m = prev[j]; return m;
}
const ed1 = (a, b) => { if (Math.abs(a.length - b.length) > 1) return false; let i = 0; while (i < a.length && a[i] === b[i]) i++; return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i); };
// how many of the words typed a text's words hold: whole (1), as the start of a word (0.9), one letter apart (0.8) or inside
// a joined word (0.7: दीन दयाल in दीनदयाल)
const wordsIn = (qs, ws) => qs.reduce((n, q) => n + (ws.includes(q) ? 1 : q.length >= 3 && ws.some(w => w.startsWith(q)) ? .9 : q.length >= 4 && ws.some(w => ed1(q, w)) ? .8 : q.length >= 3 && ws.some(w => w.includes(q)) ? .7 : 0), 0);
// the words typed whole or begun, every one, in any order (a work's text, folded)
const allIn = (qs, ws) => qs.every(q => ws.includes(q) || (q.length >= 3 && ws.some(w => w.startsWith(q))));
// what was typed, as it stands, at the start of a word: 2 ending a word too (whole words), 1 inside the last (begun), 0 not
// (a match across two words, hanu in kahan te, is chance)
// (nw: over no more words than were typed, for a spelling with its short vowels left out, where short words run together)
function aligned(vw, vt, qj, nw){ const st = new Set(), en = new Set(); let n = 0; vw.forEach(w => { st.add(n); n += w.length; en.add(n); });
  let best = 0; for (let p = vt.indexOf(qj); p >= 0; p = vt.indexOf(qj, p + 1)) if (st.has(p)){
    if (nw){ let c = 0; for (let j = p; j < p + qj.length; j++) if (st.has(j)) c++; if (c > nw) continue; }
    if (en.has(p + qj.length)) return 2; best = 1; } return best; }
// English meanings: the words that carry it (not the, is, of) and a plural as its singular (ghosts finds ghost)
const ESTOP = new Set('a an the is are was were be been am of to in on at by for from with and or but not as it its this that these those he she they his her their them him who whom which what so do does did'.split(' '));
const estem = w => w.replace(/'s$/, '').replace(/ies$/, 'y').replace(/([^s])s$/, '$1');
const idxKey = () => W.id + MK().map(k => (SRC[k] || {}).id).join('|');
// First-letter search, as Gurbani is often looked up: the first letter of each word of a line, typed together (ਸਨਕਪ, or snkp,
// for ਸਤਿ ਨਾਮੁ ਕਰਤਾ ਪੁਰਖੁ). A word's first letter is folded as search folds letters (ब/व, स/श/ष, न/ण), and the vowel
// carriers by their family: ੳ (ਉ ਊ ਓ), ਅ (ਆ ਐ ਔ), ੲ (ਇ ਈ ਏ).
const FLD = {'ॲ': 'इ', 'ॳ': 'उ', 'आ': 'अ', 'ऐ': 'अ', 'औ': 'अ', 'अइ': 'अ', 'अउ': 'अ', 'ई': 'इ', 'ए': 'इ', 'ऊ': 'उ', 'ओ': 'उ'};
const firstD = w => { const c = w[0]; return FLD[w.slice(0, 2)] || FLD[c] || c; };
const flLine = l => fD(l).filter(w => w !== 'ॴ').map(firstD).join('');   // ੴ is a sign, not a word typed by its letter
// the same letters in Roman, as they are typed (ਸ s, ਵ w or v, ਫ f or p, ਅ a, ੲ i or e, ੳ u or o), folded as search folds them
const LATF = {'क': 'k', 'ख': 'k', 'ग': 'g', 'घ': 'g', 'ङ': 'n', 'च': 'c', 'छ': 'c', 'ज': 'j', 'झ': 'j', 'ञ': 'n', 'ट': 't', 'ठ': 't', 'ड': 'd', 'ढ': 'd', 'न': 'n',
  'त': 't', 'थ': 't', 'द': 'd', 'ध': 'd', 'प': 'p', 'फ': 'p', 'ब': 'b', 'भ': 'b', 'म': 'm', 'य': 'y', 'र': 'r', 'ल': 'l', 'स': 's', 'ह': 'h', 'अ': 'a', 'इ': 'i', 'उ': 'u', 'ॴ': ''};
const flLat = fd => [...fd].map(c => LATF[c] != null ? LATF[c] : c).join('');
// one search scope per meaning language (h, e, and the code of any other: pa); Latin script is searched as Latin
// cut: only these lines of the verse, [from, to) (pageCut), where the meaning is given line by line
const meanText = (k, id, cut) => { const s = SRC[k], m = s && s.m[id], p = cut && m && s.p && s.p[id]; return !m ? '' : Array.isArray(p) ? p.slice(cut[0], cut[1]).filter(Boolean).join(' ') : m[0]; };
const idxMean = (r, it, cut) => { r.h = fD(meanText('hi', it.id, cut)).join(' '); r.e = normL(meanText('en', it.id, cut));
  MK().forEach(k => { if (k !== 'hi' && k !== 'en') r[k] = fD(meanText(k, it.id, cut)).join(' '); }); return r; };
const idxOf = (it, cut) => { const c = l => cut ? (l || []).slice(cut[0], cut[1]) : l || [], V = c(it.v), L = c(it.t), vw = fD(V.join(' ')), tw = fL(L.join(' ')), r = {vw, v: vw.join(''), tw, t: tw.join(''), ts: tw.map(w => w.replace(FOLDPA ? /[aiu]/g : /a/g, '')), sk: skel(tw), skl: L.map(l => skel(fL(l))), fd: V.map(flLine)}; r.fl = r.fd.map(flLat); return idxMean(r, it, cut); };
function buildIdx(){ FOLDPA = W.lang === 'pa'; IDX = IT.map(it => idxOf(it)); IDX.w = idxKey(); }
const scopes = new Set(['v', 'h', 'e', 'n', 'pa']);
$$('#scope .chip').forEach(c => c.onclick = () => { const s = c.dataset.scope; if (scopes.has(s)) scopes.delete(s); else scopes.add(s); c.classList.toggle('on'); runSearch(); });
let sT; $('#q').addEventListener('input', () => { clearTimeout(sT); sT = setTimeout(runSearch, 250); });
// a verse found by its sound (ਹਰ ਹਰ ਨਾਮ for ਹਰਿ ਹਰਿ ਨਾਮੁ): its lines from the one holding most of the words typed
// the line it is found at (a result opens there: the owner, a long shabad is hard to search by eye): the line typed as it
// is, else, in Roman letters, the line (with the next) whose consonants hold it, else the line holding most of its words
function bestLine(i, q, latin){ const qs = latin ? fL(q) : fD(q), v = IT[i].v, t = IT[i].t || [], nq = latin ? '' : normD(q), [A, B] = pageCut(i) || [0, v.length];   // within the page searched
  if (nq){ const n = v.findIndex((l, n) => n >= A && n < B && normD(l).includes(nq)); if (n >= 0) return n; }
  if (latin){ const qk = skel(qs), sl = IDX[i].skl, kk = Math.floor(qk.length / 5); if (qk.length >= 5) for (let n = A; n < sl.length && n < B; n++) if (near(qk, sl[n] + (n + 1 < B && sl[n + 1] || ''), kk) <= kk && near(qk.slice(0, 4), sl[n], 0) === 0) return n; }
  let best = A, bs = -1; v.forEach((l, n) => { if (n < A || n >= B) return; const sc = wordsIn(qs, latin ? fL(t[n] || '') : fD(l)); if (sc > bs){ bs = sc; best = n; } }); return best; }
function bestLines(i, q, latin){ return IT[i].v.slice(bestLine(i, q, latin)).join(' । '); }
// the line of a meaning given line by line that holds what was typed (else 0: the verse's first line)
function meanLine(i, kind, q){ const m = kind && mean(kind, i), nq = /[a-zA-Z]/.test(q) ? normL(q) : normD(q); const [A, B] = pageCut(i) || [0, Infinity]; if (!m || !Array.isArray(m.p)) return A;
  const n = m.p.findIndex((x, n) => n >= A && n < B && (/[a-zA-Z]/.test(q) ? normL(x || '') : normD(x || '')).includes(nq)); return n > A ? n : A; }
// a result's preview, from the line found, with every word that answers what was typed in saffron (the owner: to find at a
// glance the words typed): a word typed whole or begun, a letter off, its short vowels spelt otherwise, or words typed apart
// that the text joins (pavan tanay, पवनतनय); typed in Roman letters, the verse's word whose Roman is so (by the verse's own
// Roman, word for word, line by line); in English meanings, the words that carry the meaning (ghosts, ghost); and with first
// letters, the words they begin
const isWord = t => fD(t).some(w => !/^[०-९]+$/.test(w));   // a verse number (॥੧॥) is not a word of its Roman
const WTOK = /([^\s।॥|,.;:!?"“”‘’()\-–—]+)/;
// (stricter than finding: a word begun only as the last word typed, a letter off only in five letters or more, so that a
// preview lights the words typed and not their neighbours: man mere lights ਮਨ ਮੇਰੇ, not ਮਨਮੁਖ or ਮਰਿ)
function wordHit(key, qs){ if (!key) return false; const SV = /[िुaiu]/g, k0 = key.replace(SV, ''), qj = qs.join(''), last = qs[qs.length - 1];
  return qs.some(q => key === q || (q === last && q.length >= 3 && key.startsWith(q)) || (q.length >= 5 && ed1(q, key)) || ((q.replace(SV, '').length >= 3 || (q.length >= 2 && q === q.replace(SV, ''))) && key.length >= 3 && k0 === q.replace(SV, ''))   /* rho for ਰਹੁ */)
    || (qs.length > 1 && key.length >= qj.length - 1 && (key.startsWith(qj) || k0.startsWith(qj.replace(SV, ''))))
    || (key.length >= 3 && qs.some(q => q.length > key.length && q.startsWith(key))); }
function snip(text, q, latin, cx){ cx = cx || {}; const src = text; const low = latin ? normL(src) : normD(src); const nq = latin ? normL(q) : normD(q); let p = low.indexOf(nq), a = 0, b = Math.min(src.length, 160);
  if (p >= 0){ a = p < 100 ? 0 : Math.max(0, p - 60); b = Math.min(src.length, Math.max(160, p + nq.length + 80)); if (a > 0){ const sp = src.indexOf(' ', a); if (sp > -1 && sp < p) a = sp + 1; } }
  const qLat = /[a-zA-Z]/.test(q), toks = src.split(WTOK);   // odd places are words
  // what each word is compared by: its folded self, or (a verse, typed in Roman) the Roman of the verse's word at that place
  let keys;
  if (latin){ const ew = normL(q).split(/[^a-z']+/).filter(w => w && !ESTOP.has(w)).map(estem); keys = toks.map((t, n) => n % 2 && ew.some(w => { const k = estem(normL(t)); return k === w || (w.length >= 3 && k.startsWith(w)); })); }
  else if (cx.fl){ keys = toks.map(() => false); const ws = []; toks.forEach((t, n) => { if (n % 2){ const f = fD(t).filter(w => w !== 'ॴ'); if (f.length) ws.push([n, cx.lat ? flLat(firstD(f[0])) : firstD(f[0])]); } });
    const fs = ws.map(w => w[1]).join(''), at = fs.indexOf(cx.fl); if (at >= 0) for (let j = at; j < at + cx.fl.length && j < ws.length; j++) keys[ws[j][0]] = true; }
  else if (qLat && cx.i != null){ const it = IT[cx.i], rom = []; it.v.slice(cx.ln || 0).forEach((l, n) => { const vw = l.split(WTOK).filter((t, j) => j % 2 && isWord(t)), tw = fL((it.t || [])[(cx.ln || 0) + n] || '');   // its Roman, folded word by word (ik oankar one word, as ੴ)
      vw.forEach((t, j) => rom.push(vw.length === tw.length ? tw[j] : null)); });
    const qs = fL(q); let w = 0; keys = toks.map((t, n) => n % 2 && isWord(t) ? wordHit(rom[w++], qs) : false); }
  else { const qs = fD(q); keys = toks.map((t, n) => n % 2 && wordHit(fD(t)[0], qs)); }
  // a meaning's preview shows the words found (the owner: it began at the meaning's start, the words typed further on): where
  // most of the different words lit stand within a preview's length, the first such place; where no word is lit (what was typed
  // is only the beginning or the inside of a longer word), that word is lit
  if (cx.mean){ const w0 = latin ? normL(q).split(/[^a-z0-9']+/).filter(Boolean)[0] : fD(q)[0], sound = t => latin ? normL(t) : fD(t).join('');
    if (w0 && !keys.some(Boolean)){ const at = f => toks.findIndex((t, n) => n % 2 && f(sound(t))), n0 = at(t => t.startsWith(w0)), n1 = n0 >= 0 ? n0 : at(t => t.includes(w0)); if (n1 >= 0) keys[n1] = true; }
    let o = 0, best = 0; const L = []; toks.forEach((t, n) => { if (keys[n]) L.push([o, sound(t)]); o += t.length; });
    L.forEach(([s], j) => { const c = new Set(L.slice(j).filter(x => x[0] < s + 100).map(x => x[1])).size; if (c > best){ best = c; p = s; } });
    if (best){ a = p < 60 ? 0 : src.indexOf(' ', p - 40) + 1; if (a > p) a = p; b = Math.min(src.length, a + 160); } }
  // the words in view, each marked or not; the cut falls between words
  let out = '', pos = 0; toks.forEach((t, n) => { const e = pos + t.length, from = Math.max(a, pos), to = Math.min(b, e); pos = e; if (to <= from) return;
    const part = esc(t.slice(from - (e - t.length), to - (e - t.length))); out += keys[n] ? '<mark>' + part + '</mark>' : part; });
  return (a > 0 ? '…' : '') + out + (b < src.length ? '…' : ''); }
// A number typed into a work's search finds by number. In a work counted by dohas (the Manas, its kands), the doha is the main
// counter and the chaupais count again under each: "45" (or "दोहा ४५") finds Doha 45 in each part, "45.3" (or "45 3") Chaupai 3
// under Doha 45. In a work without dohas (a stotra, an Upanishad), a number finds the verse of that number.
// A number typed in a work's search finds the verses cited so (CIT): "45" Doha 45 of each kand (and 45क, 45ख), "45.3"
// the verse cited 45.3 (a chaupai before a chhand of the same number), "2.1.1" the Katha's mantra, "दोहा ४५" or "chhand 10.1"
// with the type's name; a number that only begins citations ("2.1" in the Katha) opens the first verse under it in each part
const CKEY = s => String(s).replace(/[०-९]/g, c => '०१२३४५६७८९'.indexOf(c)).replace(/[੦-੯]/g, c => '੦੧੨੩੪੫੬੭੮੯'.indexOf(c)).toLowerCase().replace(/[\s()]/g, '');
function numQuery(q){
  const d = CKEY(q.trim().replace(/\s*[\/:,]\s*|\s+(?=\d)/g, m => /\d/.test(m) ? m : '.')), m = /^([^\d.]*?)\.?(\d{1,4}(?:\.\d{1,3}){0,3})([^\d.]{0,2})$/.exec(d);
  if (!m) return null; const word = m[1].replace(/\.+$/, '');
  const f = x => fold(GUR(String(x || '').normalize('NFC')).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()).replace(/\s/g, '');
  const w = f(word), is = nm => (nm || []).some(x => x && (f(x) === w || f(x) === w.replace(/e$/, 'a')));
  let ty = null; const C = W.cite || {};
  if (word){ ty = Object.keys(TYPEN).filter(k => is(TYPEN[k]) || is(VSHORT[k]) || (C.word && C.word[k] && is([C.word[k].hi, C.word[k].en, C.word[k].pa])));
    // the section's own name ("दोहा ४५", "Sarga 15"): as the bare number, in the numbered sections
    if (C.sec && is([C.sec.hi, C.sec.en, C.sec.pa]) && !ty.length && !m[2].includes('.')) return {c: m[2] + m[3], base: m[2], ty: Object.keys(C.types || {}), word: false};
    if (C.sec && is([C.sec.hi, C.sec.en, C.sec.pa])) ty = ty.concat(Object.keys(C.types || {}));
    if (!ty.length) return null; }
  else if (C.sec && !m[2].includes('.')) ty = Object.keys(C.types || {});   // a bare number in a work counted by dohā is the dohā
  return {c: m[2] + m[3], base: m[2], ty, word: !!word};
}
function numHits(Q, hits){
  const v = i => (IT[i].v || []).map(l => l.trim()).join(' '), add = i => hits.push([hits.length, i, ST('search_work_verse'), v(i), false]); let pl = null;   // pl: a page's number: the line its first verse is opened at
  const all = IT.map((it, i) => i).filter(i => vNum(CIT(IT[i]))), K = {}; all.forEach(i => { K[i] = CKEY(CIT(IT[i])); });
  const find = ty => { const ok = i => !ty || ty.includes(IT[i].y);
    // the number itself, and where only digits were typed its lettered forms too (3 → 3क, 3ख); 13a → 13अ
    let got = all.filter(i => ok(i) && (K[i] === Q.c || (Q.c === Q.base && K[i].startsWith(Q.base) && /^[^\d.]/.test(K[i].slice(Q.base.length)))));
    if (!got.length) got = all.filter(i => ok(i) && K[i].startsWith(Q.base) && /^[^\d.]/.test(K[i].slice(Q.base.length)));
    if (!got.length){ const seen = new Set(); got = all.filter(i => ok(i) && K[i].startsWith(Q.c + '.') && !seen.has(IT[i].p) && seen.add(IT[i].p)); }   // 2.1 → the first of 2.1.x
    return got; };
  // a bare number in a work counted by dohā: the dohā of that number in each part (not an opening soratha of the same number)
  const bare = !Q.word && Q.ty, inSec = bare ? all.filter(i => isNum(IT[i].s)) : null;
  let got = bare ? find(Q.ty).filter(i => inSec.includes(i)) : find(Q.ty);
  // a lettered number typed bare is that citation whatever the verse's type (the Mānas's śloka 122ग beside dohās 122क, 122ख)
  if (bare && Q.c !== Q.base){ const ex = all.filter(i => K[i] === Q.c); if (ex.length) got = ex; }
  const atV = GROUPINGS.find(v => v.at && W.cite && W.cite.sec && TT(v.name) === TT(W.cite.sec));
  if (bare && atV && !Q.base.includes('.') && Q.c === Q.base && +Q.base >= 1 && +Q.base <= atV.at.length){
    const first = ID[atV.at[+Q.base - 1]]; pl = (atV.line || [])[+Q.base - 1] || 0; got = [first].concat(IT.map((x, i) => i).filter(i => i !== first && SNUM(IT[i].s) === Q.base)); }
  // a work counted by sections with no verse cited alone (the Valmiki: Sarga 15): a bare number opens that section in each part
  if (!got.length && bare && !Q.ty.length){ const seen = new Set(); got = inSec.filter(i => SNUM(IT[i].s) === Q.base && !seen.has(IT[i].p) && seen.add(IT[i].p)); }
  if (!got.length && bare) got = find(null);
  got.forEach(add); if (pl != null && hits.length){ hits.page = true; hits[0].ln = pl; }
}
function runSearch(){
  if (SCOPE === 'lib'){ const q = $('#q').value; if (q.trim()) libSearch(q); else openSearch('lib', true); return; }
  if (!wReady){ WREADY.then(runSearch); return; }   // searching a work needs its meanings
  const q = $('#q').value.trim(), box = $('#sRes'), num = numQuery(q);
  if (q.length < 2 && !num && !/ੴ/.test(q)){ box.innerHTML = '<div class="empty">' + ST('search_work_too_short') + '</div>'; return; }
  if (!IDX || IDX.w !== idxKey()) buildIdx();
  if (BYPART() && PARTS.some(P => !partReady(P.k))) searchParts(); const loading = SLOADING;   // the meanings of the parts not in yet
  const latin = /[a-zA-Z]/.test(q), nq = latin ? normL(q) : normD(q);
  const qs = latin ? fL(q) : fD(q), qj = qs.join(''), k = Math.floor(qj.length / 6), need = qs.length >= 3 ? qs.length - Math.max(1, Math.floor(qs.length / 3)) : qs.length;   // most words: all of two, all but one of three to five, then two in three
  const qsk = latin ? skel(qs) : '', ksk = Math.floor(qsk.length / 5);   // five consonants or more: fewer match lines by chance
  // letters typed as first letters (abmmsmp, no vowels) are not a word spelt loosely: no consonant match for them (it found
  // dozens of lines by chance and pushed the line out)
  const flq0 = !num && scopes.has('v') ? flQuery(q, latin) : '';
  // English: the words that carry the meaning, as singulars; all of them, or most where three or more were typed
  const ewAll = latin ? nq.split(/[^a-z']+/).filter(Boolean) : [], ew0 = ewAll.filter(w => !ESTOP.has(w)), ew = (ew0.length ? ew0 : ewAll).map(estem), eNeed = ew.length >= 3 ? ew.length - Math.max(1, Math.floor(ew.length / 3)) : ew.length;
  const eStart = new RegExp('(^|[^a-z0-9])' + nq.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const eHas = (t, n) => ew.filter(w => t.includes(w)).length >= n;
  const meanK = MK().filter(k => k !== 'hi' && k !== 'en' && scopes.has(k)), hits = [];
  // a meaning holding what was typed: as it stands from the start of a word (how 0), every word (1), most of them (2), or
  // only inside another word (3: मन in कामना, art in earth)
  const mean = (x, how) => { const qm = qs.join(' '); if (!latin){ const ok = t => how === 0 ? (' ' + t).includes(' ' + qm) : how === 3 ? t.includes(qm) : how === 1 ? allIn(qs, t.split(' ')) : wordsIn(qs, t.split(' ')) >= need;
      if (scopes.has('h') && x.h && ok(x.h)) return ['h', ST('common_hindi_meaning'), meanText('hi', IT[x.i].id, pageCut(x.i)), false];
      for (const m of meanK) if (x[m] && ok(x[m])) return [m, LBM(m), meanText(m, IT[x.i].id, pageCut(x.i)), false]; }
    else if (scopes.has('e') && x.e && (how === 0 ? eStart.test(x.e) : how === 3 ? x.e.includes(nq) : how === 1 ? eHas(x.e, ew.length) : ew.length >= 3 && eHas(x.e, eNeed))) return ['e', ST('common_english_meaning'), meanText('en', IT[x.i].id, pageCut(x.i)), true];
    return null; };
  FOLDPA = W.lang === 'pa';
  // What was typed comes first, in this order: the verse holding it as it stands, whole words before a word begun (0–0.2);
  // a meaning holding it (1); in Roman letters a line holding its consonants (1.5); a verse holding every word, in any order
  // (2); a meaning holding every word (2.5). A spelling a letter or two away, a match across two words or most of the words
  // are near spellings (4 and on):
  // they follow, folded into one row (h.t false), and show plainly only when nothing holds what was typed. The owner:
  // “waheguru” found 148 verses, chance ones first
  const add = (r, i, lab, text, lat, t) => { const h = [r, i, lab, text, lat]; h.t = t; hits.push(h); };
  if (num){ numHits(num, hits); hits.forEach(h => h.t = true); }   // a number: the doha of that number (or a chaupai under it), not the digits in the text
  else if (qj) for (let i = 0; i < IT.length; i++){
    const cut = pageCut(i), x = cut ? idxOf(IT[i], cut) : IDX[i]; x.i = i; const vt = latin ? x.t : x.v, vw = latin ? x.tw : x.vw, V = scopes.has('v') && vt;
    const d = V ? near(qj, vt, k) : k + 1, al = d === 0 ? aligned(vw, vt, qj) : 0, sc = V && qs.length > 1 ? wordsIn(qs, vw) : 1;
    // the short vowels spellings drop or add are what was typed too, with them left out of both: in Roman letters the a a
    // compound keeps between its words (pavanatanaya for pavan tanay); in Devanagari and Gurmukhi a short i or u inside a word
    // (ਵਾਹਗੁਰੂ and ਵਾਹਿਗੁਰੂ, ਸਤਗੁਰ and ਸਤਿਗੁਰ, सुमिर and सुमिरि), and in Gurbani's Roman letters its i and u as well. In Roman
    // letters this is so however far the spelling typed is (the owner: “kr kirpa” is ਕਰਿ ਕਿਰਪਾ, and came after ਕੂੜੇ … ਕਾਰ)
    const SV = latin ? (FOLDPA ? /[aiu]/g : /a/g) : /[िु]/g, aw = !al && d > 0 && d <= k ? (latin ? x.ts : vw.map(w => w.replace(SV, ''))) : null, al2 = aw ? aligned(aw, aw.join(''), qs.map(w => w.replace(SV, '')).join(''), qs.length) === 2 : false;   // whole words only: ਵਾਹੁ ਵਾਹੁ ਗੁਰਮੁਖ is not ਵਾਹਿਗੁਰੂ
    // typed in Roman letters, word for word: each word typed the verse's word, or written without its vowels (kr for kari),
    // or a letter from it with them left out (kirpa for kirapa); not two words whose consonants only happen to agree
    const wq = latin && !al && !al2 && V && qs.length <= 8 ? qs.map(q => [q, q.replace(SV, '')]) : null;
    const al3 = wq ? x.tw.some((_, j) => wq.every(([q, q0], m) => { const w = x.tw[j + m], w0 = x.ts[j + m]; return w != null && (w === q || (w0 === q0 && (q === q0 || ed1(q, w)))); })) : false;
    if (al || al2 || al3){ add((al === 2 ? 0 : al ? .2 : .3) - sc / 1000, i, ST('search_work_verse'), IT[i].v.join(' । '), false, true); continue; }
    let m = mean(x, 0); if (m){ add(m[0] === 'e' && !new RegExp('\\b' + nq.replace(/[^a-z0-9 ]/g, '') + '\\b').test(x.e) ? 1.1 : 1, i, m[1], m[2], m[3], true); continue; }
    // in Roman letters, a line whose consonants are what was typed, the vowels spelt any way (the owner: “Ae Man mere tu sada
    // rho”): what was typed, after a meaning holding it, before words scattered over the verse
    if (latin && qsk.length >= 5 && !flq0 && V && x.sk){ const d2 = near(qsk, x.sk, ksk); if (d2 <= ksk){ add(1.5 + d2 / 10, i, ST('search_work_verse'), IT[i].v.join(' । '), false, true); continue; } }
    if (V && qs.length > 1 && allIn(qs, vw)){ add(2 - sc / 1000, i, ST('search_work_verse'), IT[i].v.join(' । '), false, true); continue; }
    if (qs.length > 1 || (latin && ew.length > 1)){ m = mean(x, 1); if (m){ add(2.5, i, m[1], m[2], m[3], true); continue; } }
    // near spellings: a near match that holds few of the words typed is chance; the closer and the more words, the higher
    if (V && d <= k && (qs.length < 2 || sc >= qs.length / 2)){ add(4 + d - sc / 100, i, ST('search_work_verse'), IT[i].v.join(' । '), false, false); continue; }
    const sw = qs.length >= 2 && scopes.has('v') && vw.length ? wordsIn(qs, vw) : 0; if (sw && sw >= need - .25){ add(4 + k + 3 - sw / 100, i, ST('search_work_verse'), IT[i].v.join(' । '), false, false); continue; }
    m = (qs.length >= 2 || ew.length >= 3) && mean(x, 2); if (m){ add(4 + k + 4, i, m[1], m[2], m[3], false); continue; }
    m = mean(x, 3); if (m) add(4 + k + 5, i, m[1], m[2], m[3], false);
  }
  // first letters (one word of three or more letters, or letters with spaces between, without vowel signs): a line beginning
  // with them comes first in Gurbani, where they are the usual way to look a line up, and elsewhere after the verses holding
  // what was typed as it is; a line holding them further in, after the meanings that hold it
  // six letters or more may be one letter off (ਸਤਿਗੁਰੂ typed sg, a word missed): a line beginning so, after the exact ones; a verse
  // already found another way is found here instead when this puts it higher. First letters are typed on purpose: never near
  const flq = flq0, fk = flq.length >= 6 ? 1 : 0;
  if (flq){ const seen = new Map(hits.map((h, n) => [h[1], n])); for (let i = 0; i < IT.length; i++){ const cut = pageCut(i), ls = (l => cut ? l.slice(cut[0], cut[1]) : l)(latin ? IDX[i].fl : IDX[i].fd); let at = -1, k0 = -1;
    for (let n = 0; n < ls.length; n++){ const p = ls[n].indexOf(flq); if (p === 0){ at = n; k0 = 0; break; } if (p > 0 && at < 0) at = n; }
    if (at < 0 && fk) for (let n = 0; n < ls.length; n++){ const t = ls[n] + (ls[n + 1] || ''); if (t[0] === flq[0] && near(flq, t.slice(0, flq.length + fk), fk) <= fk){ at = n; k0 = 1; break; } }
    if (at < 0) continue; if (cut) at += cut[0];
    const r = k0 === 0 ? (FOLDPA && flq.length >= 4 ? -2 : .5) : k0 === 1 ? (FOLDPA ? -1 : .7) : 1.5, h = [r, i, ST('search_work_first_letter'), IT[i].v.slice(at, at + 2).join(' । '), false, at]; h.t = true;
    if (!seen.has(i)) hits.push(h); else if (hits[seen.get(i)][0] > r) hits[seen.get(i)] = h; } }
  const kept = hits.filter(h => inSearch(h[1])); kept.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const MKIND = {[ST('common_hindi_meaning')]: 'hi', [ST('common_english_meaning')]: 'en'}; MK().forEach(m => { if (m !== 'hi' && m !== 'en') MKIND[LBM(m)] = m; });
  // every verse shown from the line found, in whatever script it was typed (the owner: a long shabad is hard to search by eye)
  const row = r => r[1] === ST('search_work_verse') ? ((ln => [r[0], r[1], sv(IT[r[0]].v.slice(ln).join(' । ')), r[3], ln])(r.ln != null ? r.ln : bestLine(r[0], q, latin)))
    : r[4] != null ? r : [r[0], r[1], r[2], r[3], meanLine(r[0], MKIND[r[1]], q)];
  const typed = kept.filter(h => h.t), nearH = typed.length ? kept.filter(h => !h.t) : [];
  const res = (typed.length ? typed : kept).slice(0, 300).map(h => row(Object.assign(h.slice(1), {ln: h.ln}))), resN = nearH.slice(0, 300).map(h => row(h.slice(1)));
  if (scopes.has('n')) for (const p of SHOWN()) for (const k in p.notes){ if (!k.startsWith(W.id + ':')) continue; const i = ID[k.slice(W.id.length + 1)]; if (i == null || !inSearch(i)) continue; p.notes[k].forEach(n => { if ((latin ? normL(n.t) : normD(n.t)).includes(nq)) res.push([i, ST('search_work_note'), n.t, latin, 0]); }); }
  const note = loading ? '<p class="small muted sload">' + ST('search_work_loading') + '</p>' : '';
  // the parts and the groups (the Granth's raags and writers) named by what was typed open from the top of the results
  const jumps = num || SIN && !SALL ? [] : nameHits(q, latin), jl = jumps.map(j => '<button class="jmp" data-jump="' + j.key + '"><div class="where">' + esc(j.kind) + '</div><div class="snip"><b>' + esc(j.name) + '</b> ›</div></button>').join('');
  const rowH = r => '<button class="res" data-i="' + r[0] + '" data-ln="' + (r[4] || 0) + '"><div class="where">' + esc(itemLabel(r[0])) + (r[1] === ST('search_work_verse') ? '' : ' · ' + esc(r[1])) + '</div><div class="snip' + (r[3] ? ' lat' : '') + '">' + snip(r[2], q, r[3], {i: r[0], ln: r[4] || 0, fl: r[1] === ST('search_work_first_letter') ? flq0 : '', lat: latin, mean: !!MKIND[r[1]]}) + '</div></button>';
  // the near spellings, when what was typed is found too: one row at the end that opens them in place
  const nearRow = resN.length ? '<button class="nearmore" id="nearMore">' + DEV(resN.length) + (resN.length >= 300 ? '+' : '') + ST('search_work_near_suffix') + ' ›</button><div id="nearList" hidden></div>' : '';
  const list = jl + (res.length ? '<p class="small muted">' + DEV(res.length) + (res.length >= 300 ? '+' : '') + ST('search_work_result_suffix') + '</p>' + res.map(rowH).join('') + nearRow : jl ? '' : '<div class="empty">' + ST('search_work_nothing_found') + '</div>');
  // a part's meanings arriving while the same results show: only the note changes, so a result being tapped stays in place
  if (box._list === list && box._first && box.contains(box._first)){ const n = box.querySelector('.sload'); if (loading && !n) box.insertAdjacentHTML('afterbegin', note); else if (!loading && n) n.remove(); return; }
  box.innerHTML = note + list; box._list = list; box._first = box.querySelector('.res, .empty');
  const wireRes = () => $$('#sRes .res[data-i]').forEach(b => b.onclick = () => openReader(readOrg(), +b.dataset.i, true, +b.dataset.ln, !!hits.page || !!SIN && !SALL && !!SIN.page));   // at the line found (the owner); found by a page's number, or in a page, it is that page that is read
  wireRes(); const nm = $('#nearMore'); if (nm) nm.onclick = () => { const l = $('#nearList'); l.innerHTML = resN.map(rowH).join(''); l.hidden = false; nm.remove(); wireRes(); };
  $$('#sRes [data-jump]').forEach(b => b.onclick = () => { const k = b.dataset.jump; if (GROUP[k]) openReader(k, GROUP[k].list[0]); else openReader('k', PARTS[+k.slice(5)].a); });
}
// what was typed as first letters, or '' (one word of three or more letters, or single letters with spaces between, with no
// vowel sign: ਸਨਕਪ, ਸ ਨ ਕ ਪ, snkp)
function flQuery(q, latin){
  const t = q.trim(); if (!t) return '';
  if (latin){ if (!(/^[a-zA-Z]{3,}$/.test(t) && (t.match(/[aeiou]/gi) || []).length <= (t.length >= 4 ? 1 : 0)) && !/^([a-zA-Z] ){2,}[a-zA-Z]$/.test(t)) return '';   /* a word has vowels: snkp, aknp are letters */ return t.replace(/ /g, '').toLowerCase().replace(/[vw]/g, 'b').replace(/f/g, 'p').replace(/z/g, 'j').replace(/q/g, 'k').replace(/o/g, 'u').replace(/e/g, 'i'); }
  const d = GUR(t.normalize('NFC')).replace(/[ंँ़्]/g, ''); if (!/^[ऀ-ॿ]+$/.test(d.replace(/ /g, '')) || /[ा-ौॢॣ]/.test(d)) return '';
  const ws = d.split(/\s+/); if (!(ws.length === 1 ? ws[0].length >= 3 : ws.length >= 3 && ws.every(w => w.length === 1))) return '';
  return [...ws.join('')].map(c => fD(c).map(firstD).join('')).join('');
}
// parts and groups (raags, writers) whose names hold every word typed (the last may be begun): Raag Asa, ਆਸਾ, kabir
function nameHits(q, latin){
  const qs = latin ? fL(q) : fD(q); if (!qs.length || qs.join('').length < 3) return [];
  const has = ws => qs.every((x, n) => ws.includes(x) || (n === qs.length - 1 && x.length >= 3 && ws.some(w => w.startsWith(x))));
  const named = o => [o.en, o.hi, o.pa].filter(Boolean).some(s => has(/[a-zA-Z]/.test(s) ? fL(s) : fD(s)));
  const out = [];
  if (PARTS.length > 1) PARTS.forEach(p => { if (named(BOOK().list[p.k])) out.push({key: 'part.' + p.k, kind: TT(BOOK().name), name: KNAME(p.k)}); });
  GROUPINGS.forEach(v => (v.groups || []).forEach(g => g.list.forEach(m => { if (named(m)) out.push({key: v.id + '.' + m.id, kind: TT(v.name), name: GNAME(v.id + '.' + m.id)}); })));
  return out.slice(0, 6);
}

/* ---------------- bookmarks ---------------- */
// the part open in each grouped list (none at first: the owner) and how many of its rows show; not saved
const BMGROUP = 25, BMSTEP = 50, BMOPEN = {bm: -1, notes: -1}, BMSHOW = {};
function renderBookmarks(){
  const bms = [], notes = [], pre = W.id + ':';
  for (const p of SHOWN()){ for (const k in p.bm) if (k.startsWith(pre) && ID[k.slice(pre.length)] != null) bms.push([ID[k.slice(pre.length)], p]); for (const k in p.notes) if (k.startsWith(pre) && ID[k.slice(pre.length)] != null) p.notes[k].forEach(n => notes.push([ID[k.slice(pre.length)], p, n])); }
  bms.sort((a, b) => a[0] - b[0]); notes.sort((a, b) => a[0] - b[0]);
  // each list folds under its title: open by default, and a fold is remembered
  const fold = S.settings.bmFold || {}, sec = (key, title, body) => '<details class="bmsec" data-fold="' + key + '"' + (fold[key] ? '' : ' open') + '><summary><h2>' + title + '</h2></summary>' + body + '</details>';
  let h = '';
  // a long list (BMGROUP or more) of a work with parts is grouped by part (the owner: 882 bookmarks were too many to walk
  // through): one row per part, its name and count, closed at first, one open at a time, showing BMSTEP at a time; a
  // place there leaves out the part's name, its title. Bookmarks have Read › on each part (that part's bookmarked verses)
  // besides Read all; a shorter list stays one plain list
  const grouped = list => list.length >= BMGROUP && PARTS.length > 1;
  const where = (i, inPart) => esc(inPart ? joinPlace([SECN(PAGES[itemPage[i]].s), playLabel(i)]) : itemLabel(i));
  const bmRow = (b, inPart) => '<div class="bmrow"><button class="res" data-i="' + b[0] + '"><div class="where">' + where(b[0], inPart) + '</div><div class="snip" style="font-weight:700">' + esc(sv(IT[b[0]].v[0])) + '</div></button><button class="bmdel" data-del="' + b[0] + '" aria-label="' + ST('bookmarks_remove') + '"><svg><use href="#i-bin"/></svg></button></div>';
  const noteRow = (n, inPart) => '<button class="res" data-i="' + n[0] + '"><div class="where">' + where(n[0], inPart) + '</div><div class="snip">' + esc(n[2].t.slice(0, 200)) + '</div></button>';
  const parts = (key, list, row, read) => { const by = new Map(); list.forEach(x => { const p = IT[x[0]].p; if (!by.has(p)) by.set(p, []); by.get(p).push(x); });
    return '<div class="bmparts">' + [...by].map(([p, xs]) => { const open = BMOPEN[key] === p, n = Math.min(xs.length, BMSHOW[key] || BMSTEP), left = xs.length - n;
      return '<div class="bmpart"><div class="bmph"><button class="bmpt" data-bmp="' + key + ':' + p + '" aria-expanded="' + open + '"><span class="chev' + (open ? ' on' : '') + '">›</span><b>' + esc(KNAME(p)) + '</b><span class="cnt">' + DEV(xs.length) + '</span></button>' +
        (read ? '<button class="bmpr" data-bmr="' + p + '">' + ST('bookmarks_read_part') + ' ›</button>' : '') + '</div>' +
        (open ? '<div class="bmpl">' + xs.slice(0, n).map(x => row(x, true)).join('') + (left ? '<button class="bmmore" data-bmm="' + key + '">' + ST('bookmarks_show_next', {n: Math.min(BMSTEP, left)}) + ' ›</button>' : '') + '</div>' : '') + '</div>'; }).join('') + '</div>'; };
  // each bookmark has its own bin to remove it (the bin means remove everywhere; ✕ closes, stops or cancels); read them all as the reader shows a verse (meanings, words, ▶), only the bookmarked ones
  const bmh = !bms.length ? '<p class="muted">' + ST('bookmarks_empty') + '</p>' :
    '<button class="btn bmread" id="bmRead">' + (grouped(bms) ? ST('bookmarks_read_all', {n: bms.length}) : ST('bookmarks_read')) + ' ›</button>' +
    (grouped(bms) ? parts('bm', bms, bmRow, true) : bms.map(b => bmRow(b)).join(''));
  h += sec('bm', ST('bookmarks_bookmark_title') + DEV(bms.length), bmh);
  h += sec('notes', ST('bookmarks_note_title') + DEV(notes.length), notes.length ? (grouped(notes) ? parts('notes', notes, noteRow, false) : notes.map(n => noteRow(n)).join('')) : '<p class="muted">' + ST('bookmarks_note_empty') + '</p>');
  h += '<h2 style="font-size:19px;margin:26px 0 4px">' + ST('settings_my_file_title') + '</h2><p class="small muted">' + ST('settings_my_file_note') + (canStore ? '' : ' <b>' + ST('settings_my_file_not_kept') + '</b>') + '</p>' +
    '<div class="acts"><button class="btn" id="exp">' + ST('common_save') + '</button><button class="btn ghost" id="imp">' + ST('common_open') + '</button></div>';   // the title above says My file
  $('#bmBody').innerHTML = h + '<div style="height:40px"></div>';
  $('#exp').onclick = exportFile; $('#imp').onclick = () => $('#fileIn').click();
  $$('#bmBody .bmsec').forEach(d => d.ontoggle = () => { S.settings.bmFold = S.settings.bmFold || {}; if (d.open) delete S.settings.bmFold[d.dataset.fold]; else S.settings.bmFold[d.dataset.fold] = 1; save(); });
  $$('#bmBody .res').forEach(b => b.onclick = () => openReader(readOrg(), +b.dataset.i, true));
  if ($('#bmRead')) $('#bmRead').onclick = () => { const g = bmGroup(); if (g) openReader('bm', g.list[0]); };
  $$('#bmBody [data-bmr]').forEach(b => b.onclick = () => { const g = bmGroup(+b.dataset.bmr); if (g) openReader('bm', g.list[0]); });
  // a part opened or closed stays where the finger is
  $$('#bmBody [data-bmp]').forEach(b => b.onclick = () => { const [key, p] = b.dataset.bmp.split(':'), y = b.getBoundingClientRect().top; BMOPEN[key] = BMOPEN[key] === +p ? -1 : +p; BMSHOW[key] = BMSTEP; renderBookmarks();
    const nb = document.querySelector('#bmBody [data-bmp="' + b.dataset.bmp + '"]'); if (nb) window.scrollBy(0, nb.getBoundingClientRect().top - y); });
  $$('#bmBody [data-bmm]').forEach(b => b.onclick = () => { const key = b.dataset.bmm, y = scrollY; BMSHOW[key] = (BMSHOW[key] || BMSTEP) + BMSTEP; renderBookmarks(); window.scrollTo(0, y); });
  $$('#bmBody [data-del]').forEach(b => b.onclick = () => { const k = KEY(IT[+b.dataset.del].id); for (const p of S.profiles) delete p.bm[k]; save(); const y = scrollY; renderBookmarks(); window.scrollTo(0, y); toast(ST('common_bookmark_removed')); });
}

/* ---------------- settings ---------------- */
// "Meanings in the bar": which two meaning switches the header capsule shows, only where there is a pair to choose (as a
// source, the owner): Sri Guru Granth Sahib has Punjabi and English only, one pair, so nothing to choose
function pairPick(){ if (!W || pairOptions().length < 2) return ''; const cur = capKinds().join(','), nm = k => (LANGS[k].meaning || {}).short || k;
  return '<div class="field"><label>' + ST('settings_reading_pair') + '</label><select id="sPair">' + pairOptions().map(p => '<option value="' + p.join(',') + '"' + (p.join(',') === cur ? ' selected' : '') + '>' + p.map(nm).join(' · ') + '</option>').join('') + '</select></div>'; }
/* Contact us (☰ › More settings › Help): a problem or a suggestion goes as an email the reader sends from their own mail
   app, written for them with where they are (the work, the verse, the app's version, the phone), so nothing is sent by the app
   and there is no form for a robot to fill. Against spam: the address is put together only when tapped (never in the page for
   a harvester to read), each kind opens at most once a minute on a phone (a double tap is one email), and the subject starts
   with "[Scriptures]" and the kind, for the inbox's filters. */
const MAILTO = () => ['support', 'craadle.org'].join('@');
function contactSheet(){
  const kinds = [['bug', ST('contact_problem'), ST('contact_problem_hint')],
    ['idea', ST('contact_suggestion'), ST('contact_suggestion_hint')],
    ['mail', ST('contact_message'), ST('contact_message_hint')]];
  openSheet('<h2>' + ST('contact_title') + '</h2><div class="menu">' + kinds.map(([k, t, d]) => '<button data-mail="' + k + '"><span style="display:flex;flex-direction:column;align-items:flex-start;text-align:left"><b>' + t + '</b><small style="color:var(--muted)">' + d + '</small></span></button>').join('') + '</div>' +
    '<p style="color:var(--muted);font-size:14px;margin:12px 4px 0">' + ST('contact_address') + '<span id="mailAddr"></span></p>');
  $('#mailAddr').textContent = MAILTO();
  $$('#sheetBody [data-mail]').forEach(b => b.onclick = () => sendMail(b.dataset.mail));
}
function sendMail(kind){
  let last = {}; try { last = JSON.parse(localStorage.getItem('mailAt') || '{}'); } catch (e) {}
  if (Date.now() - (last[kind] || 0) < 60000){ toast(ST('contact_already_open')); return; }
  last[kind] = Date.now(); try { localStorage.setItem('mailAt', JSON.stringify(last)); } catch (e) {}
  const en = LANG() === 'en', l = W && WS().last, i = l && IT[l.i] ? l.i : null;
  const ver = ((document.querySelector('script[src*="app.js"]') || {}).src || '').split('v=')[1] || '';
  const where = [W ? TT(W.title) + (i != null ? ' · ' + itemLabel(i) + ' (' + IT[i].id + ')' : '') : '', 'App ' + ver, navigator.userAgent, innerWidth + '×' + innerHeight].filter(Boolean).join('\n');
  const subj = ST({bug: 'contact_mail_problem', idea: 'contact_mail_suggestion', mail: 'contact_mail_message'}[kind]);
  const ask = {bug: ST('contact_mail_problem_ask'), idea: ST('contact_mail_suggestion_ask'), mail: ''}[kind];
  const body = (ask ? ask + '\n\n\n' : '') + (kind === 'mail' ? '' : '— ' + ST('contact_mail_where') + ' —\n' + where);
  closeSheet(); location.href = 'mailto:' + MAILTO() + '?subject=' + encodeURIComponent('[Scriptures] ' + subj) + '&body=' + encodeURIComponent(body);
}
// More settings opened from the library is the library's (the owner): Daily reading and Help; opened from a
// work it is that work's: Reading, Sources, Audio timing, Help. The work last opened (W) is never the library's
const shelfHidden = id => (S.settings.hideShelves || []).includes(id);
// one setting (hideShelves), one place that changes it: the Shelves sheet from the library's header (the owner); at least one
// shelf always stays shown; a hidden shelf's works are still found by search and opened from bookmarks
function setShelf(id, show){
  const h = new Set(S.settings.hideShelves || []), c = LIB.find(x => x.id === id); if (!c) return false;
  if (show) h.delete(id); else { if (LIB.filter(x => !h.has(x.id) && x.id !== id).length < 1){ toast(ST('library_shelf_choice_last')); return false; } h.add(id); }
  S.settings.hideShelves = [...h]; if (!h.size) delete S.settings.hideShelves; save();
  if (CURVIEW === 'library') renderLibrary();
  return true;
}
// the Shelves sheet (the owner): every shelf in the library's order with its switch, on = shown on the library page; Show all
// while any is off. The library behind it changes as a switch is turned
function shelvesSheet(){
  const off = LIB.some(c => shelfHidden(c.id));
  openSheet('<h2>' + ST('library_shelf_choice_title') + '</h2><p class="small muted">' + ST('library_shelf_choice_hint') + '</p>' +
    LIB.map(c => sw('ssh-' + c.id, '<span class="shn' + (LANG() !== 'en' ? ' dev' : '') + '">' + esc(TT(c.title)) + '</span>', '', !shelfHidden(c.id))).join('') +   // the name in the language chosen, blue, at the size of the other settings (the owner)
    (off ? '<div class="acts"><button class="btn ghost" id="shAll">' + ST('library_shelf_choice_show_all') + '</button></div>' : ''));
  LIB.forEach(c => { const el = document.getElementById('ssh-' + c.id); if (el) el.onchange = () => { if (!setShelf(c.id, el.checked)) el.checked = true; shelvesSheet(); }; });
  if ($('#shAll')) $('#shAll').onclick = () => { delete S.settings.hideShelves; save(); if (CURVIEW === 'library') renderLibrary(); shelvesSheet(); };
}
function renderSettings(){   // the "More settings" page: the rare things only — transliteration, sources, audio timing, privacy
  if (!W || FROMV === 'library') return renderLibSettings();
  const cur = S.src[W ? W.id : ''] || {};
  // a source is offered only where there is a choice (the owner: a menu with one answer only clutters): two sources or
  // more; a single recording is not
  // offered (the owner: Off alone is no choice for audio), two or more come with Off
  const pick = (kind, label, off) => { const list = W ? srcList(kind) : []; if (list.length < 2) return ''; const sel = cur[kind] || list[0].id; return '<div class="field"><label>' + label + '</label><select data-src="' + kind + '">' + list.map(s => '<option value="' + s.id + '"' + (sel === s.id ? ' selected' : '') + '>' + esc(TT(s.title)) + (s.draft ? ST('settings_source_draft_suffix') : '') + '</option>').join('') + (off ? '<option value="off"' + (sel === 'off' ? ' selected' : '') + '>' + ST('common_off') + '</option>' : '') + '</select></div>'; };
  // Reading: Transliteration (the owner: kept, people may find it useful) and the switches this work has
  const rd = sw('str', ST('settings_reading_transliteration'), ST('settings_reading_transliteration_hint'), S.settings.tr) + (hasSvara() ? sw('ssv', ST('settings_reading_accent_mark'), ST('settings_reading_accent_mark_hint'), svOn()) : '') + (hasLines() ? sw('slines', ST('settings_reading_meaning_per_line'), ST('settings_reading_meaning_per_line_note'), S.settings.lines) : '') + (hasNotes() ? sw('sfn', ST('common_footnote'), ST('settings_reading_footnote_hint'), fnOn()) : '');
  // the commentaries: a switch each, with the languages it is written in
  const lname = k => TT(((LANGS[k] || {}).meaning || {}).name || (LANGS[k] || {}).name || {hi: k, en: k}), cl = W ? cmAll() : [];
  const cmRows = cl.length ? '<div class="cmsw"><h3>' + ST('settings_source_commentary') + '</h3>' + cl.map((s, n) => sw('scm' + n, esc(cmTitle(s).replace(/^.+ — /, '')), esc(cmSet(s).map(o => lname(o.lang)).join(' · ')), cmIs(s))).join('') + '</div>' : '';
  const sr = W ? MK().map(k => pick(k, LBM(k))).join('') + pairPick() + cmRows + pick('au', ST('common_recording'), true) +
      Object.values(W.sources || {}).flat().filter(o => o.personal).map(o => '<div class="acts"><button class="btn ghost" data-prm="' + esc(o.id) + '">' + ST('settings_source_remove') + esc(TT(o.title)) + '</button></div>').join('') : '';
  let h = '<h2>' + ST('settings_reading_title') + '</h2>' + rd +
    (sr ? '<h2>' + ST('settings_source_title') + '</h2>' + sr : '') +
    timingHTML() +
    '<h2>' + ST('settings_help') + '</h2><div class="acts"><a class="btn ghost" href="privacy.html" target="_blank" rel="noopener">' + ST('settings_privacy') + '</a><button class="btn ghost" id="sContact">' + ST('contact_title') + '</button></div>' +
    '<div style="height:50px"></div>';
  $('#setBody').innerHTML = h; $('#setBody').dataset.page = 'work';
  if ($('#str')) $('#str').onchange = e => { S.settings.tr = e.target.checked; save(); };   // seen in the reader on the next open
  if ($('#ssv')) $('#ssv').onchange = e => { S.settings.svara = e.target.checked; save(); };
  if ($('#slines')) $('#slines').onchange = e => { S.settings.lines = e.target.checked; save(); };
  if ($('#sfn')) $('#sfn').onchange = e => { S.settings.fn = e.target.checked; save(); };
  cl.forEach((s, n) => { $('#scm' + n).onchange = async e => { cmSwitch(s, e.target.checked); await loadSources('meanings'); }; });
  bindTiming();
  if ($('#sPair')) $('#sPair').onchange = e => { S.settings.pair = e.target.value; save(); syncLayers(); toast(ST('settings_reading_pair_changed')); };
  $$('[data-prm]').forEach(b => b.onclick = () => askYes(ST('settings_source_remove_question'), ST('common_yes_remove'), async () => { await persRemove(b.dataset.prm); renderSettings(); }));
  if ($('#sContact')) $('#sContact').onclick = contactSheet;
  $$('[data-src]').forEach(s => s.onchange = async () => { const c = S.src[W.id] = S.src[W.id] || {}; c[s.dataset.src] = s.value; save(); if (s.dataset.src === 'au') stopAudio(); await loadSources(); IDX = null; toast(ST('settings_source_changed')); });
}
// the library's More settings: Daily reading (the iPhone app, a fold, open when the page opens) and Help; the shelves to show
// are the Shelves sheet's, from the library's header
function renderLibSettings(){
  let h = '';
  if (NATIVE){
    const r = rem(), D = [['settings_reminder_sunday_short', 'settings_reminder_sunday'], ['settings_reminder_monday_short', 'settings_reminder_monday'], ['settings_reminder_tuesday_short', 'settings_reminder_tuesday'], ['settings_reminder_wednesday_short', 'settings_reminder_wednesday'], ['settings_reminder_thursday_short', 'settings_reminder_thursday'], ['settings_reminder_friday_short', 'settings_reminder_friday'], ['settings_reminder_saturday_short', 'settings_reminder_saturday']];
    const hm = String(r.h).padStart(2, '0') + ':' + String(r.m).padStart(2, '0'), n = r.days.filter(Boolean).length;
    const tm = new Date(2000, 0, 1, r.h, r.m).toLocaleTimeString(LANG() === 'en' ? 'en-US' : LOCALE(), {hour: 'numeric', minute: '2-digit'});
    const sum = !r.on ? ST('common_off') : ST('settings_reminder_on') + ' · ' + tm + ' · ' + (n === 7 ? ST('settings_reminder_every_day') : ST('settings_reminder_day_per_week', {n}));
    h += foldSec('dr', ST('settings_reminder_title'), sum, sw('srem', ST('settings_reminder_switch'), ST('settings_reminder_switch_hint'), r.on) +
      (r.on ? '<div class="remrow"><label for="srt">' + ST('settings_reminder_time') + '</label><input type="time" id="srt" value="' + hm + '"></div>' +
        '<p class="remsub">' + ST('settings_reminder_day') + '</p><div class="remdays">' + D.map((d, i) => '<button data-rd="' + i + '" aria-pressed="' + !!r.days[i] + '" aria-label="' + ST(d[1]) + '">' + ST(d[0]) + '</button>').join('') + '</div>' +
        '<p class="remsub">' + ST('settings_reminder_open') + '</p><div class="remopen">' + [['left', ST('settings_reminder_open_left')], ['today', ST('settings_reminder_open_today')]].map(([k, l]) => '<button data-ro="' + k + '" aria-pressed="' + (r.opens === k) + '">' + l + '</button>').join('') + '</div>' : ''), iosBadge());
  }
  h += '<h2>' + ST('settings_help') + '</h2><div class="acts"><a class="btn ghost" href="privacy.html" target="_blank" rel="noopener">' + ST('settings_privacy') + '</a><button class="btn ghost" id="sContact">' + ST('contact_title') + '</button></div>' +
    '<div style="height:50px"></div>';
  $('#setBody').innerHTML = h; $('#setBody').dataset.page = 'library';
  $$('#setBody [data-fold]').forEach(b => b.onclick = () => { SETSEC = SETSEC === b.dataset.fold ? null : b.dataset.fold; renderLibSettings(); });
  const setRem = ch => { DEVS.rem = Object.assign(rem(), ch); devSave(); remSend(); renderLibSettings(); };
  if ($('#srem')) $('#srem').onchange = e => setRem({on: e.target.checked});
  if ($('#srt')) $('#srt').onchange = e => { const [hh, mm] = (e.target.value || '').split(':').map(Number); if (hh >= 0 && mm >= 0) setRem({h: hh, m: mm}); };
  $$('#setBody [data-rd]').forEach(b => b.onclick = () => { const d = rem().days.slice(), i = +b.dataset.rd; d[i] = d[i] ? 0 : 1; if (!d.some(Boolean)){ toast(ST('settings_reminder_day_needed')); return; } setRem({days: d}); });
  $$('#setBody [data-ro]').forEach(b => b.onclick = () => setRem({opens: b.dataset.ro}));
  $('#sContact').onclick = contactSheet;
}
/* timing review: ☰ › More settings › Audio timing. While it is on, each verse shows its times and “Starts now” / “Ends now” (markBar), and the player bar the ± step;
   recordings still being checked (drafts) can be played. Starts confirmed go to the library through a GitHub issue, which
   the workflow .github/workflows/confirmed-times.yml applies (tools/audio/apply_confirmed_times.py). */
function pendingStarts(){ if (!SRC.au) return {}; const fx = myStarts(), sent = S.timing.sent[tkey()] || {}, out = {}; for (const id in fx) if (ID[id] != null && !fromOf(id) && JSON.stringify(sent[id]) !== JSON.stringify(fx[id])) out[id] = fx[id]; return out; }
function timingHTML(){
  if (!ADMIN()) return '';   // the timing tools are the admins' only
  if (!W) return '';
  let h = '<h2>' + ST('settings_audio_timing_title') + '</h2>' + sw('stm', ST('settings_audio_timing_set'), '', S.timing.on) +
    '<div class="acts"><button class="btn ghost" id="sAdminOff">' + ST('settings_audio_timing_hide') + '</button></div>';
  if (S.timing.on && SRC.au){
    const n = Object.keys(myStarts()).filter(id => ID[id] != null).length, p = Object.keys(pendingStarts()).length, pl = Object.keys(pendingLines()).length;
    h += (SRC.au.meta.status === 'draft' ? sw('stp', ST('settings_audio_timing_publish_recording'), (Object.keys(pendingStarts()).length > SEND_MAX ? ST('settings_audio_timing_publish_last_part') : ST('settings_audio_timing_publish_next')), !!(S.timing.publish || {})[tkey()]) : '') +
      toHearList() + helperList() +
      '<p class="small" style="margin:14px 0 8px">' + esc(TT(SRC.au.meta.title)) + ': ' + (n ? DEV(n) + ST('settings_audio_timing_mine_suffix') : ST('settings_audio_timing_mine_none')) + (p ? ' · ' + DEV(p) + ST('settings_audio_timing_pending_suffix') : '') + (pl ? ' · ' + ST('settings_audio_timing_line_pending', {n: pl}) : '') + '</p>' +
      '<div class="acts"><button class="btn" id="tSend"' + (p || pl || (S.timing.publish || {})[tkey()] ? '' : ' disabled') + '>' + ST('settings_audio_timing_publish') + (p > SEND_MAX ? '<br><small>' + ST('settings_audio_timing_first_part') + DEV(Math.ceil(p / SEND_MAX)) + ST('settings_audio_timing_tap_again') + '</small>' : '') + '</button><button class="btn ghost" id="tSave"' + (n ? '' : ' disabled') + '>' + ST('common_save') + '</button><button class="btn ghost" id="tOpen">' + ST('common_open') + '</button>' + (n || Object.keys(myLines()).length ? '<button class="btn ghost" id="tClear">' + ST('settings_audio_timing_reset') + '</button>' : '') + '</div>' +
      '<p class="small muted">' + ST('settings_audio_timing_helper_note') + '</p>';
  }
  return h;
}
function toHearList(){
  const ids = [...new Set([...[...((SRC.au && SRC.au.toHearSet) || [])].filter(id => !myStarts()[id]), ...FLAGGED])].filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]); if (!ids.length) return '<p class="small muted">' + ST('settings_audio_timing_to_hear_none') + '</p>';
  return '<details class="thear"><summary>' + ST('settings_audio_timing_to_hear') + DEV(ids.length) + ST('common_verse_suffix') + '</summary><div class="tlist">' + ids.slice(0, 400).map(id => '<button data-go-i="' + ID[id] + '">' + esc(itemLabel(ID[id])) + ' <span class="muted">' + fmtT(SRC.au.at[id][1]) + '</span></button>').join('') + '</div></details>';
}
// marks loaded from helpers' files that you have not checked yet
function helperList(){
  const f = S.timing.from[tkey()] || {}, ids = Object.keys(f).filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]); if (!ids.length) return '';
  const names = [...new Set(ids.map(id => f[id]))].map(esc).join(', ');
  return '<details class="thear" open><summary>' + names + ST('settings_audio_timing_helper_of') + DEV(ids.length) + ST('settings_audio_timing_helper_to_hear_suffix') + '</summary><div class="tlist">' + ids.slice(0, 400).map(id => '<button data-go-i="' + ID[id] + '">' + esc(itemLabel(ID[id])) + ' <span class="muted">' + fmtT(SRC.au.at[id][1]) + '</span></button>').join('') + '</div><div class="acts"><button class="btn ghost small" id="tOkAll">' + ST('settings_audio_timing_confirm_all') + '</button><button class="btn ghost small" id="tDropAll">' + ST('settings_audio_timing_remove_all') + '</button></div></details>';
}
function clearTimingAsk(){ askYes(ST('settings_audio_timing_reset_question', {name: esc(TT(SRC.au.meta.title))}), ST('common_yes_remove'), () => { delete S.timing.fix[tkey()]; delete S.timing.sent[tkey()]; delete S.timing.from[tkey()]; delete S.timing.lines[tkey()]; delete S.timing.lsent[tkey()]; delete S.timing.lundo[tkey()]; save(); buildAudio(); renderSettings(); }); }
function bindTiming(){
  $$('[data-go-i]').forEach(b => b.onclick = () => openReader('k', +b.dataset.goI, true));
  if (!$('#stm')) return;
  $('#stm').onchange = async e => { S.timing.on = e.target.checked; save(); applyTiming(); await timingSwitched(); renderSettings(); };
  if ($('#sAdminOff')) $('#sAdminOff').onclick = () => { S.admin = 0; S.timing.on = false; save(); applyTiming(); renderSettings(); if (CURVIEW === 'reader') refreshReader(); };
  if ($('#stp')) $('#stp').onchange = e => { S.timing.publish = S.timing.publish || {}; if (e.target.checked) S.timing.publish[tkey()] = true; else delete S.timing.publish[tkey()]; save(); renderSettings(); };
  if ($('#tClear')) $('#tClear').onclick = clearTimingAsk;
  if ($('#tSend')) $('#tSend').onclick = sendStarts;
  if ($('#tSave')) $('#tSave').onclick = saveTimingFile;
  if ($('#tOpen')) $('#tOpen').onclick = () => $('#fileIn').click();
  if ($('#tOkAll')) $('#tOkAll').onclick = () => askYes(ST('settings_audio_timing_confirm_all_question'), ST('settings_audio_timing_confirm_all_yes'), () => { delete S.timing.from[tkey()]; save(); renderSettings(); });
  if ($('#tDropAll')) $('#tDropAll').onclick = () => askYes(ST('settings_audio_timing_remove_all_question'), ST('common_yes_remove'), () => { const f = S.timing.from[tkey()] || {}, fx = myStarts(); Object.keys(f).forEach(id => delete fx[id]); delete S.timing.from[tkey()]; if (!Object.keys(fx).length) delete S.timing.fix[tkey()]; save(); buildAudio(); renderSettings(); });
}
// a helper saves their marks to a file and sends it to the owner (on a phone, the share sheet: WhatsApp, e-mail…)
function timingDoc(by){
  const fx = myStarts(), starts = {};
  Object.keys(fx).filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]).forEach(id => { const [t, sec, end] = fx[id], yt = SRC.au.tracks[t].yt; (starts[yt] = starts[yt] || {})[id] = end != null ? [sec, end] : sec; });
  return {kind: 'scriptures-timing', path: W.path, work: TT(W.title), source: SRC.au.meta.id, recording: TT(SRC.au.meta.title), by, made: new Date().toISOString(), starts};
}
function saveTimingFile(){
  if (!Object.keys(myStarts()).length) return;
  askText(ST('settings_audio_timing_your_name'), S.timing.name || (ME() || {}).name || '', async name => {
    S.timing.name = name; save();
    const text = JSON.stringify(timingDoc(name), null, 1), fname = 'timing-' + W.id + '-' + SRC.au.meta.id + '-' + todayStr() + '.json';
    try { const file = new File([text], fname, {type: 'application/json'}); if (navigator.canShare && navigator.canShare({files: [file]})){ await navigator.share({files: [file], title: fname}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'application/json'})); a.download = fname; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
    toast(ST('settings_audio_timing_file_saved'));
  });
}
// the owner opens a helper's file: checked against this work and recording, then loaded as marks "from <helper>" to check
async function importTiming(X){
  if (!W || W.path !== X.path){ toast(ST('timing_helper_file_other_work', {name: X.work || X.path})); return; }
  if (!S.timing.on){ S.timing.on = true; save(); applyTiming(); }
  if (!SRC.au || SRC.au.meta.id !== X.source){
    if (!srcList('au').some(s => s.id === X.source)){ toast(ST('timing_helper_file_other_recording')); return; }
    (S.src[W.id] = S.src[W.id] || {}).au = X.source; save(); stopAudio(); await loadSources();
  }
  buildAudio();
  const tr = {}; SRC.au.tracks.forEach((t, k) => { tr[t.yt] = k; });
  const got = {}; let bad = 0;
  for (const yt in (X.starts || {})) for (const id in X.starts[yt]){
    const v = X.starts[yt][id], s = Array.isArray(v) ? v[0] : v, e = Array.isArray(v) ? v[1] : null, t = tr[yt], tk = SRC.au.tracks[t], i = ID[id];
    const ok = t != null && i != null && i >= tk.fi && i <= tk.li && typeof s === 'number' && isFinite(s) && s >= (tk.start || 0) && (!tk.dur || s < trEnd(tk)) && (e == null || (typeof e === 'number' && isFinite(e) && e > s));
    if (ok) got[id] = [t, Math.round(s * 10) / 10, e == null ? null : Math.round(e * 10) / 10]; else bad++;
  }
  const mine = myStarts(), ids = Object.keys(got), nw = ids.filter(id => !mine[id]), diff = ids.filter(id => mine[id] && JSON.stringify(mine[id]) !== JSON.stringify(got[id]));
  const who = esc(String(X.by || ST('timing_helper_file_unnamed')).slice(0, 40));
  openSheet('<h2>' + ST('timing_helper_file_title') + '</h2><p><b>' + who + '</b> · ' + esc(TT(SRC.au.meta.title)) + (X.made ? ' · ' + esc(String(X.made).slice(0, 10)) : '') + '</p><p class="small">' +
    DEV(ids.length) + ST('timing_helper_file_verse_suffix') + DEV(nw.length) + ST('timing_helper_file_new_suffix') + ' · ' + DEV(diff.length) + ST('timing_helper_file_different_suffix') + ' · ' + DEV(ids.length - nw.length - diff.length) + ST('timing_helper_file_same_suffix') + (bad ? ' · ' + DEV(bad) + ST('timing_helper_file_invalid_suffix') : '') + '</p>' +
    '<p class="small muted">' + ST('timing_helper_file_how', {name: who}) + '</p>' +
    '<div class="menu">' + (nw.length + diff.length ? '<button id="tiAll">' + ST('timing_helper_file_load') + (diff.length ? '<br><small class="muted">' + ST('timing_helper_file_load_hint') + '</small>' : '') + '</button>' : '') + (diff.length && nw.length ? '<button id="tiNew">' + ST('timing_helper_file_load_new') + '<br><small class="muted">' + ST('timing_helper_file_load_new_hint') + '</small></button>' : '') + '<button id="tiNo">' + ST('common_cancel') + '</button></div>');
  const load = list => { const fx = S.timing.fix[tkey()] = S.timing.fix[tkey()] || {}, fr = S.timing.from[tkey()] = S.timing.from[tkey()] || {}; list.forEach(id => { fx[id] = got[id]; fr[id] = String(X.by || ST('timing_helper_file_unnamed')).slice(0, 40); }); save(); buildAudio(); closeSheet(); toast(DEV(list.length) + ST('timing_helper_file_loaded_suffix')); renderSettings(); };
  if ($('#tiAll')) $('#tiAll').onclick = () => load(nw.concat(diff));
  if ($('#tiNew')) $('#tiNew').onclick = () => load(nw);
  $('#tiNo').onclick = () => closeSheet();
}
const SEND_MAX = 150, LSEND_MAX = 30;   // verses in one GitHub issue (a longer link is refused); more go in further sends
function sendStarts(){
  const pend = pendingStarts(), ids = Object.keys(pend).sort((a, b) => ID[a] - ID[b]), part = ids.slice(0, SEND_MAX), starts = {};
  part.forEach(id => { const [t, sec, end] = pend[id], yt = SRC.au.tracks[t].yt; (starts[yt] = starts[yt] || {})[id] = end != null ? [sec, end] : sec; });
  const last = ids.length <= SEND_MAX, pub = last && !!(S.timing.publish || {})[tkey()], doc = {path: W.path, source: SRC.au.meta.id, starts}; if (pub) doc.publish = true;   // "publish" goes with the last part only
  // the lines of long verses go with the last part, at most LSEND_MAX verses a send (a longer link is refused): each verse's
  // every line mark on each of its tracks, which replaces what the library had for it there ([] where none is left)
  const pl = pendingLines(), lids = last ? Object.keys(pl).sort((a, b) => ID[a] - ID[b]).slice(0, LSEND_MAX) : [], lines = {}, lsent = S.timing.lsent[tkey()] || {};
  lids.forEach(id => { const tr = new Set(pl[id].map(o => o[0]).concat(pubLines(id).map(o => o[0]), lsent[id] ? JSON.parse(lsent[id]).map(o => o[0]) : []));
    tr.forEach(t => { const yt = SRC.au.tracks[t].yt; (lines[yt] = lines[yt] || {})[id] = pl[id].filter(o => o[0] === t).map(o => [o[2], o[1], o[3]]); }); });
  if (lids.length) doc.lines = lines;
  const title = 'Timing: ' + W.path + ' / ' + SRC.au.meta.id;
  const body = ST('settings_audio_timing_issue_body') + '\n\n```json\n' + JSON.stringify(doc) + '\n```\n';
  const url = 'https://github.com/goyaldarwin/scriptures/issues/new?title=' + encodeURIComponent(title) + '&body=' + encodeURIComponent(body);
  window.open(url, '_blank', 'noopener');
  const sent = S.timing.sent[tkey()] = S.timing.sent[tkey()] || {}; part.forEach(id => sent[id] = pend[id]); if (pub) delete S.timing.publish[tkey()];
  if (lids.length){ const ls = S.timing.lsent[tkey()] = S.timing.lsent[tkey()] || {}; lids.forEach(id => { ls[id] = JSON.stringify(pl[id]); }); } save();
  const lleft = Object.keys(pl).length - lids.length;
  toast(last && !lleft ? ST('settings_audio_timing_submit') : ST('settings_audio_timing_submit_more', {n: ids.length - part.length + lleft}));
  setTimeout(renderSettings, 400);
}
function todayStr(){ const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
async function exportFile(){
  const fname = 'scriptures-my-file-' + todayStr() + '.json', text = JSON.stringify(Object.assign({kind: 'manas-personal', exported: new Date().toISOString()}, S, {timing: Object.assign({}, S.timing, {on: false}), admin: undefined}), null, 1);   // an admin's phone stays one phone
  try { if (window.claude && window.claude.use){ const dl = await window.claude.use('downloads'); if (dl){ try { const r = await dl.save({filename: fname, data: text}); if (r && r.status === 'saved') toast(ST('settings_my_file_saved')); } catch (e) {} return; } } } catch (e) {}
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'application/json'})); a.download = fname; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); toast(ST('settings_my_file_saved_download'));
}
$('#fileIn').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  let X; try { X = JSON.parse(await f.text()); } catch (err) { toast(ST('settings_my_file_open_failed')); return; }
  if (X && X.kind === 'scriptures-timing'){ importTiming(X); return; }
  if (X && X.kind === 'scriptures-source'){ persAdd(X); return; }
  if (!X || !Array.isArray(X.profiles) || !X.profiles.length){ toast(ST('settings_my_file_foreign')); return; }
  const tmp = S; try { S = X; migrate(); X = S; } catch (err) { toast(ST('settings_my_file_open_failed')); return; } finally { S = tmp; }
  const nn = Object.values(X.profiles[0].notes || {}).reduce((a, b) => a + b.length, 0);
  openSheet('<h2>' + ST('settings_my_file_open_title') + '</h2><p>' + ST('settings_my_file_content') + '<b>' + DEV(Object.values(X.profiles[0].bm || {}).length) + ST('settings_my_file_bookmark_suffix') + DEV(nn) + (nn === 1 ? ST('settings_my_file_note_suffix_one') : ST('settings_my_file_note_suffix')) + '</b></p><div class="menu"><button id="imAdd">' + ST('settings_my_file_add') + '<br><small class="muted">' + ST('settings_my_file_add_hint') + '</small></button><button id="imRep">' + ST('settings_my_file_replace') + '<br><small class="muted">' + ST('settings_my_file_replace_hint') + '</small></button></div>');
  $('#imAdd').onclick = () => { X.profiles.forEach(p => mergeInto(ME(), p)); save(); closeSheet(); toast(ST('settings_my_file_added')); onView(CURVIEW); };
  $('#imRep').onclick = () => askYes(ST('settings_my_file_replace_question'), ST('settings_my_file_replace_yes'), () => { const on = !!S.timing.on, adm = S.admin; S = Object.assign(defaults(), X); migrate(); delete S.kind; delete S.exported; S.timing.on = on; S.admin = adm; save(); closeSheet(); applyState(); toast(ST('settings_my_file_opened')); });
};
function askText(title, val, cb){ openSheet('<h2>' + esc(title) + '</h2><input id="askT" value="' + esc(val) + '"><div class="acts"><button class="btn" id="askOk">' + ST('common_ok') + '</button><button class="btn ghost" id="askNo">' + ST('common_cancel') + '</button></div>'); setTimeout(() => $('#askT').focus(), 250); $('#askOk').onclick = () => { const v = $('#askT').value.trim(); closeSheet(); if (v) cb(v); }; $('#askNo').onclick = () => closeSheet(); }
function askYes(msg, yes, cb){ openSheet('<p style="font-size:17px">' + msg + '</p><div class="acts"><button class="btn" id="askOk">' + esc(yes) + '</button><button class="btn ghost" id="askNo">' + ST('common_cancel') + '</button></div>'); $('#askOk').onclick = () => { closeSheet(); cb(); }; $('#askNo').onclick = () => closeSheet(); }

/* ---------------- vidhi & āratī ---------------- */
let vidTab = 'v';
$$('#vidSeg button').forEach(b => b.onclick = () => { vidTab = b.dataset.v; renderVidhi(); });
$$('#vidLang button').forEach(b => b.onclick = () => { const en = b.dataset.l === 'e'; if (en === (LANG() === 'en')) return; chooseLang(en ? 'en' : 'hi'); save(); applyLang(); syncLayers(); renderVidhi(); });
const vW = l => wordsHTML(l);
function renderVidhi(){
  if (!W || !W.vidhi) return;
  if (vidTab === 'visarjan' && !W.vidhi.visarjan) vidTab = 'v';
  $$('#vidSeg button').forEach(b => { b.classList.toggle('on', b.dataset.v === vidTab); if (b.dataset.v === 'visarjan') b.hidden = !W.vidhi.visarjan; });
  const en = LANG() === 'en'; $$('#vidLang button').forEach(b => b.classList.toggle('on', (b.dataset.l === 'e') === en));
  const V = W.vidhi, L = en ? ' lat' : ''; let h = '';
  if (vidTab === 'aarti') h = '<div class="h' + L + '">' + esc(pageTitle('aarti')) + '</div>' + V.aarti.map(l => '<div class="v">' + vW(l) + '</div>').join('');
  else if (vidTab === 'visarjan'){ const X = V.visarjan; h = '<div class="h' + L + '">' + esc(TT(X.title)) + '</div><div class="vtip' + L + '">' + esc(TT(X.when)) + '</div>' + X.verses.map(x => '<div class="vcard"><div class="vcv">' + x.v.map(l => '<div>' + vW(l) + '</div>').join('') + '</div><div class="vce' + L + '">' + esc(en ? x.en : x.hi) + '</div></div>').join(''); }
  else (V[en ? 'en' : 'hi'] || []).forEach(([k, s]) => {
    if (k === 'h') h += Array.isArray(s) ? '<div class="h lat">' + esc(s[0]) + ' <span class="hh">' + esc(s[1]) + '</span></div>' : '<div class="h' + L + '">' + esc(s) + '</div>';
    else if (k === 'p') h += '<p class="vp' + L + '">' + esc(s) + '</p>';
    else if (k === 'tip') h += '<div class="vtip' + L + '">' + esc(s) + '</div>';
    else if (k === 'note') h += '<p class="vnote">' + (/इति/.test(s) ? vW(s) : esc(s)) + '</p>';
    else if (k === 'list') h += '<ol class="vlist' + L + '">' + s.map(x => '<li>' + esc(x) + '</li>').join('') + '</ol>';
    else if (k === 'card') h += '<div class="vcard">' + (s.t ? '<div class="vct' + L + '">' + esc(s.t) + (s.th ? ' <span class="hh">' + esc(s.th) + '</span>' : '') + '</div>' : '') + (s.v ? '<div class="vcv">' + s.v.map(l => '<div>' + vW(l) + '</div>').join('') + '</div>' : '') + (s.m ? '<div class="vcm">' + s.m.map(l => '<div>' + vW(l) + '</div>').join('') + '</div>' : '') + (s.e ? '<div class="vce' + L + '">' + esc(s.e) + '</div>' : '') + '</div>';
    else if (k === 'nyasa') h += '<div class="vny">' + s.map((r, n) => '<div class="vnr"><div class="vnn">' + DEV(n + 1) + '</div><div class="vnb"><div class="vcv">' + r.v.split(/(?<=।)\s+(?=[^।])/).map(x => '<div>' + vW(x) + '</div>').join('') + '</div>' + (r.e ? '<div class="vce' + L + '">' + esc(r.e) + '</div>' : '') + '<div class="vna"><span class="vcm">' + vW(r.m) + '</span>' + (r.a ? '<span class="' + L.trim() + '"> — ' + esc(r.a) + '</span>' : '') + '</div></div></div>').join('') + '</div>';
  });
  $('#vidBody').innerHTML = h;
}
$('#vidBody').addEventListener('click', ev => { const w = ev.target.closest('.w'); if (w){ w.classList.add('sel'); wordSheet(w.dataset.w || w.textContent, vidTab === 'v' ? W.vg : vidTab === 'visarjan' ? W.vidhi.visarjan.g : null, W.lang); } });

/* ---------------- first-run tour: done, not read ----------------
   A welcome card, then the reader is taken into the Sundarakāṇḍa and asked to do each thing for real — open the text, tap a
   word, close its drawer, switch a meaning on, play one verse — with that spot lit and the rest dimmed; each step moves on
   when it has been done. Shown once; ☰ › “Take the tour” shows it again. closeTour() ends it at any point. */
let TOUR = null;   // {k: step, t0, base}
function tourWork(){ const leafs = []; (function walk(n){ (n || []).forEach(c => c.work ? leafs.push(c.work) : walk(c.children)); })(LIB); const w = LANG() === 'pa' ? 'japji-sahib' : 'sundarkand'; return leafs.includes(w) ? w : leafs[0]; }   // in Punjabi a work whose pages are in Punjabi
function inView(el){ const r = el.getBoundingClientRect(); return r.width && r.top > 70 && r.bottom < innerHeight - 90; }
function firstVisible(sel){ const all = $$(sel); return all.find(inView) || all[0] || null; }
// the tour's first step finds the Sundarakāṇḍa part by its Hindi name, which does not change with the English spelling
function tourSteps(){
  return [
    {t: () => { const rows = $$('#orgList [data-open]'), k = PARTS.findIndex(p => (p.hi || '') === 'सुन्दरकाण्ड'); return (W && W.id === 'sundarkand' && k >= 0 && rows[k]) || rows[0]; }, allow: '#orgList .it', p: ST('tour_step_open'), done: () => CURVIEW === 'reader' && !!$('#rBody .verse')},
    {t: () => firstVisible('#rBody .verse .vtext .w'), allow: '#rBody .vtext .w', p: ST('tour_step_word'), done: () => $('#sheet').classList.contains('on')},
    {t: () => $('#sheet'), allow: '#sheet', p: ST('tour_step_drawer'), done: () => !$('#sheet').classList.contains('on'), top: true},
    {t: () => $('#reader .szp'), allow: '#reader .szp', p: ST('tour_step_larger'), enter: () => { TOUR.base = S.settings.size; }, done: () => S.settings.size > TOUR.base || (TOUR.tap && TOUR.base >= 34)},   // already at the largest: the tap is enough
    // A− is a step of its own: after A+, people reach for it
    {t: () => $('#reader .szm'), allow: '#reader .szm', p: ST('tour_step_smaller'), enter: () => { TOUR.base = S.settings.size; }, done: () => S.settings.size < TOUR.base || (TOUR.tap && TOUR.base <= 16)},   // already at the smallest: the tap is enough
    {t: () => { const [a, b] = capKinds().map(LK); return $('#rLayers [data-l="' + (layerOn(a) ? b : a) + '"]'); }, allow: '#rLayers [data-l="h"], #rLayers [data-l="e"], #rLayers [data-l="pa"], #rLayers [data-l="w"]', p: () => { const [a, b] = capKinds(), l = layerOn(LK(a)) ? b : a; return l === 'en' ? ST('tour_step_layer_english') : l === 'pa' ? ST('tour_step_layer_punjabi') : ST('tour_step_layer_hindi'); },
     enter: () => { TOUR.base = JSON.stringify(S.settings.layers); }, done: () => JSON.stringify(S.settings.layers) !== TOUR.base},
    {t: () => $('#rLayers [data-l="r"]'), allow: '#rLayers [data-l="r"]', p: ST('tour_step_recitation'), done: () => !!S.settings.recite},
    {t: () => firstVisible('#rBody .vbm'), allow: '#rBody .vbm', p: ST('tour_step_bookmark'),
     enter: () => { TOUR.bmAdded = false; }, done: () => !!TOUR.bmAdded},   // any bookmark made in this step — even one taken off and put back
    // search looks where the reader is (this part first, a chip widens it); the next step brings the reader back
    {t: () => $('#rSearch'), allow: '#rSearch', p: ST('tour_step_search'), done: () => CURVIEW === 'search'},
    {enter: () => { if (CURVIEW === 'search') history.back(); }, t: () => CURVIEW === 'reader' ? firstVisible('#rBody .vplay') : null, allow: '#rBody .vplay', p: ST('tour_step_play'), done: () => PL.on},
  ];
}
// while the tour runs, only what the current step asks for can be tapped (a ▶ on the work's page would start the audio
// and lose the tour); the tour's own bubble always works
document.addEventListener('click', e => {
  if (!TOUR || TOUR.k < 0) return; const x = tourSteps()[TOUR.k]; if (!x) return;
  if (e.target.closest('#cbub, #tour')) return;
  if (x.allow && e.target.closest(x.allow)){ TOUR.tap = true; return; }   // the step's own control was tapped
  e.preventDefault(); e.stopPropagation();
}, true);
function startTour(){
  closeTour(true); TOUR = {k: -1};
  $('#tourArt').innerHTML = '<div class="ta-om">ॐ</div>'; $('#tourT').textContent = ST('tour_welcome');
  $('#tourP').textContent = ST('tour_welcome_text');
  $('#tourDots').innerHTML = ''; $('#tourSkip').textContent = ST('tour_skip'); $('#tourNext').textContent = ST('tour_start');
  $('#tourSkip').onclick = () => closeTour(); $('#tourNext').onclick = async () => { $('#tour').hidden = true; await openWork(tourWork()); WS().org = 'k'; renderHome(); tourStep(0); };
  $('#tour').hidden = false;
}
function tourStep(k){
  const st = tourSteps(); if (!TOUR) return;
  if (k >= st.length){ return tourEnd(); }
  TOUR.k = k; TOUR.t0 = Date.now(); TOUR.tap = false; const x = st[k]; if (x.enter) x.enter();
  const el = x.t(); if (el && el.scrollIntoView && !x.top && !inView(el)) el.scrollIntoView({block: 'center'});
  $('#coach').hidden = false; $('#cbText').textContent = typeof x.p === 'function' ? x.p() : x.p; $('#cbStep').textContent = DEV(k + 1) + ' / ' + DEV(st.length);
  $('#cbBack').hidden = k === 0;
}
// ‹ Back: the step before. A step whose action is already in effect (the drawer already closed, recitation
// mode already on) would move on at once, so Back goes to the step before that one; the first step needs the work's page.
function tourBack(){
  if (!TOUR || TOUR.k <= 0) return; const st = tourSteps(); let k = TOUR.k - 1;
  if (!$('#sheet').classList.contains('on') && k === 2) k = 1;   // "close the drawer" needs an open drawer: back to "tap a word"
  if (k === 1 && $('#sheet').classList.contains('on')) closeSheet();   // "tap a word" needs a closed drawer, or it would count as done at once
  if (k === 6 && S.settings.recite) toggleRecite();             // back to recitation mode: turn it off so it can be tried again
  if (k === 0 && CURVIEW !== 'home') show('home');
  TOUR.k = -1; $('#cspot').style.opacity = 0; setTimeout(() => tourStep(k), 250);
}
// After ▶ the tour lets the verse play for 5 seconds, then takes the reader to the library with a parting message.
// Closing the player sooner ends it the same way.
function tourEnd(){ if (!TOUR) return; TOUR.k = -1; TOUR.waiting = true; TOUR.until = Date.now() + 5000; $('#coach').hidden = true; if (!PL.on) tourFinish(); }
function tourFinish(){
  if (S.settings.recite) toggleRecite();   // the meanings come back after the tour
  closeTour(); libPath = []; show('library');
  toastLight(ST('tour_complete'));
}
function closeTour(keep){ if (!keep) S.hinted = 1;  $('#tour').hidden = true; $('#coach').hidden = true; $('#tourSkip').hidden = false; TOUR = null; if (!keep){ S.settings.tour = 1; save(); } }
// keep the light on the step's spot as the page moves; move on when the step has been done (a step that cannot be shown is skipped)
setInterval(() => {
  if (TOUR && TOUR.waiting){ if (PL.on && Date.now() >= TOUR.until) stopAudio(); if (!PL.on) tourFinish(); return; }
  if (!TOUR || TOUR.k < 0) return; const x = tourSteps()[TOUR.k]; if (!x) return;
  if (x.done()){ const nx = TOUR.k + 1; TOUR.k = -1; $('#cspot').style.opacity = 0; setTimeout(() => tourStep(nx), 450); return; }
  const el = x.t(), sp = $('#cspot'), cb = $('#cbub');
  if (!el){ if (Date.now() - TOUR.t0 > 6000) tourStep(TOUR.k + 1); sp.style.opacity = 0; return; }
  const r = el.getBoundingClientRect(), pad = 6; sp.style.opacity = 1;
  Object.assign(sp.style, {left: (r.left - pad) + 'px', top: (r.top - pad) + 'px', width: (r.width + 2 * pad) + 'px', height: (r.height + 2 * pad) + 'px'});
  const below = x.top ? false : r.top < innerHeight / 2; cb.style.top = below ? Math.min(innerHeight - 160, r.bottom + 16) + 'px' : ''; cb.style.bottom = below ? '' : (x.top ? innerHeight - r.top + 16 : innerHeight - r.top + 16) + 'px';
}, 250);
$('#cbSkip').onclick = () => closeTour();
$('#cbBack').onclick = () => tourBack();

// keep only the shelves on the list (paths of shelf ids: "hinduism", "sikhism/gurbani/guru-arjan-dev/sukhmani-sahib")
function pruneLib(nodes, shelves){
  const want = shelves.map(x => x.split('/'));
  const walk = (ns, at) => ns.map(n => {
    const p = at.concat(n.id), whole = want.some(w => w.length <= p.length && w.every((x, k) => x === p[k]));
    if (whole) return n;
    if (!want.some(w => w.length > p.length && p.every((x, k) => x === w[k]))) return null;
    const kids = walk(n.children || [], p); return kids.length ? Object.assign({}, n, {children: kids}) : null;
  }).filter(Boolean);
  return walk(nodes, []);
}
/* ---------------- group paath: one device plays, the others follow ---------------- */
// People reading together (docs/PLAYBOOK.md §7, "Group paath"): one device, the leader's, plays the recording; every other
// device follows it, lighting and turning to the verse being recited from the leader's place in the recording and the verse
// times it already has. Only the leader's device plays (ten devices playing one recording in a room drift apart and echo),
// unless the leader turns on "Followers can also play audio" (for those joining from another place): each follower is then
// asked whether to play audio on its own device too, in step with the leader (Follow without audio is the default).
// The leader's device sends where it is (the work, the recording, the track, the time, playing or paused, the speed, the
// mode) through a small relay (tools/group/, a Cloudflare Worker), to the devices that joined with its 6-digit code or QR
// code; nothing about a reader is sent or kept.
// A code and a sitting are two things (the owner: a paath read 3 hours a day for days keeps one link and one QR code): the
// code stays the leader's, for its next sitting, until the leader ends the code (or no device is on it for 15 days); a sitting
// ends when the leader ends it for today, or after an hour with nothing playing, and every follower is then sent home with a
// way to join again. Nothing stays stuck: a device away from a sitting for 30 minutes is not put back in it by itself.
// The relay's address is apps/app.json → "group" (written in by build.py); without one, Group paath is not offered.
const GP_BACK = 30 * 60 * 1000;   // a refresh or a short absence keeps the device in its sitting; after this it is the normal app again
function gpOn(){ return !!GROUP_URL; }
function gpSave(){ try { if (GP.role) localStorage.setItem(GPK, JSON.stringify({role: GP.role, code: GP.code, key: GP.key, m: GP.m, at: Date.now(), prev: GP.prevAu, joined: !!GP.joined})); else localStorage.removeItem(GPK); } catch (e) {} }
function gpGet(k){ try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }
function gpPut(k, v){ try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) {} }
function gpMine(){ const o = gpGet(GPM); return o && /^\d{6}$/.test(o.code) && o.key ? o : null; }   // the leader's own code, kept for its next sitting
function gpLast(){ const o = gpGet(GPJ); return o && /^\d{6}$/.test(o.code) ? o.code : ''; }
function gpCode(){ const a = new Uint32Array(1); crypto.getRandomValues(a); return String(100000 + a[0] % 900000); }
function gpKey(){ const a = new Uint8Array(16); crypto.getRandomValues(a); return Array.from(a, b => b.toString(16).padStart(2, '0')).join(''); }
function gpLink(){ const app = new URLSearchParams(location.search).get('app'); return location.origin + location.pathname + '?join=' + GP.code + (app ? '&app=' + encodeURIComponent(app) : ''); }
function gpFmt(c){ return c.slice(0, 3) + ' ' + c.slice(3); }
function gpConnect(){
  clearTimeout(GP.retryT); if (!GP.role) return;
  let ws; try { ws = new WebSocket(GROUP_URL + '/s/' + GP.code + '?role=' + (GP.role === 'lead' ? 'lead&key=' + GP.key + '&m=' + GP.m : 'follow')); } catch (e) { gpRetry(); return; }
  GP.ws = ws;
  ws.onopen = () => { if (GP.ws !== ws) return; GP.live = true; GP.wait = 1000; GP.sent = null; GP.pongDue = 0; gpPing(); if (GP.role === 'lead') gpLead(true); gpUI(); };   // sent = null: the leader's state goes again, every 250 ms until a send gets through
  ws.onmessage = e => {
    if (GP.ws !== ws) return;
    if (e.data === 'pong'){ GP.pongDue = 0; const r = (performance.now() - GP.pingAt) / 2000; if (r > 0 && r < 1){ GP.rtts = GP.rtts.concat(r).slice(-5); GP.lat = Math.min(...GP.rtts); } return; }   // how late a state arrives: half the quickest of the last 5 round trips (one slow ping never sets it)
    let d; try { d = JSON.parse(e.data); } catch (x) { return; }
    if (d.type === 'count'){ GP.n = d.n; if (GP.role === 'lead' && d.n){ GP.joined = true; gpSave(); const o = gpMine(); if (o && o.code === GP.code && !o.used) gpPut(GPM, Object.assign({}, o, {used: 1})); } gpUI(); pSub(); }   // a code someone has joined is never changed again
    else if (d.type === 'mode' && GP.role === 'follow'){ GP.none = false; GP.on = true; gpPut(GPJ, {code: GP.code}); gpMode(d.m); }   // a code that answers is remembered ("Join … again")
    else if (d.type === 'state' && GP.role === 'follow') gpApply(d.s, performance.now() - Math.min(60000, Math.max(0, +d.age || 0)));   // age: a state kept by the relay for a device that joins later
    else if (d.type === 'wait' && GP.role === 'follow'){ GP.on = false; if (d.none){ if (gpLast() === GP.code) gpPut(GPJ, null); gpStop(ST('common_no_group_path_code')); return; } gpPut(GPJ, {code: GP.code}); gpBar(); gpUI(); }   // a code no leader holds: not joined (the owner: nothing stuck)
    else if (d.type === 'taken' && GP.role === 'lead') gpTaken();
    else if (d.type === 'away' && GP.role === 'follow') gpAway();   // the leader's device has gone (closed, locked, offline)
    else if (d.type === 'end') gpEnded(d.why);
  };
  ws.onclose = () => { if (GP.ws !== ws) return; GP.live = false; GP.ws = null; gpUI(); gpRetry(); };
}
// the network dropped: try again, a little later each time (1 s, 2 s, 4 s … 15 s)
function gpRetry(){ if (!GP.role) return; clearTimeout(GP.retryT); GP.retryT = setTimeout(gpConnect, GP.wait); GP.wait = Math.min(GP.wait * 2, 15000); }
// keep the connection open through mobile networks, and measure how long a message takes
function gpPing(){ if (GP.role) gpSave(); if (GP.ws && GP.live){ GP.pingAt = performance.now(); if (!GP.pongDue) GP.pongDue = GP.pingAt + 8000; try { GP.ws.send('ping'); } catch (e) {} } }
setInterval(gpPing, 15000);
// a ping not answered in 8 s: the connection is dead though it looks open (a mobile network can keep one so for minutes): drop
// it and connect again
function gpWatch(){ if (!GP.pongDue || performance.now() < GP.pongDue || !GP.ws) return; const ws = GP.ws; GP.ws = null; GP.live = false; GP.pongDue = 0; try { ws.close(); } catch (e) {} gpUI(); gpRetry(); }
setInterval(gpWatch, 1000);
// back on the screen (a device unlocked): check the connection at once
document.addEventListener('visibilitychange', () => { if (!document.hidden && GP.role) gpPing(); });
// the leader's place: the recording's time now, from the player's last report and the time since — never counting a pause
// (the last report before a pause is old when playing resumes: time counts from the resume) or a report older than 1.5 s
// (YouTube reports about 4 times a second while it plays)
function gpTime(){
  const t = playTime(), now = performance.now(); if (ytInfo.st === 1 && GP.lastSt !== 1) GP.playAt = now; GP.lastSt = ytInfo.st;
  const since = now - Math.max(ytInfo.at || 0, GP.playAt || 0); return t + (ytInfo.st === 1 && ytInfo.at && PL.seekT == null && since < 1500 ? RATE() * since / 1000 : 0);
}
function gpState(){
  if (!W) return null; const on = !!(PL.on && SRC.au && PL.snip == null && PL.cur >= 0);
  const s = {w: W.id, au: SRC.au ? SRC.au.meta.id : null, on: on ? 1 : 0, m: GP.m};
  if (on){ s.k = PL.t; s.t = Math.round(gpTime() * 100) / 100; s.p = ytInfo.st === 1 ? 1 : 0; s.r = RATE(); s.i = PL.cur; s.org = PL.org || 'k'; s.l = Math.round(GP.lat * 1000) / 1000; }   // l: how long this takes to reach the relay
  return s;
}
// sent when something changes (the work, the recording, play or pause, the speed, a seek: the time is not where the last state
// puts it), and every 5 s while it plays (30 s otherwise), so a device that missed a message, or got one late, catches up
function gpLead(force){
  if (GP.role !== 'lead' || !GP.live) return; const s = gpState(); if (!s) return;
  const o = GP.sent, now = performance.now();
  const moved = o && s.on && o.on && o.k === s.k ? Math.abs(s.t - (o.t + (o.p ? o.r * (now - GP.sentAt) / 1000 : 0))) > 0.25 : true;
  const changed = !o || ['w', 'au', 'on', 'k', 'p', 'r'].some(k => o[k] !== s[k]) || (s.on && moved);
  if (!force && !changed && now - GP.sentAt < (s.on && s.p ? 5000 : 30000)) return;
  try { GP.ws.send(JSON.stringify({type: 'state', s})); GP.sent = s; GP.sentAt = now; } catch (e) {}
}
setInterval(() => gpLead(false), 250);
// a follower: the leader's state comes in; open its work and recording, and light its verse from its time
// a state is used only when it is well formed: a work on this library's shelf, finite numbers (the relay passes on what the
// leader's device sends, and a page must never break on it)
function gpValid(s){
  if (!s || typeof s.w !== 'string' || !/^[a-z0-9-]{1,80}$/.test(s.w) || workPath(s.w) === s.w) return false;
  if (s.m != null && s.m !== 'room' && s.m !== 'apart') return false;
  return !s.on || (Number.isInteger(s.k) && Number.isInteger(s.i) && [s.t, s.r].every(Number.isFinite) && s.r >= 0.25 && s.r <= 4 && (s.org == null || typeof s.org === 'string'));
}
async function gpApply(s, at){
  if (!gpValid(s)) return;
  if (s.m) gpMode(s.m);
  GP.s = s; GP.sAt = at; GP.lastAt = performance.now(); GP.away = false; GP.none = false; GP.on = true;
  if (s.on) GP.base = {t: s.t, at: at - (GP.lat + Math.min(2, Math.max(0, +s.l || 0))) * 1000, p: s.p, r: s.r};
  if (GP.busy){ GP.again = true; return; } GP.busy = true;
  try {
    const was = GP.last || {}; GP.last = s;
    if (!W || W.id !== s.w){ GP.opened = false; await openWork(s.w, true); }
    if (!W || W.id !== s.w) return;
    if (s.au && (!SRC.au || SRC.au.meta.id !== s.au)){   // the leader's recording (this device's own choice comes back on leaving)
      const c = S.src[W.id] = S.src[W.id] || {}; if (!(W.id in GP.prevAu)){ GP.prevAu[W.id] = c.au || null; gpSave(); } c.au = s.au; save(); await loadSources('au');
    }
    if (s.on && SRC.au && AUT[s.k] && AUT[s.k].length){
      PL.on = true; PL.t = s.k; PL.org = isOrg(s.org) ? s.org : 'k'; PL.end = null; PL.one = false; PL.snip = null; PL.seekT = null; PL.whole = false;
      if (!GP.hear){ ytOK = true; ytInfo.st = s.p ? 1 : 2; }
      // the reader opens at the leader's verse on joining, when the leader starts playing and in another work; after that the
      // reader may look elsewhere ("↑ Go to …" brings the verse back)
      if (!GP.opened || !was.on || was.w !== s.w){ GP.opened = true; PL.cur = -1; openReader(s.org || 'k', IT[s.i] ? s.i : firstAu(0, IT.length - 1)); }
      wake(true); gpTick();
    } else if (PL.on){ PL.on = false; if (GP.hear) ytPost('pauseVideo'); $$('#rBody .verse.now').forEach(v => v.classList.remove('now')); $('#pJump').hidden = true; }
    if (!s.on && was.w !== s.w) show('home');   // another work, nothing playing yet: its page (never the last work's pages under the new one)
    gpBar();
  } finally { GP.busy = false; if (GP.again){ GP.again = false; gpApply(GP.s, GP.sAt); } }   // the newest state, timed from when it came
}
// every 300 ms on a following device (tick): the leader's time now, the verse it is on; a device that plays the sound keeps
// its own recording in step
function gpTick(){
  gpBar(); const b = GP.base; if (!b || !PL.on || !SRC.au || !AUT[PL.t] || !AUT[PL.t].length) return;
  if (b.p && performance.now() - GP.lastAt > 16000) gpAway();   // nothing from a playing leader for 16 s (it sends every 5 s)
  const time = b.t + (b.p ? b.r * (performance.now() - b.at) / 1000 : 0);
  if (GP.hear) gpHearSync(time); else { ytInfo.t = time; ytInfo.at = performance.now(); ytInfo.st = b.p ? 1 : 2; }
  const i = curAt(time), show = i;
  setCur(show); followLines(show, time, SRC.au.lineSet[IT[show].id] ? lineAt(show, time) : null);
  partBar(show, time, null);   // the leader's bar, over the part being heard
}
// a follower that plays the sound: its own YouTube player on the leader's recording, at the leader's place (checked every
// tick). A drift is put right by moving to the leader's place (the owner: as ⏭ puts everyone in step):
// - at the start of each verse, where the pause between verses hides the move, when it is more than 0.25 s;
// - at any moment when it is more than a second (a stalled network, an advertisement), at most every 3 s.
// A move takes the player a moment, so it aims ahead by this device's own lead: 1.5 s after each move, where it landed
// against the leader corrects the lead for the next one (it starts at 0.3 s).
function gpHearSync(time){
  const b = GP.base, now = performance.now(), tr = SRC.au.tracks[PL.t], since = now - (GP.seekAt || 0);
  if (!b.p || GP.away){ if (ytInfo.st === 1 || ytInfo.st === 3) ytPost('pauseVideo'); return; }
  if (ytVid !== tr.yt || !ytFrame()){ if (since > 900){ ytLoad(tr.yt, time + 1); GP.seekAt = now; GP.calAt = 0; } return; }   // loading takes a moment: start a little ahead
  if (!ytOK || ytInfo.st === 3) return;   // still loading, or buffering: it plays on by itself
  if (ytInfo.st !== 1){ if (since > 900) gpSeek(time, now); return; }
  const off = ytInfo.t + (ytInfo.at ? b.r * (now - ytInfo.at) / 1000 : 0) - time;   // > 0: this device is ahead
  if (GP.calAt && now >= GP.calAt){ GP.calAt = 0; if (Math.abs(off) < 1) GP.lead = Math.max(0, Math.min(1.2, (GP.lead == null ? 0.3 : GP.lead) - 0.7 * off)); }
  const a = AUT[PL.t], v = curAt(time), at = a.find(x => x[0] === v), start = at ? at[1] : -1;
  const fresh = v !== GP.hv; if (fresh) GP.hv = v;
  if (fresh && start >= 0 && time - start < 0.8 && Math.abs(off) > 0.25 && since > 1500){ gpSeek(time, now); return; }   // a new verse has just begun
  if (Math.abs(off) > 1 && since > 3000) gpSeek(time, now);
}
function gpSeek(time, now){ ytPost('seekTo', [time + (GP.lead == null ? 0.3 : GP.lead), true]); if (ytInfo.st !== 1) ytPost('playVideo'); GP.seekAt = now; GP.calAt = now + 1500; }
// the leader's device has gone (closed, locked, offline): the light stops where the recording was, until it is back
function gpAway(){ const b = GP.base; if (b && b.p) GP.base = {t: b.t + b.r * (performance.now() - b.at) / 1000, at: performance.now(), p: 0, r: b.r}; GP.away = true; if (GP.hear) ytPost('pauseVideo'); gpBar(); }
// the sitting's mode, from the relay or the leader's state. "room": this device never plays. "apart": it asks once, on
// joining, whether to play the sound here (the answer is a tap, which also lets the browser start the sound)
function gpMode(m){
  const was = GP.m; GP.m = m === 'apart' ? 'apart' : 'room';
  if (GP.m === 'room' && GP.hear){ GP.hear = false; gpQuiet(); }
  if (GP.role === 'follow' && GP.m === 'apart' && GP.hear == null && !GP.asked){ GP.asked = true; gpAsk(); }
  if (was !== GP.m){ gpBar(); gpUI(); }
}
function gpAsk(){
  $('#toast').classList.remove('on', 'act');   // "Joining…" must not cover the answers
  openSheet('<h2 class="gph">' + ST('group_path_join_audio_question') + '</h2><p class="gpi">' + ST('group_path_join_audio_hint') + '</p><div class="rates gpask">' +
    '<button class="btn" data-hear="0">' + ST('group_path_following_without_audio') + '</button>' +   // the default, first (the owner): no echo in a room
    '<button class="btn ghost" data-hear="1">' + ST('group_path_following_with_audio') + '</button></div>');
  $$('#sheetBody [data-hear]').forEach(x => x.onclick = () => { closeSheet(); gpHear(x.dataset.hear === '1'); });
}
function gpHear(on){
  if (GP.role !== 'follow') return;
  GP.hear = !!on && GP.m === 'apart'; GP.seekAt = 0; GP.calAt = 0; GP.hv = null;
  if (!GP.hear) gpQuiet(); else if (PL.on) gpTick();
  gpSave(); gpBar(); gpUI();
}
function gpQuiet(){ ytPost('pauseVideo'); $('#ytBox').innerHTML = ''; ytVid = ''; ytOK = !!GP.base; if (GP.base) ytInfo.st = GP.base.p ? 1 : 2; }
// a follower tapped ▶: in a room, only the leader's device plays; elsewhere, it may play the sound here instead
function gpNoPlay(){
  if (GP.m === 'apart' && !GP.hear){ toastAct(ST('group_path_following_audio_leader'), ST('group_path_following_with_audio'), () => gpHear(true)); return; }
  toast(ST('group_path_following_audio_leader_only'));
}
// a following device's bar: what is recited, and that it follows (no controls: the leader plays, pauses and moves on); a device
// that plays the sound shows its video too
function gpBar(){
  if (GP.role !== 'follow') return;
  $('#player').hidden = false; $('#player').classList.add('follow'); $('#player').classList.toggle('hear', !!GP.hear); document.body.classList.add('playing', 'gpf');
  if (!PL.on) $('#pVerse').textContent = ST('group_path_title');
  pSub(); gpStLine($('#gpBody .gpst'));   // the open sheet's status line follows too
}
function gpCount(){ return GP.n ? STN('group_path_lead_device_count', GP.n) : ST('group_path_lead_nobody'); }   // the leader's bar and sheet, in the same words
// a follower may go to the verse being recited (from the library, a work's page or the Group paath sheet)
function gpGo(){ return GP.role === 'follow' && GP.live && !GP.none && !GP.away && PL.on && PL.cur >= 0 && CURVIEW !== 'reader'; }
// the Group paath sheet's status line: as the player's, with "Go to verse ›" a button that closes the sheet and opens the verse
function gpStLine(st){
  if (!st) return; st.textContent = gpSub(true); if (!gpGo()) return;
  const b = document.createElement('button'); b.type = 'button'; b.className = 'gpgo'; b.textContent = ST('common_go_to_verse');
  b.onclick = () => { closeSheet(); toPlaying(); }; st.append(' · ', b);
}
function gpSub(bare){   // the player's small line in a group paath (bare: without "Go to verse ›", which the sheet makes a button)
  if (GP.role === 'lead') return ST('player_group_path') + (GP.live ? gpCount() : ST('common_connecting'));
  if (GP.role !== 'follow') return '';
  if (!GP.live) return ST('common_connecting');
  if (GP.none) return ST('common_no_group_path_code');
  if (GP.away) return ST('group_path_following_leader_away');
  if (!PL.on) return ST('group_path_following_waiting');
  return (GP.base && GP.base.p ? ST('group_path_following_on') + (GP.hear ? ST('group_path_following_playing_here') : '') : ST('group_path_following_paused')) + (!bare && CURVIEW !== 'reader' ? ST('player_group_path_go_to_verse') : '');
}
// start leading (m: "room" or "apart", with the leader's own code) or join (a follower; hear is asked when the mode is known)
function gpStart(role, code, m){
  const own = gpMine(); if (role === 'follow' && own && own.code === code){ toast(ST('group_path_join_own_code_link')); return; }   // a leader never follows itself
  if (GP.role) gpStop();
  GP.role = role; GP.code = code; GP.on = false; GP.n = 0; GP.sent = null; GP.s = null; GP.base = null; GP.opened = false; GP.last = null; GP.away = false; GP.none = false; GP.wait = 1000; GP.pongDue = 0; GP.asked = false; GP.joined = false;
  if (role === 'lead'){ const o = gpMine(); GP.key = o && o.code === code ? o.key : gpKey(); GP.m = m === 'apart' ? 'apart' : 'room'; gpPut(GPM, {code, key: GP.key, m: GP.m}); }   // the code keeps its answer for the next sitting
  else { GP.key = ''; GP.m = 'room'; GP.hear = null; }
  gpSave(); gpConnect();
  if (role === 'follow'){ if (PL.on) stopAudio(); gpBar(); toast(ST('group_path_join_joining')); }
  gpUI(); pSub();
}
// leave (a follower) or end (the leader: 4100 ends today's sitting, the code staying the leader's; 4101 ends the code too).
// msg: the white capsule's words, when the sitting was ended elsewhere; again: the code to offer "Join again" for
function gpStop(msg, how, again){
  const role = GP.role, ws = GP.ws; if (!role) return;
  GP.role = null; GP.ws = null; GP.live = false; GP.n = 0; GP.away = false; GP.hear = false; clearTimeout(GP.retryT); gpSave();
  try { if (ws) ws.close(role === 'lead' ? (how === 'code' ? 4101 : 4100) : 1000, 'bye'); } catch (e) {}
  if (role === 'lead' && how === 'code') gpPut(GPM, null);
  if (role === 'follow'){
    $('#player').classList.remove('follow', 'hear'); document.body.classList.remove('gpf'); PL.on = false; ytOK = false; ytInfo = {t: 0, st: -1, d: 0}; stopAudio(); wake(false);
    gpGiveBack();
  }
  gpUI(); pSub();
  if (msg && again) toastAct(msg, ST('group_path_following_join_again'), () => gpStart('follow', again)); else if (msg) toastLight(msg, 6000);
}
// a code nobody has joined yet, today or before: the leader may still change it (the owner: a code people know never changes)
function gpNew(){ const o = gpMine(); return GP.role === 'lead' && GP.n === 0 && !(o && o.code === GP.code && o.used); }
// the leader takes a code of its own choosing (only before anyone has joined): the code it had is let go, the new one is
// tried; one another leader holds says so in red, and the code before comes back
function gpOwnCode(c){
  if (c.length !== 6){ gpJoinErr(ST('group_path_code_needed')); return; }
  if (c === GP.code){ GP.edit = false; gpUI(); return; }
  GP.prevCode = {code: GP.code, key: GP.key, m: GP.m}; const m = GP.m;
  gpStop('', 'code'); GP.chosen = true; GP.edit = false; GP.err = ''; gpStart('lead', c, m);
}
// the leader changes its answer to "Is anyone joining from another place?": kept with the code, and the sitting goes on in
// the new mode (its device connects again with it; the relay tells the followers, who are asked about sound, or lose it)
function gpSetMode(m){
  if (GP.role !== 'lead') return; GP.m = m === 'apart' ? 'apart' : 'room';
  const o = gpMine(); if (o && o.code === GP.code) gpPut(GPM, Object.assign({}, o, {m: GP.m}));
  gpSave(); gpConnect(); gpUI();
}
// a follower's ✕: it leaves, with a way back (the owner: an undo, not a question)
function gpLeave(){ const c = GP.code; gpStop(); toastAct(ST('group_path_following_left'), ST('group_path_following_join_again'), () => gpStart('follow', c)); }
// the relay ended the sitting: the leader ended it for today or ended the code, or nothing played for an hour
function gpEnded(why){
  const c = GP.code, role = GP.role; GP.ws = null;
  if (role === 'lead'){ gpStop(ST('group_path_idle_end'), 'end'); return; }
  if (why === 'idle') gpStop(ST('group_path_idle_end'), '', c);
  else if (why === 'code') gpStop(ST('group_path_following_code_deleted'));
  else gpStop(ST('group_path_following_ended'));
}
// the code is held by another leader: one this leader just chose ("choose another"), or its own kept code, let go after 15 days
// unused and taken since (a new one, said so)
function gpTaken(){
  const chosen = GP.chosen; GP.chosen = false; const m = GP.m;
  try { GP.ws && GP.ws.close(); } catch (e) {} GP.ws = null; GP.role = null; gpSave(); gpPut(GPM, null);
  if (chosen){ const p = GP.prevCode; GP.prevCode = null; if (p) gpPut(GPM, p); gpStart('lead', p ? p.code : gpCode(), m); GP.edit = true; openSheet('<div id="gpBody"></div>'); gpUI(); gpJoinErr(ST('group_path_lead_code_taken')); return; }
  gpStart('lead', gpCode(), m); toast(ST('group_path_lead_code_expired') + gpFmt(GP.code));
}
// the recordings a following device was given for each work go back to its own choices (on leaving, or on a later start when
// the sitting has lapsed)
function gpGiveBack(prev){
  const p = prev || GP.prevAu; GP.prevAu = {}; let cur = false;
  for (const w in p){ const c = S.src[w] = S.src[w] || {}; if (p[w]) c.au = p[w]; else delete c.au; if (W && W.id === w) cur = true; }
  if (Object.keys(p).length){ save(); if (cur) loadSources('au'); }
}
// ☰ › Group paath: start one (the leader, inside a work with a recording: its own code, and where everyone is), join one by
// its code (or the last one again), or the one this device is in
function gpSheet(){
  openSheet('<div id="gpBody"></div>'); GP.edit = false; GP.err = ''; gpUI();
}
function gpUI(){
  const box = $('#gpBody'); if (!box) return;
  const h = '<h2 class="gph">' + ST('group_path_title') + '</h2>';
  if (GP.role === 'lead'){
    // ‹ Back while no one has joined this sitting (the owner: a Start tapped by mistake must undo, never trap): it ends the
    // sitting quietly, nobody to tell, and goes back to Join; once anyone has joined, End says what it does
    const undo = !GP.joined && !GP.n;
    box.innerHTML = (undo ? '<div class="gptop"><button class="lnk gpback" id="gpLeadBack">‹ ' + ST('common_back') + '</button>' + h + '</div>' : h) + '<p class="gpi">' + ST('group_path_lead_hint') + '</p>' +
      '<div class="gpqr">' + qrSVG(gpLink(), ST('group_path_lead_qr')) + '</div>' +
      (GP.edit && gpNew()
        ? '<div class="gpcoderow"><button class="gpshare gpl" id="gpEditNo" aria-label="' + ST('common_cancel') + '"><svg><use href="#i-x"/></svg></button><input class="gpcode gpcodein" id="gpOwn" inputmode="numeric" autocomplete="off" maxlength="7" value="' + gpFmt(GP.code) + '" aria-label="' + ST('group_path_lead_own_code') + '" aria-describedby="gpErr"><button class="gpshare" id="gpUse" aria-label="' + ST('group_path_lead_use_code') + '"><svg><use href="#i-ok"/></svg></button></div><p class="gperr" id="gpErr" role="alert">' + esc(GP.err || '') + '</p>'
        : '<div class="gpcoderow">' + (gpNew() ? '<button class="gpshare gpl" id="gpOwnCode" aria-label="' + ST('group_path_lead_choose_code') + '"><svg><use href="#i-edit"/></svg></button>' : '<span></span>') + '<span class="gpcode">' + gpFmt(GP.code) + '</span><button class="gpshare" id="gpShare" aria-label="' + ST('group_path_lead_share') + '"><svg><use href="#i-share"/></svg></button></div>') +
      '<p class="gpst">' + (GP.live ? gpCount() : ST('common_connecting')) + '</p>' +
      '<div class="gpjoinv"><button class="btn ghost" id="gpEnd">' + (GP.n ? ST('group_path_lead_disconnect') : ST('group_path_lead_end')) + '</button></div>' +   // says what it does: with followers, it disconnects them   // ends today's group paath: followers go home, the code stays (the owner)
      '<p class="small muted gpkeep">' + ST('group_path_lead_code_kept', {code: gpFmt(GP.code)}) + '<button class="lnk gpdel" id="gpEndCode">' + ST('group_path_lead_delete_code') + '</button></p>' +
      '<div class="gpsw">' + sw('gpMode', ST('group_path_lead_follower_audio'), '', GP.m === 'apart') + '</div>';
    if ($('#gpShare')) $('#gpShare').onclick = gpShare;
    if ($('#gpLeadBack')) $('#gpLeadBack').onclick = () => { gpStop(); GP.err = ''; gpUI(); };
    if ($('#gpOwnCode')) $('#gpOwnCode').onclick = () => { GP.edit = true; gpUI(); const i = $('#gpOwn'); i.focus(); i.select(); };
    if ($('#gpEditNo')) $('#gpEditNo').onclick = () => { GP.edit = false; GP.err = ''; gpUI(); };
    if ($('#gpUse')){ const use = () => gpOwnCode(($('#gpOwn').value || '').replace(/\D/g, '')); $('#gpUse').onclick = use; $('#gpOwn').onkeydown = e => { if (e.key === 'Enter') use(); }; gpDigits($('#gpOwn'), $('#gpUse')); }
    $('#gpMode').onchange = e => gpSetMode(e.target.checked ? 'apart' : 'room');
    $('#gpEnd').onclick = () => { const had = GP.n; closeSheet(); gpStop(); toast(had ? ST('group_path_lead_disconnected') : ST('group_path_lead_ended')); };
    $('#gpEndCode').onclick = () => askYes(ST('group_path_lead_delete_code_question', {code: gpFmt(GP.code)}), ST('group_path_lead_delete_code'), () => { gpStop('', 'code'); toast(ST('group_path_lead_code_deleted')); });
    return;
  }
  if (GP.role === 'follow'){
    box.innerHTML = h + '<div class="gpcode">' + gpFmt(GP.code) + '</div><p class="gpst"></p>' +
      '<p class="gpi">' + (GP.hear ? ST('group_path_following_audio_here') : ST('group_path_following_audio_leader_note')) + '</p>' +
      '<div class="acts gpacts">' + (GP.m === 'apart' ? '<button class="btn" id="gpSound">' + (GP.hear ? ST('group_path_following_without_audio') : ST('group_path_following_with_audio')) + '</button>' : '') +
      '<button class="btn ghost" id="gpLeave">' + ST('group_path_following_leave') + '</button></div>';
    gpStLine($('#gpBody .gpst'));
    if ($('#gpSound')) $('#gpSound').onclick = () => gpHear(!GP.hear);
    $('#gpLeave').onclick = () => { closeSheet(); gpLeave(); };
    return;
  }
  // not in one (the owner: Join is the default, most people join and one leads): the code box (the last code joined
  // already in it) and Join; under it, small, "Lead a group paath from this device", which starts leading at once (a kept
  // code with its setting, a new one in a room, the safer default; the leader's toggle opens it), with ‹ Back until
  // someone joins. A group paath starts anywhere, the library too: followers wait until the leader plays.
  const mine = gpMine(), last = gpLast();
  box.innerHTML = '<div class="gptop">' + h + '</div><div class="gpstep"><p class="gpi">' + ST('group_path_join_hint') + '</p>' +
    '<div class="gpjoinv"><input id="gpIn" inputmode="numeric" autocomplete="off" maxlength="7" value="' + (last ? gpFmt(last) : '') + '" placeholder="' + ST('group_path_code_needed') + '" aria-label="' + ST('group_path_join_code_label') + '" aria-describedby="gpErr">' +
    '<p class="gperr" id="gpErr" role="alert">' + esc(GP.err || '') + '</p><button class="btn" id="gpJoin">' + ST('group_path_join_button') + '</button></div>' +
    '<div class="gpor"><span></span>' + ST('group_path_join_or') + '<span></span></div><button class="lnk gplead" id="gpGoStart">' + ST('group_path_join_lead') + '</button></div>';
  const join = () => gpTryJoin(($('#gpIn').value || '').replace(/\D/g, ''));
  $('#gpJoin').onclick = join; $('#gpIn').onkeydown = e => { if (e.key === 'Enter') join(); };
  gpDigits($('#gpIn'), $('#gpJoin'));
  $('#gpGoStart').onclick = () => { GP.chosen = false; GP.edit = false; GP.err = ''; if (mine) gpStart('lead', mine.code, mine.m || 'room'); else gpStart('lead', gpCode(), 'room'); };
}
// Join from the sheet: the code is checked while the sheet is open (the owner: a code that cannot be joined is said in red
// under its box, which keeps it for correcting; the sheet closes only for a group paath that is there). again: the
// last code joined, kept in the box, is forgotten when no longer there
// a code box takes digits only, at most 6, shown as 123 456; its button waits for all 6 (the owner: no error to make)
function gpDigits(inp, btn){
  const fix = () => { const d = (inp.value || '').replace(/\D/g, '').slice(0, 6), v = d.length > 3 ? d.slice(0, 3) + ' ' + d.slice(3) : d; if (inp.value !== v) inp.value = v; if (btn) btn.disabled = d.length !== 6; gpJoinErr(''); };
  inp.addEventListener('input', fix); const kept = GP.err; fix(); if (kept) gpJoinErr(kept);
}
function gpJoinErr(msg){ GP.err = msg; const e = $('#gpErr'), i = $('#gpIn') || $('#gpOwn'); if (e) e.textContent = msg; if (i) i.classList.toggle('bad', !!msg); }   // kept in GP.err: a redraw (a reconnection) keeps it
async function gpTryJoin(c){
  if (c.length !== 6){ gpJoinErr(ST('group_path_code_needed')); return; }
  const own = gpMine(); if (own && own.code === c){ gpJoinErr(ST('group_path_join_own_code')); return; }
  const b = $('#gpJoin'); if (b) b.disabled = true; gpJoinErr(''); const st = $('#gpErr'); if (st) st.textContent = ST('group_path_join_checking');
  const r = await gpProbe(c); if (b) b.disabled = false;
  if (!$('#gpBody')) return;   // the sheet was closed meanwhile
  if (r === 'ok'){ closeSheet(); gpStart('follow', c); return; }
  if (r === 'none'){ if (gpLast() === c) gpPut(GPJ, null); gpJoinErr(ST('common_no_group_path_code')); if ($('#gpIn')) $('#gpIn').focus(); return; }
  gpJoinErr(ST('group_path_join_failed'));
}
// ask the relay whether a group paath holds this code: 'ok' (one is there, started or waiting for its leader), 'none' (no
// leader holds it), or 'error' (the relay could not be reached in 8 s)
function gpProbe(c){
  return new Promise(res => {
    let ws, done = false; const end = r => { if (done) return; done = true; clearTimeout(t); try { ws && ws.close(1000, 'probe'); } catch (e) {} res(r); };
    const t = setTimeout(() => end('error'), 8000);
    try { ws = new WebSocket(GROUP_URL + '/s/' + c + '?role=follow'); } catch (e) { end('error'); return; }
    ws.onmessage = e => { let d; try { d = JSON.parse(e.data); } catch (x) { return; } if (d.type === 'wait') end(d.none ? 'none' : 'ok'); else if (d.type === 'mode' || d.type === 'state') end('ok'); };
    ws.onerror = () => end('error'); ws.onclose = () => end('error');
  });
}
async function gpShare(){
  const link = gpLink(), text = ST('group_path_lead_share_text') + link;
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the phone's own share sheet
  try { if (navigator.share){ await navigator.share({title: ST('group_path_title'), text}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(link); toast(ST('common_link_copied')); } catch (e) { toast(link); }
}
// a link with ?join=<code> joins at once (the code leaves the address bar); a refresh or a short absence (30 minutes) keeps the
// device in the sitting it was in; after longer it is the normal app again, with "Join again" under ☰ (the owner: nothing
// stays stuck for someone who forgot). A follower that played the sound is asked again (the browser needs a tap for sound).
function gpBoot(){
  if (!gpOn()) return false;
  const q = new URLSearchParams(location.search), j = (q.get('join') || '').replace(/\D/g, '');
  if (q.has('join')){ q.delete('join'); history.replaceState(history.state, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash); }
  if (j.length === 6){ gpStart('follow', j); return GP.role === 'follow'; }
  const o = gpGet(GPK);
  // a sitting the leader started and no one joined is not brought back (the owner: opening the app later must not land on
  // a QR code nobody asked for); one with followers is, a refresh must not drop them
  if (o && o.role && /^\d{6}$/.test(o.code) && Date.now() - o.at < GP_BACK && (o.role === 'follow' || o.joined)){
    GP.role = o.role; GP.joined = !!o.joined; GP.code = o.code; GP.key = o.key || ''; GP.m = o.m === 'apart' ? 'apart' : 'room'; GP.hear = o.role === 'follow' ? null : false; GP.asked = false; GP.prevAu = o.prev || {};
    gpConnect(); if (o.role === 'follow') gpBar(); pSub(); return o.role === 'follow';
  }
  if (o){ gpGiveBack(o.prev || {}); try { localStorage.removeItem(GPK); } catch (e) {} }   // a sitting this device was away from: its own recordings back
  return false;
}
// A QR code for a short link (the group paath's join link): byte mode, error correction M, versions 1–10, the mask with the
// lowest penalty (ISO/IEC 18004). Returns the module matrix (true = dark).
function qrMatrix(text){
  const ECC = [0, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26], BLK = [0, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5];
  const rawMods = v => { let r = (16 * v + 128) * v + 64; if (v >= 2){ const n = Math.floor(v / 7) + 2; r -= (25 * n - 10) * n - 55; if (v >= 7) r -= 36; } return r; };
  const dataCw = v => Math.floor(rawMods(v) / 8) - ECC[v] * BLK[v];
  const mul = (x, y) => { let z = 0; for (let i = 7; i >= 0; i--){ z = (z << 1) ^ ((z >>> 7) * 0x11D); z ^= ((y >>> i) & 1) * x; } return z; };
  const rsDiv = deg => { const r = new Array(deg).fill(0); r[deg - 1] = 1; let root = 1;
    for (let i = 0; i < deg; i++){ for (let j = 0; j < deg; j++){ r[j] = mul(r[j], root); if (j + 1 < deg) r[j] ^= r[j + 1]; } root = mul(root, 2); } return r; };
  const rsRem = (data, div) => { const r = div.map(() => 0); data.forEach(b => { const f = b ^ r.shift(); r.push(0); div.forEach((c, i) => { r[i] ^= mul(c, f); }); }); return r; };
  const bytes = Array.from(new TextEncoder().encode(text));
  let v = 1; while (v <= 10 && 12 + (v < 10 ? 0 : 8) + bytes.length * 8 > dataCw(v) * 8) v++;
  if (v > 10) throw new Error('too long for a QR code here');
  const bits = [], put = (x, n) => { for (let i = n - 1; i >= 0; i--) bits.push((x >>> i) & 1); };
  put(4, 4); put(bytes.length, v < 10 ? 8 : 16); bytes.forEach(b => put(b, 8));
  const cap = dataCw(v) * 8; put(0, Math.min(4, cap - bits.length)); put(0, (8 - bits.length % 8) % 8);
  for (let p = 0xEC; bits.length < cap; p ^= 0xEC ^ 0x11) put(p, 8);
  const data = []; for (let i = 0; i < bits.length; i += 8){ let b = 0; for (let j = 0; j < 8; j++) b = (b << 1) | bits[i + j]; data.push(b); }
  // error correction, block by block, then interleaved
  const nb = BLK[v], ec = ECC[v], raw = Math.floor(rawMods(v) / 8), nShort = nb - raw % nb, sLen = Math.floor(raw / nb), div = rsDiv(ec), blocks = [];
  for (let i = 0, k = 0; i < nb; i++){ const dat = data.slice(k, k += sLen - ec + (i < nShort ? 0 : 1)), e = rsRem(dat, div); if (i < nShort) dat.push(0); blocks.push(dat.concat(e)); }
  const cw = []; for (let i = 0; i < blocks[0].length; i++) blocks.forEach((b, j) => { if (i !== sLen - ec || j >= nShort) cw.push(b[i]); });
  // the function patterns
  const N = 4 * v + 17, M = [], F = [];
  for (let y = 0; y < N; y++){ M.push(new Array(N).fill(false)); F.push(new Array(N).fill(false)); }
  const setF = (x, y, d) => { M[y][x] = d; F[y][x] = true; };
  for (let i = 0; i < N; i++){ setF(6, i, i % 2 === 0); setF(i, 6, i % 2 === 0); }
  [[3, 3], [N - 4, 3], [3, N - 4]].forEach(([x, y]) => { for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++){ const d = Math.max(Math.abs(dx), Math.abs(dy)), xx = x + dx, yy = y + dy; if (xx >= 0 && xx < N && yy >= 0 && yy < N) setF(xx, yy, d !== 2 && d !== 4); } });
  if (v > 1){ const n = Math.floor(v / 7) + 2, step = Math.ceil((v * 4 + 4) / (n * 2 - 2)) * 2, pos = [6]; for (let p = N - 7; pos.length < n; p -= step) pos.splice(1, 0, p);
    pos.forEach((x, i) => pos.forEach((y, j) => { if ((i === 0 && j === 0) || (i === 0 && j === n - 1) || (i === n - 1 && j === 0)) return; for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) setF(x + dx, y + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1); })); }
  const fmt = mask => { const d = mask; let r = d; for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537); const b = ((d << 10) | r) ^ 0x5412, g = i => ((b >>> i) & 1) === 1;   // level M: 00
    for (let i = 0; i <= 5; i++) setF(8, i, g(i)); setF(8, 7, g(6)); setF(8, 8, g(7)); setF(7, 8, g(8)); for (let i = 9; i < 15; i++) setF(14 - i, 8, g(i));
    for (let i = 0; i < 8; i++) setF(N - 1 - i, 8, g(i)); for (let i = 8; i < 15; i++) setF(8, N - 15 + i, g(i)); setF(8, N - 8, true); };
  fmt(0);
  if (v >= 7){ let r = v; for (let i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1F25); const b = (v << 12) | r;
    for (let i = 0; i < 18; i++){ const d = ((b >>> i) & 1) === 1, a = N - 11 + i % 3, c = Math.floor(i / 3); setF(a, c, d); setF(c, a, d); } }
  // the data, in two-column zigzags from the bottom right
  for (let right = N - 1, i = 0; right >= 1; right -= 2){ if (right === 6) right = 5;
    for (let vert = 0; vert < N; vert++) for (let j = 0; j < 2; j++){ const x = right - j, up = ((right + 1) & 2) === 0, y = up ? N - 1 - vert : vert;
      if (!F[y][x] && i < cw.length * 8){ M[y][x] = ((cw[i >>> 3] >>> (7 - (i & 7))) & 1) === 1; i++; } } }
  const MASK = [(x, y) => (x + y) % 2 === 0, (x, y) => y % 2 === 0, x => x % 3 === 0, (x, y) => (x + y) % 3 === 0, (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0,
    (x, y) => x * y % 2 + x * y % 3 === 0, (x, y) => (x * y % 2 + x * y % 3) % 2 === 0, (x, y) => ((x + y) % 2 + x * y % 3) % 2 === 0];
  const apply = k => { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) if (!F[y][x] && MASK[k](x, y)) M[y][x] = !M[y][x]; };
  // penalty: runs of five or more, 2×2 blocks, finder-like patterns, dark/light balance
  const penalty = () => { let p = 0, dark = 0; const line = get => { let run = 1; for (let i = 1; i <= N; i++){ if (i < N && get(i) === get(i - 1)) run++; else { if (run >= 5) p += run - 2; run = 1; } }
      for (let i = 0; i + 7 <= N; i++){ const s = [0, 1, 2, 3, 4, 5, 6].map(k => get(i + k)); if (s[0] && !s[1] && s[2] && s[3] && s[4] && !s[5] && s[6]){ const lt = k => k < 0 || k >= N || !get(k); if ([1, 2, 3, 4].every(k => lt(i - k)) || [7, 8, 9, 10].every(k => lt(i + k))) p += 40; } } };
    for (let y = 0; y < N; y++){ line(x => M[y][x]); line(x => M[x][y]); for (let x = 0; x < N; x++){ if (M[y][x]) dark++; if (x + 1 < N && y + 1 < N){ const c = M[y][x]; if (c === M[y][x + 1] && c === M[y + 1][x] && c === M[y + 1][x + 1]) p += 3; } } }
    return p + 10 * Math.floor(Math.abs(dark * 20 - N * N * 10) / (N * N)); };
  let best = 0, bp = Infinity;
  for (let k = 0; k < 8; k++){ apply(k); fmt(k); const p = penalty(); if (p < bp){ bp = p; best = k; } apply(k); }
  apply(best); fmt(best);
  return M;
}
// the code as an SVG, with its quiet zone, dark on light whatever the theme (a camera needs the contrast)
function qrSVG(text, label){ const M = qrMatrix(text), N = M.length; let d = '';
  M.forEach((row, y) => row.forEach((on, x) => { if (on) d += 'M' + (x + 4) + ' ' + (y + 4) + 'h1v1h-1z'; }));
  return '<svg class="qr" viewBox="0 0 ' + (N + 8) + ' ' + (N + 8) + '" shape-rendering="crispEdges" role="img" aria-label="' + esc(label || 'QR') + '"><rect width="100%" height="100%" fill="#fff"/><path d="' + d + '" fill="#000"/></svg>'; }

/* ---------------- boot ---------------- */
(async function boot(){
  if (!S.settings.lightDefault){ if (S.settings.theme === 'auto') S.settings.theme = 'light'; S.settings.lightDefault = 1; save(); }
  applyTheme(); applyLang(); applyRecite(); syncLayers(); applyTiming();
  showSalute('');   // starting or refreshing: no greeting (it belongs to opening a work from the library)
  try { LIB = await getJSON('index'); } catch (e) { $('#loading').textContent = ST('offline_load_failed'); return; }
  // one app per tradition: ?app=<id> shows only the shelves library/apps.json lists for that app
  // (the Hindu app also carries the Sukhmani Sahib). The address keeps it while you move around; changing the list
  // needs no app update. Without ?app the website shows the whole library.
  const appId = new URLSearchParams(location.search).get('app');
  if (appId){ try { const A = (await getJSON('apps'))[appId]; if (A) LIB = pruneLib(LIB, A.shelves); } catch (e) {} }
  LIB = libView(LIB);
  const leafs = []; (function walk(n){ (n || []).forEach(c => c.work ? leafs.push(c.work) : walk(c.children)); })(LIB);
  // a link may name a work (?w=<work id>): the app's shortcuts and store pages open straight to it
  const asked = new URLSearchParams(location.search).get('w');
  const start = asked && leafs.includes(asked) ? asked : S.work && leafs.includes(S.work) ? S.work : (leafs.length === 1 ? leafs[0] : null);
  // the iPhone app's daily reminder and widget: ?resume=1 opens the work last read where it was left, ?today=1 today's verse
  const qs = new URLSearchParams(location.search), wantResume = qs.has('resume'), wantToday = qs.has('today');
  if (wantResume || wantToday){ qs.delete('resume'); qs.delete('today'); history.replaceState(history.state, '', location.pathname + (qs.toString() ? '?' + qs : '') + location.hash); }
  const tv = wantToday ? await todayVerse() : null;
  // a link to a work or a verse (?w=, &l=) opens once: it leaves the address, so a refresh keeps the page the reader is on
  const lnk = qs.get('l'); if (asked || lnk){ ['w', 'l', 'utm_source'].forEach(k => qs.delete(k)); history.replaceState(history.state, '', location.pathname + (qs.toString() ? '?' + qs : '') + location.hash); }
  const nav = (performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {};
  const was = !asked && (nav.type === 'reload' || nav.type === 'back_forward') && history.state && history.state.v ? history.state : null;
  if (tv && leafs.includes(tv.w)){ await openWork(tv.w, true); history.replaceState(snap('library'), ''); if (ID[tv.id] != null) openReader('k', ID[tv.id], true); else show('home'); }
  else if (wantResume && S.work && leafs.includes(S.work)){ await openWork(S.work, true); history.replaceState(snap('library'), ''); reopenReader(); }
  else if (was){ await restore(was); if (!W) await hideSalute(); }   // a refresh: the same page, with the same way back
  // opened again (not a refresh or Back): always the library (readers asked for it; Resume on the work's page is a tap away);
  // a link to a work opens that work, and a library of one work opens it
  else if (start && asked && lnk){ await openWork(start, true); history.replaceState(snap('library'), ''); show('home'); await whenReady(); if (!(await openLink(lnk))) show('home'); appBar(); }
  else if (start && (asked || leafs.length === 1)){ await openWork(start, true); history.replaceState(snap('library'), ''); show('home'); }
  else { history.replaceState(snap('library'), ''); renderLibrary(); await hideSalute(); }
  cloudInit(); adminFromLink(); const joining = gpBoot();
  if (!S.settings.tour && !joining) startTour();   // a phone that came to follow a group paath goes straight to it (the tour waits for another start)
  // offline reading: the service worker keeps the app and every library file it has fetched (sw.js, build.py)
  if ('serviceWorker' in navigator && (location.protocol === 'https:' || window.__SW_TEST) && !BUNDLE) navigator.serviceWorker.register('sw.js').catch(() => {});
})();
