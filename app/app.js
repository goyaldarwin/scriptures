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
const TYPEN = {do: ['दोहा', 'Doha'], so: ['सोरठा', 'Soratha'], cha: ['छंद', 'Chhand'], shloka: ['श्लोक', 'Shloka'], cau: ['चौपाई', 'Chaupai']};
const TYPE = new Proxy({}, {get: (o, k) => TYPEN[k] ? (PAH() && TYPEN[k][2] ? TYPEN[k][2] : T(TYPEN[k][0], TYPEN[k][1])) : ''});
const TT = o => o ? (typeof o === 'string' ? o : T(o.hi, o.en || o.hi)) : '';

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
  return ok || opts.find(p => p[1] === (S.settings.ui === 'hi' ? 'hi' : 'en')) || opts[0]; }
const LBM = kind => kind === 'hi' ? LB.h() : kind === 'en' ? LB.e() : TT((LANGS[kind] && LANGS[kind].meaning || {}).name || {hi: kind, en: kind}) + T(' अर्थ', ' meaning');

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
    if (h === ADMIN_SHA){ S.admin = 1; save(); toast(T('इस डिवाइसपर ऑडियोका समय चालू', 'Audio timing is on for this device')); } } catch (e) {}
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
// Gurbani's titles in Gurmukhi (the owner): in the reader of a work in Gurmukhi, with ਪੰ chosen and not En, a part's, a
// section's and a verse type's name is its Punjabi one (work.json "pa"), where it has one
const PAH = () => !!(W && W.lang === 'pa' && CURVIEW === 'reader' && S.settings.layers.pa && !S.settings.layers.e);
const TP = o => o && typeof o === 'object' && o.pa && PAH() ? o.pa : TT(o);
const LANG = () => CURVIEW === 'reader' ? (S.settings.layers.e ? 'en' : S.settings.layers.h ? 'hi' : (S.settings.ui === 'hi' ? 'hi' : 'en')) : (S.settings.ui === 'hi' ? 'hi' : 'en');
function T(hi, en){ return LANG() === 'en' ? en : hi; }
const ME = () => S.profiles.find(p => p.id === S.active) || S.profiles[0];
const SHOWN = () => S.profiles.filter(p => S.show.includes(p.id));
const WS = () => (S.w[W.id] = S.w[W.id] || {pos: {}, last: null, org: 'k'});
const KEY = id => W.id + ':' + id;
const DONE = (p, plan) => ((p.done[W.id] = p.done[W.id] || {})[plan] = p.done[W.id][plan] || {});

/* ---------------- shared labels ---------------- */
const LB = {
  h: () => T('हिंदी अर्थ', 'Hindi meaning'), e: () => T('अंग्रेज़ी अर्थ', 'English meaning'), w: () => T('शब्दार्थ', 'Word meanings'), au: () => T('ऑडियो', 'Audio'),
  tr: () => T('रोमन लिप्यन्तरण', 'Transliteration'), trSub: () => T('पदके नीचे रोमन अक्षरोंमें', 'The verse in Roman letters, under it'),
  sv: () => T('स्वर-चिह्न', 'Accent marks'), svSub: () => T('वैदिक स्वर: उदात्त, अनुदात्त, स्वरित', 'The Vedic svaras: udātta, anudātta, svarita'),
  lines: () => T('हर पंक्तिका अर्थ', 'Meaning per line'), linesSub: () => T('अर्थको पंक्ति-अनुसार बाँटें', 'Split the meanings by line'),
  rc: () => T('पाठ मोड', 'Recitation mode'), rcSub: () => T('केवल मूल पाठ, बड़े अक्षर', 'Verses only, larger letters'),
  size: () => T('अक्षरका आकार', 'Letter size'), theme: () => T('रंग', 'Theme'), more: () => T('और सेटिंग', 'More settings'), tour: () => T('परिचय (टूर)', 'Take the tour'),
  sections: () => T('प्रसंग', 'Sections'), search: () => T('खोजें', 'Search'),
  bm: () => T('बुकमार्क और टिप्पणियाँ', 'Bookmarks & notes'), verses: () => T('मूल पाठ', 'Verses'),
  lib: () => T('पुस्तकालय', 'Library'), src: () => T('स्रोत', 'Sources'), vidhi: () => T('पारायण-विधि', 'Parayan vidhi'),
  cm: () => T('टीका', 'Commentary'), fn: () => T('पाद-टिप्पणियाँ', 'Footnotes'), fnSub: () => T('अर्थ और टीकाके नीचे पुस्तककी टिप्पणियाँ', 'The book\'s notes, under the meaning or commentary')
};

/* ---------------- ui helpers ---------------- */
let toastT;
// a toast with one action (e.g. “Continue ▶” after a verse has been played); it stays a little longer and can be tapped
function toastAct(msg, label, fn){ const t = $('#toast'); t.innerHTML = esc(msg) + ' <button class="tact">' + esc(label) + '</button>'; t.classList.add('on', 'act'); t.querySelector('.tact').onclick = () => { t.classList.remove('on', 'act'); fn(); }; clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on', 'act'), 8000); }
// The two capsules (docs/PLAYBOOK.md §7): the dark one (toast) answers a tap — what was just done, or why it could not be —
// and goes by itself; the white one is the reading speaking: where playing ended or the reader is (Finished · ▶ Play on,
// Recitation complete, Tour complete, ↑ Go to …, ↓ Back to …), with a way on where there is one.
// a message in the white capsule of "Finished · ▶ Play on", without a button
function toastLight(msg, ms){ const t = $('#toast'); t.textContent = msg; t.classList.add('on', 'act'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on', 'act'), ms || 4000); }
function toast(msg){ $('#toast').classList.remove('act'); const t = $('#toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 2600); }
function applyLang(){ const en = LANG() === 'en'; document.documentElement.lang = en ? 'en' : 'hi'; if (NATIVE && applyLang.ui !== S.settings.ui){ applyLang.ui = S.settings.ui; nativeSend({type: 'widget', lang: S.settings.ui === 'hi' ? 'hi' : 'en'}); }   // the iPhone widget follows हिं · En
  $$('[data-en]').forEach(el => { if (el.dataset.hi == null) el.dataset.hi = el.innerHTML; el.innerHTML = en ? el.dataset.en : el.dataset.hi; });
  $$('[data-en-ph]').forEach(el => { if (el.dataset.hiPh == null) el.dataset.hiPh = el.placeholder; el.placeholder = en ? el.dataset.enPh : el.dataset.hiPh; }); }
function applyTheme(){ const r = document.documentElement; if (S.settings.theme === 'auto') r.removeAttribute('data-theme'); else r.setAttribute('data-theme', S.settings.theme); r.style.setProperty('--verse-size', S.settings.size + 'px'); r.style.setProperty('--mean-size', Math.round(S.settings.size * 0.78 * 10) / 10 + 'px'); r.style.setProperty('--ui-zoom', (1 + (S.settings.size - 21) * 0.025).toFixed(3));
  const m = document.querySelector('meta[name=theme-color]'); if (m) m.setAttribute('content', S.settings.theme === 'dark' ? '#14130F' : '#2B3A8C'); }   // the phone's own bar dark too at night   // A−/A+ also scale the library and work pages
let FROMV = 'library';   // the page a page was opened from: More settings opened from the library searches the library
function show(id, push = true, from){ { const was = LANG(); if (from) FROMV = from; else if (id !== CURVIEW && !['settings', 'bookmarks', 'vidhi', 'search', 'downloads'].includes(CURVIEW)) FROMV = CURVIEW; CURVIEW = id; if (LANG() !== was) applyLang(); }
  if (push && history.state) history.replaceState(Object.assign({}, history.state, {y: scrollY}), '');   // the height of the page left, for Back (not the reader: it returns to its verse)
  $$('.view').forEach(v => v.classList.toggle('on', v.id === id)); if (push) history.pushState(snap(id), ''); else history.replaceState(snap(id), ''); if (id !== 'reader') window.scrollTo(0, 0); onView(id); }
// Every page is an entry in the browser's history that carries where you are: the page, the open work and the library
// shelf. Back (the button or the phone's gesture) returns to exactly the previous one — a shelf
// included — and a refresh reopens the same page, because the browser keeps these entries across a reload.
function snap(v){ return {v, w: W ? W.id : null, from: FROMV, lib: libPath.slice(), scope: v === 'search' ? SCOPE : undefined, r: v === 'reader' && R.at ? Object.assign({}, R.at) : undefined}; }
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
  if (v === 'reader'){ const r = st.r, i = r && W && ID[r.id]; if (i != null && isOrg(r.org)) openReader(r.org, i); else reopenReader(); }   // the reader's own place: a plan day stays that day
}
function back(){ history.back(); }
// Back with a drawer open closes the drawer and stays on the page (its entry is put back)
window.addEventListener('popstate', e => { if ($('#sheet').classList.contains('on')){ closeSheet(); history.pushState(snap(CURVIEW), ''); return; } const st = e.state; popping = popping.then(() => restore(st)); });
function onView(id){ if (PL.on) pSub(); backPill();   /* “Back to …” belongs to the reader of the work open: drawn again (or hidden) on every screen */ if (id === 'library') renderLibrary(); if (id === 'home') renderHome(); if (id === 'bookmarks') renderBookmarks(); if (id === 'settings'){ SETSEC = 'dr'; renderSettings(); } if (id === 'downloads') renderDownloads(); if (id === 'vidhi') renderVidhi(); wake(id === 'reader'); if (id === 'search') setTimeout(() => $('#q').focus(), 50); }
$$('[data-back]').forEach(b => b.onclick = back);
$$('[data-go]').forEach(b => b.onclick = () => show(b.dataset.go));
function openSheet(html){ $('#sheetBody').innerHTML = html; $$('#sheetBody [data-tour]').forEach(b => b.onclick = () => { closeSheet(); startTour(); }); $('#sheet').classList.add('on'); $('#scrim').classList.add('on'); $('#sheet').scrollTop = 0; }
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
const mb = b => b < 1e6 ? T('लगभग ' + DEV(Math.max(0.1, Math.round(b / 1e5) / 10)) + ' MB', 'about ' + Math.max(0.1, Math.round(b / 1e5) / 10) + ' MB') : T('लगभग ' + DEV(Math.round(b / 1e6)) + ' MB', 'about ' + Math.round(b / 1e6) + ' MB');
// today's verse (app/verses-<app>.json, made by build.py): day d, local days since 2000-01-01, shows verse d mod the list's length;
// the widget (apps/ios/Widget) counts the same way, so the widget, the reminder and the app agree
const APPID = () => new URLSearchParams(location.search).get('app') || 'hinduism';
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
  if (bad){ toast(T('डाउनलोड पूरा नहीं हुआ। इंटरनेट जाँचकर फिर करें।', 'The download did not finish. Check the internet and try again.')); }
  else { DEVS.dl[id] = {b: m.works[id][0], at: Date.now()}; devSave(); }
  if (CURVIEW === 'downloads') renderDownloads();
}
async function removeDownload(id){
  const m = await dlMap(); delete DEVS.dl[id]; devSave();
  if (m && m.works[id]) try { const c = await caches.open('lib-v1'); await Promise.all(m.works[id][1].map(f => c.delete('library/' + f + '.json'))); } catch (e) {}
  renderDownloads();
}
async function renderDownloads(){
  const m = await dlMap(), body = $('#dlBody'); if (!body) return;
  const title = id => { const n = findWork(id); return n ? TT(n.title) : id; };
  const kept = Object.keys(DEVS.dl).filter(id => findWork(id)), busy = Object.keys(DLBUSY).filter(id => !kept.includes(id));
  const total = kept.reduce((a, id) => a + (DEVS.dl[id].b || 0), 0);
  const recent = Object.keys(S.w || {}).filter(id => findWork(id) && !kept.includes(id) && !busy.includes(id) && S.w[id].at).sort((a, b) => S.w[b].at - S.w[a].at).slice(0, 5);
  const row = (id, meta, end) => '<div class="lrow dlrow"><span class="dlw"><span>' + esc(title(id)) + '</span><small>' + meta + '</small></span>' + end + '</div>';
  const bin = id => '<button class="lbk" data-dlrm="' + esc(id) + '" aria-label="' + esc(T('हटाएँ: ', 'Remove: ') + title(id)) + '"><svg><use href="#i-bin"/></svg></button>';
  let h = '<p class="dlnote">' + T('डाउनलोड की गई रचनाएँ बिना इंटरनेटके पढ़ी जाती हैं।', 'Downloaded works read without the internet.') + '</p>';
  if (kept.length || busy.length){
    h += '<h2>' + T('डाउनलोड की गईं', 'Downloaded') + ' <span class="cnt">' + DEV(kept.length) + (total ? ' · ' + mb(total) : '') + '</span></h2><div class="lcard">' +
      kept.map(id => row(id, mb(DEVS.dl[id].b) + ' · ' + T('डाउनलोड हो गई', 'downloaded'), '<svg class="dlok" role="img" aria-label="' + T('डाउनलोड हो गई', 'Downloaded') + '"><use href="#i-ok"/></svg>' + bin(id))).join('') +
      busy.map(id => row(id, (m && m.works[id] ? mb(m.works[id][0]) + ' · ' : '') + T('डाउनलोड हो रही है', 'downloading'), '<span class="dlbar"><span data-dlbar="' + esc(id) + '" style="width:' + Math.round(DLBUSY[id] * 100) + '%"></span></span>')).join('') + '</div>';
  }
  if (recent.length) h += '<h2>' + T('हालमें खोली गईं', 'Opened recently') + '</h2><div class="lcard">' +
    recent.map(id => row(id, T('जो खोला वह बिना इंटरनेटके भी', 'What you opened reads offline') + (m && m.works[id] ? ' · ' + T('पूरी ', 'whole ') + mb(m.works[id][0]) : ''), '<button class="btn ghost dlget" data-dlget="' + esc(id) + '">' + T('डाउनलोड', 'Download') + '</button>')).join('') + '</div>';
  if (!kept.length && !busy.length && !recent.length) h += '<p class="dlnote">' + T('कोई रचना खोलें; वह यहाँ दिखेगी।', 'Open a work and it shows here.') + '</p>';
  h += '<p class="dlnote">' + T('सुननेके लिए इंटरनेट चाहिए: पाठ YouTube से चलते हैं।', 'Playing needs the internet: the recordings play from YouTube.') + '</p><div style="height:50px"></div>';
  body.innerHTML = h;
  $$('#dlBody [data-dlget]').forEach(b => b.onclick = () => downloadWork(b.dataset.dlget));
  $$('#dlBody [data-dlrm]').forEach(b => b.onclick = () => askYes(T('यह रचना इस डिवाइससे हटेगी; इंटरनेटसे फिर खुलेगी।', 'This work will be removed from this device; it still opens with the internet.'), T('हाँ, हटाएँ', 'Yes, remove'), () => removeDownload(b.dataset.dlrm)));
}
/* Daily reading (iPhone app; the library's ☰ › More settings, open when the page opens): the phone itself reminds at the time and on the days chosen,
   with or without the internet. Tapping it opens the work last read where it was left (?resume=1), or today's verse (?today=1). */
const REM0 = {on: false, h: 6, m: 30, days: [1, 1, 1, 1, 1, 1, 1], opens: 'left'};
const rem = () => Object.assign({}, REM0, DEVS.rem || {});
function remSend(){
  const r = rem(), n = S.work && findWork(S.work);
  nativeSend({type: 'reminder', on: r.on, hour: r.h, minute: r.m, days: r.days, title: T('शास्त्र', 'Scriptures'),
    body: r.opens === 'today' ? T('आजका पद आपकी प्रतीक्षामें है।', "Today's verse is waiting for you.") : n ? T('पाठका समय: ', 'Time for your reading: ') + TT(n.title) : T('पाठका समय।', 'Time for your reading.'),
    path: '/?app=' + encodeURIComponent(APPID()) + (r.opens === 'today' ? '&today=1' : '&resume=1')});
}
window.__native = ev => {
  if (ev && ev.type === 'reminder-denied'){ DEVS.rem = Object.assign(rem(), {on: false}); devSave(); if (CURVIEW === 'settings') renderSettings();
    toast(T('सूचनाएँ बंद हैं: iPhone की Settings › Scriptures › Notifications में चालू करें।', 'Notifications are off: turn them on in the iPhone’s Settings › Scriptures › Notifications.')); }
};
// a section of More settings that opens and closes (one open at a time, Shelves open when the page opens): its name and a line
// saying how it is set, so every setting is a tap away rather than a scroll (foldSec)
let SETSEC = 'dr';
const foldSec = (key, name, sum, inner, badge) => '<div class="fold' + (SETSEC === key ? ' open' : '') + '"><button class="foldh" data-fold="' + key + '" aria-expanded="' + (SETSEC === key) + '"><svg class="chev"><use href="#i-chev"/></svg><span class="grow"><span class="fn">' + name + (badge || '') + '</span><small>' + sum + '</small></span></button>' + (SETSEC === key ? '<div class="foldb">' + inner + '</div>' : '') + '</div>';
const iosBadge = () => ' <span class="iosb">' + T('iPhone ऐप', 'iPhone app') + '</span>';

/* ---------------- wake lock ---------------- */
let wl = null;
// the screen stays on while reading or playing — always, no setting
async function wake(on){ try { if (on && 'wakeLock' in navigator){ if (!wl){ wl = await navigator.wakeLock.request('screen'); wl.addEventListener('release', () => wl = null); } } else if (wl && !PL.on){ await wl.release(); wl = null; } } catch (e) {} }
document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && ($('#reader').classList.contains('on') || PL.on)) wake(true); });

/* ---------------- word meanings: one dictionary per language (library/glossary/<lang>.json) ----------------
   A word is looked up in the language of the verse it is in, then in that language's fallbacks
   (languages.json). A work may refine a sense in <work>/glossary.json; a reader's own meaning wins. */
const PUNCT = /[\s।॥|,.;:!?\-—‘’“”'"()\[\]०-९੦-੯0-9]/g;   // Devanagari and Gurmukhi digits are verse numbers, not words
const SVARA = /[\u0951-\u0954\u1CD0-\u1CFF\uA8E0-\uA8F1]/g;   // Vedic accent marks: shown in the text, ignored when looking a word up
function cleanWord(w){ return w.replace(PUNCT, '').replace(SVARA, '').normalize('NFC'); }   // PUNCT takes spaces too: ॥ is kept with its word by a no-break space
function langOf(i){ return (i != null && IT[i] && IT[i].l) || W.lang; }
function langChain(lang){ return [lang].concat((LANGS[lang] || {}).fallback || []); }
async function loadGlossaries(){
  if (!Object.keys(LANGS).length) LANGS = await getJSON('glossary/languages');
  const need = new Set(['hi', 'en']); [W.lang].concat(IT.map(x => x.l).filter(Boolean)).forEach(l => langChain(l).forEach(c => need.add(c)));   // hi, en: the hard words of the meanings
  await Promise.all([...need].filter(c => !GL[c]).map(async c => { try { GL[c] = await getJSON('glossary/' + c); } catch (e) { GL[c] = {}; } }));
  WG = {}; if (W.glossary && !BYPART()){ try { WG = await getJSON(W.path + '/glossary'); } catch (e) {} }   // a work loaded by part: glossary/<part> (loadPart)
}
// a word's lookup form (fold() in tools/text/standard.py): a class nasal before its stop, ꣳ (also as typed, ग्ं) and a
// word-final म् are ं, so गङ्गा finds गंगा and इदम् finds इदं
function fold(w){ return w.replace(/ग्ं/g, 'ं').replace(/ꣳ/g, 'ं').replace(/[ङञणनम]्(?=[कखगघचछजझटठडढतथदधपफबभ])/g, 'ं').replace(/म्$/, 'ं'); }
function foldIndex(d){ if (!d) return null; if (!d.__fold){ const f = {}; for (const k in d){ const g = fold(k); if (!(g in f)) f[g] = d[k]; } Object.defineProperty(d, '__fold', {value: f}); } return d.__fold; }
function dictEntry(lang, w){
  const e = (WG[lang] && WG[lang][w]) || (GL[lang] && GL[lang][w]); if (e) return e;
  const f = fold(w); return (foldIndex(WG[lang]) || {})[f] || (foldIndex(GL[lang]) || {})[f] || null;
}
function lookup(w, lang){
  w = cleanWord(w); if (!w) return null; lang = lang || W.lang;
  const chain = langChain(lang);
  for (const c of chain){
    for (const p of SHOWN()) if (p.gloss[c + ':' + w]) return Object.assign({w, lang: c, mine: p.name}, dictEntry(c, w) || {}, p.gloss[c + ':' + w]);
    const e = dictEntry(c, w); if (e) return Object.assign({w, lang: c}, e);
  }
  for (const c of chain){ const L = LANGS[c] || {};
    for (const sfx of L.suffixes || []){ if (w.length > sfx.length + 1 && w.endsWith(sfx)){ const b = w.slice(0, -sfx.length); for (const st of L.stems || ['']){ const e = dictEntry(c, b + st); if (e) return Object.assign({w, lang: c, possible: b + st}, e); } } } }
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
function wbHTML(lines, lang){
  return '<div class="wb">' + wordList(lines).map(w => { const g = lookup(w, lang); if (!g || g.none) return ''; const m = (g.pa && layerOn('pa') ? '<span class="gur">' + esc(g.pa) + '</span> · ' : '') + esc(g.hi || '') + (g.en ? ' <span class="en">' + (g.hi ? '· ' : '') + esc(g.en) + '</span>' : '') + (g.possible ? ' <span class="q">(' + esc(g.possible) + ')</span>' : ''); return '<span class="ww w" data-w="' + esc(w) + '">' + esc(w) + '</span><span class="wm">' + m + '</span>'; }).join('') + '</div>';
}
// Editing a meaning (glossEdit, editSheet) stays in the code, but no button offers it (the owner: no one edits, and taking
// readers' edits into the library is cumbersome); a reader's earlier edits still show and can still be removed
const EDITS = false;
// The word's sheet: the word with its language beside it, then what a reader looks for first (its parts, then its meaning in
// Punjabi, Hindi, English), and last, for the advanced reader, its root. The grammar (g) stays in the data and the checks,
// but the sheet does not show it (the owner)
const GRAMMAR = false;
function wordSheet(raw, alt, lang){
  const w = cleanWord(raw); if (!w) return; const g = (alt && alt[w]) || lookup(raw, lang);
  const ln = g && !g.none && g.lang && LANGS[g.lang] ? ' <span class="wlang">(' + esc(TT(LANGS[g.lang].name)) + ')</span>' : '';
  let h = '<h2>' + esc(w) + ln + '</h2>';
  if (g && !g.none){
    if (g.possible) h += '<p class="small muted">' + T('मूल शब्द: ', 'Root: ') + '<b>' + esc(g.possible) + '</b></p>';
    const row = (k, v, c) => '<dt>' + k + '</dt><dd' + (c ? ' class="' + c + '"' : '') + '>' + v + '</dd>';
    h += '<dl class="kv">' + (g.p && g.p.length ? row(T('शब्द-खण्ड', 'Parts'), g.p.map(x => '<b>' + esc(x[0]) + '</b> (' + esc(x[1]) + ')').join(' + ')) : '')
      + (g.pa ? row(T('पंजाबी', 'Punjabi'), esc(g.pa), 'gur') : '') + (g.hi ? row(T('हिंदी', 'Hindi'), esc(g.hi)) : '') + (g.en ? row('English', esc(g.en), 'lat') : '')
      + (g.r && g.r !== w ? row(T('मूल', 'Root'), esc(g.r)) : '') + (GRAMMAR && g.g ? row(T('व्याकरण', 'Grammar'), esc(g.g)) : '') + '</dl>';
  }
  else h += '<p class="small muted">' + T('इस शब्दका अर्थ अभी नहीं जोड़ा गया है।', 'This word\'s meaning is not added yet.') + '</p>';
  if (EDITS) h += '<div class="acts"><button class="btn small ghost" id="gEdit">' + (g && !g.none ? T('अर्थ बदलें / जोड़ें', 'Edit meaning') : T('अर्थ जोड़ें', 'Add meaning')) + '</button></div>';
  openSheet(h); if ($('#gEdit')) $('#gEdit').onclick = () => glossEdit(w, lang || W.lang);
}
function glossEdit(w, lang){
  const me = ME(), key = lang + ':' + w, cur = me.gloss[key] || {}, base = dictEntry(lang, w) || {};
  openSheet('<h2>' + T('शब्दार्थ: ', 'Meaning: ') + esc(w) + '</h2><div class="field"><label>' + LB.h() + '</label><input id="gh" value="' + esc(cur.hi || base.hi || '') + '"></div><div class="field"><label>' + LB.e() + '</label><input id="ge" class="lat" value="' + esc(cur.en || base.en || '') + '"></div><p class="small muted">' + T('यह आपकी फ़ाइलमें “' + esc(me.name) + '” के नामसे सेव होगा।', 'Saved in your file as “' + esc(me.name) + '”.') + '</p><div class="acts"><button class="btn" id="gSave">' + T('सेव करें', 'Save') + '</button>' + (me.gloss[key] ? '<button class="btn ghost" id="gDel">' + T('मेरा अर्थ हटाएँ', 'Remove my meaning') + '</button>' : '') + '</div>');
  $('#gSave').onclick = () => { me.gloss[key] = {hi: $('#gh').value.trim(), en: $('#ge').value.trim()}; save(); closeSheet(); toast(T('शब्दार्थ सेव हुआ', 'Meaning saved')); refreshReader(); };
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
  return GROUP.bm = {key: 'bm', m: {hi: 'बुकमार्क', en: 'Bookmarks'}, list, set, ix: new Map(list.map((i, n) => [i, n])), pgs, pos: new Map(pgs.map((p, n) => [p, n]))};
}
const RG = () => GROUP[R.org] || null;   // the group the reader shows (a writer), or none
const GNAME = o => T(GROUP[o].m.hi, GROUP[o].m.en);
const isOrg = o => o === 'k' || !!PLAN[o] || !!GROUP[o];
// what the reader shows, by name: the part, the plan's day, or the group (a writer)
const RNAME = () => R.org === 'k' ? KNAME(R.n) : GROUP[R.org] ? GNAME(R.org) : VN(R.n);
// a group's first verse from a on, up to b (none: -1)
function gFirst(g, a, b){ let lo = 0, hi = g.list.length; while (lo < hi){ const m = (lo + hi) >> 1; if (g.list[m] < a) lo = m + 1; else hi = m; } return lo < g.list.length && g.list[lo] <= b ? g.list[lo] : -1; }
function topicOf(i){ let lo = 0, hi = TOPICS.length - 1, r = null; while (lo <= hi){ const m = (lo + hi) >> 1; if (TOPICS[m].i <= i){ r = TOPICS[m]; lo = m + 1; } else hi = m - 1; } return r && IT[r.i].p === IT[i].p ? r : null; }
function dayRange(plan, n){ const P = PLAN[plan]; return [n === 1 ? 0 : P.ends[n - 2] + 1, P.ends[n - 1]]; }
function dayOf(plan, i){ const P = PLAN[plan]; for (let n = 1; n <= P.n; n++){ if (i <= P.ends[n - 1]) return n; } return P.n; }
const BOOK = () => W.partitions[0];   // the book's own partition (kind "book"); the reading plans and groupings follow it
const KNAME = k => TP(BOOK().list[k]);
const TNAME = t => t.pa && PAH() ? t.pa : T(t.hi, t.en || t.hi);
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
const SECW = () => W && W.cite && W.cite.sec ? TP(W.cite.sec) : '';
// a numbered section's number: the number its id ends with ("106"; the Valmiki's "sundara.15" → 15), none for a named section
const SNUM = s => { const m = /(\d+)$/.exec(s || ''); return m && +m[1] && !SECN(s) ? String(+m[1]) : ''; };
const isNum = s => !!SECW() && !!SNUM(s);
// a work may name its sections (work.json → "sections": {section id: {hi, en}}, e.g. bala.1 → सर्ग १ / Sarga 1)
const SECN = s => W && W.sections && W.sections[s] ? TP(W.sections[s]) : '';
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
   (☰ › Bookmarks & notes › Open a file). It is kept in this browser's IndexedDB, never sent anywhere, and joins the work's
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
  if (!persValid(X)){ toast(T('यह स्रोत-फ़ाइल ठीक नहीं है', 'This source file is not valid')); return; }
  try { await persTx('readwrite', st => st.put(X, X.work + '/' + X.source.id)); } catch (e) { toast(T('इस डिवाइसमें सहेजा नहीं जा सका', 'Could not keep it on this device')); return; }
  toast(TT(X.source.title) + T(' — केवल इस डिवाइसमें जुड़ा', ' — added on this device only'));
  if (!X.source.cm){ S.settings.layers[LK(X.source.lang)] = true; S.settings.recite = false; save(); }   // its meaning shows at once
  if (W && W.id === X.work){ await persJoin(); await loadSources('meanings'); IDX = null; syncLayers(); if (CURVIEW === 'reader') refreshReader(); }
}
async function persRemove(id){ if (!W) return; try { await persTx('readwrite', st => st.delete(W.id + '/' + id)); } catch (e) {}
  for (const k in W.sources) W.sources[k] = W.sources[k].filter(o => !(o.personal && o.id === id)); delete PERS.src[id];
  await loadSources('meanings'); IDX = null; syncLayers(); toast(T('इस डिवाइससे हटाया', 'Removed from this device')); }

/* ---------------- sources: meanings, commentaries and audio ---------------- */
function srcList(kind){ return ((W.sources || {})[kind] || []).filter(s => s.status !== 'draft' || S.timing.on); }   // a draft recording is heard only while reviewing timings
// a commentary ("cm") is off until the reader picks one (☰ › More settings › Sources › Commentary); the other kinds start on their first source
// a single recording is never Off: its menu is not offered, so Off could not be undone
function srcChoice(kind){ const list = srcList(kind); const sel = ((S.src[W.id] || {})[kind]); if ((sel === 'off' && !(kind === 'au' && list.length < 2)) || (kind === 'cm' && !sel)) return null; return (list.find(s => s.id === sel) || list[0] || null); }
// only: 'au' the recording alone (all the work's page needs), 'meanings' the meaning sources alone; nothing: both. The
// sources are fetched together, not one after another; ALT keeps each kind's sources in their listed order.
let PREAU = null;   // the recording fetched alongside the work (openWork), taken by loadSources if it is still the one chosen
async function loadSources(only){
  if (!Object.keys(LANGS).length) LANGS = await getJSON('glossary/languages');   // the meaning languages are listed there
  // a work loaded by part starts each meaning source empty; loadPart fills in each part it opens
  const get = async c => c.personal ? (PERS.src[c.id] ? {meta: c, id: c.id, title: c.title, m: PERS.src[c.id].m, p: PERS.src[c.id].p || {}} : null) : BYPART() ? {meta: c, id: c.id, title: c.title, m: {}, p: {}, got: new Set()} : Object.assign({meta: c}, await getJSON(W.path + '/' + c.file));
  if (only !== 'meanings'){ const c = srcChoice('au'), pre = PREAU; PREAU = null; SRC.au = null;
    if (c){ try { SRC.au = Object.assign({meta: c}, (pre && pre.file === c.file && await pre.got) || await getJSON(W.path + '/' + c.file)); WS().au = c.file; } catch (e) {} } buildAudio(); }
  if (only === 'au') return;
  await Promise.all(MK().concat('cm').map(async kind => { const c = srcChoice(kind); SRC[kind] = null; if (c){ try { SRC[kind] = await get(c); } catch (e) {} } }));
  // the other meaning sources of a kind fill in verses the chosen one doesn't cover (e.g. a stotra appended to a kāṇḍa)
  await Promise.all(MK().map(async kind => { const c = SRC[kind] && SRC[kind].meta;
    const got = await Promise.all(((W.sources || {})[kind] || []).filter(s => c && s.id !== c.id).map(s => get(s).catch(() => null)));
    ALT[kind] = got.filter(Boolean); }));
  for (let n = 0; n < 2 && BYPART(); n++) await Promise.all([...PWANT].map(loadPart));   // the parts already open, from the sources now chosen
  syncLayers();
}
/* A big work is loaded by part (work.json "load": "parts"): each meaning source is meanings/<source>/<part>.json and its own
   word senses glossary/<part>.json. A part is fetched when a verse of it is shown (pageHTML) or touched (a word, ⋮, copy,
   a correction), and kept in memory; search fetches every part, one at a time. The service worker keeps each part fetched,
   so a part opened once is readable offline. Other works load whole, as before. */
const BYPART = () => !!W && W.load === 'parts';
let PWANT = new Set(), PLOAD = {}, WGOT = new Set(), SLOADING = false, SFAIL = 0;   // the parts opened in this work; the loads under way; the parts of WG in
function partReset(){ PWANT = new Set(); PLOAD = {}; WGOT = new Set(); }
function partObjs(){ return MK().flatMap(k => [SRC[k]].concat(ALT[k] || [])).concat(SRC.cm).filter(Boolean); }
function partReady(k){ return !BYPART() || k == null || (partObjs().every(o => !o.got || o.got.has(k)) && (!W.glossary || WGOT.has(k))); }
// resolves true when something new came in (then the page is drawn again); false when nothing was needed or nothing could be fetched
function loadPart(k){
  if (partReady(k)) return Promise.resolve(false);
  if (PLOAD[k]) return PLOAD[k];
  const w = W, objs = partObjs().filter(o => o.got && !o.got.has(k)), gl = W.glossary && !WGOT.has(k), get = f => getJSON(W.path + '/' + f).catch(() => null);
  return PLOAD[k] = Promise.all([Promise.all(objs.map(o => get(o.meta.file + '/' + k))), gl ? get('glossary/' + k) : null]).then(([ms, g]) => {
    if (W !== w) return false; delete PLOAD[k]; let got = false;
    objs.forEach((o, n) => { const x = ms[n]; if (!x) return; Object.assign(o.m, x.m || {}); if (x.p) Object.assign(o.p, x.p); o.got.add(k); got = true; });
    if (g){ for (const lg in g) WG[lg] = Object.assign({}, WG[lg] || {}, g[lg]); WGOT.add(k); got = true; }   // a new object: its fold index is made again
    if (got){ PWANT.add(k); IDX = null; }
    return got;
  });
}
// a page drawn before its part is in shows the verses at once; the meanings and word meanings follow, without moving the page
function needPart(k){ if (!partReady(k)) loadPart(k).then(got => { if (got && CURVIEW === 'reader') refreshReader(); }); }
// search: every part's meanings, one part at a time; the verses (work.json) are searched at once, the meanings as each part comes
async function searchParts(){
  if (!BYPART() || SLOADING || Date.now() - SFAIL < 30000) return; SLOADING = true; const w = W;   // after a part could not be fetched (offline), tried again 30 s later
  let left = false;
  try { for (const P of PARTS){ if (W !== w || CURVIEW !== 'search' || SCOPE === 'lib'){ left = true; break; } if (await loadPart(P.k) && W === w && CURVIEW === 'search' && SCOPE !== 'lib') runSearch(); } }
  finally { SLOADING = false; }
  if (W !== w) return; if (!left && PARTS.some(P => !partReady(P.k))) SFAIL = Date.now();
  if (CURVIEW === 'search' && SCOPE !== 'lib' && $('#sRes .sload')) runSearch();   // the note goes: every part is searched, or what could be fetched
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
const hasNotes = () => !!W && Object.values(W.sources || {}).some(l => l.some(s => s.footnotes));
// a meaning given line by line ("p"; work.json → sources → lines): only then has "Meaning per line" anything to do
const hasLines = () => !!W && Object.entries(W.sources || {}).some(([k, l]) => k !== 'cm' && l.some(s => s.lines));   // a commentary line by line is always shown so
// the chosen commentary's text for a verse: [text, footnotes?], or null
function cmOf(i){ const c = SRC.cm; return c && c.m[IT[i].id] || null; }
// a commentary written line by line (its "p": one piece per verse line, as the Faridkot Teeka) shows each line's piece as
// its own paragraph, and a paragraph break inside a piece as a line break; any other, its text whole
function cmBody(i, cm){ const pc = SRC.cm.p && SRC.cm.p[IT[i].id], br = x => esc(x).replace(/\n/g, '<br>'); return pc ? pc.filter(x => x).map(br).join('<br>') : br(cm[0]); }
const shownKinds = () => capKinds().filter(k => layerOn(LK(k)));   // the meaning layers on, in the capsule's order

/* ---------------- reader: continuous scroll over a kāṇḍa or a day's pāṭh ---------------- */
let R = {org: 'k', a: 0, b: 0, n: 0, pf: -1, pt: -1};
const VSHORT = {cau: ['चौ॰', 'Chau.'], do: ['दो॰', 'Do.'], so: ['सो॰', 'So.'], cha: ['छं॰', 'Cha.'], shloka: ['श्लो॰', 'Shl.']};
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
  const LT = lineButtons(i);   // a long verse in timing mode: ⏱ and ⏹ on each of its lines
  const vcls = '<div class="vtext' + (VEDIC.test(vv0.v.join('')) ? ' vedic' : '') + '">';
  const pl = vv.v.map((l, y) => {
    const last = y === vv.v.length - 1;
    let ln = last && (it.y === 'cau' || it.y === 'cha') && it.n && /॥\s*$/.test(l) && !/॥[^॥]+॥\s*$/.test(l) ? l.replace(/\s*॥\s*$/, ' ॥' + it.n + '॥') : l;
    const w = wordsHTML(ln).replace(/॥\s*([0-9०-९੦-੯][^\s॥<]*)\s*॥/, '<span style="white-space:nowrap">॥$1॥</span>');
    // corners, each inside the gutter so they never touch the text: ▶ (top left), ⋮ (top right, the owner: beside ▶ at the
    // verse's start, where Play from here is chosen), bookmark (bottom right, the owner: at the verse's end, where a verse
    // liked is kept once it has been read or heard). A one-line verse is given a second line's height so the corners stay apart.
    // A verse flagged for its timing has the blue dot on ▶ (the owner: the flag and the dot, nothing in ⋮)
    const top = y === 0 ? (hasAu(i) ? '<button class="vb vplay" data-a="play" aria-label="play"><svg><use href="#i-play"/></svg>' + (SRC.au && flagsNow()[id] ? REVB : '') + '</button>' : '') + '<button class="vb vmore" data-a="menu" aria-label="more"><svg><use href="#i-more"/></svg></button>' : '';
    // the bottom-left corner in timing mode (the owner: Undo and Correct never make sense together, so they share it):
    // ✓ Confirm on a verse still to hear (a helper's mark, one the library lists, one flagged), ↶ Undo on a start you set
    const by = S.timing.on && SRC.au ? fromOf(id) : undefined, mine = S.timing.on && SRC.au && (myStarts()[id] || lineUndoable(id));
    const okB = '<span class="vundo"><button class="vb" data-a="tok" aria-label="' + T('पुष्टि', 'Confirm') + '" title="' + T('पुष्टि', 'Confirm') + '"><svg><use href="#i-ok"/></svg></button></span>';
    const undo = !last || !S.timing.on || !SRC.au ? '' : by ? okB : mine ? '<span class="vundo"><button class="vb" data-a="tundo" aria-label="' + T('पहले जैसा', 'Undo') + '" title="' + T('पहले जैसा', 'Undo') + '"><svg><use href="#i-undo"/></svg></button></span>' : toHear(i) && SRC.au.at[id] ? okB : '';
    // ⚑ (bottom left) for the reader who turned on "Review timing" (☰ › More settings › Audio timing), outside timing
    // mode (where ↶ has that corner): shown while playing on the verse being recited and the verses just before and after it
    // (the light may already have moved on), and always once marked (filled blue, the blue dot on ▶ too)
    const flagOn = ADMIN() && S.timing.flagsOn && !S.timing.on, flag = last && flagOn && hasAu(i) ? '<span class="vflag"><button class="vb' + (SRC.au && flagsNow()[id] ? ' on' : '') + '" data-a="tflag" aria-label="' + T('ऑडियोका समय जाँचें', 'Review audio timing') + '"><svg><use href="#i-flag"/></svg></button></span>' : '';
    const tail = last ? '<span class="vend"><button class="vb vbm' + (bm ? ' bm-on' : '') + '" data-a="bm" aria-label="bookmark"><svg><use href="#i-bm"/></svg></button></span>' + undo + flag : '';
    const lt = LT[y] || ['', ''];
    const pc = [vv.v.length === 1 ? 'one' : '', LT[y] ? 'lt' : ''].filter(Boolean).join(' ');
    return '<p' + (pc ? ' class="' + pc + '"' : '') + '>' + top + lt[0] + w + lt[1] + tail + '</p>'; });
  // lit as it is drawn when it is the verse being recited: playing may start before the reader is open (▶ on the work's page)
  // or the page may be drawn again around it, and the light must not wait for the next verse
  let h = '<div class="verse' + (toHear(i) ? ' tohear' : '') + (PL.on && PL.cur === i ? ' now' : '') + '" id="v' + i + '" data-i="' + i + '">';
  const trl = l => '<div>' + svT(l).split(/(?<=,)\s+/).map(x => '<span class="half">' + esc(x).replace(/\s*॥\s*([^॥]*?)\s*॥((?:[^॥\s]+॥)*)/g, ' <span class="dd">॥$1॥$2</span>') + '</span>').join(' ') + '</div>';
  const num = x => esc(x).replace(/\s*(॥[^॥]*॥)\s*$/, '<span style="white-space:nowrap"> $1</span>');
  // one meaning layer: Hindi and Punjabi keep the verse number on its line; English only when line by line
  const lay = (kind, m, x, fn) => '<div class="layer ' + LCLS(kind) + '">' + hardWords(kind !== 'en' || m.p ? num(x) : esc(x), kind).replace(/\n/g, '<br>') + (m.edited ? '<span class="tag">' + (kind === 'en' ? 'edited' : T('संशोधित', 'edited')) + '</span>' : '') + (fn && m.f && fnOn() ? '<div class="fn">' + m.f.map(esc).join('<br>') + '</div>' : '') + '</div>';
  const ks = shownKinds(), MS = {}; ks.forEach(k => { const m = mean(k, i); if (m) MS[k] = m; });
  const on = ks.filter(k => MS[k]);
  // line by line (☰ › More settings › "Meaning per line", off by default): a source that gives one piece per verse line
  // shows each piece under its line; otherwise, and for a source without pieces (or a reader's own correction of the verse or
  // the meaning), the meaning is shown whole after the verse
  const lines = m => S.settings.lines && m && !m.edited && !vv.edited && Array.isArray(m.p) && m.p.length === vv.v.length ? m.p : null;
  const PS = {}; on.forEach(k => { PS[k] = lines(MS[k]); });
  const trOk = S.settings.tr && it.t && it.t.length === vv.v.length;
  // whole meanings: English after the word meanings, the others before them (as with हिं · En)
  const whole = (late) => on.filter(k => !PS[k] && (k === 'en') === late).map(k => lay(k, Object.assign({}, MS[k], {p: null}), MS[k].x, true)).join('');
  if (on.some(k => PS[k])){
    const lastOf = ps => ps ? ps.map(x => !!x.trim()).lastIndexOf(true) : -1, LAST = {}; on.forEach(k => { LAST[k] = lastOf(PS[k]); });
    pl.forEach((p, y) => {
      h += vcls.replace('vtext', 'vtext vline') + p + '</div>';
      if (trOk) h += '<div class="tr">' + trl(it.t[y]) + '</div>';
      on.forEach(k => { if (PS[k] && PS[k][y].trim()) h += lay(k, MS[k], PS[k][y], y === LAST[k]); });
    });
    if (S.timing.on && SRC.au) h += markBar(i);
    if (S.settings.tr && it.t && it.t.length && !trOk) h += '<div class="tr">' + it.t.map(trl).join('') + '</div>';
  } else {
    h += vcls + pl.join('') + '</div>';
    if (S.timing.on && SRC.au) h += markBar(i);
    if (S.settings.tr && it.t && it.t.length) h += '<div class="tr">' + it.t.map(trl).join('') + '</div>';
  }
  h += whole(false);
  if (layerOn('w')) h += '<div class="layer wl">' + wbHTML(vv.v, langOf(i)) + '</div>';
  h += whole(true);
  // the commentary, when one is chosen: after the meanings, under its name, in its own language's letters
  const cm = cmOf(i); if (cm) h += '<div class="layer cm' + (SRC.cm.meta.lang === 'en' ? ' lat' : '') + '" lang="' + esc(SRC.cm.meta.lang) + '"><span class="lbl">' + esc(TT(SRC.cm.meta.title)) + '</span>' + cmBody(i, cm) + (cm[1] && fnOn() ? '<div class="fn">' + cm[1].map(esc).join('<br>') + '</div>' : '') + '</div>';
  for (const p of SHOWN()) (p.notes[KEY(id)] || []).forEach((n, k) => { h += '<div class="note"><div class="who">' + new Date(n.ts).toLocaleDateString(LANG() === 'en' ? 'en-IN' : 'hi-IN') + (p.id === me.id ? '<button data-a="enote" data-k="' + k + '">' + T('बदलें', 'Edit') + '</button>' : '') + '</div>' + esc(n.t).replace(/\n/g, '<br>') + '</div>'; });
  return h + '</div>';
}
function pauseHTML(i){
  const list = pauseAfter[i]; if (!list) return '';
  return list.filter(([o]) => R.org === 'k' || R.org === o).map(([o, n]) => { const done = DONE(ME(), o)[n]; return '<div class="pause" data-pause="' + o + n + '"><b>' + PNAME(o) + ' · ' + VN(n, o) + '</b><div class="sub">' + T('यहाँ विश्राम करें', 'A place to pause the reading') + '</div><button class="btn small' + (done ? ' ghost' : '') + '" data-a="done" data-o="' + o + '" data-n="' + n + '" data-i="' + i + '">' + (done ? T('✓ पूर्ण — बदलें', '✓ Completed — undo') : T(UNIT(o).hi + ' पूर्ण करें', 'Mark ' + UNIT(o).en.toLowerCase() + ' complete')) + '</button></div>'; }).join('');
}
// the verse type as a title above the verse, “॥ चौपाई ॥”, shown only where the type changes:
// before the first chaupāī of a run, then before the dohā that follows, and so on — and at the start of what is read
function typeHead(i, pv){
  const y = IT[i].y, nm = TYPEN[y]; if (!nm) return '';
  const q = pv !== undefined ? pv : i !== R.a && i > 0 ? i - 1 : null;   // the verse before it in what is read (in a group: its own)
  if (q != null && IT[q].y === y && IT[q].p === IT[i].p) return '';
  return '<div class="vtype">॥ ' + esc(PAH() && nm[2] ? nm[2] : T(nm[0], nm[1])) + ' ॥</div>';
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
function updateHeader(){
  if (!IT.length) return; const i = topVisibleItem(), t = topicOf(i);
  const s = curSection(i), where = R.org === 'k' ? (PARTS.length > 1 ? KNAME(R.n) : '') : RNAME(), topic = s ? TNAME(s) : '';
  const pg = pageAtTop(i);   // a work whose pages begin inside verses (the Angs): the page of the line at the top
  $('#rMid').innerHTML = '<span class="ml">' + (pg != null ? SECW() + ' ' + DEV(pg) : s ? spanLabel(Math.max(s.i, R.a), Math.min(s.end, R.b)) : spanLabel(R.a, R.b)) + ' ▾</span><small>' + esc(where || TT(W.title)) + '</small>'; navSibs();   // only the part (or reading day): a small footer; the topic heads the page
}
let scT;
// a timer set while reading acts only if the reader is still open on the same work and reading (Back, then another work
// opened within the delay, would otherwise read the new work's verses with the old reading's range)
const readingNow = () => [W, R.org, R.a, R.b].join('|');
const stillReading = (w, r) => W === w && readingNow() === r && $('#reader').classList.contains('on');
window.addEventListener('scroll', () => { if (!$('#reader').classList.contains('on')) return; ensure(); clearTimeout(scT); const w = W, r = readingNow(); scT = setTimeout(() => { if (stillReading(w, r)) { updateHeader(); savePos(); } }, 200); }, {passive: true});
function savePos(i){ if (i == null) i = topVisibleItem(); const ws = WS(); ws.pos[R.org] = i; ws.last = {org: R.org, i, id: IT[i].id}; save();
  R.at = {org: R.org, id: IT[i].id}; if (CURVIEW === 'reader' && history.state && history.state.v === 'reader') history.replaceState(snap('reader'), ''); }   // Back and a refresh return here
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
    const h = '<b><span class="arr">' + (a.i >= topVisibleItem() ? '↓' : '↑') + '</span>' + T('', 'Back to ') + esc(playLabel(a.i)) + T(' पर लौटें', '') + '</b>' + (where ? '<small>' + esc(where) + '</small>' : '');   // as “Go to …”: an arrow pointing the way, the place, the part or day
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
function openReader(org, i, flash, line){
  if (!wReady){ whenReady().then(() => openReader(org, i, flash, line)); return; }   // the meanings are still on their way (openWork)
  if (!S.hinted && !TOUR){ S.hinted = 1; save(); setTimeout(() => toast(T('किसी शब्दको छूकर अर्थ देखें · नीचेसे प्रसंग चुनें', 'Tap any word for its meaning · choose a section at the bottom')), 900); }
  if (!isOrg(org)) org = 'k';
  const g0 = GROUP[org]; if (g0 && !g0.set.has(i)){ const f = gFirst(g0, i, IT.length - 1); i = f >= 0 ? f : g0.list[g0.list.length - 1]; }
  R.org = org; [R.a, R.b, R.n] = rangeFor(org, i);
  if (!$('#reader').classList.contains('on')) show('reader');
  renderAround(i); if (flash){ const el = document.getElementById('v' + i); if (el) el.classList.add('flash'); }
  if (line > 0){ scrollToLine(i, line); updateHeader(); }   // a page that begins inside the verse: at its first line
  savePos(i); anchorJump(i); setTimeout(backPill, 80);
}
function reopenReader(){ fixLast(); const l = WS().last; if (l && IT[l.i]) openReader(l.org, l.i); else show('home', false); }
function jumpTo(i){
  if (i < R.a || i > R.b || (RG() && !RG().set.has(i))){ openReader(R.org, i); return; }
  const pg = itemPage[i];
  if (pg >= R.pf && pg <= R.pt) scrollToItem(i, false); else renderAround(i);
  const w = W, r = readingNow(); setTimeout(() => { if (stillReading(w, r)) { updateHeader(); savePos(i); anchorJump(i); backPill(); } }, 60);
}
function refreshReader(){
  if (!$('#reader').classList.contains('on')) return;
  // keep the line at the top where it is, not only its verse: meanings that arrive with a part (needPart) grow the lines above it
  const bar = $('#reader .bar').getBoundingClientRect().bottom, top = [...document.querySelectorAll('#pages .verse .vtext p')].find(p => p.getBoundingClientRect().top >= bar - 2);
  const tv = top && top.closest('.verse'), i = tv ? +tv.dataset.i : topVisibleItem(), k = tv ? [...tv.querySelectorAll('.vtext p')].indexOf(top) : -1;
  const at = () => (k >= 0 && lineEl(i, k)) || document.getElementById('v' + i), off = document.getElementById('v' + i) ? at().getBoundingClientRect().top : 80;
  const pf = R.pf, pt = R.pt; let h = ''; for (let p = pf; p <= pt; p++) h += pageHTML(p);
  $('#pages').innerHTML = h; $('#endB').innerHTML = endHTML();
  if (document.getElementById('v' + i)) window.scrollBy(0, at().getBoundingClientRect().top - off);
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
function navSibs(){ const [a, b] = sibs(), set = (el, x, svg, first) => { el.hidden = !x; el.innerHTML = x ? (first ? svg : '') + '<span>' + esc(x.name) + '</span>' + (first ? '' : svg) : '';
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
  const row = (r, ln) => '<button data-to="' + r.i + '"' + (ln ? ' data-ln="' + ln + '"' : '') + ' class="' + (on(r) ? 'on' : '') + '"><span class="sr">' + esc(r.label || spanLabel(r.i, r.end)) + '</span><span class="sn">' + esc(r.name) + '</span></button>';
  openSheet('<label class="goq"><svg aria-hidden="true"><use href="#i-search"/></svg><input id="goQ" type="search" enterkeyhint="search" autocomplete="off" placeholder="' + esc(W.cite && W.cite.sec || GROUPINGS.some(v => v.at) ? T('अंग, संख्या या कोई पंक्ति', 'Ang, number or a line') : T('संख्या या कोई पंक्ति', 'A number or a line')) + '" aria-label="' + esc(T('इसमें खोजें', 'Find in this part')) + '"></label><div class="secs" id="goList">' + rows.map(r => row(r)).join('') + '</div>');
  const wire = () => $$('#goList [data-to]').forEach(b => b.onclick = () => { closeSheet(); const ln = +(b.dataset.ln || 0); if (ln) openReader(R.org, +b.dataset.to, true, ln); else jumpTo(+b.dataset.to); });
  // what the box finds, in what is open only: the sections whose label or name holds it (an Ang or a number is in the label),
  // then its lines that hold it, each opening at its line
  $('#goQ').oninput = () => { const q = $('#goQ').value.trim(), latin = /[a-zA-Z]/.test(q), f = x => latin ? normL(x || '') : normD(x || ''), nq = f(q);
    if (!q){ $('#goList').innerHTML = rows.map(r => row(r)).join(''); wire(); return; }
    const hit = rows.filter(r => f(r.label || spanLabel(r.i, r.end)).includes(nq) || f(r.name).includes(nq)), out = hit.map(r => row(r));
    if (nq.length >= 2) for (let i = A; i <= B && out.length < 60; i++){ if (g && !g.set.has(i)) continue; const t = IT[i].t || [];
      IT[i].v.forEach((l, n) => { if (out.length < 60 && (f(l).includes(nq) || latin && f(t[n]).includes(nq))) out.push(row({i, name: l, label: itemLabel(i)}, n)); }); }
    $('#goList').innerHTML = out.join('') || '<div class="empty">' + T('कुछ नहीं मिला।', 'Nothing found.') + '</div>'; wire(); };
  wire(); const o = $('#goList .on'); if (o) setTimeout(() => o.scrollIntoView({block: 'center'}), 60);
}
$('#rMid').onclick = () => sectionSheet();
$('#rBack').onclick = back;
// the same हिं · En · शब्द switch in every header (library, work, reader): one setting, shown and changed anywhere
$$('.lyr.layers button').forEach(b => b.onclick = () => { if (b.dataset.l === 'r'){ toggleRecite(); return; }
  if (S.settings.recite){ S.settings.recite = false; delete S.settings.preRecite; applyRecite(); }   // a meaning turned on ends recitation mode: only that meaning shows
  const was = LANG(), l = b.dataset.l; S.settings.layers[l] = !S.settings.layers[l];
  // the meanings and the app's language are coupled: English meaning on → English; only Hindi → Hindi; neither → unchanged
  if (S.settings.layers.e) S.settings.ui = 'en'; else if (S.settings.layers.h) S.settings.ui = 'hi';
  save(); syncLayers(); if (LANG() !== was) applyLang();
  const v = CURVIEW; if (v === 'reader') refreshReader(); });
// हिं · En on the library and work pages sets the language and the meaning with it: Hindi → the Hindi meaning only, English → the English meaning only
$$('.lyr.uilang button').forEach(b => b.onclick = () => { if (S.settings.ui === b.dataset.u) return; S.settings.ui = b.dataset.u; S.settings.layers.h = b.dataset.u === 'hi'; S.settings.layers.e = b.dataset.u === 'en'; if (S.settings.recite){ S.settings.recite = false; delete S.settings.preRecite; applyRecite(); } save(); applyLang(); syncLayers(); onView(CURVIEW); });
function syncLayers(){
  // the capsule's first two places are the two meaning switches shown for this work (capKinds)
  const cb = $$('#rLayers button'), ck = capKinds(); if (cb.length >= 2) [0, 1].forEach(n => { cb[n].hidden = !!W && n >= ck.length; });   // a meaning switch only for a meaning the work has
  if (cb.length >= 2 && Object.keys(LANGS).length) ck.forEach((k, n) => { const b = cb[n], M = LANGS[k] && LANGS[k].meaning; b.dataset.l = LK(k); b.textContent = M ? M.short : k; b.classList.toggle('lat', k === 'en'); b.classList.toggle('gur', k === 'pa'); });
  $$('.lyr.layers button').forEach(b => b.classList.toggle('on', b.dataset.l === 'r' ? !!S.settings.recite : layerOn(b.dataset.l))); $$('.lyr.uilang button').forEach(b => b.classList.toggle('on', S.settings.ui === b.dataset.u)); }
// a whole new state (a file opened with "Replace everything", or the cloud's): theme, language, meanings and the page all follow it
function applyState(){ applyTheme(); applyLang(); applyRecite(); applyTiming(); if (CURVIEW === 'reader' && W) refreshReader(); else onView(CURVIEW); }
function applyRecite(){ document.body.classList.toggle('recite', !!S.settings.recite); $('#rRecite').hidden = true; syncLayers(); }
// recitation mode is the fourth button of the reader's हिं · En · शब्द · 📖 capsule: turning it on hides
// the meanings (the layers that were on are remembered); turning it off — or turning any meaning on — brings them back
function toggleRecite(){
  const on = !S.settings.recite; S.settings.recite = on;
  if (on){ S.settings.preRecite = Object.assign({}, S.settings.layers); for (const k in S.settings.layers) S.settings.layers[k] = false; }
  else if (S.settings.preRecite){ Object.assign(S.settings.layers, S.settings.preRecite); delete S.settings.preRecite; }
  save(); applyRecite(); applyLang(); if (CURVIEW === 'reader') refreshReader();
  toast(on ? T('पाठ मोड: केवल मूल पाठ', 'Recitation mode: verses only') : T('अर्थ फिर दिखेंगे', 'Meanings shown again'));
}
$('#rRecite').onclick = toggleRecite;
// One ☰ sheet on every page: Bookmarks & notes (inside a work), the dark theme, the tour, and "More" — a
// page with the rare things (transliteration, sources, audio timing, privacy). Nothing here repeats the header:
// the meanings, recitation mode, the text size and the language are the header's capsules; sections are the reader's
// footer; the playing speed is in the player.
function mainMenu(){
  const inWork = !!W && CURVIEW !== 'library', th = S.settings.theme;
  openSheet('<div class="menu">' + (inWork ? '<button data-m="bm"><svg><use href="#i-bm"/></svg>' + LB.bm() + '</button>' : '') +
    '<div class="menusw">' + sw('mth', T('गहरा रंग (रात)', 'Dark theme'), '', th === 'dark', 'theme') + '</div>' +
    (S.timing.on && inWork ? '<div class="menusw"><label class="sw tsw"><svg class="swic" style="stroke:var(--saffron)"><use href="#i-clock"/></svg><span style="flex:1">' + T('ऑडियोका समय', 'Audio timing') + '</span><span class="tg"><input type="checkbox" id="mtm" checked><span></span></span></label></div>' + (SRC.au && Object.keys(myStarts()).filter(id => ID[id] != null).length ? '<button data-m="tclear" class="tsaf"><svg><use href="#i-undo"/></svg>' + T('मेरे बदलाव हटाएँ', 'Clear adjustments') + '</button>' : '') : '') +
    (gpOn() ? '<button data-m="group"><svg><use href="#i-group"/></svg>' + T('सामूहिक पाठ', 'Group paath') + (GP.role === 'lead' ? ' <span class="gplive">' + T('चला रहे हैं · ', 'Leading · ') + gpFmt(GP.code) + '</span>' : GP.role ? ' <span class="gpdot"></span>' : '') + '</button>' : '') +
    '<button data-m="share"><svg><use href="#i-share"/></svg>' + T('ऐप साझा करें', 'Share the app') + '</button>' +
    (NATIVE ? '<button data-m="dl"><svg><use href="#i-dl"/></svg><span class="grow">' + T('डाउनलोड', 'Downloads') + '</span>' + iosBadge() + '</button>' : '') +
    '<button data-tour><svg><use href="#i-tour"/></svg>' + LB.tour() + '</button>' +
    '<button data-m="set"><svg><use href="#i-set"/></svg>' + LB.more() + '</button></div>');
  if ($('#mtm')) $('#mtm').onchange = async () => { S.timing.on = false; save(); applyTiming(); closeSheet(); await timingSwitched(); if (CURVIEW === 'reader') refreshReader(); if (CURVIEW === 'settings') renderSettings(); toast(T('ऑडियोका समय: बंद', 'Audio timing: off')); };   // while on, ☰ turns it off
  $('#mth').onchange = e => { S.settings.theme = e.target.checked ? 'dark' : 'light'; applyTheme(); save(); };   // light or dark, nothing else
}
$('#rMore').onclick = mainMenu;
$('#sheetBody').addEventListener('click', ev => {
  const b = ev.target.closest('[data-m]'); if (!b) return;
  const m = b.dataset.m; closeSheet();
  if (m === 'bm') show('bookmarks'); if (m === 'set') show('settings'); if (m === 'tclear') clearTimingAsk(); if (m === 'share') shareApp(); if (m === 'group') gpSheet(); if (m === 'dl') show('downloads');
});
// ☰ › Share the app: one short line and one link, <site>/get, which sends an Android phone to the store app
// (library/apps.json → "store") and anything else to the website; chat apps show the site's card under it (title, the
// library's contents, the picture app/share-card.png). Through the phone's share sheet, or copied where there is none
async function shareApp(){
  // ?app=<id> only for a store app other than the first (library/apps.json): with one app the link stays short
  const app = new URLSearchParams(location.search).get('app'); let first = '';
  try { first = Object.keys(await getJSON('apps')).find(k => !k.startsWith('_')) || ''; } catch (e) {}
  const link = location.origin + '/get' + (app && app !== first ? '?app=' + encodeURIComponent(app) : '');
  const text = T('शास्त्र — पढ़ें, अर्थ समझें और पाठ सुनें। निःशुल्क, बिना विज्ञापन।', 'Scriptures — read, understand and listen. Free, no ads.') + '\n' + link;   // the card under the link says what is inside
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the phone's own share sheet
  try { if (navigator.share){ await navigator.share({title: T('शास्त्र', 'Scriptures'), text}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(text); toast(T('लिंक कॉपी हो गया — अब कहीं भी चिपकाएँ', 'Copied — paste it anywhere')); } catch (e) { toast(link); }
}
function setSize(d){
  const i = topVisibleItem(); S.settings.size = Math.max(16, Math.min(34, S.settings.size + d)); applyTheme(); save();
  if ($('#reader').classList.contains('on') && i != null) scrollToItem(i);
  toast(LB.size() + ' ' + DEV(S.settings.size));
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
  const v = ev.target.closest('.verse'), i = v ? +v.dataset.i : null;
  const a = ev.target.closest('[data-a]');
  if (a){
    const act = a.dataset.a;
    if (act === 'play'){ qClear(); playFrom(i, i); }   // ▶ beside a verse plays that verse; “Listen from here” keeps going
    else if (act === 'tstart' || act === 'tend'){
      if (!PL.on || !ytOK){ toast(T('पहले ऑडियो चलाएँ — फिर जिस पदको सुन रहे हैं उसीके बटन दबाएँ', 'Start the audio first, then tap the buttons of the verse you are hearing')); return; }
      setTime(i, act === 'tstart' ? 1 : 2, nowAt()); if (act === 'tstart'){ flagDone(IT[i].id); save(); } rerenderItem(i);
    }
    else if (act === 'tn'){ const x = SRC.au.at[IT[i].id], k = +a.dataset.k; if (setTime(i, k, Math.max(0, x[k] + a.dataset.d * step())) === false) return; if (k === 1){ flagDone(IT[i].id); save(); } rerenderItem(i); if (!livePlay()) snippet(i, k); }
    else if (act === 'tflag') toggleFlag(i);
    else if (act === 'tok'){
      // ✓ Confirm: a helper's time becomes yours; a start the library lists to check (or a flagged one) is kept as it is,
      // as a start confirmed, so it leaves the to-hear list and goes with your next send
      if (confirmVerse(i) !== false) toast(T('पुष्टि हुई — अब यह आपका है', 'Confirmed — it is now yours'));
    }
    else if (act === 'tundo'){ if (!undoLine(i)) clearStart(i); toast(T('पहले जैसा', 'Restored')); }
    else if (act === 'lstart' || act === 'lend'){
      if (!PL.on || !ytOK){ toast(T('पहले ऑडियो चलाएँ — फिर जो पंक्ति सुन रहे हैं उसीका बटन दबाएँ', 'Start the audio first, then tap the buttons of the line you are hearing')); return; }
      markLine(i, +a.dataset.k, act === 'lend');
    }
    else if (act === 'tnone'){ setTime(i, 2, null); rerenderItem(i); }
    else if (act === 'bm'){ const me = ME(), k = KEY(IT[i].id); const had = !!me.bm[k]; if (had) delete me.bm[k]; else { me.bm[k] = Date.now(); if (TOUR) TOUR.bmAdded = true; } save(); rerenderItem(i); toast(!had ? T('बुकमार्क जोड़ा', 'Bookmarked') : T('बुकमार्क हटाया', 'Bookmark removed')); }
    else if (act === 'enote') noteSheet(i, +a.dataset.k);
    else if (act === 'menu') itemMenu(i);
    else if (act === 'done'){ const o = a.dataset.o, n = +a.dataset.n, d = DONE(ME(), o); if (d[n]) delete d[n]; else d[n] = Date.now(); save(); const box = a.closest('.pause'); const tmp = document.createElement('div'); tmp.innerHTML = pauseHTML(+a.dataset.i); const nb = Array.from(tmp.children).find(x => x.dataset.pause === o + n); if (box && nb) box.replaceWith(nb); if (d[n]) toast(VN(n, o) + T(' पूर्ण', ' complete')); }
    return;
  }
  const w = ev.target.closest('.w'); if (w){ w.classList.add('sel'); const vb = w.closest('.verse'); wordSheet(w.dataset.w || w.textContent, null, vb ? langOf(+vb.dataset.i) : W.lang); }
}
function noteSheet(i, k){
  const me = ME(), key = KEY(IT[i].id), arr = me.notes[key] || [], cur = k != null ? arr[k] : null;
  openSheet('<h2>' + (cur ? T('टिप्पणी बदलें', 'Edit note') : T('अपनी टिप्पणी लिखें', 'Write a note')) + '</h2><p class="small muted">' + esc(itemLabel(i)) + '</p><textarea id="nt" placeholder="' + T('अपने विचार, भाव या कथा यहाँ लिखें…', 'Your thoughts or the story behind this verse…') + '">' + esc(cur ? cur.t : '') + '</textarea><div class="acts"><button class="btn" id="nSave">' + T('सेव करें', 'Save') + '</button>' + (cur ? '<button class="btn ghost" id="nDel">' + T('हटाएँ', 'Delete') + '</button>' : '') + '</div>');
  setTimeout(() => $('#nt').focus(), 250);
  $('#nSave').onclick = () => { const t = $('#nt').value.trim(); if (!t){ closeSheet(); return; } if (cur){ cur.t = t; cur.ts = Date.now(); } else { (me.notes[key] = arr).push({t, ts: Date.now()}); } save(); closeSheet(); rerenderItem(i); toast(T('टिप्पणी सेव हुई', 'Note saved')); };
  if ($('#nDel')) $('#nDel').onclick = () => { arr.splice(k, 1); if (!arr.length) delete me.notes[key]; save(); closeSheet(); rerenderItem(i); };
}
function itemMenu(i){
  const id = IT[i].id, edited = verseOf(i).edited || MK().some(k => { const m = mean(k, i); return m && m.edited; });
  openSheet('<p class="small muted">' + esc(itemLabel(i)) + '</p><div class="menu">' + (hasAu(i) ? '<button data-x="play"><svg><use href="#i-play"/></svg>' + T('यहाँसे सुनें', 'Play from here') + '</button>' : '') + '<button data-x="note"><svg><use href="#i-note"/></svg>' + T('टिप्पणी लिखें', 'Write a note') + '</button>' + '<button data-x="copy"><svg><use href="#i-copy"/></svg>' + T('पद और अर्थ कॉपी करें', 'Copy verse and meaning') + '</button>' + '<button data-x="sv"><svg><use href="#i-share"/></svg>' + T('पद साझा करें', 'Share verse') + '</button>' + (EDITS ? '<button data-x="edit"><svg><use href="#i-edit"/></svg>' + T('पद या अर्थ सुधारें', 'Improve verse or meaning') + '</button>' : '') + (edited ? '<button data-x="revert"><svg><use href="#i-edit"/></svg>' + T('मेरा सुधार हटाएँ (पद लौटाएँ)', 'Remove my correction (restore the verse)') + '</button>' : '') + '</div>');
  $$('#sheetBody [data-x]').forEach(b => b.onclick = () => {
    const x = b.dataset.x; closeSheet();
    if (x === 'play'){ qClear(); playFrom(i, R.b); PL.whole = false; PL.endMsg = RNAME() + T(' पूर्ण', ' finished'); }   // to the end of what is open: the kāṇḍa, or the vishram
    if (x === 'copy'){ const ks = shownKinds().length ? shownKinds() : capKinds(); const txt = verseOf(i).v.map(sv).join('\n') + ks.map(k => mean(k, i)).filter(Boolean).map(m => '\n\n' + m.x).join(''); (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast(T('कॉपी हो गया', 'Copied'))).catch(() => toast(T('कॉपी नहीं हो सका', 'Could not copy'))); }
    if (x === 'sv') shareLink('v', i);
    if (x === 'note') noteSheet(i, null);
    if (x === 'edit') editSheet(i);
    if (x === 'revert'){ S.profiles.forEach(p => { delete p.fix[KEY(id)]; MK().forEach(k => { if (SRC[k]) delete p.fix[KEY(SRC[k].id + ':' + id)]; }); }); save(); rerenderItem(i); toast(T('पद लौटाया', 'Verse restored')); }
  });
}
function editSheet(i){
  const id = IT[i].id, vv = verseOf(i), EK = MK().filter(k => SRC[k] && mean(k, i));
  openSheet('<h2>' + T('सुधार करें', 'Correct') + '</h2><p class="small muted">' + T('अपनी छपी पुस्तकसे मिलाकर सुधारें। मूल डेटा नहीं बदलेगा — सुधार आपकी फ़ाइलमें रहेगा और कभी भी हटाया जा सकता है।', 'Your correction is kept in your file and can be removed any time.') + '</p><div class="field"><label>' + esc(itemLabel(i)) + '</label><textarea id="ev" style="font-weight:700">' + esc(vv.v.join('\n')) + '</textarea></div>' + EK.map(k => '<div class="field"><label>' + LBM(k) + ' · ' + esc(TT(SRC[k].meta.title)) + '</label><textarea id="em-' + k + '"' + (k === 'en' ? ' class="lat"' : '') + '>' + esc(mean(k, i).x) + '</textarea></div>').join('') + '<div class="acts"><button class="btn" id="eSave">' + T('सेव करें', 'Save') + '</button></div>');
  $('#eSave').onclick = () => {
    const me = ME(); const v = $('#ev').value.split('\n').map(s => s.trim()).filter(Boolean);
    if (v.join('\n') !== IT[i].v.join('\n')) me.fix[KEY(id)] = {v}; else delete me.fix[KEY(id)];
    EK.map(k => [k, '#em-' + k]).forEach(([k, sel]) => { if (!$(sel) || !SRC[k]) return; const x = $(sel).value.trim(), orig = (SRC[k].m[id] || [])[0], key = KEY(SRC[k].id + ':' + id); if (x !== orig) me.fix[key] = {m: x}; else delete me.fix[key]; });
    save(); closeSheet(); rerenderItem(i); toast(T('सुधार सेव हुआ', 'Correction saved'));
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
  if (!url){ toast(T('यह लिंक नहीं बन सका', 'Could not make this link')); return; }
  // the message (the owner): a verse's first four lines, a part's name and work; the link on a line of its own. The chat's
  // card says where it is from and carries the meaning, so the message does not repeat it
  const tl = new Set(IT[i].tl || []), lines = verseOf(i).v.filter((l, k) => !tl.has(k)).slice(0, 4).map(sv);
  const text = (name ? name + ' · ' + TT(W.title) : kind === 'v' ? lines.join('\n') : KNAME(IT[i].p) + ' · ' + TT(W.title)) + '\n' + url;   // a part, a section or a topic: its name and work
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the device's own share sheet
  if (navigator.share) navigator.share({text}).catch(() => {});   // the link inside the text: a url apart would be joined to it on one line
  else (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => toast(T('लिंक कॉपी हो गया', 'Link copied'))).catch(() => toast(T('कॉपी नहीं हो सका', 'Could not copy')));
}
// Share <work> (the owner: as a verse and a part are shared), at the end of About this work: the work's name, then its link
// on a line of its own, s.craadle.org/w12 (its place in library/links.json "w", which never changes), else the site's ?w=
async function shareWork(id){
  let url = null; try { const G = await getJSON('links'), n = (G.w || []).indexOf(id); if (SHARE_URL && n >= 0) url = SHARE_URL + '/w' + (n + 1); } catch (e) {}
  if (!url) url = location.origin + location.pathname + '?w=' + encodeURIComponent(id);
  const nd = workNode(id), text = TT(nd.title || (W && W.id === id ? W.title : {hi: id, en: id})) + '\n' + url;
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the device's own share sheet
  if (navigator.share) navigator.share({text}).catch(() => {});
  else (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => toast(T('लिंक कॉपी हो गया', 'Link copied'))).catch(() => toast(T('कॉपी नहीं हो सका', 'Could not copy')));
}
// a part's or a section's row: its ⋮ (or a long press on the row) opens a sheet with its name, how much and how long, then
// ▶ Play, Add to queue and Share <name> (the owner, in that order); Play and Add to queue only where it has a recording.
// share: [kind, verse] of its link — a part 'p', a section 's', or a stretch that is neither (a topic) by its first verse 'v'
function rowSheet(name, a, b, share, li){
  const ds = li && li.querySelector('.ds') ? li.querySelector('.ds').textContent : '', dur = li && li.querySelector('.ldur') ? li.querySelector('.ldur').textContent : '', au = firstAu(a, b) != null;
  openSheet('<h2>' + esc(name) + '</h2>' + (ds || dur ? '<p class="small muted">' + esc([ds, dur].filter(Boolean).join(' · ')) + '</p>' : '') + '<div class="menu">' +
    (au ? '<button data-x="rplay"><svg><use href="#i-play"/></svg>' + T('सुनें', 'Play') + '</button><button data-x="rqueue"><svg><use href="#i-queue"/></svg>' + T('कतारमें जोड़ें', 'Add to queue') + '</button>' : '') +
    '<button data-x="rshare"><svg><use href="#i-share"/></svg>' + esc(T('साझा करें: ', 'Share ') + name) + '</button></div>');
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
  toastLight(T(name + ' कतारमें जुड़ा · आगे ' + DEV(PL.q.length), name + ' added to queue · ' + PL.q.length + ' up next'));
}
function qNext(){ while (PL.q.length){ const x = PL.q.shift(); if (playRange('k', x.a, x.b, true)) return true; } return false; }
// opening a link: the verse lit, the section at its first verse, the part at its start with "▶ Play <part>"
async function openLink(l){
  const m = /^([vsp])([0-9]+)$/.exec(l || ''); if (!m) return false;
  let L; try { L = await linkIndex(); } catch (e) { return false; }
  const n = +m[2]; let i = null;
  if (m[1] === 'v'){ const C = await linkChunk(L, Math.floor((n - 1) / L.chunk)); if (C[n] && ID[C[n][0]] != null) i = ID[C[n][0]]; }
  else if (m[1] === 's'){ const e = L.s[n]; if (e) i = IT.findIndex(x => x.p === e[0] && String(x.s) === e[1]); }
  else { const e = L.p[n]; if (e) i = IT.findIndex(x => x.p === e[0]); }
  if (i == null || i < 0) return false;   // a verse no longer in the work: the work's own page
  openReader('k', i, m[1] === 'v');
  if (m[1] === 'p' && hasAu(i)){ const p = IT[i].p; let b = i; while (b + 1 < IT.length && IT[b + 1].p === p) b++; setTimeout(() => toastAct(KNAME(p), '▶ ' + T('सुनें', 'Play'), () => playRange('k', i, b)), 600); }
  return true;
}
// "Get the app": a phone with Android that came by a link, on the website (not in the app); ✕ hides it for good
async function appBar(){
  if (S.settings.noAppBar || IN_APP || !/Android/i.test(navigator.userAgent) || BUNDLE) return;
  let store = ''; try { const A = await getJSON('apps'), wp = (W && W.path) || ''; for (const k in A){ const a = A[k]; if (a && a.store && (a.shelves || []).some(x => wp === x || wp.startsWith(x + '/'))){ store = a.store; break; } } } catch (e) {}
  if (!store) return;
  const b = document.createElement('div'); b.id = 'appBar'; b.className = 'appbar';
  b.innerHTML = '<span>' + T('ऐप में पढ़ें और सुनें', 'Read and play in the app') + '</span><a class="btn small" href="' + esc(store + (store.includes('?') ? '&' : '?') + 'referrer=utm_source%3Dshare') + '" target="_blank" rel="noopener">' + T('ऐप लें', 'Get the app') + '</a><button class="vb" aria-label="close">✕</button>';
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
function markBar(i){
  const x = SRC.au.at[IT[i].id], mine = myStarts()[IT[i].id], own = ownAt(IT[i].id), est = toHear(i), by = fromOf(IT[i].id);
  // a start set by the verse before's Ends now says so (the owner: ↶ came on a verse he had not touched, with no ✓)
  const pm = i > 0 && myStarts()[IT[i - 1].id], fromEnd = mine && x && pm && pm[0] === x[0] && pm[2] != null && Math.abs(pm[2] - x[1]) < 0.001;
  const when = x ? T('शुरू ', 'Start ') + fmtT(x[1]) + (x[2] != null ? T(' · अंत ', ' · end ') + fmtT(x[2]) : '') : T('ऑडियोमें समय नहीं', 'No time in the recording');
  // − / + sit on either side of "Starts now" / "Ends now", in the same line: for a start you set, and for an end that is set
  const grp = (k, act, label, on) => '<span class="tgrp">' + (on ? '<button class="tn" data-a="tn" data-k="' + k + '" data-d="-1" aria-label="−">−</button>' : '') + '<button data-a="' + act + '">' + label + '</button>' + (on ? '<button class="tn" data-a="tn" data-k="' + k + '" data-d="1" aria-label="+">+</button>' : '') + '</span>';
  // a time confirmed — on this phone ("yours") or by the owner and already in the library ("sent") — has − / + for fine-tuning
  // under the times: "Until next" when an end is set; ↶ Undo is the verse's bottom-left corner; the step is in the player bar; the ⋮ menu holds nothing about timing
  const chips = own && x && x[2] != null ? '<button class="tchip" data-a="tnone">' + T('अगले पद तक', 'Until next') + '</button>' : '';
  return '<div class="tmark">' + grp(1, 'tstart', '⏱ ' + T('अभी शुरू', 'Starts now'), !!(own && x)) + grp(2, 'tend', '⏹ ' + T('अभी समाप्त', 'Ends now'), !!(own && x && x[2] != null)) + 
    '<span class="tinfo">' + when + (by ? ' · <b class="test">' + T('', 'from ') + esc(by) + T(' का — सुनें', ' — to hear') + '</b>' : mine ? ' · <b>' + T('आपका', 'yours') + (fromEnd ? T(' — ' + playLabel(i - 1) + 'के अंतसे', ', from the end of ' + playLabel(i - 1)) : '') + '</b>' : own ? ' · <b>' + T('भेजा हुआ', 'sent') + '</b>' : est && SRC.au.toHearSet.has(IT[i].id) ? ' · <b class="test">' + T('अनुमान', 'estimated') + '</b>' : est ? ' · <b class="test">' + T('आपके समयके अनुसार खिसकाया', 'moved to fit your times') + '</b>' : '') + '</span>' + (chips ? '<span class="tchips">' + chips + '</span>' : '') + '</div>';
}
// how far each − / + moves a time: the saffron ±… s chip in the player bar, beside ✕, shown while timing is on
const STEPS = [0.1, 0.25, 0.5, 1];
function syncStep(){ const b = $('#pStep'); b.hidden = !S.timing.on; b.textContent = '±' + step() + ' s'; syncToHear(); }
// Next ▸ (saffron, beside the step while Audio timing is on): the next verse still to hear after the one playing (or in view),
// round to the first; one tap goes there and plays it. It shows how many are left and hides when none is.
function toHearIds(){ const A = SRC.au; if (!S.timing.on || !A || !A.toHearSet) return []; return IT.map((x, i) => i).filter(toHear); }
function syncToHear(){ const b = $('#pToHear'), n = toHearIds().length; b.hidden = !n; b.textContent = T('अगला ▸ ', 'Next ▸ ') + DEV(n); }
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
  toast(had ? T('ऑडियोका समय जाँचना — हटाया', 'Review audio timing — removed') : T('यह पद सुननेकी सूचीमें है', 'This verse is on the to-hear list'));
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
   nothing could correct it). Only in a verse of more than 5 lines, in timing mode: ⏱ at a line's left, "this line starts
   now"; ⏹ at its right, "it ends now" (music or a refrain follows), which also starts the next line when you have not set
   its start, as a verse's Ends now does. No times are shown: a button you set has a saffron circle behind its sign, blue once sent. Each mark
   is a singing of that line ([track, start, line, end]); a tap within 4 s of your mark of the same line is that singing
   again (the new tap wins), a later one another singing (a rahao sung again). ↶ takes back the last line mark of the verse.
   They go with Publish changes ("lines" in the Timing: issue; tools/audio/apply_confirmed_times.py → confirmed-alignment-lines.json) and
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
  const ic = { s: '⏱', e: '⏹' };   // the very signs of the verse's Starts now / Ends now (the owner: nothing new to learn)
  return IT[i].v.map((_, k) => {
    const ms = L.filter(o => o[2] === k), es = ms.filter(o => o[3] != null), n = DEV(k + 1);
    return ['<button class="vb lt ls' + st(ms) + '" data-a="lstart" data-k="' + k + '" aria-label="' + T('पंक्ति ' + n + ' अभी शुरू', 'Line ' + n + ' starts now') + '">' + ic.s + '</button>',
      '<button class="vb lt le' + st(es) + '" data-a="lend" data-k="' + k + '" aria-label="' + T('पंक्ति ' + n + ' अभी समाप्त', 'Line ' + n + ' ends now') + '">' + ic.e + '</button>'];
  });
}
function markLine(i, k, isEnd){
  const A = SRC.au, id = IT[i].id, t = PL.t, a = AUT[t] || [], m = a.findIndex(x => x[0] === i);
  if (m < 0){ toast(T('यह पद दूसरी रिकॉर्डिंगमें है — उसी रिकॉर्डिंगको चलाकर लगाएँ', 'This verse is in another recording — play that recording to mark it')); return; }
  const sec = Math.round(nowAt() * 10) / 10, vs = a[m][1], ve = endOf(i) ?? (m + 1 < a.length ? a[m + 1][1] : null);
  if (sec < vs - 0.05){ toast(T('यह पदकी शुरुआतसे पहले है — पहले पदकी शुरुआत ठीक करें', 'That is before the verse starts — move the verse’s start first')); return; }
  if (ve != null && sec > ve + 0.05){ toast(T('यह पदके बाद है — पहले पदका अंत या अगले पदकी शुरुआत ठीक करें', 'That is after the verse — move its end or the next verse’s start first')); return; }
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
      if (s0 == null || s0 >= sec){ toast(T('पहले ⏱ से इस पंक्तिकी शुरुआत लगाएँ', 'Mark this line’s start first (⏱)')); return; }
      o = [t, Math.round(s0 * 10) / 10, k, null]; L.push(o); }
    const was = o[3]; o[3] = sec;
    // ⏹ also starts the next line; ⏹ tapped again moves the start it gave the next line with the end (the owner, Shabad 13.1:
    // the end was corrected, but the next line kept starting at the first ⏹, so the line went on being left at its old end)
    const nx = was != null && L.find(x => x !== o && x[0] === t && x[2] === k + 1 && Math.abs(x[1] - was) < 0.05);
    if (nx){ if (nx[3] == null || nx[3] > sec) nx[1] = sec; }
    else if (k + 1 < IT[i].v.length && !L.some(x => x[0] === t && x[2] === k + 1 && x[1] >= o[1])) L.push([t, sec, k + 1, null]);
  }
  L.sort((x, y) => x[0] - y[0] || x[1] - y[1]);
  const LS = S.timing.lines[tkey()] = S.timing.lines[tkey()] || {}; LS[id] = L;
  const U = S.timing.lundo[tkey()] = S.timing.lundo[tkey()] || []; U.push([id, prev]); if (U.length > 200) U.shift();
  save(); buildAudio(); rerenderItem(i);
  toast(T('पंक्ति ', 'Line ') + DEV(k + 1) + (isEnd ? T(' अभी समाप्त', ' ends now') : T(' अभी शुरू', ' starts now')));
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
function ytPost(func, args){ const f = ytFrame(); if (f && f.contentWindow) f.contentWindow.postMessage(JSON.stringify({event: 'command', func, args: args || []}), '*'); }
function ytLoad(vid, start){
  ytVid = vid; ytOK = false; ytInfo = {t: start, st: -1, d: 0};
  // the page's address goes with the request (YouTube refuses an embed that comes without one: its error 153)
  $('#ytBox').innerHTML = '<iframe id="ytf" width="200" height="200" src="https://www.youtube.com/embed/' + vid + '?enablejsapi=1&autoplay=1&playsinline=1&rel=0&modestbranding=1&start=' + Math.floor(start) + (location.origin && location.origin !== 'null' ? '&origin=' + encodeURIComponent(location.origin) : '') + '" title="YouTube" frameborder="0" referrerpolicy="strict-origin-when-cross-origin" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';
  const f = ytFrame(); let n = 0;
  // knock until the player answers: every 0.5 s, then every second, for up to two minutes (a slow phone network)
  const hello = () => { if (ytOK || f !== ytFrame() || n++ > 130) return; try { f.contentWindow.postMessage(JSON.stringify({event: 'listening', id: 'manas', channel: 'widget'}), '*'); } catch (e) {} setTimeout(hello, n < 20 ? 500 : 1000); };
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
  return h ? DEV(h) + T(' घं', ' h') + (r ? ' ' + DEV(r) + T(' मि', ' m') : '') : DEV(m) + T(' मि', ' m'); }
function applyRate(){ if (ytOK) ytPost('setPlaybackRate', [RATE()]); if (PL.on) pSub(); syncRate(); }
function syncRate(){ const b = $('#pRate'); b.textContent = RATE() + '×'; b.classList.toggle('on', RATE() !== 1); }
function setRate(r){ RATE_NOW = RATES.includes(r) ? r : 1; applyRate(); }   // a group paath's leader sends it with its next state (gpLead)
// the speed button opens the speed sheet: Normal first and largest, then slower and faster; a tap chooses and closes it
const RATEN = {0.75: ['धीमी', 'Slower'], 1: ['सामान्य', 'Normal'], 1.25: ['तेज़', 'Faster'], 1.5: ['और तेज़', 'Fastest']};
function openRate(){
  const b = r => '<button class="btn' + (r === RATE() ? '' : ' ghost') + '" data-rate="' + r + '">' + (r === 1 ? '1× · ' + T(RATEN[1][0], RATEN[1][1]) : '<b>' + r + '×</b><small>' + T(RATEN[r][0], RATEN[r][1]) + '</small>') + '</button>';
  openSheet('<h2>' + T('चलानेकी गति', 'Playing speed') + '</h2><div class="rates">' + b(1) + '<div class="acts">' + RATES.filter(r => r !== 1).map(b).join('') + '</div></div>' +
    '<p class="small muted">' + T('ऐप दोबारा खोलनेपर गति फिर सामान्य (1×) हो जाती है।', 'The speed goes back to Normal (1×) each time the app is opened.') + '</p>');
  $$('#sheetBody [data-rate]').forEach(x => x.onclick = () => { setRate(+x.dataset.rate); closeSheet(); });
}
$('#pRate').onclick = openRate;
// 🔁 Repeat: a tap turns it on (filled saffron, "Repeat" under the verse) or off; the stretch playing starts again at its end
$('#pLoop').onclick = () => { PL.loop = !PL.loop; syncLoop(); pSub(); toastLight(PL.loop ? (PL.one ? T('यह पद दोहराया जाएगा', 'This verse will repeat') : T('अंत होनेपर यह शुरूसे फिर चलेगा', 'It will play again from its start when it ends')) : T('दोहराव बंद', 'Repeat off')); };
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
  if (navigator.onLine === false){ ytNote('<p>' + T('सुननेके लिए इंटरनेट चाहिए।', 'Playing needs the internet.') + '</p>'); return; }   // offline: not a blocked page
  const msg = why === 'refused' ? T('यह रिकॉर्डिंग YouTube के बाहर नहीं चलती।', 'This recording plays only on YouTube.')
    : why === 'gone' ? T('यह रिकॉर्डिंग YouTube पर अब नहीं मिलती।', 'This recording is no longer on YouTube.')
    : T('YouTube शुरू होनेमें समय ले रहा है…', 'YouTube is taking a while to start…');
  ytNote('<p>' + msg + '</p>' + (why === 'gone' ? '' : '<a class="btn" target="_blank" rel="noopener" href="' + ytWatchURL() + '">' + T('YouTube पर इसी पदसे सुनें ↗', 'Play on YouTube from this verse ↗') + '</a>'));
}
window.addEventListener('message', e => {
  if (!/youtube(-nocookie)?\.com$/.test((e.origin || '').replace(/^https?:\/\/(www\.)?/, ''))) return;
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
function pSub(){ const out = CURVIEW !== 'reader', g = GP.role ? gpSub() : '', sp = RATE() !== 1 && GP.role !== 'follow' ? T('गति ', 'Speed ') + RATE() + '×' : '', lp = PL.loop && GP.role !== 'follow' ? T('दोहराव', 'Repeat') : '', nq = PL.q.length && GP.role !== 'follow' ? T('आगे: ', 'Next: ') + PL.q[0].name + (PL.q.length > 1 ? ' +' + DEV(PL.q.length - 1) : '') : '';   // a speed other than 1× is named (the owner: seen, so never a mystery)
  $('#pTrack').textContent = g || [lp, sp, nq, out ? T('पदपर जाएँ ›', 'Go to verse ›') : ''].filter(Boolean).join(' · '); $('#pInfo').classList.toggle('go', out);
  $('#pInfo').setAttribute('aria-label', T('चल रहे पदपर जाएँ', 'Go to the verse playing')); }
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
  if (GP.role === 'follow'){ if (GP.on){ gpNoPlay(); return; } gpStop(); toast(T('सामूहिक पाठ छोड़ा', 'Left the group paath')); }   // in a group paath only the leader's device plays (two would echo); waiting for one not yet started, ▶ leaves it and plays here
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
  if (nx != null){ if (!g && nx > tr.li + 1) toastLight(T('आगेके अंशकी रिकॉर्डिंग नहीं है — अगली रिकॉर्डिंगसे जारी', 'No recording for the next part — continuing with the next one')); const whole = PL.whole, msg = PL.endMsg; playFrom(nx, PL.end); PL.whole = whole; PL.endMsg = msg; return; }   // the reading goes on in the next recording: what was asked for (the whole work, a part, a day) is kept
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
    const last = PL.end != null ? PL.end : tr0.li, whole = PL.whole, msg = whole ? T('पाठ पूर्ण', 'Recitation complete') : PL.endMsg || T('पूर्ण', 'Finished');
    stopAudio(); const nx = whole ? null : GROUP[PL.org] ? nextAu(last + 1, IT.length - 1, PL.org) : firstAu(last + 1, Math.min(IT.length - 1, last + 80));
    if (TOUR && TOUR.waiting) return;   // the tour's verse has been heard: the tour finishes (no "Play on")
    const P = PLAN[R.org], af = P && R.n === P.n && last === P.ends[P.n - 1] && (P.after || [])[0];
    if (nx == null && af && PAGEWORK(af)) toastAct(msg, '▶ ' + pageTitle(af), () => openPage(af, true));
    else if (nx == null) toastLight(msg); else toastAct(msg, T('▶ आगे सुनें', '▶ Play on'), () => { if (!$('#reader').classList.contains('on')) openReader(R.org, nx); qClear(); playFrom(nx); });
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
    stopAudio(); toastLight(msg || T('पूर्ण', 'Finished')); return;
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
  if (PL.on && SRC.au.at[id] && cur[0] !== PL.t && sec != null){ toast(T('यह पद दूसरी रिकॉर्डिंगमें है — उसी रिकॉर्डिंगको चलाकर लगाएँ', 'This verse is in another recording — play that recording to mark it')); return false; }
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
    else { toast(mine ? T('अंत शुरुआतके बाद होना चाहिये', 'The end must come after the start') : T('पहले “अभी शुरू” से इसकी शुरुआत लगाएँ', 'Mark its start first (Starts now)')); return false; }
  }
  if (k === 1 && v[2] != null && v[2] <= v[1]) v[2] = null;
  // Order is kept between the verses confirmed: a start cannot go before the previous set start, or at or past the
  // next set start — say which verse is in the way, so it can be moved first
  if (k === 1 && p && v[1] <= p[1] + 0.1){ toast(T('पिछला पद इसके बाद शुरू होता है (', 'The verse before starts later than that (') + fmtT(p[1]) + T(') — पहले उसकी शुरुआत आगे-पीछे करें', ') — move its start first')); return false; }
  if (k === 1 && n && v[1] >= n[1] - 0.1){ toast(T('अगला पद इससे पहले शुरू होता है (', 'The next verse starts before that (') + fmtT(n[1]) + T(') — पहले उसकी शुरुआत आगे करें', ') — move its start first')); return false; }
  // Neighbours move together: an end moved past the next set start carries that start with it; a start
  // moved before the previous verse's set end pulls that end back. Nothing is silently cut; refused only when a neighbour
  // would be squeezed to nothing (its start reaching its end, or the set start after it).
  const link = [];
  if (k === 2 && v[2] != null && n && v[2] > n[1] + 0.001){
    let nn = null; for (let q = rows.findIndex(x => IT[x[0]].id === nid) + 1; q < rows.length; q++) if (ownAt(IT[rows[q][0]].id)){ nn = ownAt(IT[rows[q][0]].id); break; }
    const room = n[2] != null ? n[2] : nn ? nn[1] : Infinity;
    if (room <= v[2] + 0.1){ toast(n[2] != null ? T('अगला पद इतनी जल्दी समाप्त होता है — पहले उसका अंत आगे करें', 'The next verse ends too soon for that — move its end first') : T('उसके बादका पद इससे पहले शुरू होता है — पहले उसकी शुरुआत आगे करें', 'The verse after next starts before that — move its start first')); return false; }
    link.push([nid, [n[0], v[2], n[2] == null ? null : n[2]]]);
  }
  if (k === 1 && p && p[2] != null && v[1] < p[2] - 0.001) link.push([pid, [p[0], p[1], v[1]]]);
  // "Ends now" also starts the next verse: an end on this verse gives the verse after it, when its start
  // is not confirmed, that end as its start — it is yours from then on, and while the two are equal the start follows the
  // end (− / + on the end move both), so no second tap is needed at the very moment the next verse begins.
  const nx = jj >= 0 ? rows[jj + 1] : null, nxid = nx ? IT[nx[0]].id : null;
  if (k === 2 && v[2] != null && nx){
    if (!ownAt(nxid)){
      if (n && v[2] >= n[1] - 0.1){ toast(T('आगेका पद इससे पहले शुरू होता है (', 'A verse after this starts before that (') + fmtT(n[1]) + T(') — पहले उसकी शुरुआत आगे करें', ') — move its start first')); return false; }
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
  toast((k === 1 ? T('शुरुआत: ', 'Starts at ') : T('अंत: ', 'Ends at ')) + (sec == null ? '—' : fmtT(sec)) + (dropped.length ? T(' · हटाई गई: ', ' · removed your earlier start for ') + dropped.map(playLabel).join(', ') : ''));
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
  const h = '<b><span class="arr">' + (i >= topVisibleItem() ? '↓' : '↑') + '</span>' + T('', 'Go to ') + esc(playLabel(i)) + T(' पर जाएँ', '') + '</b>' + (where ? '<small>' + esc(where) + '</small>' : '');   // "Go to <verse>", a big arrow pointing the way
  if (b.innerHTML !== h) b.innerHTML = h; b.style.bottom = (innerHeight - pl.top + 10) + 'px'; b.hidden = false;
}
setInterval(jumpPill, 300);
// a group's reading (a writer's verses, a bani) plays only its own verses, from its first that has a recording
function playRange(org, a, b, queued){ const g = GROUP[org], st = g ? nextAu(a, b, org) : firstAu(a, b); if (st == null) return false; if (!queued) qClear(); openReader(org, st); playFrom(st, b); PL.whole = !g && a === 0 && b === IT.length - 1; PL.endMsg = PL.whole ? '' : (g ? GNAME(org) : spanLabel(a, b)) + T(' पूर्ण', ' finished'); return true; }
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
  let crumbs = '<button data-lp="-1">' + LB.lib() + '</button>'; let n = {children: LIB};
  libPath.forEach((id, k) => { n = n.children.find(x => x.id === id); crumbs += '<span class="sep">›</span>' + (k === libPath.length - 1 ? '<span class="cur">' + esc(TT(n.title)) + '</span>' : '<button data-lp="' + k + '">' + esc(TT(n.title)) + '</button>'); });
  // on the library itself, where there is no way back, the header's left is the Shelves button: a switch per shelf (docs/PLAYBOOK.md §6)
  const cr = $('#libCrumbs'); cr.innerHTML = libPath.length ? crumbs : '<button class="ib" id="shelvesBtn" aria-label="' + esc(T('शेल्फ़ दिखाएँ या छिपाएँ', 'Show or hide shelves')) + '"><svg><use href="#i-shelves"/></svg></button>';
  if ($('#shelvesBtn')) $('#shelvesBtn').onclick = shelvesSheet;
  // too long for the header: shorten to Library › … › parent › this shelf, then Library › … › this shelf, then … › this shelf;
  // “…” lists every level
  if (libPath.length > 1 && cr.scrollWidth > cr.clientWidth + 1){
    const names = []; let m = {children: LIB}; libPath.forEach(id => { m = m.children.find(x => x.id === id); names.push(TT(m.title)); });
    const L = libPath.length, lib = '<button data-lp="-1">' + LB.lib() + '</button><span class="sep">›</span>', more = '<button class="crMore">…</button><span class="sep">›</span>', cur = '<span class="cur">' + esc(names[L - 1]) + '</span>';
    const par = L > 1 ? '<button data-lp="' + (L - 2) + '">' + esc(names[L - 2]) + '</button><span class="sep">›</span>' : '';
    for (const v of [lib + (L > 2 ? more : '') + par + cur, lib + more + cur, more + cur]){ cr.innerHTML = v; if (cr.scrollWidth <= cr.clientWidth + 1) break; }
    $$('#libCrumbs .crMore').forEach(b => b.onclick = () => { openSheet('<div class="menu"><button data-lpj="-1">' + LB.lib() + '</button>' + names.slice(0, -1).map((nm, j) => '<button data-lpj="' + j + '">' + '&nbsp;'.repeat((j + 1) * 3) + esc(nm) + '</button>').join('') + '</div>'); $$('#sheetBody [data-lpj]').forEach(x => x.onclick = () => { closeSheet(); libPath = libPath.slice(0, +x.dataset.lpj + 1); history.pushState(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); }); });
  }
  cr.scrollLeft = 1e5;   // if it still does not fit, the end (the shelf you are on) shows
  $('#libTitle').textContent = libPath.length ? TT(node.title) : LB.lib();
  const worksIn = c => { const r = []; (function w(n){ (n.children || []).forEach(x => x.work ? r.push(x) : w(x)); })(c); return r; };
  const at = w => (S.w[w.work] || {}).at || 0;
  const recent = list => list.map((w, k) => [w, k]).sort((x, y) => at(y[0]) - at(x[0]) || x[1] - y[1]).map(x => x[0]);
  const works = c => DEV(c) + T(' रचनाएँ', c === 1 ? ' work' : ' works');   // one way to say how many, everywhere
  // a work is one row: its title in the language chosen (the owner: never the other language under it), the row opening it, and
  // at its end a small open book that opens About this work (the owner: a sign for "read about this", not ⓘ, which reads as an
  // alert); a long press on the row opens About too
  const wrow = (w, big) => '<div class="lrow' + (big ? ' big' : '') + '"><button class="lw1" data-open-work="' + esc(w.work) + '">' + esc(TT(w.title)) + '</button>' +
    '<button class="lbk" data-about="' + esc(w.work) + '" aria-label="' + T('इस रचनाके बारेमें', 'About this work') + '"><svg><use href="#i-book"/></svg></button></div>';
  // the library: one card per genre (the owner: the medium look), its name in Hindi (and in English when the app is in English),
  // "All N ›", and its first three works, the ones used most recently on this phone first; the name or "All N" opens the shelf
  const shelfCard = c => { const ws = recent(worksIn(c));
    return '<li class="lcli"><div class="lcard"><div class="lchw"><button class="lch" data-node="' + esc(c.id) + '"><span class="lhi">' + esc(c.title.hi) + '</span>' +
      (S.settings.ui === 'hi' ? '' : '<span class="len">' + esc(c.title.en) + '</span>') + '</button>' +
      '<button class="lall" data-node="' + esc(c.id) + '">' + T('सभी ', 'All ') + DEV(ws.length) + ' ›</button></div>' +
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
  const sortName = t => t.replace(/^(Shri |Bhagwan |Baba |Guru )/, '').replace(/^(श्री |भगवान |बाबा |गुरु )/, '');
  const index = node => {
    const used = recent(worksIn(node)).filter(w => at(w)).slice(0, 3);
    return (used.length ? '<li class="lhead">' + T('हालमें खोले', 'Recently opened') + '</li><li class="lcli"><div class="lcard">' + used.map(w => wrow(w, true)).join('') + '</div></li>' : '') +
      '<li class="lcli"><div class="lindex">' + kids.map(c => [c, sortName(TT(c.title))]).sort((x, y) => x[1].localeCompare(y[1], S.settings.ui === 'hi' ? 'hi' : 'en')).map(([c]) =>
        '<button data-node="' + esc(c.id) + '"><span>' + esc(TT(c.title)) + '</span><span class="cnt">' + DEV(worksIn(c).length) + '</span></button>').join('') + '</div></li>';
  };
  const sub = $('#libSub'); sub.textContent = libPath.length ? (S.settings.ui === 'hi' ? node.title.en : node.title.hi) + ' · ' + works(worksIn(node).length) : '';
  $('#libList').innerHTML = !libPath.length ? kids.filter(c => !shelfHidden(c.id)).map(shelfCard).join('') : isIndex ? index(node) :
    kids.every(c => c.work) ? group(node, '', null) :
    kids.map(c => holdsShelves(c) ? section(c, c.id) : c.work ? group(c, c.id, mixed ? (c.by || c.title) : null) : group(c, c.id, c.title)).join('');
  $$('#libList [data-node]').forEach(b => b.onclick = () => {
    const ids = b.dataset.node.split('/'); let n = node, c = null; ids.forEach(id => { c = (n.children || []).find(x => x.id === id); n = c; });
    if (c.work) openWork(c.work); else { libPath.push(...ids); history.pushState(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); }
  });
  $$('#libList [data-about]').forEach(b => b.onclick = () => aboutWork(b.dataset.about));
  $$('#libList [data-open-work]').forEach(b => { b.onclick = () => { if (b.dataset.held){ delete b.dataset.held; return; } openWork(b.dataset.openWork); }; holdFor(b, () => aboutWork(b.dataset.openWork)); });
  $$('#libCrumbs [data-lp]').forEach(b => b.onclick = () => { libPath = libPath.slice(0, +b.dataset.lp + 1); history.pushState(snap('library'), ''); renderLibrary(); window.scrollTo(0, 0); });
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
    const raw = [n.id, n.path, n.work, ...['title', 'by', 'edition', 'desc'].map(k => n[k] ? (n[k].hi || '') + ' ' + (n[k].en || '') : '')].join(' ');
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
  const ttl = n => n.title ? (n.title.hi || '') + ' ' + (n.title.en || '') : '', words = nq.split(/\s+/).filter(Boolean);
  const dist = n => fq.length >= 2 ? near(fq, (latin ? fL(ttl(n)) : fD(ttl(n))).join(''), k) : k + 1;
  const fit = n => { const t = normQ(ttl(n)); return t.includes(nq) ? 0 : words.length > 1 && words.every(w => t.includes(w)) ? 1 : dist(n) <= k ? 2 : 3; };
  const named = out.filter(r => !r.n.work && fit(r.n) < 2).map(r => r.n);
  const rank = r => { const f = fit(r.n), on = r.n.work && r.trail.some(x => named.includes(x)); return !r.n.work && f < 2 ? 0 : f === 0 ? (on ? 1 : 2) : f === 1 ? (on ? 3 : 4) : on ? 5 : f === 2 ? 6 : 7; };   // in each, the works on a matched shelf first
  out.forEach((r, j) => { r.o = j; r.r = rank(r); r.d = r.r === 6 ? dist(r.n) : 0; }); out.sort((x, y) => x.r - y.r || x.d - y.d || x.o - y.o);
  // the library's search finds works and shelves only, never the verses inside them (the owner: a verse is found in its work)
  const where = r => esc(r.trail.slice(base.length ? 1 : 0).map(x => TT(x.title)).join(' › ') || (root.title ? TT(root.title) : LB.lib()));   // every row says where it is (inside Aarti: Aarti)
  $('#sRes').innerHTML = out.length ? out.map((r, j) => '<button class="res" data-hit="' + j + '"><div class="where">' + where(r) + '</div><div class="snip" style="font-weight:700">' + esc(TT(r.n.title)) + '</div></button>').join('')
    : '<div class="empty">' + T('कुछ नहीं मिला', 'Nothing found') + '</div>';
  $$('#sRes [data-hit]').forEach(b => b.onclick = () => { const r = out[+b.dataset.hit]; if (r.n.work) openWork(r.n.work); else { libPath = r.trail.map(x => x.id).concat([r.n.id]); show('library'); } });
}
// one search page for the whole app: opened from the library it finds works and shelves; from a work, its verses
let SCOPE = 'text';
// Searched from the reader, a work's search looks only in what the reader shows: its part (Bal Kand) or its day (Vishram 3),
// or in a work read as one part, the section on screen (Namaskarashtak); a chip widens it to the whole work. From the
// work's home it searches the whole work, as it always has.
let SIN = null, SALL = false;
function readerRange(){
  if (RG()) return {set: RG().set, name: RNAME()};
  if (R.a > 0 || R.b < IT.length - 1) return {a: R.a, b: R.b, name: R.org === 'k' ? KNAME(R.n) : VN(R.n)};
  const t = TOPICS.length > 1 && curSection(topVisibleItem()); return t ? {a: t.i, b: t.end, name: TT(t)} : null;
}
function renderSIn(){ const el = $('#sIn');
  if (SCOPE === 'lib'){ el.hidden = !LSIN; if (el.hidden) return;   // from a shelf: that shelf, or the whole library
    let n = {children: LIB}; LSIN.forEach(id => n = (n.children || []).find(x => x.id === id) || n);
    el.innerHTML = '<button class="chip' + (LALL ? '' : ' on') + '" data-in="part">' + esc(TT(n.title)) + '</button><button class="chip' + (LALL ? ' on' : '') + '" data-in="all">' + T('पूरी लाइब्रेरी', 'Whole library') + '</button>';
    $$('#sIn .chip').forEach(c => c.onclick = () => { LALL = c.dataset.in === 'all'; renderSIn(); const q = $('#q').value; if (q.trim()) libSearch(q); }); return; }
  el.hidden = !SIN; if (el.hidden) return;
  el.innerHTML = '<button class="chip' + (SALL ? '' : ' on') + '" data-in="part">' + esc(SIN.name) + '</button><button class="chip' + (SALL ? ' on' : '') + '" data-in="all">' + T('पूरा ग्रन्थ', 'Whole work') + '</button>';
  $$('#sIn .chip').forEach(c => c.onclick = () => { SALL = c.dataset.in === 'all'; renderSIn(); if ($('#q').value.trim()) runSearch(); }); }
const inSearch = i => !SIN || SALL || (SIN.set ? SIN.set.has(i) : i >= SIN.a && i <= SIN.b);
function setScope(scope){ SCOPE = scope; const lib = scope === 'lib'; $('#scope').hidden = lib;
  $$('#scope .chip').forEach(c => { if (!['v', 'h', 'e', 'n'].includes(c.dataset.s)) c.hidden = !workKinds().includes(c.dataset.s); });   // a third meaning language's chip, on works that have it
  $('#q').placeholder = lib ? T('ग्रन्थ, रचयिता या कोई पंक्ति खोजें', 'Search works, authors or a line') : T('शब्द, अर्थ या English में खोजें', 'Search a verse or a meaning'); }
function openSearch(scope, stay, fromReader){   // stay: only reset the page (the box was cleared), without another history entry
  setScope(scope); const lib = scope === 'lib';
  if (!stay){ SIN = fromReader && !lib ? readerRange() : null; SALL = false; LSIN = lib && libPath.length ? libPath.slice() : null; LALL = false; } renderSIn();
  $('#q').value = '';
  $('#sRes').innerHTML = '<div class="empty">' + (lib ? T('ग्रन्थका नाम, रचयिता या शेल्फ़ लिखें।', 'Type the name of a work, an author or a shelf.') : T('चौपाई, दोहे या अर्थका कोई भी शब्द लिखें।', 'Type any word from a verse, its Hindi meaning or its English meaning.')) + '</div>';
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
const pagePlay = pg => PAGEWORK(pg) ? '<button class="lplay timed" data-ppg="' + pg + '" aria-label="play"><svg><use href="#i-play"/></svg></button><span class="ldur" data-pdur="' + pg + '"></span>' : '';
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
      W = w0; W.path = path; PREAU = pre && {file: auf, got: pre};   /* another work: nothing of the last one's reading stays */ partReset(); buildWork(); moveRenamed(); fixLast();
      await loadSources('au'); await persJoin();
      wReady = false; const w = W;
      WREADY = Promise.all([loadSources('meanings'), loadGlossaries()]).then(() => { if (W !== w) return; if (BYPART()){ const l = WS().last; loadPart(l && IT[l.i] ? IT[l.i].p : 0); } })   // the part “Continue” opens
        .finally(() => { if (W === w) wReady = true; });
    }
    if (S.work !== id && rem().on && rem().opens === 'left'){ S.work = id; remSend(); }   // the reminder names the work last read
    S.work = id; WS().at = Date.now(); save();   // when it was last used: the shelf lists recent works first
  } catch (e) { const off = navigator.onLine === false || await fetch('library/.ping?' + Date.now(), {cache: 'no-store'}).then(() => false, () => true);   // offline: not even a probe gets through
    toast(off ? T('इंटरनेट नहीं है — यह ग्रन्थ इस डिवाइसपर पहले खोला नहीं गया', 'No internet — this work has not been opened on this device yet') : T('यह ग्रन्थ नहीं खुल सका', 'Could not open this work')); await coverOff(); return; }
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
function pageTitle(pg){ const V = W.vidhi || {}, t = pg === 'visarjan' ? V.visarjan && V.visarjan.title : (V.titles || {})[pg]; return t ? TT(t) : pg === 'vidhi' ? LB.vidhi() : pg; }
// how many verses a stretch of a work holds, in the work's own word (the owner: one rule on every row of every work): a work
// cited by sections counts its sections (the Manas's dohas, the Valmiki Ramayan's sargas); otherwise its verses by type
// (47 shlokas; 2 dohas; 40 chaupais), the plural made the language's way (दोहा → दोहे); closing words, peace mantras,
// titles and refrains are not counted, and a dhyana shloka is a shloka
const NOCOUNT = new Set(['iti', 'shanti', 'title', 'mool', 'tek', 'gadya']);
function verseCount(a, b, k){
  const word = (nm, n) => S.settings.ui === 'hi' ? DEV(n) + ' ' + (n > 1 ? nm[0].replace(/ा$/, 'े') : nm[0]) : n + ' ' + (n === 1 ? nm[1].toLowerCase() : nm[1].toLowerCase().replace(/([^s])$/, '$1s'));
  const sec = W.cite && W.cite.sec;
  if (sec && k != null){ const n = PAGES.filter(g => g.k === k && +String(g.s).split('.').pop() > 0).length; if (n) return word([sec.hi, sec.en], n); }
  const c = new Map();
  for (let i = a; i <= b; i++){ const y = IT[i].y === 'dhyana' ? 'shloka' : IT[i].y; if (!y || NOCOUNT.has(y)) continue; c.set(y, (c.get(y) || 0) + 1); }
  return [...c].map(([y, n]) => { const nm = TYPEN[y] || [T('पद्य', 'Verse'), 'Verse']; return /\(/.test(nm[1]) ? word([T('पद्य', 'Verse'), 'Verse'], n) : word(nm, n); }).join(' · ');
}
function renderHome(){
  if (!W) return;
  $('#hTitle').textContent = TT(W.title); fitTitle(); $('#hSub').textContent = [TT(W.by), TT(W.from)].filter(Boolean).join(' · ');   // the author and, where there is one, the parent text — never the publisher or source
  { const nd = workNode(W.id), it = nd && nd.intro ? [].concat(TT(nd.intro) || []) : []; $('#hIntro').textContent = it[0] || ''; }   // two lines of its introduction; "About this work ›" opens the rest
  // ▶ the whole work, start to end, across every part and recording
  const pa = $('#hPlayAll'), fa = firstAu(0, IT.length - 1); pa.hidden = fa == null; pa.onclick = () => playRange('k', 0, IT.length - 1);
  $('#hPlayT').textContent = fa != null ? durLabel(spanSecs(0, IT.length - 1)) : '';   // the whole recording's time, under it
  fixLast(); const L = WS().last, A = anchorOf() || (L && IT[L.i] ? {org: L.org, i: L.i} : null);
  // Resume: where you were reading (the reading anchor), named inside it in the player's short form, as large as Play all
  const shortAt = i => [placeOf(i), playLabel(i)].filter(Boolean).join(' · ');
  $('#contCard').innerHTML = A ? '<button class="btn ghost cont" id="cGo"><span>' + T('आगे पढ़ें', 'Resume') + ' ›</span><small>' + esc(shortAt(A.i)) + '</small></button>' : '';
  if ($('#cGo')) $('#cGo').onclick = () => { AN.going = true; openReader(A.org, A.i, true); };
  const org = homeOrg();
  $('#orgSeg').innerHTML = '<button data-org="k">' + esc(TT(BOOK().name)) + '</button>' + PLANS.map(p => '<button data-org="' + p.id + '">' + esc(TT(p.name)) + '</button>').join('') + GROUPINGS.map(v => '<button data-org="' + v.id + '">' + esc(TT(v.name)) + '</button>').join('');
  $$('#orgSeg button').forEach(b => { b.classList.toggle('on', b.dataset.org === org); b.onclick = () => { WS().org = b.dataset.org; save(); renderHome(); }; });
  // ▶ with its time under it, on every row that has a recording (parts, sections, reading days alike)
  // a group's row (a writer, a bani) plays and times only its own verses
  const play = (o, a, b) => { const G = GROUP[o]; if ((G ? nextAu(a, b, o) : firstAu(a, b)) == null) return '';
    return '<button class="lplay timed" data-po="' + esc(o) + '" data-pa="' + a + '" data-pb="' + b + '" aria-label="play"><svg><use href="#i-play"/></svg></button><span class="ldur">' + durLabel(G ? groupSecs(G) : spanSecs(a, b)) + '</span>'; };
  let h = '';
  $('#orgSeg').hidden = !PLANS.length && !GROUPINGS.length;   // a work without reading plans or other views needs no switch
  if (org === 'k' && PARTS.length === 1){   // a single-part work (an āratī, a stotra): list its sections straight away
    const P = PARTS[0], ts = TOPICS.length || !W.sections ? TOPICS.slice() : PAGES.filter(p => SECN(p.s)).map(p => ({i: p.from, end: p.to})); if (!ts.length || ts[0].i > P.a) ts.unshift({i: P.a, end: ts.length ? ts[0].i - 1 : P.b});
    ts.forEach((t, n) => { const name = t.hi || t.en ? TNAME(t) : KNAME(P.k); h += '<li class="rowp rm">' + play('k', t.i, t.end) + '<button class="lmore" data-ma="' + t.i + '" data-mb="' + t.end + '" aria-label="' + T('और', 'more') + '"><svg><use href="#i-more"/></svg></button>' + '<button class="it" data-open="' + t.i + '" data-sb="' + t.end + '" data-name="' + esc(name) + '"><span class="no">' + DEV(n + 1) + '</span><span class="grow"><span class="ti">' + esc(name) + '</span><br><span class="ds">' + esc(verseCount(t.i, t.end)) + '</span></span></button></li>'; });
  }
  else if (GROUPING[org] && GROUPING[org].groups) GROUPING[org].groups.forEach(gr => {   // the writers, under their titles (Gurus, Bhagats …)
    h += '<li class="lhead">' + esc(TT(gr)) + '</li>';
    gr.list.forEach((m, n) => { const G = GROUP[org + '.' + m.id]; if (!G.list.length) return; const parts = new Set(G.list.map(i => IT[i].p)).size;
      const ds = [m.mahala ? T('महला ' + DEV(m.mahala), 'Mahala ' + m.mahala) : '', DEV(G.list.length) + T(' पद', G.list.length === 1 ? ' verse' : ' verses'), DEV(parts) + ' ' + T(TT(BOOK().name), parts === 1 ? TT(BOOK().name).toLowerCase() : TT(BOOK().name).toLowerCase() + 's')].filter(Boolean).join(' · ');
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
    const line = [verseCount(p.a, p.b, p.k), tw && tps > 1 && tps < nsec ? DEV(tps) + ' ' + (S.settings.ui === 'hi' ? tw.hi : (tw.en + 's').toLowerCase()) : ''].filter(Boolean).join(' · ');   // prasangs that gather dohas; where each sarga or adhyay is its own, the count says it once
    const no = p.no != null && !/^[0-9०-९]+$/.test(String(p.no)) ? '<span class="no pg"><svg><use href="#i-lamp"/></svg></span>' : '<span class="no">' + DEV(p.no != null ? p.no : p.k + 1) + '</span>';
    h += '<li class="rowp rm">' + play('k', p.a, p.b) + '<button class="lmore" data-ma="' + p.a + '" data-mb="' + p.b + '" aria-label="' + T('और', 'more') + '"><svg><use href="#i-more"/></svg></button>' + '<button class="it" data-open="' + p.a + '" data-part="' + p.k + '" data-pb="' + p.b + '">' + no + '<span class="grow"><span class="ti">' + esc(KNAME(p.k)) + '</span><br><span class="ds">' + esc(line) + '</span></span></button></li>'; });
  else { const P = PLAN[org]; const dn = Object.keys(DONE(ME(), org)).length; h += '<li class="pdone" aria-label="' + DEV(dn) + ' / ' + DEV(P.n) + T(' ' + UNIT(org).hi + ' पूर्ण', ' ' + UNIT(org).en.toLowerCase() + 's completed') + '"><span class="pdbar"><span style="width:' + Math.round(100 * dn / P.n) + '%"></span></span><span class="pdn">' + DEV(dn) + ' / ' + DEV(P.n) + '</span></li>';   // how much of the plan is done; a vishram's number marks it done
    // pages read before the first day and after the reading (pūrvāṅga / uttarāṅga), when the plan names them
    const page = (pg, when) => { const t = pageTitle(pg); if (pg === 'visarjan') when = T('पारायणके अन्तिम दिन', 'On the last day of the parayan'); return '<li class="rowp">' + pagePlay(pg) + '<button class="it" data-page="' + pg + '"><span class="no pg"><svg><use href="#i-lamp"/></svg></span><span class="grow"><span class="ti">' + t + '</span><br><span class="ds">' + when + '</span></span><span class="chev">›</span></button></li>'; };
    (P.before || []).forEach(pg => h += page(pg, T('पाठसे पहले', 'Before the reading')));
    for (let n = 1; n <= P.n; n++){ const [a, b] = dayRange(org, n), d = DONE(ME(), org)[n], t = firstAu(a, b) != null ? durLabel(spanSecs(a, b)) : ''; h += '<li class="rowp"><button class="lmark" data-mark="' + n + '" aria-label="' + VN(n, org) + (d ? T(': पूर्ण — अपूर्ण करें', ': complete — mark not complete') : T(': पूर्ण करें', ': mark complete')) + '"></button>' + play(org, a, b) + '<button class="it" data-open="' + a + '"><span class="no' + (d ? ' done' : '') + '">' + (d ? '✓' : DEV(n)) + '</span><span class="grow"><span class="ti">' + VN(n, org) + '</span><br><span class="ds">' + rangeDesc(a, b) + '</span></span><span class="chev">›</span></button></li>'; }
    (P.after || []).forEach(pg => h += page(pg, T('पाठके बाद', 'After the reading'))); }
  $('#orgList').innerHTML = h;
  $$('#orgList [data-open]').forEach(b => { b.onclick = () => { if (b.dataset.held){ delete b.dataset.held; return; } openReader(org, +b.dataset.open); };
    const m = b.closest('li').querySelector('.lmore'); if (m){ const sheet = () => rowMenu(+b.dataset.open, b); holdFor(b, sheet); m.onclick = ev => { ev.stopPropagation(); sheet(); }; } });
  $$('#orgList [data-group]').forEach(b => b.onclick = () => { const G = GROUP[b.dataset.group]; openReader(G.key, G.list[0]); });
  $$('#orgList [data-hund]').forEach(b => b.onclick = () => { const a = +b.dataset.hund, o = S.settings.atOpen = S.settings.atOpen || {}; if (o[W.id] === a) delete o[W.id]; else o[W.id] = a; save(); renderHome();
    const at = $('#orgList .angs'); if (at) at.scrollIntoView({block: 'nearest'}); });
  $$('#orgList [data-at]').forEach(b => b.onclick = () => openReader('k', +b.dataset.at, true, +b.dataset.ln));   // an Ang opens in its part, at its first line (inside a verse that began on the page before)
  // a page that is also a work of its own (the Mānas's āratī, with its meanings and recording: vidhi.open) opens that work's reading
  $$('#orgList [data-page]').forEach(b => b.onclick = () => openPage(b.dataset.page));
  $$('#orgList [data-ppg]').forEach(b => b.onclick = ev => { ev.stopPropagation(); openPage(b.dataset.ppg, true); });
  fillPageDurs();
  $$('#orgList [data-pa]').forEach(b => b.onclick = ev => { ev.stopPropagation(); playRange(b.dataset.po, +b.dataset.pa, +b.dataset.pb); });
  // a vishram's number: tap to mark it complete, tap again to mark it not complete (as “Mark vishram complete” at its end does)
  $$('#orgList [data-mark]').forEach(b => b.onclick = ev => { ev.stopPropagation(); const n = +b.dataset.mark, d = DONE(ME(), org); if (d[n]) delete d[n]; else d[n] = Date.now(); save(); renderHome();
    toast(VN(n, org) + (d[n] ? T(' पूर्ण', ' complete') : T(' अपूर्ण किया', ' marked not complete'))); });
}
/* ⓘ About this work, under the title on the work's page: what the work is, so a reader
   can decide to read it. The shelf entry's introduction (library/index.json "intro": {hi: [paragraphs], en: [paragraphs]},
   written from the work's sources) comes first, else its one line ("desc"). On the work's page, the facts the library holds
   follow: language, length, listening time and reciter, the edition; from the library, a button opens the work. */
function workNode(id){ let r = null; (function walk(n){ (n || []).forEach(c => { if (c.work === id) r = c; else walk(c.children); }); })(LIB); return r || {}; }
function aboutWork(id){
  id = id || (W && W.id); if (!id) return; const nd = workNode(id), here = !!W && W.id === id && CURVIEW !== 'library';
  const intro = nd.intro ? [].concat(TT(nd.intro) || []) : nd.desc ? [TT(nd.desc)] : [];
  const by = here ? [TT(W.by), TT(W.from)] : [TT(nd.by)];
  let facts = '';
  if (here){
    const row = (k, v) => v ? '<dt>' + k + '</dt><dd>' + esc(v) + '</dd>' : '';
    const n = BYPART() ? 0 : IT.length, len = n ? DEV(n) + T(' पद', ' verses') : '';
    const au = SRC.au && firstAu(0, IT.length - 1) != null ? durLabel(spanSecs(0, IT.length - 1)) + ' · ' + TT(SRC.au.meta.title) : '';
    facts = '<dl>' + row(T('भाषा', 'Language'), LANGS[W.lang] ? TT(LANGS[W.lang].name) : '') + row(T('विस्तार', 'Length'), len) + row(T('रिकॉर्डिंग', 'Recording'), au) + row(T('संस्करण', 'Edition'), TT(W.edition)) + '</dl>';
  }
  openSheet('<div class="about"><h2>' + esc(TT(nd.title || (W && W.title))) + '</h2>' + (by.some(Boolean) ? '<p class="muted small">' + esc(by.filter(Boolean).join(' · ')) + '</p>' : '')
    + intro.map(p => '<p>' + esc(p) + '</p>').join('') + facts
    + '<div class="acts">' + (here ? '' : '<button class="btn" id="abOpen">' + T('पढ़ें', 'Open') + ' ›</button>') +
      '<button class="btn" id="abShare">' + esc(T('साझा करें: ', 'Share ') + TT(nd.title || (W && W.title))) + '<svg><use href="#i-share"/></svg></button></div></div>');   // Share <work>, filled as Open (the owner), worded as Share <part>; its share icon after the words, as Open has › (the owner)
  if ($('#abOpen')) $('#abOpen').onclick = () => { closeSheet(); openWork(id); };
  $('#abShare').onclick = () => shareWork(id);
}
$('#hAbout').onclick = () => aboutWork();
$('#hLib').onclick = () => { libPath = []; show('library'); };   // “‹ Library” goes to the library itself, not the shelf last visited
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
function buildIdx(){ FOLDPA = W.lang === 'pa'; IDX = IT.map((it, i) => { const h = SRC.hi && SRC.hi.m[it.id], e = SRC.en && SRC.en.m[it.id], vw = fD(it.v.join(' ')), tw = fL((it.t || []).join(' ')), r = {vw, v: vw.join(''), tw, t: tw.join(''), ts: tw.map(w => w.replace(FOLDPA ? /[aiu]/g : /a/g, '')), sk: skel(tw), skl: (it.t || []).map(l => skel(fL(l))), h: fD(h ? h[0] : '').join(' '), e: normL(e ? e[0] : ''), fd: it.v.map(flLine)}; r.fl = r.fd.map(flLat);
  MK().forEach(k => { if (k !== 'hi' && k !== 'en'){ const x = SRC[k] && SRC[k].m[it.id]; r[k] = fD(x ? x[0] : '').join(' '); } }); return r; }); IDX.w = idxKey(); }
const scopes = new Set(['v', 'h', 'e', 'n', 'pa']);
$$('#scope .chip').forEach(c => c.onclick = () => { const s = c.dataset.s; if (scopes.has(s)) scopes.delete(s); else scopes.add(s); c.classList.toggle('on'); runSearch(); });
let sT; $('#q').addEventListener('input', () => { clearTimeout(sT); sT = setTimeout(runSearch, 250); });
// a verse found by its sound (ਹਰ ਹਰ ਨਾਮ for ਹਰਿ ਹਰਿ ਨਾਮੁ): its lines from the one holding most of the words typed
// the line it is found at (a result opens there: the owner, a long shabad is hard to search by eye): the line typed as it
// is, else, in Roman letters, the line (with the next) whose consonants hold it, else the line holding most of its words
function bestLine(i, q, latin){ const qs = latin ? fL(q) : fD(q), v = IT[i].v, t = IT[i].t || [], nq = latin ? '' : normD(q);
  if (nq){ const n = v.findIndex(l => normD(l).includes(nq)); if (n >= 0) return n; }
  if (latin){ const qk = skel(qs), sl = IDX[i].skl, kk = Math.floor(qk.length / 5); if (qk.length >= 5) for (let n = 0; n < sl.length; n++) if (near(qk, sl[n] + (sl[n + 1] || ''), kk) <= kk && near(qk.slice(0, 4), sl[n], 0) === 0) return n; }
  let best = 0, bs = -1; v.forEach((l, n) => { const sc = wordsIn(qs, latin ? fL(t[n] || '') : fD(l)); if (sc > bs){ bs = sc; best = n; } }); return best; }
function bestLines(i, q, latin){ return IT[i].v.slice(bestLine(i, q, latin)).join(' । '); }
// the line of a meaning given line by line that holds what was typed (else 0: the verse's first line)
function meanLine(i, kind, q){ const m = kind && mean(kind, i), nq = /[a-zA-Z]/.test(q) ? normL(q) : normD(q); if (!m || !Array.isArray(m.p)) return 0;
  const n = m.p.findIndex(x => (/[a-zA-Z]/.test(q) ? normL(x || '') : normD(x || '')).includes(nq)); return n > 0 ? n : 0; }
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
  if (word){ ty = Object.keys(TYPEN).filter(k => is(TYPEN[k]) || is(VSHORT[k]) || (C.word && C.word[k] && is([C.word[k].hi, C.word[k].en])));
    // the section's own name ("दोहा ४५", "Sarga 15"): as the bare number, in the numbered sections
    if (C.sec && is([C.sec.hi, C.sec.en]) && !ty.length && !m[2].includes('.')) return {c: m[2] + m[3], base: m[2], ty: Object.keys(C.types || {}), word: false};
    if (C.sec && is([C.sec.hi, C.sec.en])) ty = ty.concat(Object.keys(C.types || {}));
    if (!ty.length) return null; }
  else if (C.sec && !m[2].includes('.')) ty = Object.keys(C.types || {});   // a bare number in a work counted by dohā is the dohā
  return {c: m[2] + m[3], base: m[2], ty, word: !!word};
}
function numHits(Q, hits){
  const v = i => (IT[i].v || []).map(l => l.trim()).join(' '), add = i => hits.push([hits.length, i, LB.verses(), v(i), false]);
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
    const first = ID[atV.at[+Q.base - 1]]; got = [first].concat(IT.map((x, i) => i).filter(i => i !== first && SNUM(IT[i].s) === Q.base)); }
  // a work counted by sections with no verse cited alone (the Valmiki: Sarga 15): a bare number opens that section in each part
  if (!got.length && bare && !Q.ty.length){ const seen = new Set(); got = inSec.filter(i => SNUM(IT[i].s) === Q.base && !seen.has(IT[i].p) && seen.add(IT[i].p)); }
  if (!got.length && bare) got = find(null);
  got.forEach(add);
}
function runSearch(){
  if (SCOPE === 'lib'){ const q = $('#q').value; if (q.trim()) libSearch(q); else openSearch('lib', true); return; }
  if (!wReady){ WREADY.then(runSearch); return; }   // searching a work needs its meanings
  const q = $('#q').value.trim(), box = $('#sRes'), num = numQuery(q);
  if (q.length < 2 && !num && !/ੴ/.test(q)){ box.innerHTML = '<div class="empty">' + T('कम-से-कम दो अक्षर लिखें।', 'Type at least two letters.') + '</div>'; return; }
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
  const eHas = (t, n) => ew.filter(w => t.includes(w)).length >= n;
  const meanK = MK().filter(k => k !== 'hi' && k !== 'en' && scopes.has(k)), hits = [];
  // a meaning holding what was typed: as it stands (how 0), every word (1), or most of them (2)
  const mean = (x, how) => { const qm = qs.join(' '); if (!latin){ const ok = t => how === 0 ? t.includes(qm) : how === 1 ? allIn(qs, t.split(' ')) : wordsIn(qs, t.split(' ')) >= need;
      if (scopes.has('h') && x.h && ok(x.h)) return ['h', LB.h(), SRC.hi.m[IT[x.i].id][0], false];
      for (const m of meanK) if (x[m] && ok(x[m])) return [m, LBM(m), SRC[m].m[IT[x.i].id][0], false]; }
    else if (scopes.has('e') && x.e && (how === 0 ? x.e.includes(nq) : how === 1 ? eHas(x.e, ew.length) : ew.length >= 3 && eHas(x.e, eNeed))) return ['e', LB.e(), SRC.en.m[IT[x.i].id][0], true];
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
    const x = IDX[i]; x.i = i; const vt = latin ? x.t : x.v, vw = latin ? x.tw : x.vw, V = scopes.has('v') && vt;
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
    if (al || al2 || al3){ add((al === 2 ? 0 : al ? .2 : .3) - sc / 1000, i, LB.verses(), IT[i].v.join(' । '), false, true); continue; }
    let m = mean(x, 0); if (m){ add(m[0] === 'e' && !new RegExp('\\b' + nq.replace(/[^a-z0-9 ]/g, '') + '\\b').test(x.e) ? 1.1 : 1, i, m[1], m[2], m[3], true); continue; }
    // in Roman letters, a line whose consonants are what was typed, the vowels spelt any way (the owner: “Ae Man mere tu sada
    // rho”): what was typed, after a meaning holding it, before words scattered over the verse
    if (latin && qsk.length >= 5 && !flq0 && V && x.sk){ const d2 = near(qsk, x.sk, ksk); if (d2 <= ksk){ add(1.5 + d2 / 10, i, LB.verses(), IT[i].v.join(' । '), false, true); continue; } }
    if (V && qs.length > 1 && allIn(qs, vw)){ add(2 - sc / 1000, i, LB.verses(), IT[i].v.join(' । '), false, true); continue; }
    if (qs.length > 1 || (latin && ew.length > 1)){ m = mean(x, 1); if (m){ add(2.5, i, m[1], m[2], m[3], true); continue; } }
    // near spellings: a near match that holds few of the words typed is chance; the closer and the more words, the higher
    if (V && d <= k && (qs.length < 2 || sc >= qs.length / 2)){ add(4 + d - sc / 100, i, LB.verses(), IT[i].v.join(' । '), false, false); continue; }
    const sw = qs.length >= 2 && scopes.has('v') && vw.length ? wordsIn(qs, vw) : 0; if (sw && sw >= need - .25){ add(4 + k + 3 - sw / 100, i, LB.verses(), IT[i].v.join(' । '), false, false); continue; }
    m = (qs.length >= 2 || ew.length >= 3) && mean(x, 2); if (m) add(4 + k + 4, i, m[1], m[2], m[3], false);
  }
  // first letters (one word of three or more letters, or letters with spaces between, without vowel signs): a line beginning
  // with them comes first in Gurbani, where they are the usual way to look a line up, and elsewhere after the verses holding
  // what was typed as it is; a line holding them further in, after the meanings that hold it
  // six letters or more may be one letter off (ਸਤਿਗੁਰੂ typed sg, a word missed): a line beginning so, after the exact ones; a verse
  // already found another way is found here instead when this puts it higher. First letters are typed on purpose: never near
  const flq = flq0, fk = flq.length >= 6 ? 1 : 0;
  if (flq){ const seen = new Map(hits.map((h, n) => [h[1], n])); for (let i = 0; i < IT.length; i++){ const ls = latin ? IDX[i].fl : IDX[i].fd; let at = -1, k0 = -1;
    for (let n = 0; n < ls.length; n++){ const p = ls[n].indexOf(flq); if (p === 0){ at = n; k0 = 0; break; } if (p > 0 && at < 0) at = n; }
    if (at < 0 && fk) for (let n = 0; n < ls.length; n++){ const t = ls[n] + (ls[n + 1] || ''); if (t[0] === flq[0] && near(flq, t.slice(0, flq.length + fk), fk) <= fk){ at = n; k0 = 1; break; } }
    if (at < 0) continue;
    const r = k0 === 0 ? (FOLDPA && flq.length >= 4 ? -2 : .5) : k0 === 1 ? (FOLDPA ? -1 : .7) : 1.5, h = [r, i, T('पहले अक्षर', 'First letters'), IT[i].v.slice(at, at + 2).join(' । '), false, at]; h.t = true;
    if (!seen.has(i)) hits.push(h); else if (hits[seen.get(i)][0] > r) hits[seen.get(i)] = h; } }
  const kept = hits.filter(h => inSearch(h[1])); kept.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const MKIND = {[LB.h()]: 'hi', [LB.e()]: 'en'}; MK().forEach(m => { if (m !== 'hi' && m !== 'en') MKIND[LBM(m)] = m; });
  // every verse shown from the line found, in whatever script it was typed (the owner: a long shabad is hard to search by eye)
  const row = r => r[1] === LB.verses() ? ((ln => [r[0], r[1], sv(IT[r[0]].v.slice(ln).join(' । ')), r[3], ln])(bestLine(r[0], q, latin)))
    : r[4] != null ? r : [r[0], r[1], r[2], r[3], meanLine(r[0], MKIND[r[1]], q)];
  const typed = kept.filter(h => h.t), nearH = typed.length ? kept.filter(h => !h.t) : [];
  const res = (typed.length ? typed : kept).slice(0, 300).map(h => row(h.slice(1))), resN = nearH.slice(0, 300).map(h => row(h.slice(1)));
  if (scopes.has('n')) for (const p of SHOWN()) for (const k in p.notes){ if (!k.startsWith(W.id + ':')) continue; const i = ID[k.slice(W.id.length + 1)]; if (i == null || !inSearch(i)) continue; p.notes[k].forEach(n => { if ((latin ? normL(n.t) : normD(n.t)).includes(nq)) res.push([i, T('टिप्पणी', 'Note'), n.t, latin, 0]); }); }
  const note = loading ? '<p class="small muted sload">' + T('सभी भागोंके अर्थ खोजे जा रहे हैं…', 'Searching the meanings of every part…') + '</p>' : '';
  // the parts and the groups (the Granth's raags and writers) named by what was typed open from the top of the results
  const jumps = num || SIN && !SALL ? [] : nameHits(q, latin), jl = jumps.map(j => '<button class="jmp" data-jump="' + j.key + '"><div class="where">' + esc(j.kind) + '</div><div class="snip"><b>' + esc(j.name) + '</b> ›</div></button>').join('');
  const rowH = r => '<button class="res" data-i="' + r[0] + '" data-ln="' + (r[4] || 0) + '"><div class="where">' + esc(itemLabel(r[0])) + (r[1] === LB.verses() ? '' : ' · ' + esc(r[1])) + '</div><div class="snip' + (r[3] ? ' lat' : '') + '">' + snip(r[2], q, r[3], {i: r[0], ln: r[4] || 0, fl: r[1] === T('पहले अक्षर', 'First letters') ? flq0 : '', lat: latin}) + '</div></button>';
  // the near spellings, when what was typed is found too: one row at the end that opens them in place
  const nearRow = resN.length ? '<button class="nearmore" id="nearMore">' + DEV(resN.length) + (resN.length >= 300 ? '+' : '') + T(' और, थोड़े अलग वर्तनी में', ' more, spelt a little differently') + ' ›</button><div id="nearList" hidden></div>' : '';
  const list = jl + (res.length ? '<p class="small muted">' + DEV(res.length) + (res.length >= 300 ? '+' : '') + T(' परिणाम', ' results') + '</p>' + res.map(rowH).join('') + nearRow : jl ? '' : '<div class="empty">' + T('कुछ नहीं मिला। दूसरा रूप लिखकर देखें।', 'Nothing found. Try another spelling.') + '</div>');
  // a part's meanings arriving while the same results show: only the note changes, so a result being tapped stays in place
  if (box._list === list && box._first && box.contains(box._first)){ const n = box.querySelector('.sload'); if (loading && !n) box.insertAdjacentHTML('afterbegin', note); else if (!loading && n) n.remove(); return; }
  box.innerHTML = note + list; box._list = list; box._first = box.querySelector('.res, .empty');
  const wireRes = () => $$('#sRes .res[data-i]').forEach(b => b.onclick = () => openReader(readOrg(), +b.dataset.i, true, +b.dataset.ln));   // at the line found (the owner)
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
  const bmRow = (b, inPart) => '<div class="bmrow"><button class="res" data-i="' + b[0] + '"><div class="where">' + where(b[0], inPart) + '</div><div class="snip" style="font-weight:700">' + esc(sv(IT[b[0]].v[0])) + '</div></button><button class="bmdel" data-del="' + b[0] + '" aria-label="' + T('बुकमार्क हटाएँ', 'Remove bookmark') + '"><svg><use href="#i-x"/></svg></button></div>';
  const noteRow = (n, inPart) => '<button class="res" data-i="' + n[0] + '"><div class="where">' + where(n[0], inPart) + '</div><div class="snip">' + esc(n[2].t.slice(0, 200)) + '</div></button>';
  const parts = (key, list, row, read) => { const by = new Map(); list.forEach(x => { const p = IT[x[0]].p; if (!by.has(p)) by.set(p, []); by.get(p).push(x); });
    return '<div class="bmparts">' + [...by].map(([p, xs]) => { const open = BMOPEN[key] === p, n = Math.min(xs.length, BMSHOW[key] || BMSTEP), left = xs.length - n;
      return '<div class="bmpart"><div class="bmph"><button class="bmpt" data-bmp="' + key + ':' + p + '" aria-expanded="' + open + '"><span class="chev' + (open ? ' on' : '') + '">›</span><b>' + esc(KNAME(p)) + '</b><span class="cnt">' + DEV(xs.length) + '</span></button>' +
        (read ? '<button class="bmpr" data-bmr="' + p + '">' + T('पढ़ें', 'Read') + ' ›</button>' : '') + '</div>' +
        (open ? '<div class="bmpl">' + xs.slice(0, n).map(x => row(x, true)).join('') + (left ? '<button class="bmmore" data-bmm="' + key + '">' + T('अगले ' + DEV(Math.min(BMSTEP, left)) + ' दिखाएँ (' + DEV(left) + ' बाकी)', 'Show the next ' + Math.min(BMSTEP, left) + ' of ' + left) + ' ›</button>' : '') + '</div>' : '') + '</div>'; }).join('') + '</div>'; };
  // each bookmark has its own ✕ to remove it; read them all as the reader shows a verse (meanings, words, ▶), only the bookmarked ones
  const bmh = !bms.length ? '<p class="muted">' + T('किसी भी पदके पास बुकमार्क चिह्न दबाएँ।', 'Tap the bookmark sign beside any verse.') + '</p>' :
    '<button class="btn bmread" id="bmRead">' + (grouped(bms) ? T('सभी ' + DEV(bms.length) + ' बुकमार्क किये पद पढ़ें', 'Read all ' + bms.length + ' bookmarked verses') : T('बुकमार्क किये पद पढ़ें', 'Read the bookmarked verses')) + ' ›</button>' +
    (grouped(bms) ? parts('bm', bms, bmRow, true) : bms.map(b => bmRow(b)).join(''));
  h += sec('bm', T('बुकमार्क ', 'Bookmarks ') + DEV(bms.length), bmh);
  h += sec('notes', T('टिप्पणियाँ ', 'Notes ') + DEV(notes.length), notes.length ? (grouped(notes) ? parts('notes', notes, noteRow, false) : notes.map(n => noteRow(n)).join('')) : '<p class="muted">' + T('किसी पदके ⋮ मेनूसे अपनी टिप्पणी लिखें।', 'Use the ⋮ menu of any verse to write a note.') + '</p>');
  h += '<h2 style="font-size:19px;margin:26px 0 4px">' + T('मेरी फ़ाइल', 'My file') + '</h2><p class="small muted">' + T('आपके बुकमार्क, टिप्पणियाँ, प्रगति और सुधार इसी डिवाइसमें रहते हैं। फ़ाइल सेव करके बैकअप रखें या दूसरे डिवाइसपर खोलें।', 'Your bookmarks, notes, progress and corrections stay on this device. Save the file as a backup, or open it on another device.') + (canStore ? '' : ' <b>' + T('ध्यान दें: यह डिवाइस डेटा अपने-आप नहीं रख पा रहा — पाठके बाद “फ़ाइल सेव करें” दबाएँ।', 'This device is not keeping app data — tap Save my file after each reading.') + '</b>') + '</p>' +
    '<div class="acts"><button class="btn" id="exp">' + T('फ़ाइल सेव करें', 'Save my file') + '</button><button class="btn ghost" id="imp">' + T('फ़ाइल खोलें', 'Open a file') + '</button></div>';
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
  $$('#bmBody [data-del]').forEach(b => b.onclick = () => { const k = KEY(IT[+b.dataset.del].id); for (const p of S.profiles) delete p.bm[k]; save(); const y = scrollY; renderBookmarks(); window.scrollTo(0, y); toast(T('बुकमार्क हटाया', 'Bookmark removed')); });
}

/* ---------------- settings ---------------- */
// "Meanings in the bar": which two meaning switches the header capsule shows, only where there is a pair to choose (as a
// source, the owner): Sri Guru Granth Sahib has Punjabi and English only, one pair, so nothing to choose
function pairPick(){ if (!W || pairOptions().length < 2) return ''; const cur = capKinds().join(','), nm = k => (LANGS[k].meaning || {}).short || k;
  return '<div class="field"><label>' + T('बारमें अर्थ', 'Meanings in the bar') + '</label><select id="sPair">' + pairOptions().map(p => '<option value="' + p.join(',') + '"' + (p.join(',') === cur ? ' selected' : '') + '>' + p.map(nm).join(' · ') + '</option>').join('') + '</select></div>'; }
/* Contact us (☰ › More settings › Help): a problem or a suggestion goes as an email the reader sends from their own mail
   app, written for them with where they are (the work, the verse, the app's version, the phone), so nothing is sent by the app
   and there is no form for a robot to fill. Against spam: the address is put together only when tapped (never in the page for
   a harvester to read), each kind opens at most once a minute on a phone (a double tap is one email), and the subject starts
   with "[Scriptures]" and the kind, for the inbox's filters. */
const MAILTO = () => ['support', 'craadle.org'].join('@');
function contactSheet(){
  const kinds = [['bug', T('समस्या बताएँ', 'Report a problem'), T('कुछ ठीक नहीं चल रहा', 'Something is not working')],
    ['idea', T('सुझाव दें', 'Share a suggestion'), T('ऐपको और अच्छा बनानेका विचार', 'An idea to make the app better')],
    ['mail', T('हमें लिखें', 'Write to us'), T('कोई और बात', 'Anything else')]];
  openSheet('<h2>' + T('संपर्क करें', 'Contact us') + '</h2><div class="menu">' + kinds.map(([k, t, d]) => '<button data-mail="' + k + '"><span style="display:flex;flex-direction:column;align-items:flex-start;text-align:left"><b>' + t + '</b><small style="color:var(--muted)">' + d + '</small></span></button>').join('') + '</div>' +
    '<p style="color:var(--muted);font-size:14px;margin:12px 4px 0">' + T('ईमेल आपके अपने मेल ऐपसे जाता है। हमें ईमेल पता: ', 'The email goes from your own mail app. Our address: ') + '<span id="mailAddr"></span></p>');
  $('#mailAddr').textContent = MAILTO();
  $$('#sheetBody [data-mail]').forEach(b => b.onclick = () => sendMail(b.dataset.mail));
}
function sendMail(kind){
  let last = {}; try { last = JSON.parse(localStorage.getItem('mailAt') || '{}'); } catch (e) {}
  if (Date.now() - (last[kind] || 0) < 60000){ toast(T('ईमेल अभी खुला था: अपना मेल ऐप देखें', 'The email was just opened: check your mail app')); return; }
  last[kind] = Date.now(); try { localStorage.setItem('mailAt', JSON.stringify(last)); } catch (e) {}
  const en = LANG() === 'en', l = W && WS().last, i = l && IT[l.i] ? l.i : null;
  const ver = ((document.querySelector('script[src*="app.js"]') || {}).src || '').split('v=')[1] || '';
  const where = [W ? TT(W.title) + (i != null ? ' · ' + itemLabel(i) + ' (' + IT[i].id + ')' : '') : '', 'App ' + ver, navigator.userAgent, innerWidth + '×' + innerHeight].filter(Boolean).join('\n');
  const subj = {bug: en ? 'Problem' : 'समस्या', idea: en ? 'Suggestion' : 'सुझाव', mail: en ? 'Message' : 'संदेश'}[kind];
  const ask = {bug: en ? 'What happened, and what did you expect?' : 'क्या हुआ, और क्या होना चाहिये था?', idea: en ? 'Your suggestion:' : 'आपका सुझाव:', mail: ''}[kind];
  const body = (ask ? ask + '\n\n\n' : '') + (kind === 'mail' ? '' : '— ' + (en ? 'Where (please keep)' : 'कहाँ (कृपया रहने दें)') + ' —\n' + where);
  closeSheet(); location.href = 'mailto:' + MAILTO() + '?subject=' + encodeURIComponent('[Scriptures] ' + subj) + '&body=' + encodeURIComponent(body);
}
// More settings opened from the library is the library's (the owner): Daily reading and Help; opened from a
// work it is that work's: Reading, Sources, Audio timing, Help. The work last opened (W) is never the library's
const shelfHidden = id => (S.settings.hideShelves || []).includes(id);
// one setting (hideShelves), one place that changes it: the Shelves sheet from the library's header (the owner); at least one
// shelf always stays shown; a hidden shelf's works are still found by search and opened from bookmarks
function setShelf(id, show){
  const h = new Set(S.settings.hideShelves || []), c = LIB.find(x => x.id === id); if (!c) return false;
  if (show) h.delete(id); else { if (LIB.filter(x => !h.has(x.id) && x.id !== id).length < 1){ toast(T('कम-से-कम एक शेल्फ़ दिखेगा', 'At least one shelf stays shown')); return false; } h.add(id); }
  S.settings.hideShelves = [...h]; if (!h.size) delete S.settings.hideShelves; save();
  if (CURVIEW === 'library') renderLibrary();
  return true;
}
// the Shelves sheet (the owner): every shelf in the library's order with its switch, on = shown on the library page; Show all
// while any is off. The library behind it changes as a switch is turned
function shelvesSheet(){
  const off = LIB.some(c => shelfHidden(c.id));
  openSheet('<h2>' + T('शेल्फ़', 'Shelves') + '</h2><p class="small muted">' + T('लाइब्रेरीमें कौन-से शेल्फ़ दिखें, चुनें।', 'Choose the shelves the library shows.') + '</p>' +
    LIB.map(c => sw('ssh-' + c.id, '<span class="shn' + (S.settings.ui === 'hi' ? ' dev' : '') + '">' + esc(S.settings.ui === 'hi' ? c.title.hi : c.title.en) + '</span>', '', !shelfHidden(c.id))).join('') +   // the name in the language chosen, blue, at the size of the other settings (the owner)
    (off ? '<div class="acts"><button class="btn ghost" id="shAll">' + T('सभी दिखाएँ', 'Show all') + '</button></div>' : ''));
  LIB.forEach(c => { const el = document.getElementById('ssh-' + c.id); if (el) el.onchange = () => { if (!setShelf(c.id, el.checked)) el.checked = true; shelvesSheet(); }; });
  if ($('#shAll')) $('#shAll').onclick = () => { delete S.settings.hideShelves; save(); if (CURVIEW === 'library') renderLibrary(); shelvesSheet(); };
}
function renderSettings(){   // the "More settings" page: the rare things only — transliteration, sources, audio timing, privacy
  if (!W || FROMV === 'library') return renderLibSettings();
  const cur = S.src[W ? W.id : ''] || {};
  // a source is offered only where there is a choice (the owner: a menu with one answer only clutters): two sources or
  // more, or a single commentary with Off (Off is its default, so turning it on is the choice); a single recording is not
  // offered (the owner: Off alone is no choice for audio), two or more come with Off
  const pick = (kind, label, off) => { const list = W ? srcList(kind) : []; if (list.length + (off && kind !== 'au' ? 1 : 0) < 2) return ''; const sel = cur[kind] || (kind === 'cm' ? 'off' : list[0].id); return '<div class="field"><label>' + label + '</label><select data-src="' + kind + '">' + list.map(s => '<option value="' + s.id + '"' + (sel === s.id ? ' selected' : '') + '>' + esc(TT(s.title)) + (s.draft ? T(' (सुनना बाकी)', ' (to be heard)') : '') + '</option>').join('') + (off ? '<option value="off"' + (sel === 'off' ? ' selected' : '') + '>' + T('बंद', 'Off') + '</option>' : '') + '</select></div>'; };
  // Reading: Transliteration (the owner: kept, people may find it useful) and the switches this work has
  const rd = sw('str', LB.tr(), LB.trSub(), S.settings.tr) + (hasSvara() ? sw('ssv', LB.sv(), LB.svSub(), svOn()) : '') + (hasLines() ? sw('slines', LB.lines(), LB.linesSub(), S.settings.lines) : '') + (hasNotes() ? sw('sfn', LB.fn(), LB.fnSub(), fnOn()) : '');
  const sr = W ? MK().map(k => pick(k, LBM(k))).join('') + pairPick() + pick('cm', LB.cm(), true) + pick('au', LB.au(), true) +
      Object.values(W.sources || {}).flat().filter(o => o.personal).map(o => '<div class="acts"><button class="btn ghost" data-prm="' + esc(o.id) + '">' + T('इस डिवाइससे हटाएँ: ', 'Remove from this device: ') + esc(TT(o.title)) + '</button></div>').join('') : '';
  let h = '<h2>' + T('पढ़ना', 'Reading') + '</h2>' + rd +
    (sr ? '<h2>' + LB.src() + '</h2><p class="srcof">' + esc(TT(W.title)) + '</p>' + sr : '') +
    timingHTML() +
    '<h2>' + T('सहायता', 'Help') + '</h2><div class="acts"><a class="btn ghost" href="privacy.html" target="_blank" rel="noopener">' + T('गोपनीयता', 'Privacy') + '</a><button class="btn ghost" id="sContact">' + T('संपर्क करें', 'Contact us') + '</button></div>' +
    '<div style="height:50px"></div>';
  $('#setBody').innerHTML = h; $('#setBody').dataset.page = 'work';
  if ($('#str')) $('#str').onchange = e => { S.settings.tr = e.target.checked; save(); };   // seen in the reader on the next open
  if ($('#ssv')) $('#ssv').onchange = e => { S.settings.svara = e.target.checked; save(); };
  if ($('#slines')) $('#slines').onchange = e => { S.settings.lines = e.target.checked; save(); };
  if ($('#sfn')) $('#sfn').onchange = e => { S.settings.fn = e.target.checked; save(); };
  bindTiming();
  if ($('#sPair')) $('#sPair').onchange = e => { S.settings.pair = e.target.value; save(); syncLayers(); toast(T('बार बदला', 'Bar changed')); };
  $$('[data-prm]').forEach(b => b.onclick = () => askYes(T('यह स्रोत इस डिवाइससे हटेगा।', 'This source will be removed from this device.'), T('हाँ, हटाएँ', 'Yes, remove'), async () => { await persRemove(b.dataset.prm); renderSettings(); }));
  if ($('#sContact')) $('#sContact').onclick = contactSheet;
  $$('[data-src]').forEach(s => s.onchange = async () => { const c = S.src[W.id] = S.src[W.id] || {}; c[s.dataset.src] = s.value; save(); if (s.dataset.src === 'au') stopAudio(); await loadSources(); IDX = null; toast(T('स्रोत बदला', 'Source changed')); });
}
// the library's More settings: Daily reading (the iPhone app, a fold, open when the page opens) and Help; the shelves to show
// are the Shelves sheet's, from the library's header
function renderLibSettings(){
  let h = '';
  if (NATIVE){
    const r = rem(), D = [['र', 'S', 'रविवार', 'Sunday'], ['सो', 'M', 'सोमवार', 'Monday'], ['मं', 'T', 'मंगलवार', 'Tuesday'], ['बु', 'W', 'बुधवार', 'Wednesday'], ['गु', 'T', 'गुरुवार', 'Thursday'], ['शु', 'F', 'शुक्रवार', 'Friday'], ['श', 'S', 'शनिवार', 'Saturday']];
    const hm = String(r.h).padStart(2, '0') + ':' + String(r.m).padStart(2, '0'), n = r.days.filter(Boolean).length;
    const tm = new Date(2000, 0, 1, r.h, r.m).toLocaleTimeString(S.settings.ui === 'hi' ? 'hi-IN' : 'en-US', {hour: 'numeric', minute: '2-digit'});
    const sum = !r.on ? T('बंद', 'Off') : T('चालू', 'On') + ' · ' + tm + ' · ' + (n === 7 ? T('हर दिन', 'every day') : T('सप्ताहमें ' + DEV(n) + ' दिन', n + ' days a week'));
    h += foldSec('dr', T('दैनिक पाठ', 'Daily reading'), sum, sw('srem', T('हर दिन याद दिलाएँ', 'Remind me each day'), T('डिवाइस स्वयं याद दिलाता है, इंटरनेटके बिना भी', 'The device reminds you itself, with or without the internet'), r.on) +
      (r.on ? '<div class="remrow"><label for="srt">' + T('समय', 'Time') + '</label><input type="time" id="srt" value="' + hm + '"></div>' +
        '<p class="remsub">' + T('दिन', 'Days') + '</p><div class="remdays">' + D.map((d, i) => '<button data-rd="' + i + '" aria-pressed="' + !!r.days[i] + '" aria-label="' + T(d[2], d[3]) + '">' + T(d[0], d[1]) + '</button>').join('') + '</div>' +
        '<p class="remsub">' + T('याद दिलानेपर खुले', 'The reminder opens') + '</p><div class="remopen">' + [['left', T('जहाँ छोड़ा था', 'Where I left off')], ['today', T('आजका पद', "Today's verse")]].map(([k, l]) => '<button data-ro="' + k + '" aria-pressed="' + (r.opens === k) + '">' + l + '</button>').join('') + '</div>' : ''), iosBadge());
  }
  h += '<h2>' + T('सहायता', 'Help') + '</h2><div class="acts"><a class="btn ghost" href="privacy.html" target="_blank" rel="noopener">' + T('गोपनीयता', 'Privacy') + '</a><button class="btn ghost" id="sContact">' + T('संपर्क करें', 'Contact us') + '</button></div>' +
    '<div style="height:50px"></div>';
  $('#setBody').innerHTML = h; $('#setBody').dataset.page = 'library';
  $$('#setBody [data-fold]').forEach(b => b.onclick = () => { SETSEC = SETSEC === b.dataset.fold ? null : b.dataset.fold; renderLibSettings(); });
  const setRem = ch => { DEVS.rem = Object.assign(rem(), ch); devSave(); remSend(); renderLibSettings(); };
  if ($('#srem')) $('#srem').onchange = e => setRem({on: e.target.checked});
  if ($('#srt')) $('#srt').onchange = e => { const [hh, mm] = (e.target.value || '').split(':').map(Number); if (hh >= 0 && mm >= 0) setRem({h: hh, m: mm}); };
  $$('#setBody [data-rd]').forEach(b => b.onclick = () => { const d = rem().days.slice(), i = +b.dataset.rd; d[i] = d[i] ? 0 : 1; if (!d.some(Boolean)){ toast(T('कम-से-कम एक दिन चुनें', 'Choose at least one day')); return; } setRem({days: d}); });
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
  let h = '<h2>' + T('ऑडियोका समय', 'Audio timing') + '</h2>' + sw('stm', T('ऑडियोका समय', 'Audio timing'), T('ऑडियो और पदका मेल ठीक करें', 'Fix audio and verse mismatches'), S.timing.on) +
    sw('stf', T('समय जाँचें', 'Review timing'), T('झंडा दबानेसे पद सुननेकी सूचीमें जुड़ता है', 'Tapping the flag adds a verse to the to-hear list'), !!S.timing.flagsOn) +
    '<div class="acts"><button class="btn ghost" id="sAdminOff">' + T('इस डिवाइसपर ये औज़ार बंद करें', 'Turn these tools off on this device') + '</button></div>';
  if (S.timing.on && SRC.au){
    const n = Object.keys(myStarts()).filter(id => ID[id] != null).length, p = Object.keys(pendingStarts()).length, pl = Object.keys(pendingLines()).length;
    h += (SRC.au.meta.status === 'draft' ? sw('stp', T('यह रिकॉर्डिंग पुष्टि हुई — सबके लिये चालू करें', 'This recording is confirmed: publish it for everyone'), (Object.keys(pendingStarts()).length > SEND_MAX ? T('भेजनेके अन्तिम भागके साथ जाएगा', 'Goes with the last part of the send') : T('भेजनेके साथ जाएगा', 'Goes with the next send')), !!(S.timing.publish || {})[tkey()]) : '') +
      toHearList() + helperList() +
      '<p class="small" style="margin:14px 0 8px">' + esc(TT(SRC.au.meta.title)) + ': ' + (n ? DEV(n) + T(' पदोंका समय आपने रखा', ' verses timed by you') : T('अभी आपने कोई समय नहीं रखा', 'none timed by you yet')) + (p ? ' · ' + DEV(p) + T(' प्रकाशित करने बाकी', ' to publish') : '') + (pl ? ' · ' + T('', 'lines of ') + DEV(pl) + T(' पदोंकी पंक्तियाँ प्रकाशित करनी बाकी', ' verses to publish') : '') + '</p>' +
      '<div class="acts"><button class="btn" id="tSend"' + (p || pl || (S.timing.publish || {})[tkey()] ? '' : ' disabled') + '>' + T('बदलाव प्रकाशित करें', 'Publish changes') + (p > SEND_MAX ? '<br><small>' + T('भाग १, कुल ', 'part 1 of ') + DEV(Math.ceil(p / SEND_MAX)) + T(' — फिर दोबारा दबाएँ', ' — then tap again') + '</small>' : '') + '</button><button class="btn ghost" id="tSave"' + (n ? '' : ' disabled') + '>' + T('सेव करें', 'Save') + '</button><button class="btn ghost" id="tOpen">' + T('खोलें', 'Open') + '</button>' + (n || Object.keys(myLines()).length ? '<button class="btn ghost" id="tClear">' + T('रीसेट', 'Reset') + '</button>' : '') + '</div>' +
      '<p class="small muted">' + T('सहायता कर रहे हैं? “सेव करें” दबाकर फ़ाइल साइटके मालिकको भेजें; वे पुष्टि करके लाइब्रेरीमें जोड़ेंगे। सीधे प्रकाशित केवल मालिक कर सकते हैं।', 'Helping? Tap “Save” and send the file to the site’s owner, who confirms it and adds it to the library. Only the owner can publish directly.') + '</p>';
  }
  return h;
}
function toHearList(){
  const ids = [...new Set([...[...((SRC.au && SRC.au.toHearSet) || [])].filter(id => !myStarts()[id]), ...FLAGGED])].filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]); if (!ids.length) return '<p class="small muted">' + T('सुननेको कोई पद नहीं बचा।', 'Nothing left to hear.') + '</p>';
  return '<details class="thear"><summary>' + T('सुनने हैं: ', 'To hear: ') + DEV(ids.length) + T(' पद', ' verses') + '</summary><div class="tlist">' + ids.slice(0, 400).map(id => '<button data-go-i="' + ID[id] + '">' + esc(itemLabel(ID[id])) + ' <span class="muted">' + fmtT(SRC.au.at[id][1]) + '</span></button>').join('') + '</div></details>';
}
// marks loaded from helpers' files that you have not checked yet
function helperList(){
  const f = S.timing.from[tkey()] || {}, ids = Object.keys(f).filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]); if (!ids.length) return '';
  const names = [...new Set(ids.map(id => f[id]))].map(esc).join(', ');
  return '<details class="thear" open><summary>' + names + T(' के ', ': ') + DEV(ids.length) + T(' पद सुनने बाकी — हर पदके नीचे ▶ से सुनकर “✓ पुष्टि” दबाएँ; पुष्टि किये हुए ही लाइब्रेरीमें जाएँगे', ' verses still to hear — play each with ▶ under it and tap “✓ Confirm”; only confirmed ones go to the library') + '</summary><div class="tlist">' + ids.slice(0, 400).map(id => '<button data-go-i="' + ID[id] + '">' + esc(itemLabel(ID[id])) + ' <span class="muted">' + fmtT(SRC.au.at[id][1]) + '</span></button>').join('') + '</div><div class="acts"><button class="btn ghost small" id="tOkAll">' + T('सबकी पुष्टि', 'Confirm all') + '</button><button class="btn ghost small" id="tDropAll">' + T('ये सब हटाएँ', 'Remove these') + '</button></div></details>';
}
function clearTimingAsk(){ askYes(T('“' + esc(TT(W.title)) + '” की “' + esc(TT(SRC.au.meta.title)) + '” रिकॉर्डिंगमें इस डिवाइसपर आपके सेट किये सारे समय हट जाएँगे। जो लाइब्रेरीमें भेज चुके हैं, वे वहाँ रहेंगे। दूसरे पाठ, दूसरी रिकॉर्डिंग और आपकी पढ़ाईकी प्रगति वैसी ही रहेगी।', 'All the timings you set on this device for the recording “' + esc(TT(SRC.au.meta.title)) + '” of “' + esc(TT(W.title)) + '” will be removed. Those already sent to the library stay there. Other works, other recordings and your reading progress are not touched.'), T('हाँ, हटाएँ', 'Yes, remove'), () => { delete S.timing.fix[tkey()]; delete S.timing.sent[tkey()]; delete S.timing.from[tkey()]; delete S.timing.lines[tkey()]; delete S.timing.lsent[tkey()]; delete S.timing.lundo[tkey()]; save(); buildAudio(); renderSettings(); }); }
function bindTiming(){
  $$('[data-go-i]').forEach(b => b.onclick = () => openReader('k', +b.dataset.goI, true));
  if (!$('#stm')) return;
  $('#stm').onchange = async e => { S.timing.on = e.target.checked; save(); applyTiming(); await timingSwitched(); renderSettings(); };
  if ($('#stf')) $('#stf').onchange = e => { S.timing.flagsOn = e.target.checked; save(); renderSettings(); };
  if ($('#sAdminOff')) $('#sAdminOff').onclick = () => { S.admin = 0; S.timing.on = false; save(); applyTiming(); renderSettings(); if (CURVIEW === 'reader') refreshReader(); };
  if ($('#stp')) $('#stp').onchange = e => { S.timing.publish = S.timing.publish || {}; if (e.target.checked) S.timing.publish[tkey()] = true; else delete S.timing.publish[tkey()]; save(); renderSettings(); };
  if ($('#tClear')) $('#tClear').onclick = clearTimingAsk;
  if ($('#tSend')) $('#tSend').onclick = sendStarts;
  if ($('#tSave')) $('#tSave').onclick = saveTimingFile;
  if ($('#tOpen')) $('#tOpen').onclick = () => $('#fileIn').click();
  if ($('#tOkAll')) $('#tOkAll').onclick = () => askYes(T('सहायकके सारे समय बिना सुने आपके माने जाएँगे और अगली बार लाइब्रेरीमें भेजे जाएँगे।', 'All the helper’s times will count as yours without hearing them, and go with your next send.'), T('हाँ, सबकी पुष्टि', 'Yes, confirm all'), () => { delete S.timing.from[tkey()]; save(); renderSettings(); });
  if ($('#tDropAll')) $('#tDropAll').onclick = () => askYes(T('सहायकके जो समय आपने अभी पुष्टि नहीं किये, वे हट जाएँगे।', 'The helper’s times you have not confirmed will be removed.'), T('हाँ, हटाएँ', 'Yes, remove'), () => { const f = S.timing.from[tkey()] || {}, fx = myStarts(); Object.keys(f).forEach(id => delete fx[id]); delete S.timing.from[tkey()]; if (!Object.keys(fx).length) delete S.timing.fix[tkey()]; save(); buildAudio(); renderSettings(); });
}
// a helper saves their marks to a file and sends it to the owner (on a phone, the share sheet: WhatsApp, e-mail…)
function timingDoc(by){
  const fx = myStarts(), starts = {};
  Object.keys(fx).filter(id => ID[id] != null).sort((a, b) => ID[a] - ID[b]).forEach(id => { const [t, sec, end] = fx[id], yt = SRC.au.tracks[t].yt; (starts[yt] = starts[yt] || {})[id] = end != null ? [sec, end] : sec; });
  return {kind: 'scriptures-timing', path: W.path, work: TT(W.title), source: SRC.au.meta.id, recording: TT(SRC.au.meta.title), by, made: new Date().toISOString(), starts};
}
function saveTimingFile(){
  if (!Object.keys(myStarts()).length) return;
  askText(T('आपका नाम (ताकि मालिक जानें किसने किया)', 'Your name (so the owner knows who did this)'), S.timing.name || (ME() || {}).name || '', async name => {
    S.timing.name = name; save();
    const text = JSON.stringify(timingDoc(name), null, 1), fname = 'timing-' + W.id + '-' + SRC.au.meta.id + '-' + todayStr() + '.json';
    try { const file = new File([text], fname, {type: 'application/json'}); if (navigator.canShare && navigator.canShare({files: [file]})){ await navigator.share({files: [file], title: fname}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'application/json'})); a.download = fname; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
    toast(T('फ़ाइल डाउनलोडमें सेव हुई — इसे मालिकको भेजें', 'File saved to Downloads — send it to the owner'));
  });
}
// the owner opens a helper's file: checked against this work and recording, then loaded as marks "from <helper>" to check
async function importTiming(X){
  if (!W || W.path !== X.path){ toast(T('यह फ़ाइल “', 'This file is for “') + (X.work || X.path) + T('” की है — पहले वह पाठ खोलें', '” — open that work first')); return; }
  if (!S.timing.on){ S.timing.on = true; save(); applyTiming(); }
  if (!SRC.au || SRC.au.meta.id !== X.source){
    if (!srcList('au').some(s => s.id === X.source)){ toast(T('इस फ़ाइलकी रिकॉर्डिंग इस पाठमें नहीं है', 'This file’s recording is not in this work')); return; }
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
  const who = esc(String(X.by || T('सहायक', 'a helper')).slice(0, 40));
  openSheet('<h2>' + T('सहायककी फ़ाइल', 'A helper’s file') + '</h2><p><b>' + who + '</b> · ' + esc(TT(SRC.au.meta.title)) + (X.made ? ' · ' + esc(String(X.made).slice(0, 10)) : '') + '</p><p class="small">' +
    DEV(ids.length) + T(' पद: ', ' verses: ') + DEV(nw.length) + T(' नये', ' new') + ' · ' + DEV(diff.length) + T(' आपके समयसे अलग', ' different from yours') + ' · ' + DEV(ids.length - nw.length - diff.length) + T(' आपके जैसे', ' the same as yours') + (bad ? ' · ' + DEV(bad) + T(' गलत, छोड़ दिये', ' not valid, skipped') : '') + '</p>' +
    '<p class="small muted">' + T('ये पदोंके नीचे “', 'They show under each verse as “from ') + who + T(' का — सुनें” दिखेंगे। ▶ से सुनकर “✓ पुष्टि” दबाएँ, या ⏱ से ठीक करें। पुष्टि किये हुए ही लाइब्रेरीमें जाएँगे।', ' — to hear”. Play each with ▶ and tap “✓ Confirm”, or fix it with ⏱. Only confirmed ones go to the library.') + '</p>' +
    '<div class="menu">' + (nw.length + diff.length ? '<button id="tiAll">' + T('ले आएँ', 'Load them') + (diff.length ? '<br><small class="muted">' + T('जहाँ अलग हैं वहाँ आपके समयकी जगह', 'replacing yours where they differ') + '</small>' : '') + '</button>' : '') + (diff.length && nw.length ? '<button id="tiNew">' + T('केवल नये', 'Only the new ones') + '<br><small class="muted">' + T('आपके समय वैसे ही रहेंगे', 'yours stay as they are') + '</small></button>' : '') + '<button id="tiNo">' + T('रहने दें', 'Cancel') + '</button></div>');
  const load = list => { const fx = S.timing.fix[tkey()] = S.timing.fix[tkey()] || {}, fr = S.timing.from[tkey()] = S.timing.from[tkey()] || {}; list.forEach(id => { fx[id] = got[id]; fr[id] = String(X.by || T('सहायक', 'helper')).slice(0, 40); }); save(); buildAudio(); closeSheet(); toast(DEV(list.length) + T(' पद सुननेके लिये आये', ' verses loaded to hear')); renderSettings(); };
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
  const body = T('ऐपसे भेजे गये ऑडियो-समय (पुष्टि किये हुए)। इसे वैसे ही सबमिट करें; वर्कफ़्लो इन्हें लाइब्रेरीमें जोड़ देगा।', 'Audio times confirmed in the app. Submit as it is; a workflow adds them to the library.') + '\n\n```json\n' + JSON.stringify(doc) + '\n```\n';
  const url = 'https://github.com/goyaldarwin/scriptures/issues/new?title=' + encodeURIComponent(title) + '&body=' + encodeURIComponent(body);
  window.open(url, '_blank', 'noopener');
  const sent = S.timing.sent[tkey()] = S.timing.sent[tkey()] || {}; part.forEach(id => sent[id] = pend[id]); if (pub) delete S.timing.publish[tkey()];
  if (lids.length){ const ls = S.timing.lsent[tkey()] = S.timing.lsent[tkey()] || {}; lids.forEach(id => { ls[id] = JSON.stringify(pl[id]); }); } save();
  const lleft = Object.keys(pl).length - lids.length;
  toast(last && !lleft ? T('GitHub पर “Submit” दबाएँ', 'Tap “Submit” on GitHub') : T('GitHub पर “Submit” दबाएँ, फिर बाकी ', 'Tap “Submit” on GitHub, then send again: ') + DEV(ids.length - part.length + lleft) + T(' पदोंके लिये दोबारा भेजें', ' verses left'));
  setTimeout(renderSettings, 400);
}
function todayStr(){ const d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
async function exportFile(){
  const fname = 'scriptures-my-file-' + todayStr() + '.json', text = JSON.stringify(Object.assign({kind: 'manas-personal', exported: new Date().toISOString()}, S, {timing: Object.assign({}, S.timing, {on: false}), admin: undefined}), null, 1);   // an admin's phone stays one phone
  try { if (window.claude && window.claude.use){ const dl = await window.claude.use('downloads'); if (dl){ try { const r = await dl.save({filename: fname, data: text}); if (r && r.status === 'saved') toast(T('फ़ाइल सेव हुई', 'File saved')); } catch (e) {} return; } } } catch (e) {}
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([text], {type: 'application/json'})); a.download = fname; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1500); toast(T('फ़ाइल डाउनलोडमें सेव हुई', 'File saved to Downloads'));
}
$('#fileIn').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  let X; try { X = JSON.parse(await f.text()); } catch (err) { toast(T('यह फ़ाइल नहीं खुल सकी', 'Could not open this file')); return; }
  if (X && X.kind === 'scriptures-timing'){ importTiming(X); return; }
  if (X && X.kind === 'scriptures-source'){ persAdd(X); return; }
  if (!X || !X.profiles){ toast(T('यह इस ऐपकी फ़ाइल नहीं है', 'This is not a file from this app')); return; }
  const tmp = S; S = X; migrate(); X = S; S = tmp;
  openSheet('<h2>' + T('फ़ाइल खोलें', 'Open a file') + '</h2><p>' + T('इस फ़ाइलमें: ', 'This file has: ') + '<b>' + DEV(Object.values(X.profiles[0].bm).length) + T(' बुकमार्क · ', ' bookmarks · ') + DEV(Object.values(X.profiles[0].notes).reduce((a, b) => a + b.length, 0)) + T(' टिप्पणी', Object.values(X.profiles[0].notes).reduce((a, b) => a + b.length, 0) === 1 ? ' note' : ' notes') + '</b></p><div class="menu"><button id="imAdd">' + T('इन्हें इस डिवाइसमें जोड़ें', 'Add them to this device') + '<br><small class="muted">' + T('यहाँकी आपकी चीज़ें भी रहेंगी', 'Your existing data stays') + '</small></button><button id="imRep">' + T('इस डिवाइसका सब कुछ इस फ़ाइलसे बदलें', 'Replace everything on this device') + '<br><small class="muted">' + T('सेटिंग्स और प्रगति भी फ़ाइल जैसी हो जाएँगी', 'Settings and progress also come from the file') + '</small></button></div>');
  $('#imAdd').onclick = () => { X.profiles.forEach(p => mergeInto(ME(), p)); save(); closeSheet(); toast(T('फ़ाइल जोड़ी गई', 'File added')); onView(CURVIEW); };
  $('#imRep').onclick = () => askYes(T('इस डिवाइसका वर्तमान डेटा फ़ाइलके डेटासे बदल जाएगा।', 'Data on this device will be replaced by the file.'), T('हाँ, बदलें', 'Yes, replace'), () => { const on = !!S.timing.on, adm = S.admin; S = Object.assign(defaults(), X); migrate(); delete S.kind; delete S.exported; S.timing.on = on; S.admin = adm; save(); closeSheet(); applyState(); toast(T('फ़ाइल खोली गई', 'File opened')); });
};
function askText(title, val, cb){ openSheet('<h2>' + esc(title) + '</h2><input id="askT" value="' + esc(val) + '"><div class="acts"><button class="btn" id="askOk">' + T('ठीक है', 'OK') + '</button><button class="btn ghost" id="askNo">' + T('रहने दें', 'Cancel') + '</button></div>'); setTimeout(() => $('#askT').focus(), 250); $('#askOk').onclick = () => { const v = $('#askT').value.trim(); closeSheet(); if (v) cb(v); }; $('#askNo').onclick = () => closeSheet(); }
function askYes(msg, yes, cb){ openSheet('<p style="font-size:17px">' + msg + '</p><div class="acts"><button class="btn" id="askOk">' + esc(yes) + '</button><button class="btn ghost" id="askNo">' + T('रहने दें', 'Cancel') + '</button></div>'); $('#askOk').onclick = () => { closeSheet(); cb(); }; $('#askNo').onclick = () => closeSheet(); }

/* ---------------- vidhi & āratī ---------------- */
let vidTab = 'v';
$$('#vidSeg button').forEach(b => b.onclick = () => { vidTab = b.dataset.v; renderVidhi(); });
$$('#vidLang button').forEach(b => b.onclick = () => { const en = b.dataset.l === 'e'; if (en === (LANG() === 'en')) return; S.settings.ui = en ? 'en' : 'hi'; save(); applyLang(); syncLayers(); renderVidhi(); });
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
function tourWork(){ const leafs = []; (function walk(n){ (n || []).forEach(c => c.work ? leafs.push(c.work) : walk(c.children)); })(LIB); return leafs.includes('sundarkand') ? 'sundarkand' : leafs[0]; }
function inView(el){ const r = el.getBoundingClientRect(); return r.width && r.top > 70 && r.bottom < innerHeight - 90; }
function firstVisible(sel){ const all = $$(sel); return all.find(inView) || all[0] || null; }
// the tour's first step finds the Sundarakāṇḍa part by its Hindi name, which does not change with the English spelling
function tourSteps(){
  return [
    {t: () => { const rows = $$('#orgList [data-open]'), k = PARTS.findIndex(p => (p.hi || '') === 'सुन्दरकाण्ड'); return (W && W.id === 'sundarkand' && k >= 0 && rows[k]) || rows[0]; }, allow: '#orgList .it', p: T('पढ़ना शुरू करनेके लिये यहाँ छुएँ।', 'Tap here to start reading.'), done: () => CURVIEW === 'reader' && !!$('#rBody .verse')},
    {t: () => firstVisible('#rBody .verse .vtext .w'), allow: '#rBody .vtext .w', p: T('किसी भी शब्दको छुएँ — उसका अर्थ दिखेगा।', 'Tap any word to see its meaning.'), done: () => $('#sheet').classList.contains('on')},
    {t: () => $('#sheet'), allow: '#sheet', p: T('इस पट्टीको नीचे खींचकर बंद करें।', 'Drag the drawer down to close it.'), done: () => !$('#sheet').classList.contains('on'), top: true},
    {t: () => $('#reader .szp'), allow: '#reader .szp', p: T('A+ छूकर अक्षर बड़े करें।', 'Tap A+ to make the letters larger.'), enter: () => { TOUR.base = S.settings.size; }, done: () => S.settings.size > TOUR.base || (TOUR.tap && TOUR.base >= 34)},   // already at the largest: the tap is enough
    // A− is a step of its own: after A+, people reach for it
    {t: () => $('#reader .szm'), allow: '#reader .szm', p: T('A− छूकर अक्षर छोटे करें।', 'Tap A− to make the letters smaller.'), enter: () => { TOUR.base = S.settings.size; }, done: () => S.settings.size < TOUR.base || (TOUR.tap && TOUR.base <= 16)},   // already at the smallest: the tap is enough
    {t: () => { const [a, b] = capKinds().map(LK); return $('#rLayers [data-l="' + (layerOn(a) ? b : a) + '"]'); }, allow: '#rLayers [data-l="h"], #rLayers [data-l="e"], #rLayers [data-l="pa"], #rLayers [data-l="w"]', p: () => S.settings.layers.h ? T('“En” छूकर हर पदके नीचे अंग्रेज़ी अर्थ दिखाएँ या छिपाएँ। “शब्द” से शब्दार्थ।', 'Tap “En” to show or hide the English meaning under every verse. “शब्द” gives word-by-word meanings.') : T('“हिं” छूकर हर पदके नीचे हिंदी अर्थ दिखाएँ। “En” अंग्रेज़ी, “शब्द” शब्दार्थ।', 'Tap “हिं” to show the Hindi meaning under every verse. “En” is English, “शब्द” word by word.'),
     enter: () => { TOUR.base = JSON.stringify(S.settings.layers); }, done: () => JSON.stringify(S.settings.layers) !== TOUR.base},
    {t: () => $('#rLayers [data-l="r"]'), allow: '#rLayers [data-l="r"]', p: T('पुस्तक छूकर पाठ मोड चालू करें — केवल मूल पाठ। फिर छूनेपर अर्थ लौट आते हैं।', 'Tap the book for recitation mode — the verses alone. Tap it again to bring the meanings back.'), done: () => !!S.settings.recite},
    {t: () => firstVisible('#rBody .vbm'), allow: '#rBody .vbm', p: T('बुकमार्क चिह्न छूकर यह पद सहेजें — ☰ › बुकमार्कमें मिलेगा।', 'Tap the bookmark sign to save this verse — find it in ☰ › Bookmarks.'),
     enter: () => { TOUR.bmAdded = false; }, done: () => !!TOUR.bmAdded},   // any bookmark made in this step — even one taken off and put back
    // search looks where the reader is (this part first, a chip widens it); the next step brings the reader back
    {t: () => $('#rSearch'), allow: '#rSearch', p: T('खोज छुएँ: इस भागमें कोई भी शब्द या पंक्ति ढूँढ़ें — ऊपरकी चिपसे पूरा ग्रन्थ।', 'Tap search to find any word or line in this part — a chip at the top widens it to the whole work.'), done: () => CURVIEW === 'search'},
    {enter: () => { if (CURVIEW === 'search') history.back(); }, t: () => CURVIEW === 'reader' ? firstVisible('#rBody .vplay') : null, allow: '#rBody .vplay', p: T('▶ छूकर केवल यह पद सुनें — जो गाया जा रहा है वह चमकेगा।', 'Tap ▶ to play just this verse — it lights up as it is sung.'), done: () => PL.on},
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
  $('#tourArt').innerHTML = '<div class="ta-om">ॐ</div>'; $('#tourT').textContent = T('स्वागत है', 'Welcome');
  $('#tourP').textContent = T('आइए, एक छोटा परिचय लें।', 'Let’s take a short tutorial.');
  $('#tourDots').innerHTML = ''; $('#tourSkip').textContent = T('छोड़ें', 'Skip'); $('#tourNext').textContent = T('शुरू करें', 'Start');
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
  toastLight(T('परिचय पूरा हुआ — आशा है ऐप आपको अच्छा लगेगा!', 'Tour complete — we hope you enjoy the app!'));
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
    else if (d.type === 'wait' && GP.role === 'follow'){ GP.on = false; if (d.none){ if (gpLast() === GP.code) gpPut(GPJ, null); gpStop(T('इस कोडसे कोई सामूहिक पाठ नहीं। अंक जाँचें।', 'No group paath with this code. Check the number.')); return; } gpPut(GPJ, {code: GP.code}); gpBar(); gpUI(); }   // a code no leader holds: not joined (the owner: nothing stuck)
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
  openSheet('<h2 class="gph">' + T('इस डिवाइसपर भी ऑडियो चलाएँ?', 'Play audio on this device too?') + '</h2><p class="gpi">' + T('यदि आप लीडरके साथ एक ही कमरेमें हैं, तो “बिना ऑडियो साथ चलें” चुनें।', 'If you are in the same room as the leader, choose Follow without audio.') + '</p><div class="rates gpask">' +
    '<button class="btn" data-hear="0">' + T('बिना ऑडियो साथ चलें', 'Follow without audio') + '</button>' +   // the default, first (the owner): no echo in a room
    '<button class="btn ghost" data-hear="1">' + T('ऑडियोके साथ चलें', 'Follow with audio') + '</button></div>');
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
  if (GP.m === 'apart' && !GP.hear){ toastAct(T('ऑडियो लीडरके डिवाइसपर चल रहा है', 'Audio is playing on the leader\'s device'), T('ऑडियोके साथ चलें', 'Follow with audio'), () => gpHear(true)); return; }
  toast(T('इस सामूहिक पाठमें ऑडियो केवल लीडरके डिवाइसपर चलता है', 'In this group paath, only the leader\'s device plays audio'));
}
// a following device's bar: what is recited, and that it follows (no controls: the leader plays, pauses and moves on); a device
// that plays the sound shows its video too
function gpBar(){
  if (GP.role !== 'follow') return;
  $('#player').hidden = false; $('#player').classList.add('follow'); $('#player').classList.toggle('hear', !!GP.hear); document.body.classList.add('playing', 'gpf');
  if (!PL.on) $('#pVerse').textContent = T('सामूहिक पाठ', 'Group paath');
  pSub(); gpStLine($('#gpBody .gpst'));   // the open sheet's status line follows too
}
function gpCount(){ return GP.n ? DEV(GP.n) + T(' डिवाइस साथ हैं', GP.n === 1 ? ' device following' : ' devices following') : T('अभी कोई नहीं जुड़ा', 'No one has joined yet'); }   // the leader's bar and sheet, in the same words
// a follower may go to the verse being recited (from the library, a work's page or the Group paath sheet)
function gpGo(){ return GP.role === 'follow' && GP.live && !GP.none && !GP.away && PL.on && PL.cur >= 0 && CURVIEW !== 'reader'; }
// the Group paath sheet's status line: as the player's, with "Go to verse ›" a button that closes the sheet and opens the verse
function gpStLine(st){
  if (!st) return; st.textContent = gpSub(true); if (!gpGo()) return;
  const b = document.createElement('button'); b.type = 'button'; b.className = 'gpgo'; b.textContent = T('पदपर जाएँ ›', 'Go to verse ›');
  b.onclick = () => { closeSheet(); toPlaying(); }; st.append(' · ', b);
}
function gpSub(bare){   // the player's small line in a group paath (bare: without "Go to verse ›", which the sheet makes a button)
  if (GP.role === 'lead') return T('सामूहिक पाठ · ', 'Group paath · ') + (GP.live ? gpCount() : T('जुड़ रहा है…', 'connecting…'));
  if (GP.role !== 'follow') return '';
  if (!GP.live) return T('जुड़ रहा है…', 'Connecting…');
  if (GP.none) return T('इस कोडसे कोई सामूहिक पाठ नहीं — अंक जाँचें', 'No group paath with this code — check the number');
  if (GP.away) return T('लीडरके डिवाइसके फिर जुड़नेकी प्रतीक्षा', 'Waiting for the leader\'s device to reconnect');
  if (!PL.on) return T('लीडरके शुरू करनेकी प्रतीक्षा', 'Waiting for the leader to start');
  return (GP.base && GP.base.p ? T('साथ चल रहे हैं', 'Following') : T('रुका हुआ', 'Paused')) + (GP.hear ? T(' · ऑडियोके साथ', ' · With audio') : '') + (!bare && CURVIEW !== 'reader' ? T(' · पदपर जाएँ ›', ' · Go to verse ›') : '');
}
// start leading (m: "room" or "apart", with the leader's own code) or join (a follower; hear is asked when the mode is known)
function gpStart(role, code, m){
  const own = gpMine(); if (role === 'follow' && own && own.code === code){ toast(T('यह आपका अपना कोड है। इसे चलानेके लिए ☰ › सामूहिक पाठमें “इस डिवाइससे सामूहिक पाठ चलाएँ” चुनें।', 'This is your own code. To use it, choose Lead a group paath from this device in ☰ › Group paath.')); return; }   // a leader never follows itself
  if (GP.role) gpStop();
  GP.role = role; GP.code = code; GP.on = false; GP.n = 0; GP.sent = null; GP.s = null; GP.base = null; GP.opened = false; GP.last = null; GP.away = false; GP.none = false; GP.wait = 1000; GP.pongDue = 0; GP.asked = false; GP.joined = false;
  if (role === 'lead'){ const o = gpMine(); GP.key = o && o.code === code ? o.key : gpKey(); GP.m = m === 'apart' ? 'apart' : 'room'; gpPut(GPM, {code, key: GP.key, m: GP.m}); }   // the code keeps its answer for the next sitting
  else { GP.key = ''; GP.m = 'room'; GP.hear = null; }
  gpSave(); gpConnect();
  if (role === 'follow'){ if (PL.on) stopAudio(); gpBar(); toast(T('सामूहिक पाठसे जुड़ रहे हैं', 'Joining the group paath')); }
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
  if (msg && again) toastAct(msg, T('फिर जुड़ें', 'Join again'), () => gpStart('follow', again)); else if (msg) toastLight(msg, 6000);
}
// a code nobody has joined yet, today or before: the leader may still change it (the owner: a code people know never changes)
function gpNew(){ const o = gpMine(); return GP.role === 'lead' && GP.n === 0 && !(o && o.code === GP.code && o.used); }
// the leader takes a code of its own choosing (only before anyone has joined): the code it had is let go, the new one is
// tried; one another leader holds says so in red, and the code before comes back
function gpOwnCode(c){
  if (c.length !== 6){ gpJoinErr(T('6 अंकोंका कोड डालें।', 'Enter the 6-digit code.')); return; }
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
function gpLeave(){ const c = GP.code; gpStop(); toastAct(T('सामूहिक पाठ छोड़ा', 'Left the group paath'), T('फिर जुड़ें', 'Join again'), () => gpStart('follow', c)); }
// the relay ended the sitting: the leader ended it for today or ended the code, or nothing played for an hour
function gpEnded(why){
  const c = GP.code, role = GP.role; GP.ws = null;
  if (role === 'lead'){ gpStop(T('एक घंटे कुछ न चलनेसे सामूहिक पाठ समाप्त हुआ', 'Group paath ended after an hour with nothing playing'), 'end'); return; }
  if (why === 'idle') gpStop(T('एक घंटे कुछ न चलनेसे सामूहिक पाठ समाप्त हुआ', 'Group paath ended after an hour with nothing playing'), '', c);
  else if (why === 'code') gpStop(T('लीडरने यह सामूहिक पाठ समाप्त कर दिया', 'The leader has ended this group paath'));
  else gpStop(T('आजका सामूहिक पाठ समाप्त हुआ। अगली बार भी यही कोड चलेगा।', 'Today\'s group paath has ended. The same code works next time.'));
}
// the code is held by another leader: one this leader just chose ("choose another"), or its own kept code, let go after 15 days
// unused and taken since (a new one, said so)
function gpTaken(){
  const chosen = GP.chosen; GP.chosen = false; const m = GP.m;
  try { GP.ws && GP.ws.close(); } catch (e) {} GP.ws = null; GP.role = null; gpSave(); gpPut(GPM, null);
  if (chosen){ const p = GP.prevCode; GP.prevCode = null; if (p) gpPut(GPM, p); gpStart('lead', p ? p.code : gpCode(), m); GP.edit = true; openSheet('<div id="gpBody"></div>'); gpUI(); gpJoinErr(T('यह कोड उपयोगमें है। दूसरा कोड चुनें।', 'This code is in use. Choose another.')); return; }
  gpStart('lead', gpCode(), m); toast(T('आपका पिछला कोड समाप्त हो गया था। नया कोड: ', 'Your previous code had expired. New code: ') + gpFmt(GP.code));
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
  const h = '<h2 class="gph">' + T('सामूहिक पाठ', 'Group paath') + '</h2>';
  if (GP.role === 'lead'){
    // ‹ Back while no one has joined this sitting (the owner: a Start tapped by mistake must undo, never trap): it ends the
    // sitting quietly, nobody to tell, and goes back to Join; once anyone has joined, End says what it does
    const undo = !GP.joined && !GP.n;
    box.innerHTML = (undo ? '<div class="gptop"><button class="lnk gpback" id="gpLeadBack">‹ ' + T('वापस', 'Back') + '</button>' + h + '</div>' : h) + '<p class="gpi">' + T('बाकी लोग नीचे दिए QR कोड या कोडसे जुड़ें।', 'Others join with the QR code or code below.') + '</p>' +
      '<div class="gpqr">' + qrSVG(gpLink(), T('जुड़नेका QR कोड', 'QR code to join')) + '</div>' +
      (GP.edit && gpNew()
        ? '<div class="gpcoderow"><button class="gpshare gpl" id="gpEditNo" aria-label="' + T('रहने दें', 'Cancel') + '"><svg><use href="#i-x"/></svg></button><input class="gpcode gpcodein" id="gpOwn" inputmode="numeric" autocomplete="off" maxlength="7" value="' + gpFmt(GP.code) + '" aria-label="' + T('अपना 6 अंकोंका कोड', 'Your own 6-digit code') + '" aria-describedby="gpErr"><button class="gpshare" id="gpUse" aria-label="' + T('यह कोड लें', 'Use this code') + '"><svg><use href="#i-ok"/></svg></button></div><p class="gperr" id="gpErr" role="alert">' + esc(GP.err || '') + '</p>'
        : '<div class="gpcoderow">' + (gpNew() ? '<button class="gpshare gpl" id="gpOwnCode" aria-label="' + T('अपना कोड चुनें', 'Choose your own code') + '"><svg><use href="#i-edit"/></svg></button>' : '<span></span>') + '<span class="gpcode">' + gpFmt(GP.code) + '</span><button class="gpshare" id="gpShare" aria-label="' + T('लिंक भेजें', 'Share the link') + '"><svg><use href="#i-share"/></svg></button></div>') +
      '<p class="gpst">' + (GP.live ? gpCount() : T('जुड़ रहा है…', 'Connecting…')) + '</p>' +
      '<div class="gpjoinv"><button class="btn ghost" id="gpEnd">' + (GP.n ? T('साथ चलनेवालोंको अलग करें', 'Disconnect followers') : T('सामूहिक पाठ समाप्त करें', 'End group paath')) + '</button></div>' +   // says what it does: with followers, it disconnects them   // ends today's group paath: followers go home, the code stays (the owner)
      '<p class="small muted gpkeep">' + T('कोड ' + gpFmt(GP.code) + ' अगले सामूहिक पाठके लिए तबतक सक्रिय रहेगा, जबतक आप इसे ', 'Code ' + gpFmt(GP.code) + ' stays active for next group paath till you ') + '<button class="lnk gpdel" id="gpEndCode">' + T('हटाएँ', 'Delete code') + '</button>' + T(' नहीं।', '') + '</p>' +
      '<div class="gpsw">' + sw('gpMode', T('साथ चलनेवाले डिवाइस भी ऑडियो चला सकें', 'Followers can also play audio'), T('दूसरी जगहसे जुड़नेवालोंके लिए', 'For those joining from another place'), GP.m === 'apart') + '</div>';
    if ($('#gpShare')) $('#gpShare').onclick = gpShare;
    if ($('#gpLeadBack')) $('#gpLeadBack').onclick = () => { gpStop(); GP.err = ''; gpUI(); };
    if ($('#gpOwnCode')) $('#gpOwnCode').onclick = () => { GP.edit = true; gpUI(); const i = $('#gpOwn'); i.focus(); i.select(); };
    if ($('#gpEditNo')) $('#gpEditNo').onclick = () => { GP.edit = false; GP.err = ''; gpUI(); };
    if ($('#gpUse')){ const use = () => gpOwnCode(($('#gpOwn').value || '').replace(/\D/g, '')); $('#gpUse').onclick = use; $('#gpOwn').onkeydown = e => { if (e.key === 'Enter') use(); }; gpDigits($('#gpOwn'), $('#gpUse')); }
    $('#gpMode').onchange = e => gpSetMode(e.target.checked ? 'apart' : 'room');
    $('#gpEnd').onclick = () => { const had = GP.n; closeSheet(); gpStop(); toast(had ? T('साथ चलनेवाले अलग किए गए', 'Followers disconnected') : T('सामूहिक पाठ समाप्त हुआ', 'Group paath ended')); };
    $('#gpEndCode').onclick = () => askYes(T('कोड ' + gpFmt(GP.code) + ' हटाएँ? इसका लिंक और QR कोड काम करना बंद कर देंगे।', 'Delete code ' + gpFmt(GP.code) + '? Its link and QR code will stop working.'), T('कोड हटाएँ', 'Delete code'), () => { gpStop('', 'code'); toast(T('कोड हटाया गया', 'Code deleted')); });
    return;
  }
  if (GP.role === 'follow'){
    box.innerHTML = h + '<div class="gpcode">' + gpFmt(GP.code) + '</div><p class="gpst"></p>' +
      '<p class="gpi">' + (GP.hear ? T('ऑडियो लीडरके साथ इस डिवाइसपर भी चलता है। अर्थ, अक्षरका आकार और भाषा आपकी अपनी रहती हैं।', 'Audio also plays on this device, in step with the leader. Meanings, letter size and language remain your own.')
        : T('ऑडियो लीडरके डिवाइसपर चलता है; यह डिवाइस बिना ऑडियो साथ चलता है। अर्थ, अक्षरका आकार और भाषा आपकी अपनी रहती हैं।', 'Audio plays on the leader\'s device; this device follows without audio. Meanings, letter size and language remain your own.')) + '</p>' +
      '<div class="acts gpacts">' + (GP.m === 'apart' ? '<button class="btn" id="gpSound">' + (GP.hear ? T('बिना ऑडियो साथ चलें', 'Follow without audio') : T('ऑडियोके साथ चलें', 'Follow with audio')) + '</button>' : '') +
      '<button class="btn ghost" id="gpLeave">' + T('छोड़ें', 'Leave') + '</button></div>';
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
  box.innerHTML = '<div class="gptop">' + h + '</div><div class="gpstep"><p class="gpi">' + T('कोई और जो सामूहिक पाठ चला रहा है, उससे जुड़ें।', 'Join the paath someone is leading.') + '</p>' +
    '<div class="gpjoinv"><input id="gpIn" inputmode="numeric" autocomplete="off" maxlength="7" value="' + (last ? gpFmt(last) : '') + '" placeholder="' + T('6 अंकोंका कोड डालें', 'Enter the 6-digit code') + '" aria-label="' + T('लीडरका 6 अंकोंका कोड', 'The leader\'s 6-digit code') + '" aria-describedby="gpErr">' +
    '<p class="gperr" id="gpErr" role="alert">' + esc(GP.err || '') + '</p><button class="btn" id="gpJoin">' + T('जुड़ें', 'Join') + '</button></div>' +
    '<div class="gpor"><span></span>' + T('या', 'or') + '<span></span></div><button class="lnk gplead" id="gpGoStart">' + T('इस डिवाइससे सामूहिक पाठ चलाएँ', 'Lead a group paath from this device') + '</button></div>';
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
  if (c.length !== 6){ gpJoinErr(T('6 अंकोंका कोड डालें।', 'Enter the 6-digit code.')); return; }
  const own = gpMine(); if (own && own.code === c){ gpJoinErr(T('यह आपका अपना कोड है। इसे चलानेके लिए नीचे “इस डिवाइससे सामूहिक पाठ चलाएँ” चुनें।', 'This is your own code. To use it, choose Lead a group paath from this device below.')); return; }
  const b = $('#gpJoin'); if (b) b.disabled = true; gpJoinErr(''); const st = $('#gpErr'); if (st) st.textContent = T('जाँच रहे हैं…', 'Checking…');
  const r = await gpProbe(c); if (b) b.disabled = false;
  if (!$('#gpBody')) return;   // the sheet was closed meanwhile
  if (r === 'ok'){ closeSheet(); gpStart('follow', c); return; }
  if (r === 'none'){ if (gpLast() === c) gpPut(GPJ, null); gpJoinErr(T('इस कोडसे कोई सामूहिक पाठ नहीं। अंक जाँचें।', 'No group paath with this code. Check the number.')); if ($('#gpIn')) $('#gpIn').focus(); return; }
  gpJoinErr(T('जुड़ नहीं सके। इंटरनेट जाँचकर फिर कोशिश करें।', 'Could not connect. Check the internet connection and try again.'));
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
  const link = gpLink(), text = T('सामूहिक पाठसे जुड़ें: ', 'Join the group paath: ') + link;
  if (NATIVE){ nativeSend({type: 'share', text}); return; }   // the iPhone app: the phone's own share sheet
  try { if (navigator.share){ await navigator.share({title: T('सामूहिक पाठ', 'Group paath'), text}); return; } } catch (e) { if (e && e.name === 'AbortError') return; }
  try { await navigator.clipboard.writeText(link); toast(T('लिंक कॉपी हो गया', 'Link copied')); } catch (e) { toast(link); }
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
  try { LIB = await getJSON('index'); } catch (e) { $('#loading').textContent = T('डेटा नहीं खुल सका। इंटरनेट जाँचें।', 'Could not load the data. Check the internet connection.'); return; }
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
