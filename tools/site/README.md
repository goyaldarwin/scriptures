# The site's build and checks: how long they take

`check.py` runs every check before a commit: the build, then `regen_check`, `history_check`, the proofs, the tools' tests,
`smoke_test` and the UX test in four shards, side by side. This page owns the times; another document points here.

| Step | On the session machine (2 cores) | In CI (4 cores) |
|---|---|---|
| build (`build.py`, with `library.py` and `catalogue.py`) | 3 min | 2 min |
| `regen_check.py`, every work (a later run on the same machine: only what changed) | 16 min | 12 min |
| `history_check.py`, `prove.py`, `tool_test.py` | 2 min | 1 min |
| `smoke_test.py` and the UX test (the app-wide checks, then every work) | 22 min or more | 24 min |
| everything (here side by side, in CI one after the other) | 30 min or more | 40 min |
| `--fast` (no browser tests: a data-only or documents change; they run in CI on the pull request) | 19 min the first time, a few minutes after | |

Other paths: `--quick` (every app-wide check with six sample works, while working on the app), `--works a,b` (the per-work
checks of those works only), `--browser` (the browser tests only).

What is left to gain: the per-work checks wait a fixed time after many steps (`wait_for_timeout`), most of a work's
time; waiting on a condition instead is the next step.
