# The Android and iPhone apps

**Android is on Google Play; the iPhone app is built** (`apps/ios`, the `ios` workflow) and goes to the App Store once Apple has enrolled the company.

One app per tradition, published by the owner's Canadian corporation (organization developer accounts), in every country except mainland China (Apple needs a government ICP number there, and YouTube is blocked). Each work gets its own store page (Apple custom product pages tied to search keywords; Play's full description names every work), and `?w=<work id>` links open the app straight to that work.

## How it works
- **The app shows the website.** New works, corrections and audio timings reach every phone as soon as `main` is published; the app is rebuilt only when its shell changes (name, icon, version).
- **One app per tradition.** The Hindu app, package id `org.craadle.scriptures.hinduism` (permanent), opens `/?app=hinduism`; it also carries Sri Guru Granth Sahib, the Sukhmani Sahib and the Japji Sahib (the owner's choice). Which shelves an app shows is `library/apps.json` (checked by `build.py`; changing it needs no app update). A Sikh app can follow as `org.craadle.scriptures.sikhism`.
- **Android:** a Trusted Web Activity made by Google's Bubblewrap (`apps/android/generate.mjs`) from `apps/app.json` and the site's `manifest.json`; built by `.github/workflows/android.yml` with its `app` input (a test APK always; the signed `.aab` for Play with `release: true`).
- **App links:** `build.py` writes `.well-known/assetlinks.json` from `apps/app.json` → `sha256` (Play's app-signing key, then the upload key), so the app opens without a browser bar.
- **iPhone:** a native app (Swift, `apps/ios`) that shows the website in its own web view, as Android does: the reader changes most days and every app release waits for Apple's review, so the reader cannot ship inside the app, and every edit, meaning, work and timing reaches iPhones at once. Apple turns away an app that is only a website in a frame (App Store guideline 4.2), so the app adds what only an installed app can do, each marked "iPhone app" and shown only there (the website knows it is inside the app by its bridge, `NATIVE` in `app.js`):
  - **☰ › Downloads**, after Share the app: download a whole work (every file `app/downloads.json` lists for it, kept by the site's service worker) to read it without the internet, see its size, remove it. Works opened recently are listed under it.
  - **☰ › More settings › Daily reading** (the library's, open when the page opens, before Help): a reminder at a chosen time and days, set by the phone itself (works offline, sends nothing). It opens the work last read where it was left (`?resume=1`) or today's verse (`?today=1`).
  - **The Today's verse widget** (small and medium): one verse a day with our own meaning, the same on every phone, in the language chosen in the app (हिं · En); tapping it opens that verse. The list is `app/verses-<app>.json` (`build.py`: a year of short verses whose Hindi and English meanings are both ours); day d (local days since 2000-01-01) shows verse d mod its length, in `app.js` `todayVerse()` and the widget alike.
  - **The device's share sheet** for Share the app, Group paath and a shared verse or part, and a **No internet** screen of the app's own for its very first start without internet (after that the service worker opens the library offline).
  - The web view loads only the library's own pages and YouTube's player (`WKAppBoundDomains`, which is what lets the service worker run in the app); any other link opens in Safari, Contact us in Mail. The bar behind the clock takes the page's theme colour, as on Android.

## What is in this repository
| Path | What |
|---|---|
| `apps/app.json` | the company, the site's host, and each app's identity: name, `packageId` (it can never change after the first upload), start path, version, signing fingerprints |
| `apps/android/` | the project generator; `project/` is made on every build and not committed |
| `apps/ios/` | `generate.py` makes the Xcode project (`project/`, not committed) with XcodeGen from `apps/app.json`; `App/` (the web view, the bridge, the reminder, the No internet screen, the privacy manifest), `Widget/` (Today's verse), `Shared/` (today's verse, used by both) |
| `app/downloads.json`, `app/verses-<app>.json` | made by `build.py`: the library files each work reads (☰ › Downloads), and a year of today's verses per store app |
| `library/apps.json` | which shelves each app shows, and its public store pages (`store`: where `<site>/get`, the link ☰ › Share the app sends, takes an Android phone; `appstore`: where it takes an iPhone, once the app is on the App Store) |
| `tools/store/make_icons.py` → `tools/store/icons/` | every icon from one design (ॐ on indigo); the web ones are copied into `app/` by build.py |
| `tools/store/screenshots.py` → `tools/store/out/` | captioned store screenshots made from the real app: App Store 6.9" (1320×2868) and Play phone (1080×1920), English and Hindi, plus the Play feature graphic |
| `docs/store/<app>-listing.md` | the store listing text; `tools/store/check_listing.py` checks its lengths |
| `privacy.html` (from `tools/site/privacy.html`) | the privacy policy both stores ask for |
| first-run tour (`tourSteps()` in app.js) | nine steps, each after the first with ‹ Back; ☰ › "Take the tour" |

## The publisher
- 16493041 Canada Inc., D-U-N-S 245128343, email darwin@craadle.org, website craadle.org. Developer name on Play: Craadle; support email support@craadle.org.
- The library's address is `scriptures.craadle.org`: Cloudflare DNS CNAME `scriptures` → goyaldarwin.github.io (DNS only, grey cloud). `build.py` writes the `CNAME` file from `apps/app.json` → `host`; Pages deploys from the branch, so that file sets the custom domain, and goyaldarwin.github.io/scriptures/ redirects to it. Removing the DNS record breaks the site; change the file first.
- **group.craadle.org** is the group paath relay, a Cloudflare Worker (`scriptures-group`) on that Cloudflare account, its custom domain made by Cloudflare (`tools/group/README.md`); the app reads it from `apps/app.json` → `group`.
- **craadle.org** is a one-page company site from the public repo `goyaldarwin/craadle-site` (GitHub Pages from `main`, `CNAME` craadle.org; Cloudflare A records @ → 185.199.108–111.153, DNS only). It is verified in Google Search Console (TXT record: keep it) for Play's website check.
- The public developer profile shows the business name, email and phone (address in some regions); name and address changes go through D&B first, then re-verification in Play Console.
- The Hindu app's Play content rating: IARC Everyone / PEGI 3 / USK 0 / 3+ (contact support@craadle.org); "primarily a news or educational product?" → No.

## The owner's open decision
**Content rights:** decide what launches while permissions are pending (Sant Singh Khalsa's English, the shirdisaibabakripa.org English, the Rāma Rakṣā video's English, the स्तुति चालीसा संग्रह Hindi, and the sanskritdocuments.org English of the Bilvāṣṭakam and Bhaja Govindam). The app can hide sources not yet cleared. The Gita Press meanings need no permission letter (the owner).

## Releasing on Android
1. The upload key: `upload.keystore`, kept with its passwords outside the repository and stored as repository secrets `ANDROID_KEYSTORE_B64` (`base64 -w0 upload.keystore`), `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_PASSWORD`. Play App Signing holds the app-signing key.
2. Raise `versionCode` (and `versionName`) in `apps/app.json` for every new upload.
3. Run the `android` workflow with `release: true`; upload the `.aab` to Play (internal testing first).
4. Store listing: icon `tools/store/icons/play-512.png`, feature graphic and screenshots from `tools/store/out/play/`, the text from `docs/store/<app>-listing.md`, privacy policy `https://scriptures.craadle.org/privacy.html`, category Books & Reference.
5. A new signing key (a new upload key, or a new app) needs its SHA-256 fingerprint in `apps/app.json` → `sha256` (Play Console › App integrity), then a build and push, so the app keeps opening without a browser bar.

## Releasing on iPhone
1. **The Apple Developer account** (once): an Apple Account with darwin@craadle.org and two-factor authentication; enroll the company at developer.apple.com/programs/enroll (or in the Apple Developer app) as an organization: legal entity 16493041 Canada Inc. exactly as D&B has it, D-U-N-S 245128343, website craadle.org; US$99 a year. Apple lists the legal name as the seller (it accepts no trade name). Approval takes two to four weeks or more; Apple may ask for the certificate of incorporation.
2. **The upload key** (once): App Store Connect › Users and Access › Integrations › App Store Connect API: a team key with **Admin** access (Xcode then makes the signing certificate and profiles itself; App Manager cannot). Repository secrets: `ASC_KEY_P8` (the `.p8` file's text), `ASC_KEY_ID`, `ASC_ISSUER_ID`, and `ASC_TEAM_ID` (Membership details › Team ID).
3. **The app record** (once): App Store Connect › Apps › + : the name as on Play (`docs/store/hinduism-appstore.md`), bundle id `org.craadle.scriptures.hinduism` (the `packageId`; it can never change), SKU `scriptures-hinduism`.
4. Run the `ios` workflow with `release: true`: it signs the app and uploads it; the build number is the run's number. Test it in TestFlight on a real iPhone (the recordings in YouTube's player, Downloads offline, the reminder, the widget) before submitting.
5. **Store listing:** everything to paste is in `docs/store/<app>-appstore.md` (name, subtitle, promotional text, keywords, description in English and Hindi; What's New; the App Review notes, which name what only the app does so the reviewer finds it; the store facts), its lengths checked by `tools/store/check_listing.py`. Screenshots 6.9" from `tools/store/screenshots.py` (`tools/store/out/appstore/`, with Downloads and Daily reading), and one of the widget from a real iPhone.
6. Once it is on the App Store, its address goes in `library/apps.json` → `appstore`, so ☰ › Share the app sends iPhones there.
7. A new app version is needed only when `apps/ios` changes (the shell); the content never waits for one.
