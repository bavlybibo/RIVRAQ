# RIVRAQ v0.22 — Scientific Source Admission & UX Accuracy

## Start with a double-click

Extract the whole ZIP into a new directory. On Windows:

- **`START_JUDGE_DEMO.bat`** — read-only, immediate English/Arabic judge story using the same unchanged pinned original-source demonstration bodies, updated scientific wording and the v0.21 evidence stress-test preview.
- **`START_RIVRAQ.bat`** — full local eight-page RIVRAQ. Try **History → Passport** to inspect genuine included ComCat product versions, source-backed decisions, and controlled *hypothetical* evidence loss.

On macOS/Linux use `sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh`. Python 3.10+ required; Node is needed for developer frontend tests only. The launchers choose a free `127.0.0.1` port automatically. The read-only judge preview needs no paid services or Kiro credits.

## Changes since v0.21

This edition focuses on correcting the **old foundation**, not adding unsupported scientific claims:

1. Research/holdout direct HTTP acquisition refuses redirects before following them, missing/non-200 status, incorrect URL, non-JSON content types and oversized bodies.
2. Frozen official sampling frames and individual event receipts require an explicit strict acquisition record; old uncertain local receipts cannot be silently upgraded.
3. Independent heldout evaluation is blocked if the sampling frame was merely imported from an unverified file. Training/practice packets from that source remain explicitly unverified.
4. Correct Arabic explanations now distinguish a **present but scientifically incomparable** earlier version from an **absent** earlier version. Origin magnitude/depth changes are no longer described as physical epicenter relocation.

The unchanged 24-case third-party web-transcript reconnaissance corpus still has **zero** direct original HTTP recaptures and **zero** independent human adjudications. The separate prospective holdout will sample **new** event clusters starting only after its own official frame can be acquired and frozen. No live source-acquisition success is claimed for this release.

## Scientific and competition gates still open

- Real original HTTP recapture/reconciliation of the fixed 24 reconnaissance event IDs; no convenient ID substitutions.
- Prospective official holdout frame and *independent* reviewer adjudication for newly selected events, with a reproducible event-cluster-aware error report.
- Actual browser-pixel/physical-device and Arabic/RTL usability review.
- Public read-only hosted demo + <=3-minute video, GitHub source and owner-selected code license.
- Student/age/region/prize eligibility confirmation and **final** GenHacks Devpost submission; saved draft does not count as submitted.

The official closing time is December 26, 2026 at 5:00 PM EST (December 27 at midnight Cairo). Aim to submit early.

See `rivraq/docs/PHASE2_SOURCE_ADMISSION_AUDIT_V0.22.md` for the detailed defect analysis, source links, falsification tests, scientific interpretation and phase schedule. To check engineering QA, run this from the directory containing `rivraq/`:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

Dependency reuse is not a proof of a fully fresh npm/pip installation; Chromium and physical-phone checks are separate and not automatically implied by these tests.
