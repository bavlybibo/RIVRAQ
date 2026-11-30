# RIVRAQ v0.23 — Cluster-aware Scientific Evaluation & Research Status

## One click, no Kiro credits

Extract the **complete** ZIP to a new directory first. Windows: double-click
`START_JUDGE_DEMO.bat` for a short read-only bilingual walkthrough, or
`START_RIVRAQ.bat` for all eight interactive research pages. macOS/Linux:
use `sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh` from the extracted folder.

Python **3.10+** is required; the first full-app launch installs the pinned
Python dependencies if absent and may require internet. Both launchers find
a free `127.0.0.1` port automatically. Keep the terminal open while using
the local app. The lightweight judge demonstration is read-only and does not
require AI, Kiro credits, a cloud account, or remote source access.

## What changed

1. An independently supplied future review can report **false-supporting
   decisions at the earthquake-event level**, preventing eight correlated
   claim judgments from being mistaken for eight independent earthquakes.
2. Reviewer agreement now includes raw agreement, five-category unweighted
   Cohen's kappa and per-claim breakdowns; kappa is explicitly undefined when
   both reviewers always choose the same single category.
3. A single study cannot silently pool incompatible annotation protocols or
   swap the declared reviewer identities/roles across records.
4. The **Research** page has a calm, bilingual, three-card validation ledger
   with its release date and explicit missing external evidence. Small-screen
   cards stack rather than requiring horizontal page scrolling.
5. Six new opaque-surface color pairs have reproducible 4.5:1 contrast checks.

## Scientific boundary — do not misrepresent

- Three archived ComCat event-response bodies are locally fingerprinted
  demonstration files, **not** source-origin signatures or a blind benchmark.
- **0/24** fixed external web-text reconnaissance event IDs have undergone
  direct original HTTP byte recapture in the included record.
- **0** independent human event-level adjudications are included; no actual
  kappa, external false-support rate or generalization accuracy is asserted.
- Twenty-five deletion-based stress scenarios are **synthetic** diagnostics,
  not observed earthquake revisions.
- A separate future prospective source frame and reviewer study must be
  conducted honestly; don't replace inaccessible source-event IDs.

## Tests and what remains

The ZIP includes the repeatable source/logic, UI DOM and real-loopback HTTP
tests. From the folder containing `rivraq/`, run:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tests.smoke_browser
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

The `--reuse-local-js-test-deps` option needs pre-installed `node_modules` on
the development machine and **does not** prove a fresh dependency install.
The project also has a Chromium screenshot/viewport gate, but actual live
browser rendering was unavailable in this execution environment: the
review browser cannot connect to the separate local sandbox and the local
Chromium executable is missing. **No physical/mobile pixel QA is claimed.**

Before the GenHacks deadline (Dec 26, 2026 at 5pm EST; **Dec 27 00:00
Cairo**), the owner still needs a public demo, <=3-minute YouTube/Vimeo video,
code repository, license choice, student/region eligibility confirmation,
and final Devpost submission. Read `rivraq/docs/PHASE2_CLUSTER_VALIDATION_UX_V0.23.md`
and `rivraq/docs/GENHACKS_SUBMISSION_CHECKLIST.md`.
