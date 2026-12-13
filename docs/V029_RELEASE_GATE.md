# v0.29 observed release gates

13 December 2026 checkpoint, before the requested local geographic comparison
refinement. This is a local engineering result, not independent scientific or
human usability validation. Final delivery metadata identifies the exact ZIP.

| Observed gate | Result | Evidence in workspace parent `qa_work/v029/` |
|---|---|---|
| Complete Python | PASS — 248 tests | `final/run-20261213T181028Z-26336/REPORT.json` |
| Complete JS DOM | PASS — 10 file suites | Same strict report / `node_dom.log` |
| Real HTTP | PASS — all eight routes/core APIs/export replay | Same strict report |
| Chromium responsive | PASS — 128 route/width/language cases | Same report and actual PNGs |
| Automated accessibility | PASS — 32 axe scans, zero reported violations | Raw accessibility JSON and ARIA snapshots; incomplete checks retained |
| User journeys | PASS — four EN/AR 390/1440 journeys, four reflow equivalents, two no-WebGL/provider-failure cases | `interaction_screenshots/INTERACTIONS.json` |
| Map lifecycle | PASS — consent, keyboard point popup, pause/reconnect, disconnect, offline zoom | Strict map log; clearly synthetic empty style, no geography claimed |
| Three-browser regression | PASS — Chromium/Firefox/WebKit, 390/1440 EN/AR, 96 route visits, source/focus/stale-state | `final-cross-browser-20261213T181018Z/RESULTS.json` |
| Real provider maps | PASS — one visible online/offline connection per engine, EN/AR | Same cross-browser report and actual provider PNGs |
| Local CI script | PASS — current production matrix/journeys plus historical fixture regressions | `release-validation-20261213T181526Z/RELEASE_VALIDATION.json` |
| Extracted source | PASS — manifest, 248 Python, 10 JS, offline lockfile reinstall, loopback | Same release validation |
| Windows batch | PASS — first environment installation and offline reuse | Same release validation; browser auto-open suppressed for automation |
| Dependencies | PASS — runtime pins/pip check, 17 Python pins and npm graph have no known reported advisories | `python-advisories.json`, release validation npm audit |
| Scientific lock | PASS within available sources — independent 87/24 selection, aliases, receipts, blank 192-case packets, unchanged frozen bytes/engine | `INDEPENDENT_SCIENTIFIC_LOCK_V2.json`, `HOLDOUT_SUMMARY.json` |

FAIL: earlier failed probes remain recorded, including incomplete npm offline
cache, stale startup marker/legend and double keyboard popup activation. They
were corrected and retested; they are not rewritten as successful runs.

BLOCKED: original November 24-response archive and its full alternative-ID
inventory are unavailable here. No replacement fetch is represented as its
historical original. Publisher cryptographic attestation remains absent.

NOT TESTED: human reviewers/adjudicator, 90-second comprehension study,
professional Arabic and human screen-reader review, physical Android/iOS,
actual browser-UI zoom (viewport equivalents only), non-Windows first install,
long memory soak, hosted CI and OS default-browser window opening.

Environment: Windows, Python 3.14.4, Node 24.15.0, Playwright 1.64.1,
Chromium 156.0.8078.4, Firefox 157.0, WebKit 27.2. Desktop WebKit is not a
physical iPhone. Local timings/resource bytes are observations, not a device
performance benchmark. Known-advisory checks are not a security certification;
vendored map renderer licenses/source inventory are retained separately.

Reproduce from the directory containing `rivraq/` with an actual interpreter:

```sh
python -m pip install -r rivraq/requirements.txt -r rivraq/requirements-qa.txt
cd rivraq
npm ci --ignore-scripts
cd ..
python -m playwright install chromium firefox webkit
python -m rivraq.tools.codex_qa --visual --require-visual
python -m rivraq.tools.ci_browser_gate
python -m rivraq.tools.fresh_environment_qa
```

Do not rerun cohort acquisition into the frozen private directory. Source and
review status: `V029_DECEMBER_COLLECTION.md`. No publication, deployment,
reviewer contact or competition submission was performed.
