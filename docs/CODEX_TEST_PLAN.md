# RIVRAQ — Codex QA plan and evidence ledger

**Use after opening the `rivraq/` repo.** The QA driver operates from the
repo checkout or its parent, writes reports **outside** the tracked `rivraq/`
source folder and uses an OS-selected local port; no USGS network is needed
for the default gate.

## Commands

Install `requirements.txt` and `requirements-qa.txt` in the selected Python
environment, then `npm ci --ignore-scripts` inside `rivraq/`. QA requirements
include the TestClient dependency; runtime constraints record the tested
Windows/Python resolution. Use `python -m playwright install chromium` if the
matching executable is absent. A Windows Store Python alias is not proof an
interpreter can execute; select the actual installed environment.

```bash
# From the directory containing rivraq/:
python -m rivraq.tools.codex_qa

# Hard release gate: requires a real Playwright-compatible Chromium.
python -m rivraq.tools.codex_qa --visual --require-visual

# With consent to request visible provider tiles in three engines
python -m rivraq.tests.release_browser_qa

# Custom artifact directory and explicit browser executable when needed:
RIVRAQ_BROWSER_EXECUTABLE=/absolute/path/to/chromium \
  python -m rivraq.tools.codex_qa --visual --require-visual \
  --out /absolute/path/to/RIVRAQ_CODEX_QA

# Or while your terminal is INSIDE rivraq/:
python -m tools.codex_qa --visual --require-visual
```

Outputs: `RIVRAQ_CODEX_QA/LATEST_REPORT.json`, uniquely named
`RIVRAQ_CODEX_QA/run-*/REPORT.json`, individual command logs and
`run-*/viewport_screenshots/*.png` + `*.json` **only when an actual browser
is available**. Do not package QA images/temporary data with the
public app. The command exits `0` only when all **required** steps pass,
`1` for actual failures, and `2` when a required browser test is blocked.

## Automated coverage

v0.29 production gate: 252 Python tests, 10 Node file suites, real HTTP,
128 Chromium layouts and 32 axe scans; exact executed results and release
hashes are recorded in `V029_RELEASE_GATE.md` and the delivery metadata.
The automated accessibility scope is WCAG A/AA rule checks, not certification.

| Gate | Tool | What a PASS means | What it does *not* mean |
| --- | --- | --- | --- |
| Python science/security/API | unittest discovery | Current local examples and scientific guardrails execute | Independent scientific truth or future holdout accuracy |
| JS DOM | `npm test` | UI contract/interaction tests on jsdom | Real fonts, pixels, GPU or a physical phone |
| Local HTTP integration | `tests.smoke_browser` | Actual app process, eight deep URLs, core data and signed replay | Online hosting or visual layout |
| Real routed browser | `tests.visual_responsive_qa` | Screenshots/geometry across English/Arabic routes, relevant mobile/desktop widths, focus and basic evidence fixtures | Android/iOS physical device behavior or human usability |
| Map request lifecycle | `tests.map_network_qa` | Explicit consent plus visible map required; leave/suspend/offline transitions work | Third-party tile reachability, public provider SLA, map factual completeness |
| Interactive Chromium | `tests.interaction_qa` | Four EN/AR mobile/desktop keyboard/export/verify/import/error/reduced-motion journeys and two no-WebGL fallback cases | Genuine USGS acquisition, physical-device or screen-reader certification |
| Source archive replay | `tools.phase2_source_quality` (separate archive) | Fixed-source archive receipts, manifests, field/version counts verified | Upstream USGS signed authorship or claim accuracy |
| Relocated release ZIP | `tools.fresh_environment_qa` | ZIP manifest, extracted app/demo and subprocess smoke pass | Genuine fresh online dependency installation unless explicitly exercised |

When Chromium is absent, the QA driver records visual and map stages as
`BLOCKED` and `--require-visual` exits `2`. Do not quietly treat that as a
successful release. The bare baseline command may exit `0` with optional
visual tests `NOT_RUN`; inspect `REPORT.json` before any readiness claim.

The interaction stage writes `interaction_screenshots/` and `INTERACTIONS.json`
beside the route artifacts. Uploads and failed-network responses there are
explicitly synthetic. The map lifecycle stage uses a clearly synthetic empty
vector style to test actual rendered online/offline exclusivity; it does not
claim geographic provider availability. An optional, separate invocation
`python -m rivraq.tests.interaction_qa <loopback-URL> --online-map` permits one
normal viewport against the disclosed providers and records its HTTP results.
Run it only on a test instance with isolated `RIVRAQ_DATA_DIR`.

`tools.ci_browser_gate` also captures six widths of the read-only judge preview
in both languages. Executing that script locally does not count as a hosted
GitHub Actions run. `RIVRAQ_NO_BROWSER=1` suppresses launcher auto-opening for
subprocess smoke tests; it never replaces Chromium in a browser gate.

## Browser and accessibility checklist

- Viewports: 320, 360, 390, 430, 768, 1024, 1440, 1920 CSS px on all eight
  routes in both languages: 128 cases. Full-page captures at 390/1440; the
  remaining widths capture the 900 px viewport.
- Read every screenshot, not only the aggregate count: headline/title
  wrapping, card density, actionable labels, footer/sticky navigation, map
  controls and attribution, long source hashes and IDs. The primary production
  flow has no globe; old globe assets are retained compatibility material.
- Hold the initial source request and fail it: no old marker/legend, claim or
  enabled export may remain. Inspect retry placement beside the result.
- Keyboard only: visible focus, navigation order, route-change focus, modal
  and responsive drawer escape behavior. Confirm semantic labels with a
  screen reader manually where available.
- Motion: enable `prefers-reduced-motion: reduce`; no incessant background
  shifts or flashing; critical facts remain legible without animation.
- Data views: actual saved source vs labelled synthetic demo, evidence
  `SUPPORTED` vs `WITHHELD`, deleted/method-incompatible/missing records,
  original source link and exported verification path.
- Map: default offline basemap is not disguised as online tiles; online map
  requires clear user activation and discloses external tile requests. Test
  provider failure and return to offline mode.
- Contrast and touch: numerical token audits are not a substitute for
  rendered-color/gradient inspection; ensure mobile controls are reachable.
- Final physical-device check: Android Chrome + iOS Safari, portrait and
  landscape, Arabic and English, one-click Windows launch and reduced motion.
  These remain `PENDING` until humans actually perform them.

## Defect severity and stop-ship rules

| Priority | Example | Decision |
| --- | --- | --- |
| **P0** | Invented/overstated scientific claim, source mismatch, invalid archive integrity result, private key shipped, broken main journey | Stop release immediately |
| **P1** | Mobile overflow hiding actions, Arabic RTL/focus failure, map activation crash, ambiguous data provenance | Fix and rerun browser gate before submission |
| P2 | Nonessential animation, spacing imbalance, nonblocking microcopy, small visual polish | Fix only after P0/P1 and QA coverage |

Each defect gets route, locale, viewport, exact repro, expected/actual,
screenshot or log, scientific implication where relevant, patch and retest.
Avoid visual tweaks not supported by evidence of a problem.

## Release and GenHacks criteria

The production release exposes the actual application launcher,
source/attribution inventory, source-led project story, reproducible science
and credible labels. GenHacks public deliverables and human eligibility are
tracked in `GENHACKS_SUBMISSION_CHECKLIST.md`; **they are not automatically
validated or submitted by this driver**. The user decides on the code license
and authorizes any public repository, video and final Devpost submission.

Historical read-only preview source/data remain regression fixtures; v0.29
does not export a second top-level demo launcher or a separate new product.
