# RIVRAQ v0.24 — Source-Only Blind Reviewer Workbook

## One-click application

Unzip the whole release into a new folder. Windows: double-click
`START_JUDGE_DEMO.bat` for an immediate bilingual, read-only walkthrough, or
`START_RIVRAQ.bat` for the full eight-page app. Linux/macOS:
`sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh` from the extracted folder.

Python **3.10+** is needed. The first full-app run may install pinned
dependencies using your internet connection. A free local `127.0.0.1` port
is reserved automatically. No AI model, Kiro credit, AWS account or cloud
sign-in is required. Keep the terminal running while using the application.

## What v0.24 changes and why

The critical next GenHacks scientific task is an independent study of
source-backed evidence claims. Previously reviewers only received CSV rows
and technical JSON pointers, a difficult and error-prone manual workflow.
The separate **source-only reviewer workbook** now provides a readable,
offline, no-JavaScript, responsive table with the original preserved product
properties in earlier/selected columns and explicit product status,
version pointers, hashes and question IDs. It **does not** show the Claim
Engine's predictions or submit fabricated review labels.

This workbook is **not** populated when opening the public one-click app;
it is generated only for an actual frozen private study folder, after the
selected official event source bodies have been captured:

```sh
python -m rivraq.phase2_holdout --root .rivraq-private/phase2 review-packets
```

It creates `review/reviewer-workbook.html`, a SHA-256 self-consistency file,
blank `reviewer-a.csv`, `reviewer-b.csv`, `adjudication.csv`, and a source-only
case inventory. The workbook must stay beside the private `captures/`
directory for the raw GeoJSON links to work.

The **study inputs do not yet exist as completed external evidence**:

- **0/24** original HTTP direct recaptures of the fixed separate reconnaissance sample.
- **0** independently reviewed/adjudicated held-out events.
- The *future* prospective Dec 5–10 source frame is a separate sample; its
  event IDs must never be replaced for convenience if a capture fails.

## Quality gates and provenance

The offline workbook contains no executable JS or external asset calls,
escapes untrusted source text to prevent HTML injection, and is independently
reconstructed/checked before scored human labels can be accepted. A
user-supplied unverified frame is prominently labelled **PRACTICE ONLY**
and can never be scored as an official-source held-out benchmark.

Run from the folder **containing** `rivraq/`:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tests.smoke_browser
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

The reuse flag does *not* prove a full new JavaScript install; actual
Chromium screenshots, physical mobile inspection, external expert review
and source-origin attestation remain separate, uncompleted gates.

Documentation: `rivraq/docs/PHASE2_BLIND_WORKBOOK_V0.24.md`, the existing
`rivraq/docs/PHASE2_REVIEWER_GUIDE_V0.17.md`, and the GenHacks checklist.

Submission closes Dec 26, 2026 at 5pm US Eastern time, which is **Dec 27,
00:00 Cairo**. The owner still must choose a license, confirm eligibility,
publish a code repository and a public demo, upload the <=3-minute video,
and **submit** the Devpost draft; none of these steps is automated here.
