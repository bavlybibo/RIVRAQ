# v0.29 observed release gates

13 December 2026 release lock. The exact archive SHA-256, Git commit,
post-extraction checks and commands are recorded alongside the application
in FINAL_GATE.json. Scientific and human review remain separate.

| Observed gate | Result | Evidence in workspace parent `qa_work/v029/` |
|---|---|---|
| Complete Python | PASS — 252 tests | `final/run-20261213T215532Z-1928/REPORT.json` |
| Complete JS DOM | PASS — 10 file suites | Same strict report / `node_dom.log` |
| Real HTTP | PASS — all eight routes/core APIs/export replay | Same strict report |
| Chromium responsive | PASS — 128 route/width/language cases | Same report and actual PNGs |
| Automated accessibility | PASS — 32 axe scans, zero reported violations | Raw accessibility JSON and ARIA snapshots; incomplete checks retained |
| User journeys | PASS — four EN/AR 390/1440 journeys, four reflow equivalents, two no-WebGL/provider-failure cases | `interaction_screenshots/INTERACTIONS.json` |
| Map lifecycle | PASS — consent, keyboard point popup, pause/reconnect, disconnect, offline zoom | Strict map log; clearly synthetic empty style, no geography claimed |
| Three-browser regression | PASS — Chromium/Firefox/WebKit, 390/1440 EN/AR, 96 route visits, source/focus/stale-state | Parent `RIVRAQ_CODEX_QA/final-cross-browser-20261213T215540Z/RESULTS.json` |
| Real provider maps | PASS — 12 inspected captures across six connections with offline return | Vector in Chromium/Firefox, raster on Windows WebKit. See V029_MAP_RELEASE.md |
| Local CI, extraction, installation, offline reuse | See the separate FINAL_GATE.json for the exact archive and launch records | Browser auto-open suppressed during Windows automation |
| Dependencies | 17 runtime pins, 23 including QA, both vendored versions and npm graph | See DEPENDENCY_AUDIT.json and V029_VENDOR_SECURITY.md |
| Scientific lock | PASS within available sources — independent 87/24 selection, aliases, receipts, blank 192-case packets, unchanged frozen bytes/engine | `INDEPENDENT_SCIENTIFIC_LOCK_V2.json`, `HOLDOUT_SUMMARY.json` |

The Windows WebKit vector path failed visual inspection even with loaded
tiles. The shipped raster fallback passed, including the mobile scale and
attribution collision check. The vulnerable MapLibre 5.21.1 was replaced with
5.24.1 and the attribution regression passed. The initial mobile task-fold
failure was fixed and retested. Earlier failed probes include incomplete npm offline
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
python -m rivraq.tests.release_browser_qa
python -m rivraq.tools.ci_browser_gate
python -m rivraq.tools.fresh_environment_qa
python -m rivraq.tools.release
```

The three-engine module requests only normal provider viewports. The strict
Chromium gate uses synthetic services and requires no live basemap. Use the
release builder on the unchanged source tree. The app ZIP is deterministic
with the tested Python and compression environment. Screenshots, audit
reports and the archive digest are separate delivery files.

Do not rerun cohort acquisition into the frozen private directory. Source and
review status: `V029_DECEMBER_COLLECTION.md`. No publication, deployment,
reviewer contact or competition submission was performed.
