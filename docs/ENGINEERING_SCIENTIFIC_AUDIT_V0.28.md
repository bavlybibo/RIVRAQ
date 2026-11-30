# RIVRAQ v0.28 engineering and scientific-contract audit

**30 November 2026 — local Windows audit.** This is software verification and
source-bound scientific review, not independent geophysical validation,
publisher authentication, a human usability study or competition certification.

The supplied v0.27 inventory contained 203 files; all matched its manifest
before changes. No Git directory was supplied. Local commit `30c753b` records
that supplied source baseline; it does not prove an earlier development date.
The audit used both repository skills and preserved frozen data/result bytes.
No repository was published, no service deployed, no research source recaptured
and no competition entry submitted.

## Engineering gate and evidence

The first run failed on missing runtime dependencies and Windows bare-`npm`
resolution. With isolated pinned dependencies, real HTTP, Node and Chromium
ran. The first pixel matrix reported zero overflow while screenshots revealed
overlap; an online provider screenshot then exposed a second-projection
overlay. A passing geometry counter alone was insufficient.

Retained checkpoints under `RIVRAQ_CODEX_QA/`:

| Run | Observed result |
| --- | --- |
| `run-20261130T110636Z-18120` | FAIL: missing FastAPI, bare npm executable failure; browser blocked by server startup |
| `run-20261130T110844Z-15120` | FAIL: 1 Python demo replay failure; 10 JS suites, HTTP, 56 layout cases and map lifecycle passed |
| `run-20261130T112131Z-2512` | FAIL: new mobile layout briefly lost its globe width; corrected before release |
| `run-20261130T114000Z-17468` | PASS: 233 Python tests, 10 JS suites, live HTTP, 56 layouts, map lifecycle and 6 interactive/fallback cases |

Final release results are recorded below after the final gate. Browser
artifacts remain outside the app source and are not shipped inside the app ZIP.

## Prioritized confirmed defects and corrections

Acceptance criteria below apply to the concrete failure, not to every possible
security input or scientific dataset. All adversarial data is visibly
synthetic; no failure fixture is a new USGS observation or human review.

| ID / severity | Root cause and effect | Minimal correction / objective acceptance | Regression evidence |
| --- | --- | --- | --- |
| D01 **P0** | `SVGElement.hidden` was an expando in Chromium; the coarse offline projection remained over the zoomed online basemap | Toggle the actual hidden attribute; rendered offline SVG must be `display:none` online and visible after disconnect | `map_network_qa.py`, `test_raster_dom.cjs`, real provider before/after screenshots |
| D02 **P0** | 90-character display truncation turned an invalid coordinate string with a valid numeric prefix into a qualifying estimate | Mark truncated fields and withhold numeric/coordinate inference from them; original raw text stays retained | `test_display_truncation_cannot_turn_invalid_source_text_into_measurement`; demonstrated failure before fix |
| D03 **P0** | Protocol ID alone admitted arbitrary historical windows/seeds/targets to prospective scoring | V2 fixes December window, seed and up-to-24 target; reject before reading labels/captures for scoring | `test_prospective_protocol.py`, synthetic complete reviewer pipeline |
| D04 **P0** | Live event fetch accepted a different returned event ID and persisted it as the requested capture | Compare parsed event identity before storage; mismatched response returns 502 and stores zero rows | `test_official_fetch_rejects_wrong_event_before_persisting` |
| D05 **P1** | Compare displayed a raw magnitude delta across `mb`/`mww`; copied reference also counted a method-only change as a measurement | Keep legacy signed payloads intact; qualify displayed endpoints by explicit matching methods; use modern source-estimate gate in references | `test_claim_dom.cjs`; real browser synthetic `mb`→`mww` upload shows Withheld |
| D06 **P1** | Extraction mtime became the displayed acquisition clock, changing provenance on relocation | Use preserved original local-clock registry; label it as local, uncertified provenance | stable-clock API regression and relocated release tests |
| D07 **P1** | Some bundled-source UI endpoints parsed files without enforcing their frozen digests | Reuse pinned-byte loader; mismatched body returns unavailable, never a newly fingerprinted trusted fixture | tampered-body test seam in `test_audit_regressions.py`; no fixture bytes edited |
| D08 **P1** | Signed but malformed names/schema/header structures escaped as HTTP 500; malformed Origin could also raise | Validate structural types before set/dictionary operations and replay; malformed packages return 422, malformed Origin 403 | signed adversarial capsule/passport cases and `test_local_security.py` |
| D09 **P1** | Capture JSON was unbounded before parsing; response Content-Type unchecked; whole-event stored headers dropped observed status/method | Bound capture requests to 4096 bytes; reject non-JSON Content-Type before read; retain recorded status/method | bounded-input / bad-content-type tests, existing acquisition and history tests |
| D10 **P1** | Absolutely positioned globe caption collided with mobile description and primary action in EN/AR | Mobile content/caption/globe/card use normal flow; no caption/text/action intersections, visible globe ≥180 CSS px | additional rendered overlap assertion in all Overview matrix cases |
| D11 **P1** | Workflow selection retained old Overview conclusions/export state; a failed initial source left an endless loading message | Clear active source/export state for every selection; show bilingual loading, unavailable and pending states | DOM checks and actual delayed initial request → 503, unavailable/import journeys and screenshots |
| D12 **P1** | Keyboard focused an invisible file input without a visible control indicator | Visible file target receives a focus-within outline | actual Tab traversal and EN/AR focus screenshots |
| D13 **P1** | Demo generation silently selected WGS84 vs sphere from installed dependencies; unit test rewrote the shipped result | Explicitly preserve historical spherical demo model; build test output only in temporary folders | generated bytes equal original artifact with/without GeographicLib; legacy v1–v3 canonical hashes unchanged |
| D14 **P1** | Windows QA could not resolve bare npm; relocation counter depended on Unicode spec-reporter output | Resolve npm with `shutil.which`; explicitly request TAP and check its executed-test count | mocked Windows executable contract, real Windows gate and relocation |
| D15 **P1** | QA omitted HTTP test-client install; runtime reuse checked imports only and transitives were not fixed | Include HTTPX QA dependency; record tested runtime constraints; one-click reuse checks exact installed versions | runtime mismatch/missing tests, clean isolated install and release startup checks |
| D16 **P2** | Map zoom/style fade ignored reduced motion; some mixed-direction locations read in reversed word order | Honor reduced motion in zoom/fade; isolate reported English locations and IDs | real reduced-motion render stability, bilingual screenshots and existing map DOM tests |
| D17 **P2** | Important Lab and History scope paragraphs remained English in Arabic | Translate the source/sample and separate-case caveats | bilingual DOM assertions and route screenshots; professional translation review still pending |
| D18 **P1** | Later Overview CSS overrode RTL positioning: the source-summary card covered the Arabic description/action | Mirror desktop/tablet card, globe and shading with matching specificity; card must not intersect hero text/actions | rendered overlap checks at all eight widths in EN/AR; full-page screenshot inspection |

## Architecture and maintainability

The actual entry UI is `static/dashboard.html`, served at eight explicit
FastAPI routes. `page_router.js` moves existing panels and preserves source
selection; the history case is deliberately separate from the Explore event.
Domain modules separate event captures, product histories, claims, capsules,
research selection and external labels. SQLite stores actual user captures;
the default app needs no cloud, AI account or paid model.

The architecture is suitable for a bounded local workbench. Remaining P2 debt:
many historical CSS layers overlap, translation uses a mix of keys/literal
matching/dynamic renderers, two official HTTP acquisition helpers need parallel
maintenance, and legacy `static/index.html`/`app.js` remain outside the main
route. Consolidating those deserves dedicated behavioral coverage, not a
competition-time rewrite. Historical signed schemas remain compatibility
contracts; the current UI explicitly requests Passport v4.

## Scientific claim ledger

| Statement | Exact evidence / unit | Method and uncertainty | Falsification / status |
| --- | --- | --- | --- |
| The five shipped scientific source bodies match their retained hashes | `evidence_corpus.py:FROZEN_SHA256`, `data/README.md`; five source bodies | Exact SHA-256 equality; original HTTP headers absent | mutate body in a test seam → unavailable; **OBSERVED locally**, not publisher-authenticated |
| Three selected event bodies contain 71 product versions in 33 chains, 15 revised chains | `corpus_inventory()`, original ComCat files; event/body/chain/version units distinct | Reparse raw products by source/type/code; no complete old event reconstruction | pointer/identity/count replays; **OBSERVED** curated descriptive data |
| The archived week feed contains 86 unique event rows; horizontal/depth error absent in 86/86 summaries | `data_quality.py`, pinned week-feed body | Missingness applies to this feed only; no global completeness inference | raw-field and row tests; **OBSERVED** |
| Different stored bytes need not mean different scientific estimates | raw SHA vs normalized tracked fields in `scientific_core_v2.py`; per adjacent capture | Semantic hash covers declared tracked fields only, not all scientific meaning | reformat-only and A→B→A regressions; **OBSERVED software behavior** |
| A changed origin estimate requires two nondeleted present, parseable comparable fields | `comcat_revisions.py`, Passport v4 | Same reported magnitude method; missing/deleted/truncated/invalid values do not become zero or measured change | method mismatch, null, status, coordinate bounds and truncation tests; **OBSERVED contract**, not external accuracy |
| Source-point separation is geometric only | WGS84 `geographic_distance`, labelled sphere fallback | Neither covariance nor relocation-significance model is supplied | significance claim always withheld; **SUPPORTED only as descriptive geometry** |
| Local capsule integrity and signer trust are separate | `capsule.py`, `claim_passport.py`, separately pinned public key | Ed25519 over exact app-canonical manifest; not RFC8785 or USGS signing | altered raw bytes/claims, untrusted anchor, duplicate/oversized/corrupt ZIPs; **OBSERVED locally** |
| November 24-event quality snapshot reports 436 nested versions, 17/24 with revisions, 12/24 origin comparisons | unchanged `data/phase2_24_source_quality_v0.26.json` and v0.26 methods | Derived historical report; original separate archive was not available in this workspace | **BLOCKED for fresh 24-body replay**, not newly authenticated evidence |
| Prospective source-change error/agreement can be evaluated after real review | `phase2_holdout.py`, `human_validation.py`, V2 protocol | Family and event denominators separate; undefined fractions/kappa null; no IID interval from nested rows | strict admission, reviewer identity/protocol/workbook/source replays; **SYNTHETIC pipeline only / real study PENDING** |
| USGS authored or digitally attested an exported package | No independent publisher signature retained | Local HTTPS context/hash/signature cannot establish that fact | **WITHHELD** |
| Significant earthquake relocation, hazard, prediction, linked-grid analysis or independent Claim Engine accuracy | No qualifying covariance model, study, grid bytes or human labels | These conclusions exceed available evidence | **WITHHELD / PENDING**, never substituted with synthetic results |

The conventional `10^(1.5 ΔM)` comparison remains explicitly approximate and
limited to matching recognized moment-magnitude estimators; it is not measured
radiated energy, shaking intensity or a physical change to an already occurred
earthquake. The static demo explicitly retains spherical separations of 5.8924
and 8.8795 km where applicable; this installed WGS84 runtime gives 5.9109 and
8.8400 km. Both describe model-dependent point geometry, not accuracy.

The frozen 16-case/128-decision reference is developer curated and uses the
legacy compatibility evaluator. Its zero mismatches must not be presented as
external v4 accuracy. The November retrospective, three judge examples and
future December cohort remain distinct. See the V2 amendment for the corrected
prospective window and admission boundary.

Primary documentation checked during this audit:

- [USGS event API](https://earthquake.usgs.gov/fdsnws/event/1/wsdl): superseded products include deleted products; the two include flags are mutually exclusive.
- [USGS magnitude methods](https://www.usgs.gov/faqs/why-do-usgs-earthquake-magnitudes-differ-those-published-other-agencies): different estimators and data can yield different estimates.
- [USGS magnitude, energy and intensity](https://www.usgs.gov/programs/earthquake-hazards/earthquake-magnitude-energy-release-and-shaking-intensity): distinguish those physical quantities and approximate conversions.
- [Karney's geodesic algorithms](https://arxiv.org/abs/1109.4448) and [GeographicLib](https://geographiclib.sourceforge.io/): inverse ellipsoidal geometry, not a seismic uncertainty model.
- [Cohen (1960)](https://journals.sagepub.com/doi/10.1177/001316446002000104): nominal agreement; no claim that kappa proves reviewer independence.

## Actual screenshot and interaction findings

All eight routes were exercised in both languages at
320/360/390/430/768/1024/1440/1920 CSS-pixel widths. The final 128 PNGs and
geometry files are actual Chromium output. Earlier checkpoints used 56 cases. Widths
390/1440 include full pages. Other widths capture a 900-pixel viewport.

- **Overview:** readable hierarchy and visible primary action; mobile caption
  overlap fixed using content flow; the Arabic desktop/tablet summary card,
  globe and shading are mirrored so the summary cannot cover the main action.
  Delayed and failed initial source requests now show explicit bilingual states.
  The actual WebGL globe and forced
  no-WebGL orthographic fallback both display genuine bundled coastlines.
- **Explore:** online vector and offline outline no longer coexist. Actual
  provider tests returned OpenFreeMap or VersaTiles styles/tiles for a normal
  visible viewport. Provider availability is a dated observation, not an SLA.
  Coordinates stay LTR in Arabic. Offline zoom/reset and deferred networking
  execute. Natural Earth is generalized context, not roads/terrain/hazard.
- **Compare:** one-view empty state stays explicit. The labelled synthetic
  `mb`→`mww` input shows both values while withholding magnitude/depth deltas
  when comparability/values are absent. It is not upstream evidence.
- **History:** source cases, version ordering, field/method caveats and
  original-byte links remain visible. Selecting a case does not replace the
  separate Explore record; its Arabic scope caveat is now translated.
- **Passport:** eight verdicts retain source pointers, missing prerequisites,
  claim dependencies and clearly hypothetical evidence removal. Signed export
  is re-uploaded and recomputed in the actual browser. Long pages remain a
  P2 information-density concern; they do not clip the export path.
- **Lab:** 86-row sample denominators and missing uncertainty remain explicit;
  Arabic introductory/sample-validity caveats now translate. No confidence
  score or worldwide completeness result is manufactured.
- **Verify:** successful local replay, corrupt ZIP rejection and synthetic
  tamper rejection are exercised. Keyboard Tab gives the file target a visible
  gold outline in EN/AR; native OS file-dialog usability is not certified.
- **Research:** distinct response/version/row/review units and zero external
  adjudications remain visible. Some advanced diagnostics/prose are still
  English; a professional Arabic terminology review remains P2 work.

Reduced-motion cases in actual Chromium showed no continuing WebGL draws
over the measured 300 ms settled interval and no running infinite CSS
animations. Initial local resource transfer was approximately 2.21 MB in
the four inspected home cases. Chromium reported a coarse 10 MB JS-heap
bucket; that is not process RSS or a memory-leak/phone benchmark. History's
deep-link test confirms it skips the unrelated 1.6 MB geography. A memory
soak, physical mobile GPU study and assistive-technology/user study are
**NOT TESTED**. Opaque token contrast tests are separate from rendered visual
inspection and do not establish full WCAG conformance.

## Remaining research and competition requirements

| Status / priority | Required action / owner |
| --- | --- |
| **BLOCKED / P1** | Provide the separate original 24-response archive to replay the November descriptive result; research owner. No silent refetch/replacement was performed. |
| **PENDING / P1** | After December 11 00:00 UTC, explicitly authorize new frame/captures under V2, externally document protocol/code, recruit genuine blinded reviewers/adjudicator, retain labels and report actual family/event denominators. |
| **NOT TESTED / P1** | Physical Android Chrome/iOS Safari, target-device orientation and screen-reader/user comprehension; humans with those devices. |
| **NOT TESTED / P1** | Hosted CI run and inspected remote artifacts; local execution of its script is separate. |
| **PENDING / P1** | Owner chooses the original-code license, confirms eligibility/chronology and approves any public code/video/demo/submission actions. |
| **PENDING / P2** | Cross-platform first install, wheel-hash/offline installation supply chain, memory soak, professional Arabic review and CSS consolidation. |

[Current official rules](https://genhacks-open.devpost.com/rules) and
[submission requirements](https://genhacks-open.devpost.com/) were rechecked:
student age 13+, work after the hackathon begins, tool/AI disclosure, a code
link, up-to-three-minute embedded YouTube/Vimeo demonstration, project page,
track and team entries are required. Deadline: **26 December 2026 17:00 EST /
27 December 00:00 Cairo**. The four stated judging dimensions each carry 25%.
A hosted app is useful presentation work; the retrieved requirements specify
a code link and working video, not a compulsory hosted URL. Personal legal
eligibility and prize conditions require the participant; this audit does not
certify them.

## Reproduction

From the parent of `rivraq/`, use the isolated environment's actual Python:

```sh
python -m pip install -r rivraq/requirements.txt -r rivraq/requirements-qa.txt
python -m playwright install chromium
cd rivraq
npm ci --ignore-scripts
python -m tools.codex_qa --visual --require-visual
cd ..
python -m rivraq.tools.ci_browser_gate
python -m rivraq.tools.fresh_environment_qa
python -m rivraq.tools.release
```

Use `RIVRAQ_QA_DIR` outside the source to retain CI-script screenshots, and
`RIVRAQ_NO_BROWSER=1` to suppress only automatic browser opening during launcher
smoke tests. A real interactive browser is still launched by the QA scripts.
The release ZIP manifest checks exact members; repeated builds must produce
identical ZIP bytes. Git objects, node dependencies, caches, user databases,
private research and signing keys remain excluded.

## Final release gate

The final strict run `run-20261130T212552Z-30708` finished **PASS** at
21:28 UTC on November 30. Its six stages passed: **236 Python tests**, **10
JavaScript suites**, actual HTTP integration across eight deep links, **128
Chromium responsive cases**, map projection/network lifecycle and **six
interactive/fallback cases** (four EN/AR journeys plus two no-WebGL cases).
The 128 screenshot tops were inspected as route contact sheets, with tiled
full-page review at 390/1440 and separate interaction screenshots. This is
pixel inspection, not a pixel-diff benchmark against an approved design.

`release-validation-20261130T212108Z` records a passing local CI browser script
(including 12 judge-preview screenshots), relocated 236 Python tests and 10
JS suites, offline `npm ci` from lockfile, isolated stdlib-only parser,
relocated full/demo loopback startup, exact runtime checks, `pip check`, npm
advisory audit, and actual Windows batch first-install, offline-reuse and
judge-preview launches. That orchestrator's aggregate is **FAIL** because its
earlier strict run caught the initial loading-state startup-order issue.
The corrected strict run above supersedes only that failed stage; the older
record is retained unedited. The final evidence index records both sources.

The separately repeated `provider-verified/INTERACTIONS.json` records **seven
PASS** cases including a real, settled VersaTiles map centered west of Okinawa,
with source marker, scale and attribution; the offline SVG is actually hidden.
This single visible viewport does not certify provider uptime or all styles.
The exact 17 pinned runtime packages had no known vulnerabilities in the
retained pip-audit result; npm's known-advisory audit also passed. These are
time-bound advisory checks. Python emitted a Starlette HTTPX deprecation and
an implicitly cleaned HTTPError resource warning; neither failed the suite,
and both remain P2 maintenance work.

**FAIL:** no unresolved failure in the final local engineering/visual gate;
earlier failed checkpoints remain visible. **BLOCKED:** fresh replay of the
separate November 24-response archive, which was not supplied. **NOT TESTED:**
hosted CI, physical devices, screen-reader review, non-Windows first install,
memory soak and independent scientific study. **PENDING:** future V2 cohort,
real independent reviewers, owner eligibility/license and public submission.
These limits prevent calling the project independently validated or fully
competition-certified. No private keys/databases are included in either the
application release or the selected screenshot/log evidence archive.
