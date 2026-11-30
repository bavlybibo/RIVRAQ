# RIVRAQ v0.17 — Phase 2 Validation Toolkit / GenHacks 2026

Unzip the **entire** archive into a new folder. RIVRAQ is an independent
student research application, not affiliated with USGS or a hazard-warning tool.

## Launch in one click

- **Fast bilingual read-only judge preview (no pip install):** on Windows,
  double-click `START_JUDGE_DEMO.bat`; on macOS/Linux, run
  `sh START_JUDGE_DEMO.sh`.
- **Complete eight-page app:** double-click `START_RIVRAQ.bat` on Windows or
  `sh START_RIVRAQ.sh` on macOS/Linux. First run may need online Python
  dependency installation.
- Both select a free `127.0.0.1` port automatically. Python 3.10+ is needed.
  No Kiro, credits, API key or AWS account is required.

## Phase 2 scientific evaluation is prepared, NOT artificially claimed

No new real held-out source bytes or independent human review labels are
bundled. Existing development captures remain source-backed demonstration
data, **not** prospective benchmark success. We exclude all 86 development-
exposed event IDs, freeze selection from a future source frame, retain
exact raw fetches and failures, then create **prediction-blind** external
review files for real people to complete.

Start here: `rivraq/docs/PHASE2_REAL_DATASET_VALIDATION_V0.17.md`.

The toolkit provides the following commands after new source capture becomes
available: `python -m rivraq.phase2_holdout --help`, `fetch-frame`, `freeze`,
`acquire`, `audit`, `review-packets`, and finally `evaluate` **only after**
real reviewers independently finish their assignments.

From the outer folder, verify the supplied implementation with:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa
```

The fresh test requires Node/npm and an existing npm dependency cache. The
full app's first internet dependency install, physical phone/browser layout,
and genuine reviewer expertise/blinding still need independent checks.

For copyright/source attribution and limits, consult
`rivraq/RIGHTS_AND_ATTRIBUTION.md` and `rivraq/README.md`.
