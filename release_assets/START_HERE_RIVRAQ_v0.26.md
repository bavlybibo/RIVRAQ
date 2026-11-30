# RIVRAQ v0.26 — Source Quality & Honest Evaluation Gate

## Open the app

Extract the ZIP into a folder. On Windows, double-click
`START_JUDGE_DEMO.bat` for the bilingual three-step read-only demo or
`START_RIVRAQ.bat` for the full local app. On Linux/macOS, run
`sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh` from the extracted folder.
The launchers select an available local `127.0.0.1` port automatically.
Python 3.10+ is needed; the full app may need an internet-connected initial
dependency installation. No Kiro credits, AWS, external sign-in or model API
are required.

## Real science boundary in this release

The fixed November 24-event USGS source archive was independently re-profiled:
24 complete local original-HTTP receipts, 17 events with included revisions,
12 with included `origin` revisions, 436 nested product versions (not 436
earthquakes), 7 deleted versions and one origin-magnitude change rejected for
changed measurement method. The three curated judge-demo sources are unchanged.

The evaluator now separates the **three source-change evidence questions**
from the **local-hash self-consistency control** and **four conservative
WITHHELD-by-design scientific scope guardrails**. This avoids reporting
agreement on predetermined refusals as a measure of scientific prediction
accuracy. External human labels, future prospective data and a real accuracy
estimate are **not** present.

The separately supplied
`RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip`
contains original bytes and local receipts; it is not embedded in this UI
release. `RIVRAQ_PHASE2_24_SOURCE_QUALITY_V0.26.json` gives its replayed
quality profile. Validate with:

```sh
python -m rivraq.tools.phase2_source_quality \
  --archive RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tests.smoke_browser
```

Source methods: `rivraq/docs/PHASE2_QUALITY_AND_EVALUATION_V0.26.md`.
Student eligibility, independent human reviewers, prospective sample after
Dec 10, actual phone/browser layout QA, public code/demo, project license,
three-minute video and final GenHacks submission remain open gates.
