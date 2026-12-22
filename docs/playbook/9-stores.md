# Playbook §9: Apps and store

The rules every section shares, and which section a task needs: `docs/PLAYBOOK.md`.

- **One app per tradition** (the Hindu app also shows Sri Guru Granth Sahib and every bani of the Gurbani shelf, the owner: a Hindu reader reads the Gurbani too; `library/apps.json`, held by `library.py`), published by the owner's corporation, in every country except mainland China, on Android and iPhone. The app shows the website, so content never waits for an app update. Details: `docs/APPS.md`.
- **Store pictures come from the real app** (`tools/store/screenshots.py`): a light, warm background, and only verses whose meanings are our own.
- **The iPhone app shows the website, as Android does**, because the reader changes most days and an app release waits for Apple's review; to be more than a website in a frame it adds only what an installed app can do (☰ › Downloads, More settings › Daily reading, the Today's verse widget, the share sheet, a No internet screen), each marked "iPhone app", inside the same ☰ and More settings, never a second set of screens (the owner: no tab bar, no second Settings; the library page and the reader are the website's own).
- **More settings folds** (the owner: a tap shows the next setting, not a scroll): Daily reading is a title that opens and closes, with a line saying how it is set, open when the page opens; then Help.
- **Today's verse** is one verse a day, the same on every phone, from verses whose Hindi and English meanings are both our own (`app/verses-<app>.json`); a downloaded work is called downloaded ("Downloaded 2 · about 17 MB"), never kept.
- Support email: support@craadle.org.
