# RIVRAQ v0.25 — Audited Source Reconciliation

## Open the project in one click

Extract the complete ZIP first. On Windows, double-click
`START_JUDGE_DEMO.bat` for the source-derived, bilingual 3-step demonstration
or `START_RIVRAQ.bat` for the complete local eight-section app. On Linux/macOS,
run `sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh` from the extracted folder.

Python **3.10+** is required. The local app selects an available
`127.0.0.1` port automatically. Dependencies for the complete app may require
internet on first launch. No Kiro, AI model, AWS credits or cloud account are
needed. Keep the launcher terminal open while testing.

## What is scientifically new in v0.25?

The previously fixed **24-event November reconnaissance sample** was retrieved
through direct official USGS HTTPS requests. All **24 exact original response
bodies** and locally observed HTTP receipt records were saved separately and
checked against the earlier browser-extracted texts. **24/24** have identical
decoded JSON content but **0/24** identical raw bytes; all **436** nested
product versions agree by source/type/code/update-time identity and JSON
payload. This validates the representation of *that sample*, not engine
prediction accuracy or publisher signing.

The separately supplied file
`RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip`
holds the archived source materials, individual SHA-256 receipts and the
reconciliation. It is **not bundled with the one-click app** to avoid
confusing November source reconnaissance with the new December holdout.

The updated **Research** panel reports the November 24/24 reconciliation,
while the main demo still uses three earlier frozen, locally hashed event
records. No external human review or independent Claim Engine accuracy
evaluation has been completed. The Dec 5–10 prospective frame, blind human
reviewers and independent adjudicator remain pending.

## Reproduce the checks

From the folder containing `rivraq/`:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tests.smoke_browser
```

With Node 20+ and its already installed test dependencies, `cd rivraq && npm
test` runs the DOM contracts. Tests use named synthetic fixtures where external
reviewer labels or future source frames are unavailable; do not present them
as real scientific outcomes.

Methodology: `rivraq/docs/PHASE2_DIRECT_RECAPTURE_V0.25.md` and
`rivraq/docs/GENHACKS_SUBMISSION_CHECKLIST.md`.

Actual rendered/mobile-browser QA, public source code hosting, a hosted demo,
owner-specific eligibility confirmation, project license, three-minute video
and final Devpost submission remain **open**. The deadline is December 26,
2026 at 5:00 PM US Eastern (December 27 at 00:00 Cairo).
