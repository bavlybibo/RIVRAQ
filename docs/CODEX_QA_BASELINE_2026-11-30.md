# RIVRAQ v0.27 — Initial Codex readiness QA

**Date:** 30 November 2026 (UTC). **Test environment:** Linux executor with
Python 3 and Node dependencies already present, Playwright Python module
importable, and a `/usr/bin/chromium` wrapper whose Chromium engine is
**missing**. This is an engineering test report, not a scientific validation
paper or a phone-device certification.

## Observed results

| Gate | Actual result | Evidence and limits |
| --- | --- | --- |
| Python science/security/HTTP contracts | **PASS — 219 tests** | unittest discovery; includes two new QA-status negative checks |
| JavaScript DOM suites | **PASS — 10 suites** | Node/jsdom; not actual CSS layout or rendered pixels |
| Local live HTTP smoke | **PASS** | App started on an OS-selected loopback port; eight routes and data/Passport/verification contract checks passed |
| Relocated ZIP replay | **PASS** | Manifest member digests, executable full app, static demo and Python parser isolated-venv smoke; JS test packages reused rather than installed fresh |
| Real Chromium responsive screenshots | **BLOCKED — exit 2** | Browser binary cannot start, so no screenshots/viewport geometry were produced by this run |
| Real Chromium map lifecycle | **BLOCKED — exit 2** | Same browser absence; no third-party tile availability tested |
| Real Android / iOS devices | **NOT TESTED** | Must run outside this environment |
| External human judgment / prospective December holdout | **NOT TESTED** | Neither real independent review nor a new prospective dataset exists yet |

The strict command `python -m rivraq.tools.codex_qa --visual --require-visual`
**returned exit code 2** even after successful Python, DOM
and live HTTP tests. That is intentional fail-closed behavior: a blocked
browser may never be recorded as a clean visual-release pass. The optional
engineering-only command returns a distinct `PASS_ENGINEERING_ONLY` status.

## How to close the visual gate

1. On the user's Codex machine, install an actual Playwright-compatible
   Chromium engine and its operating system dependencies. Do not treat the
   presence of a `chromium` command name as proof it launches.
2. Run the strict command in `CODEX_TEST_PLAN.md` and inspect all actual PNG
   images, geometry JSON files and command logs, route by route.
3. Fix reproducible P0/P1 failures and rerun the same gate; do not hide a
   failing viewport or remove a scientific warning to improve screenshot
   appearance.
4. Follow with actual Android Chrome and iOS Safari checks before describing
   the interface as physically device-tested.

## Scientific boundary unchanged

This Codex handoff adds **no new scientific data**. The fixed November 24
source-response archive remains descriptive and separate from the three
public judge examples and the future December 5–10 prospective holdout.
There are still **zero real external blind adjudications** and no independent
Claim Engine accuracy estimate. See `PHASE2_QUALITY_AND_EVALUATION_V0.26.md`
for the reproducible source-quality calculation and its denominators.
