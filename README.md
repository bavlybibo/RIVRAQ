# RIVRAQ — Evidence Survives the Disconnect

**GenHacks 2026 / independently developed Open-track research prototype / v0.29.0**

RIVRAQ is an offline-first evidence continuity workbench for public scientific records. It preserves exact captured USGS earthquake-event source bytes, compares *observed* versions with scientifically qualified maths, and exports an Ed25519-signed ZIP capsule whose contents can be verified without a network connection. The prototype intentionally distinguishes three different questions:

1. **Integrity:** Are these exactly the bytes included when RIVRAQ signed the package? **Cryptographically checked.**
2. **Signer identity/trust:** Does the signature verify against an independently pinned RIVRAQ public key? **Checked separately.**
3. **Official source authenticity and scientific truth:** Did the USGS sign or vouch for this exported package? **No. Not established by RIVRAQ.**

Not affiliated with USGS. Not a real-time warning, earthquake prediction or hazard/risk tool. A current event response is *not* a complete historical revision archive.

## v0.29 — The Evidence Atlas

The production application now opens on the selected source-bound result,
with one product/version context across Map, Revisions, Evidence and Verify.
Evidence Frontier lists typed missing prerequisites; Claim Stability replays
existing v4 rules across actual included versions. The new unsigned trace
exports exact references, moment-estimate semantics and scoped PROV-O/DQV.
Historical signed formats and frozen source/protocol bytes are preserved.

Detailed maps require explicit activation. English/Arabic core views share
the same evidence state. The original whole-event tools and diagnostics remain
available in Advanced source tools, with their separate scope.

The local comparison uses exact WGS84 source coordinates and equal km axes;
regional context has a separate scale. Coincident points are never jittered.
The current bundled renderer is MapLibre **5.24.1**, with verified package
integrity and the attribution sanitizer patch. Historical version notes below
describe their original releases.

See [product audit](docs/V029_PRODUCT_AUDIT.md),
[design research](docs/V029_DESIGN_RESEARCH.md),
[design system](docs/V029_DESIGN_SYSTEM.md),
[local geographic comparison](docs/V029_LOCAL_COMPARISON.md),
[vendored security correction](docs/V029_VENDOR_SECURITY.md),
[scientific methods](docs/V029_SCIENTIFIC_METHODS.md),
[December collection and blank review packets](docs/V029_DECEMBER_COLLECTION.md),
[evidence gaps](docs/V029_EVIDENCE_GAPS.md), and
[actual release gate](docs/V029_RELEASE_GATE.md).

## v0.28 — Scientific admission, source safety and real-browser audit (Nov 30)

Real Windows Chromium now exercises all eight routes in English and Arabic:
the 128-case responsive matrix, keyboard/focus, reduced motion, exact-byte
export/verification, labelled synthetic unavailable/import cases and real
no-WebGL globe fallback. Screenshots exposed an online/offline map projection
overlay and a mobile caption/action collision; both have narrow regression
checks. Local browser QA is separate from physical-device or expert review.

The audit also closes wrong-event capture, extraction-time provenance drift,
incompatible magnitude display, malformed signed-metadata failures and an
invalid-value truncation path. Frozen source bytes, historic result files and
the static demo's labelled spherical calculations remain unchanged. The live
workbench continues to use WGS84 when installed.

Future scoring now requires **RIVRAQ-P2-DEC2026-V2**: December 5–10 inclusive
UTC events, fixed seed and an up-to-24 target. Admission starts only after
December 11 at 00:00 UTC. The v0.17 November-frame proposal remains a historical
artifact. **No new prospective captures or real independent reviews exist.**

See the [engineering/scientific audit, defects and evidence](docs/ENGINEERING_SCIENTIFIC_AUDIT_V0.28.md)
and [prospective protocol amendment](docs/PROSPECTIVE_PROTOCOL_V2_V0.28.md).
Current release: **RIVRAQ_GenHacks_v0.28.0_AUDITED_BROWSER_GATE_ONE_CLICK.zip**.
Its launchers verify the tested runtime pins before reusing an environment.
No publication, external deployment or competition submission was performed.

## v0.27 — Codex Handoff, Repo Skills & Fail-closed Visual QA (Nov 30)

**Codex-ready repository:** `AGENTS.md` defines durable research and release
constraints; two dedicated repo-scoped skills live in `.agents/skills/`:
`$rivraq-scientific-audit` for evidence/methodology and `$rivraq-visual-qa`
for actual responsive/Arabic/English/map/3D screenshot verification. The
architecture, exact product requirements, acceptance criteria and ready-to-paste
Codex task are in `docs/CODEX_PROJECT_HANDOFF.md`; the runnable test matrix and
release stop-ship conditions are in `docs/CODEX_TEST_PLAN.md` and the skill
index is `docs/CODEX_SKILLS.md`.

**One-command machine QA:** from the *parent directory* run
`python -m rivraq.tools.codex_qa` (science/Node/live HTTP), or
`python -m rivraq.tools.codex_qa --visual --require-visual` for the 128-case
real-Chromium viewport gate and live map lifecycle. A missing Chromium must
report `BLOCKED` with exit code 2, **never a screenshot PASS**; outputs go
into a unique `RIVRAQ_CODEX_QA/run-*/` outside the app source. On a computer
where the terminal opens *inside* `rivraq/`, use
`python -m tools.codex_qa --visual --require-visual`.

This is a workflow/quality release, **not a completed physical-device QA or
independent scientific validation**. The fixed evidence, 24-source November
quality results and zero prospective external reviews are unchanged.

**Current one-click app:** `RIVRAQ_GenHacks_v0.27.0_CODEX_QA_HANDOFF_ONE_CLICK.zip`.
The ZIP also includes `OPEN_IN_CODEX.bat` and `OPEN_IN_CODEX.sh` for an
**already-installed, signed-in Codex CLI**; they open the extracted `rivraq/`
folder without altering application data.
See [Codex task workflow and remaining gates](docs/CODEX_PROJECT_HANDOFF.md).
Initial observed [Codex engineering/visual QA status](docs/CODEX_QA_BASELINE_2026-11-30.md)
keeps the unavailable browser explicitly blocked.

## v0.26 — Source Quality & Honest Claim-Family Evaluation (Nov 30)

**Focused scientific gate; no new user-facing feature creep.** The
manifest-locked 24-event original-USGS source archive is now independently
replayed through `tools/phase2_source_quality.py`, with a JSON quality record
that preserves event, nested-version and origin-revision denominators.
Observed in the fixed November reconnaissance cohort: **17/24** events have
included prior product revisions; **12/24** have an `origin` comparison,
**81** revised product chains within **436** correlated version objects,
**7** deleted product versions, **15** adjacent origin transitions and **one**
origin magnitude difference blocked by a changed reported method. All 24
source-reported event lon/lat values are valid. These are descriptive data
quality results, **not** accuracy or population estimates.

The future external evaluation now **separates three source-dependent change
questions**, one local-hash control and four predefined WITHHELD-by-design
scope guardrails. Reviewer agreement and false-support denominators are
reported per observed family, so fixed refusals cannot masquerade as a
scientific prediction result. Frozen protocol ID and consistent adjudicator
identity are required; actual human reviewers and new Dec 5–10 source
responses remain **uncollected**. See [v0.26 scientific methods and results](docs/PHASE2_QUALITY_AND_EVALUATION_V0.26.md).

**Current one-click app:** `RIVRAQ_GenHacks_v0.26.0_QUALITY_AND_EVALUATION_GATE_ONE_CLICK.zip`.
**Separate source-derived JSON:** `RIVRAQ_PHASE2_24_SOURCE_QUALITY_V0.26.json`.
The earlier 24-source byte archive remains separately available for audit;
the three curated judge examples remain unchanged.

## v0.25 — Actual 24/24 Direct-USGS Source Reconciliation (Nov 30)

**Completed the fixed November source-data gap, not the independent accuracy study.**
After repairing a v0.19 archived-manifest replay regression without rewriting
archived files, the unchanged 24-event reconnaissance selection was fetched via
direct canonical USGS HTTPS: **24/24** captured original response bodies, each
with a locally recorded HTTP-200, exact-URL, no-redirect receipt and retained
SHA-256. All **24/24** decoded JSON bodies agree with earlier browser-extracted
JSON text; **0/24** raw byte strings are identical. Across the 24 events,
**436** nested product versions agree with **0** missing/added identities or
same-version JSON changes. These are source-reconciliation units, **not 436
independent earthquake observations**, and not an external Claim Engine
accuracy estimate. There is no independently verified USGS signature.

The separate, hash-inventoried
`RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip` includes
all 24 exact received response bodies and receipts, the unchanged earlier
web-text ZIP, the reconciliation JSON and no reviewer labels or private keys.
The *future* Dec 5–10 prospective independent holdout remains **0 captured / 0
real human reviews**; a new frame now fails admission if its local receipt
precedes the end of the UTC sampling window. The reconciling script also
rejects weak transport receipts. **215 Python checks and 10 JavaScript DOM
suites** passed locally (synthetic fixtures remain explicitly synthetic).
See [source reconciliation and external-study limits](docs/PHASE2_DIRECT_RECAPTURE_V0.25.md).

**Previous v0.25 one-click app:** `RIVRAQ_GenHacks_v0.25.0_ORIGINAL_SOURCE_RECONCILIATION_ONE_CLICK.zip`.
The UI retains the three frozen demonstration sources; the separate 24-response
reconnaissance archive is for offline audit, not silently mixed into the
public demo or prospective study.

## v0.24 — Source-Only Blind Reviewer Workbook (Nov 30)

**The highest-value next preparation gate is now implemented:** after a real prospective event frame and its selected direct HTTP captures are available, `python -m rivraq.phase2_holdout --root <private-folder> review-packets` creates not only blank reviewer CSVs, but a **read-only `reviewer-workbook.html`** showing the exact selected product identity, original response hash/JSON pointer, earlier included product when present, source-provided properties side by side, and the eight question/case identifiers. It shows **no Claim Engine verdicts** and has no JavaScript, external assets or automatic network requests. Reviewer answers still go in two separate, independent CSVs. The generated HTML and SHA-256 are checked against the retained source before any evaluation proceeds; a changed workbook blocks scoring. An imported, unverified sampling frame is prominently labelled **PRACTICE ONLY**; it cannot become an official-source benchmark.

The workbook makes missing prior versions, missing values, real `DELETE`/`UPDATE` status and user-facing evidence access easier to inspect without prematurely exposing the engine's classifications. Original file locations remain in the private review folder and are **never packaged as actual third-party review data** inside the public project ZIP. This improvement is a methodology/UI preparation step, **not new independent human review**. We still have **0/24** original HTTP recaptures of the separate reconnaissance set and **0** real external adjudications. **211 Python checks, 10 UI/DOM suites, 8-route HTTP smoke and relocated-source QA passed**; five additional opaque workbook color pairs meet 4.5:1. Real pixel QA remains open. See [v0.24 research and falsification protocol](docs/PHASE2_BLIND_WORKBOOK_V0.24.md).

**Previous v0.24 one-click app:** `RIVRAQ_GenHacks_v0.24.0_BLIND_REVIEW_WORKBOOK_ONE_CLICK.zip`. The main local app and judge demonstration retain all v0.23 features and automated free-port launchers; the extra reviewer workbook is built on demand only after actual study inputs are frozen.

## v0.23 — Cluster-aware Validation & Clear Research Status (Nov 30)

**The human-review evaluation protocol now reports separate claim-row and event-cluster denominators**, including how many independent earthquake-event candidates had at least one falsely supported claim. It also computes Cohen's unweighted nominal agreement coefficient across the five unordered verdict states, alongside observed agreement and per-claim breakdowns. Undefined kappa (all reviewers select one identical category) is `null`, not fabricated agreement strength. Different annotation protocol IDs and reviewer identity/role changes across cases cannot silently enter one pooled study.

The **Research** page now shows a deliberately dated English/Arabic validation-status snapshot: 3 locally fingerprinted archived demonstration event-response bodies, **0/24** original-HTTP direct recaptures of the separate web-text reconnaissance set and **0** independently adjudicated event clusters. It explains why these denominators are different and links to the original Cohen (1960) work. Six additional opaque sRGB status-panel text/background pairs pass WCAG-derived 4.5:1 contrast checks. No human testing or physical device certification is implied. **208 Python checks and 10 frontend DOM suites passed**, plus live-loopback eight-route smoke and ZIP relocation with reused JS test dependencies. Strict new offline npm installation was blocked by an uncached `xmlchars` dependency, so it is *not* counted as a pass.

**Actual browser limit in this execution environment:** Official GenHacks rules were opened visually in Chromium on November 30; the cloud review browser could *not* reach the separately isolated `127.0.0.1` app, and the local Chromium binary was unavailable. Therefore responsive pixel screenshots are **not** a completed gate in this release. Local live-loopback API smoke, source/DOM regression tests and relocated one-click ZIP QA remain separately reported. The project still has **no** independent accuracy estimate, USGS attestation or hosted public judge URL. See the [v0.23 methodological/QA record](docs/PHASE2_CLUSTER_VALIDATION_UX_V0.23.md).

**Previous v0.23 one-click app:** `RIVRAQ_GenHacks_v0.23.0_CLUSTER_VALIDATION_AND_UX_ONE_CLICK.zip`. Unzip and run the matching `START_JUDGE_DEMO` for a read-only bilingual walkthrough or `START_RIVRAQ` for the eight-page local app; free-port auto-selection remains built in. Python 3.10+ is required; no Kiro/AWS credits.

## v0.22 — Phase 2 Source Admission & Scientific Language Audit (Nov 30)

**An audit of older code uncovered two high-impact scientific communication/provenance flaws and closed their future acceptance paths:** Phase-2 research capture and sampling-frame tools previously allowed automatic redirect following before final-URL inspection, and in some cases did not require positively observed HTTP `200`; now both use an exact-URL, no-redirect, HTTP-200-only, bounded-source transport with explicit header and Content-Type checks. Future missing/ambiguous acquisition receipts are refused, old uncertain receipts are listed separately and cannot silently become a completed independent holdout. A user-provided sampling frame without a real capture receipt remains usable for **practice packets**, but cannot be scored as an official-source prospective held-out benchmark.

**Arabic scientific wording corrected:** a previous `origin` version can exist while method mismatch or missing/invalid values block scientific comparability; the interface now explains that distinction. A magnitude/depth estimate change is no longer mislabelled as a change of the earthquake's physical location or epicenter. New regression tests exercise these forbidden interpretations. The frozen source bytes, real historical product chains, v4 scientific claim rules and saved judge demonstration remain unchanged.

The 24 browser-extracted event transcripts are *separate* from the prospective future holdout, which will sample up to 24 **new** event clusters after its source frame can be frozen. There are still **0/24 directly recaptured original HTTP responses** in the reconnaissance corpus and **0 independent reviewer labels**. See the [source-admission audit, falsification matrix, original references and exact remaining gates](docs/PHASE2_SOURCE_ADMISSION_AUDIT_V0.22.md).

**Previous v0.22 one-click app:** `RIVRAQ_GenHacks_v0.22.0_PHASE2_SOURCE_ADMISSION_AUDIT_ONE_CLICK.zip` (the same full eight-page app, bilingual read-only judge preview and v0.21 Critical Evidence Inspector). **205 Python tests and 10 UI/DOM suites passed locally**; real Chromium-pixel and physical-device tests remain separate gates. No Kiro/AWS credits required.

## v0.21 — Critical Evidence Inspector (Nov 30)

**Now see which scientific claim depends on which evidence — with a controlled, clearly hypothetical test.** In `/passport`, choose an actual preserved source-product version. The new **Evidence Stress Test** makes temporary in-memory copies of the source record, removes either the immediately earlier included product or one already-qualifying estimate field, and recomputes the same strict v4 rules. It shows precisely when a previously supported *source-level* conclusion would lose support. The original source bytes, saved SHA-256, signed bundles and scientific claims are **never** overwritten with these simulations. The UI compares the original-passport SHA-256 to the stress-test source SHA-256 so changing saved data between requests is a visible blocker, not a false comparison.

The static one-click judge preview includes the same source-derived hypothetical stress results across its **nine** selected historical lineages: **25** bounded single-removal scenarios in total, **not** 25 real upstream revisions or independent scientific samples. It remains English/Arabic and read-only. Source originality and external scientific validation boundaries are unchanged (0/24 direct HTTP recaptures, 0 independent human adjudications). See [method, equations, source links and acceptance limits](docs/PHASE3_CRITICAL_EVIDENCE_V0.21.md).

**Previous v0.21 one-click app:** `RIVRAQ_GenHacks_v0.21.0_CRITICAL_EVIDENCE_INSPECTOR_ONE_CLICK.zip`. Unzip, then double-click `START_JUDGE_DEMO.bat` for a fast preview or `START_RIVRAQ.bat` for the full local app; `.sh` equivalents are included. No Kiro or paid AI model is required. **197 Python tests and 10 JS/DOM suites passed** for that version; fresh-directory and live launcher QA were separate, without claiming physical-device visual testing.

## v0.20 — Source-Gated Claim Survival Replay (Nov 30)

**New: source-reported assertion replay in both full app and static judge preview.** On `/history`, choose an actual bundled ComCat case and `origin` product. The new replay panel fixes the *first included product version* as a baseline, then displays reported magnitude, depth, latitude and longitude for every included version. `REPORTED_VALUE_DIFFERS` describes the recorded value only; `AGREES_WITH_BASELINE` supports numerical agreement, and missing/deleted records or incomparable magnitude methods are visibly withheld. This is **not** a hypothesis test, earthquake relocation, proof a previous value was wrong, or a reconstructed historical event snapshot. Non-origin products intentionally do not display origin-value claims. The read-only, no-private-key **judge preview** includes the same source-derived comparison so reviewers can see the distinguishing user story without installing the full app.

**Source acquisition strengthened:** both local official-source capture API paths now disable HTTP redirects, require the *exact canonical URL* and `HTTP 200` before reading or retaining source bytes, preserve response context, and reject contradictory replies. Tests cover misleading final URLs, non-200 responses, absent status, no silent storage and original-source data continuity. HTTPS and local signatures still **do not prove USGS signed the saved response**.

**Current validation boundaries unchanged:** 24 separate web-extracted Phase-2 event transcripts, **0/24** direct original HTTP recaptures, **0** independent reviewer labels; 181+ local Python tests and ten DOM suites are engineering QA, not external scientific validation. No public hosted app, actual Chromium-pixel/physical-device pass, published source repository or Devpost final submission is asserted. See [v0.20 scientific and user-experience protocol](docs/PHASE3_CLAIM_SURVIVAL_V0.20.md).

**Current one-click app:** `RIVRAQ_GenHacks_v0.20.0_CLAIM_SURVIVAL_SOURCE_GUARD_ONE_CLICK.zip`. The separate data ZIP remains `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip` with its explicit unverified web-text provenance.

## v0.19 — Human-ready Corpus Observatory & Source Reconciliation (Nov 30)

**Now inspect the actual new research collection:** the standalone data ZIP `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip` includes **`OPEN_PHASE2_CORPUS.html`**. After unzipping, double-click this offline English/Arabic, RTL-aware observatory: 24 source-derived event transcripts, magnitude filters, fixed sample/revision sorting, readable product-history counts, explicit evidence-tier notices, local GeoJSON links and official query URLs. It never depends on Kiro credits, remote map tiles or hosted services. Responsive and DOM-interaction contracts pass; the environment's Chromium wrapper is broken, so real browser-pixel/physical-device QA has not been completed.

**New scientific reconciliation gate:** `python -m rivraq.tools.phase2_reconcile` independently verifies the entire ZIP (member inventory, per-member SHA-256, safe paths, fixed selection seed, raw event identity and all 436 version/81 chain structural counts) and compares any future local direct HTTPS receipts against the **same 24 fixed event IDs**, recording exact-byte agreement, semantic JSON agreement only, product-identity differences and missing original HTTP capture separately. Run `--fetch-direct` *explicitly* on a host with direct USGS internet access; the source IDs never get substituted after a failed request. This environment's 8-second direct-USGS HTTPS attempt timed out. **As of Nov 30: 24/24 web-text transcripts, 0/24 original HTTP recaptures, 0 independent adjudications, and no prospective model accuracy estimate.** Do not promote browser extracted content to an authenticated Evidence Passport.

**Previous v0.19 downloads:** `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip` (research data and offline observatory) and `RIVRAQ_GenHacks_v0.19.0_RECONCILIATION_AND_OBSERVATORY_ONE_CLICK.zip` (prior app package). [Read complete Phase 2 v0.19 protocol, limits and commands](docs/PHASE2_SOURCE_RECONCILIATION_V0.19.md). v0.18 archives and the earlier frozen sample proposal remain unchanged historical milestones.

## v0.18 — Web-retrieved real-source revision data (30 Nov)

**Actual new observations, with an explicit provenance ceiling:** Using a third-party web-extraction service on the documented official USGS API URLs, RIVRAQ obtained **one 107-event GeoJSON sampling-frame transcript and 24 distinct event-history GeoJSON transcripts**, selected with the existing frozen seed and **zero** event-ID overlap against the 86 development-exposed IDs. All 24 parse, match their fixed IDs and contain **436 nested ComCat product versions** and **81 revised same-product chains**. These are structural counts inside 24 responses, not 436/81 independent test cases. One failed extraction was retried for the **same** selected event, never replaced. Both selection and per-event sha256 checks are included in a standalone research-data ZIP.

**Source integrity distinction:** These are **third-party browser-extracted JSON text representations**, not proven original HTTP response bytes. No original HTTP status/ETag headers or USGS signing authority were retained; their saved-text SHA-256s authenticate local storage only. Consequently this phase still has **0 direct-source original-byte-held-out receipts and 0 independent human labels or adjudicated Claim Engine error measurements**. This corpus is purposely **not** bundled into the one-click app ZIP or silently turned into verified Evidence Passport cases. Original-byte recapture and prediction-blind human validation are the next distinct scientific gates; the proposed December 5–10 schedule remains forthcoming.

**Downloads:** `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_NOT_RAW_2026-11-30.zip` (separate 24-event web-text research corpus, manifest and audit) and `RIVRAQ_GenHacks_v0.18.0_PHASE2_WEB_SCOUT_ONE_CLICK.zip` (eight-page local app, one-click launchers, unchanged demonstration sources, validated research tooling and three new synthetic regression tests). Full method, sampling frame, source limitations and per-case metadata: [Phase 2 web-transcript audit](docs/PHASE2_WEB_TRANSCRIPT_DATASET_V0.18.md). We keep the [frozen earlier Phase 2 original-byte protocol](docs/PHASE2_REAL_DATASET_VALIDATION_V0.17.md) rather than retroactively weakening its standards.

**QA environment note:** 174 Python tests and nine local JS suites pass. A strict November 30 clean ZIP QA run passed the relocated Python/HTTP stages but could not finish `npm ci --offline`: the offline cache lacked `xmlchars@2.2.0`. The alternate `--reuse-local-js-test-deps` mode intentionally skips fresh npm reinstall and reports that limitation explicitly, while still exercising relocated source, local HTTP and frontend suites. Neither mode proves a clean network-dependent first installation or real physical-device UX.

## v0.17 Phase 2 — Real Dataset & Independent Validation (Dec 5–10 planned)

**Scientific readiness, not simulated achievement:** a genuine unseen held-out dataset has **not** been captured and no independent reviewers have yet completed labels. The currently archived five USGS source bodies remain development evidence. As of Nov 29, **86 distinct IDs** have been exposed through development ComCat files, the single detail view and the saved 86-row feed; all are now excluded from future `holdout` evaluations, preventing a false claim that a familiar feed event was unseen. This direct-exposure rule is broader than the former three-event blocklist.

**New testable Phase-2 pipeline:** `python -m rivraq.phase2_holdout` supports bounded official source-frame capture, fixed-seed stratified event selection with exact original-frame SHA-256 and freeze manifest, immutable event-history raw receipts, append-only failure attempts, event-grain completeness checks, **prediction-blind CSV packets for two separate human reviewers**, and a strictly source-replayed v4 claim evaluation only after genuine labels/adjudication are supplied. Missing events are not substituted with convenient ones; incomplete holdouts cannot quietly produce reviewed benchmark results. The QA corpus built with synthetic test fixtures is **never** counted as human or USGS external evidence.

**Current source restriction:** the development environment could not reach `earthquake.usgs.gov` directly (timed out), and the 5–10 Dec work window is still in the future. Thus **0 new held-out real HTTP responses, 0 reviewed external human pairs, and 0 externally adjudicated claims** are reported. Target: up to 24 event clusters, one fixed product selection per event, eight claim labels each; actual denominators depend on valid available records. Proposed historical event frame: Nov 15–21 UTC, sampled after Dec 5. This is explicitly not an internationally representative earthquake sample. See [Phase 2 exact source-and-validation protocol](docs/PHASE2_REAL_DATASET_VALIDATION_V0.17.md) and [prediction-blind reviewer guide](docs/PHASE2_REVIEWER_GUIDE_V0.17.md).

**Local engineering QA:** **171 Python tests and nine Node/jsdom suites pass**. The final archive is unpacked into a separate directory, checksummed, re-tested, and both local web launchers are exercised over real HTTP. Eight new synthetic regression tests cover blinded review packets, aborted captures, tamper rejection, reproducible selection, actual denominator handling and detection of previously exposed event IDs. This is not a result on new USGS records or from real reviewers.

**Download:** `RIVRAQ_GenHacks_v0.17.0_PHASE2_VALIDATION_READY_ONE_CLICK.zip` contains the full 8-page local app, existing source-backed bilingual judge preview, complete v0.16 science, the v0.17 validation toolkit and tests. Unzip to a new folder and run `START_JUDGE_DEMO.bat` (fast read-only) or `START_RIVRAQ.bat` (full app); macOS/Linux `.sh` launchers are included. No AI credits or Kiro required.

## v0.16 Phase 1 — Scientific Correctness (Nov 29 implementation; Dec 1–4 planned gate)

**New evidence behavior:** the selected product-version Passport uses **v4** to distinguish `ABSENT`, `NULL`, `UNSUPPORTED_TYPE` and `PRESENT` values; deleted product versions and unsupported numbers never count as changed measurements. Magnitude comparisons require two finite values with the **same explicitly reported magnitude method**. A switch between `mb` and `mww`, a changed method alone, or the string change `5.0` → `5.00` remains a raw difference, not evidence of a different measured estimate. A valid latitude/longitude/depth/time difference can be described as a *source-reported estimate revision* but never as a significant earthquake relocation. The preserved source responses remain untouched.

**Independent claim behavior:** `scientific_core_v3` adds method-aware gates for full event-response comparisons alongside the preserved historic v2 evaluation. The existing signed Passport v1/v2/v3 output is not overwritten; a fixed-canonical-hash compatibility gate and signed-v4 offline replay tests check that prior schemas remain independently verifiable. USGS documents that `includesuperseded=true` **already includes deleted products**. Optional future captures can instead use mutually exclusive `includedeleted=true` to request deleted events/products, **without superseded history**. The three existing pinned responses were not silently replaced or represented as independent capture samples.

**Local verification:** 163 Python tests and nine DOM suites passed, including **new-directory ZIP extraction, file-manifest SHA-256 checks, relocated test execution, live HTTP smoke tests of both launchers on automatically chosen local ports, an offline lockfile-based Node reinstall, and source parsing in a separate Python environment with no inherited third-party packages**. The clean-directory test uses already-installed app runtime libraries and an existing npm cache; a clean internet-dependent `pip install` has *not* been established. Real Chromium UI checks are now configured as a separate hosted CI job but **were not executed here**, because this execution environment lacks an operational browser binary. Physical-device QA, independent scientific validation, real publisher attestation and user testing remain open. See [Phase 1 scientific correctness evidence and limits](docs/PHASE1_SCIENTIFIC_CORRECTNESS_V0.16.md).

**Recommended ZIP:** `RIVRAQ_GenHacks_v0.16.0_SCIENTIFIC_CORRECTNESS_ONE_CLICK.zip` with `START_HERE_RIVRAQ_v0.16.md` at the root. For immediate read-only review, double-click `START_JUDGE_DEMO.bat` on Windows or use `sh START_JUDGE_DEMO.sh`. The full project starts with `START_RIVRAQ.bat` or `sh START_RIVRAQ.sh`. Both choose a free local port automatically. No Kiro credits needed.

## v0.15 reproducibility and judge experience (Nov 29)

**Fastest preview (read-only, no pip/Node installs):** extract the full release ZIP, double-click `START_JUDGE_DEMO.bat` on Windows or run `sh START_JUDGE_DEMO.sh` on macOS/Linux. Python 3.10+ is the only requirement. The preview binds only to an automatically selected free `127.0.0.1` port. It presents three **archived, exact-byte** USGS ComCat event responses, 71 nested product versions, 15 historically revised product chains and nine source-backed walkthroughs. Choose event → source product → a claim, then inspect its original JSON pointer, exact response SHA-256 and downloadable original bytes. It is available in English and Arabic; this is **not a public hosted demo, a live feed or a USGS signature**. The full eight-page application continues to have a separate one-click launcher.

**Scientific contract v3:** splits source-reported value changes from field availability (`ABSENT`, `NULL`, `UNSUPPORTED_TYPE`, `PRESENT`) and status/deletion transitions; it does not mistake a newly supplied value for a changed prior measurement. It records an observed same-product lineage graph separate from the **claim-prerequisite Evidence Impact Graph**, plus explicit evidence gaps. Signed v1/v2 verification remains compatible; v3 is opt-in on the API, and the UI requests v3. All signed manifests remain *local* statements, not publisher authentication.

**Reproducibility:** local Git baseline tag `v0.14.0-audited-baseline`, fixed JS test dependency in `package-lock.json`, CI workflow for Python + JS + deterministic static-data bytes, copyright/source ledger, content-addressed optional new-capture protocol and independent-label evaluation gates. Currently **149 Python tests and nine jsdom suites pass**. The standalone static demo is not published to the web; real-device pixel review, external blind annotators, an independent prospective corpus, public repository, and final Devpost submission remain separate pending tasks. Read [v0.15 phase execution and evidence report](docs/PHASE_GATE_EXECUTION_V0.15.md) for what *is and is not* complete.

Regenerate and inspect the judge-demo output from the ZIP's parent folder:

```bash
python -m rivraq.demo.build
python -m rivraq.tools.release
python -m unittest discover -s rivraq/tests -q
```

From `rivraq/` after `npm ci`, run `npm test`. The release generator creates a deterministic ZIP with `RELEASE_MANIFEST.json`, and excludes Git history, signing keys, private captures, local databases, caches, dependencies and secret files. Neither the Git baseline nor the release manifest constitutes independent proof of the original code's start date.

## Open the application in one action (Windows)

1. Extract **the entire ZIP** into a **new directory**, rather than reusing an old release folder. Do not launch `.bat` inside the compressed archive. Close any earlier RIVRAQ window/server to avoid opening the old version accidentally.
2. Double-click **`START_RIVRAQ.bat`**. It selects and **reserves** a free `127.0.0.1` TCP port, starts the local server, checks health and opens your default browser.
3. First run needs **Python 3.10+** and **internet to install four pinned Python packages**. Future launches work without network for the included demo, saved real-source event, local source history, generalized Natural Earth map and local signature verification, as long as Python/dependencies remain installed.
4. Keep the launcher window open. Close the window or press `Ctrl+C` to stop.

**No Kiro, AI credits, AWS account, server hosting, user sign-in or subscription is required.** If the browser doesn't open automatically, use the `RIVRAQ_READY_URL` printed in the window. Different runs choose different available ports; do not hardcode a port.

If an old map still appears, refresh the browser with `Ctrl+F5`, open the local `/health` route to check `"version": "0.28.0"`, and expand **Map connection details**. This separates opening an old installation from a real external tile-provider or WebGL failure.

## v0.14 Scientific Evidence Expansion — what can a claim actually prove?

The **Research** page now audits five separately preserved USGS-source response bodies without disguising the product objects inside them as independent source captures: three ComCat histories yield **71 distinct product versions in 33 chains** (15 chains have earlier included versions), the saved USGS weekly feed contains **86 summary rows**, and another saved body is one detailed event view. All five byte-for-byte hashes and exact original-source query URLs are inspectable.

The Claim Engine is now regression-checked against **16 manually frozen raw-JSON reference selections** from three separate event-response bodies, each with eight labels (**128 claim decisions; 0 observed disagreements on this selected developer-curated sample**). A distinct validator checks JSON pointers and prior product identity directly from original source fields. These are **not blind external expert labels**, and zero observed mismatches does not establish real-world predictive/generalization accuracy. Read the [Stage-2 scientific protocol](docs/SCIENTIFIC_EVIDENCE_EXPANSION_V0.14.md) before presenting the result to judges.

In **Passport**, a claim-by-claim **Evidence Impact Graph** makes actual rule dependencies understandable and shows the evidence needed next. The signed **Passport v2** includes capture metadata, explicit markers for **unrecorded** HTTP status/headers, source hashes and per-claim gap explanations; older signed v1 files remain verifiable. A single calm fixed background replaces moving ambient overlays, with the genuine 3D globe maintained as the main introduction. The interface also accommodates Arabic/English, small-screen dependency cards and readable long hashes. The original 8-route navigation and optional external map-tile privacy boundary remain intact.

## v0.13 Reliability Gate — the 3D globe is back

The first page now prioritizes the **Evidence Planet** again: genuine bundled-data WebGL 3D when possible, and an honest orthographic globe fallback if the GPU is unavailable. The globe is **decorative source context**, not terrain, impact or shaking. The accurate detailed **street/place-name map starts only on opening `/explore`**; map engine files are loaded locally at that point and paused when leaving. A visible network notice explains third-party map tiles, and the existing no-tile offline outline remains available. All eight routes now transfer keyboard focus to their visible heading; return visits refresh the correct canvas dimensions. The local API blocks foreign Host, Origin and cross-site fetch-metadata access. **122 Python checks, seven DOM suites and 56 Chromium route/viewport/language checks passed.** See [Reliability Gate v0.13 technical protocol](docs/RELIABILITY_GATE_V0.13.md) for the exact tests, remaining device checks and primary references.

## Current experience — eight focused pages (v0.14)

The old single-scroll document now has eight directly openable local routes. The top bar on phones/tablets and the left navigation on wide screens switch between pages **without resetting the selected evidence, current product version or filters**.

| Local page | What it's for |
| --- | --- |
| `/` | Quick answer, limits, four next-step cards |
| `/explore` | Real map, event source controls, reported measurements |
| `/compare` | Raw versus semantic revision, with conditional claims |
| `/history` | Observed ComCat product versions |
| `/passport` | Eight rule-checked claims and signed evidence export |
| `/lab` | 86-row quality ledger and searchable archived summary feed |
| `/verify` | Offline signature and recomputation tests |
| `/research` | Methods, primary sources and falsifiable hypotheses |

Routes can be refreshed directly and the Back button works. The page canvas is now continuous and static; the globe retains its reduced-motion support. Mobile navigation is a horizontally scrollable tab strip, avoiding one very long full-page walkthrough. **Real-device pixel and assistive-technology testing remain open.**

**New measured science:** In the *one saved 86-row USGS weekly summary*, 86 IDs are unique, 86 geographic points are valid, and 86 paired event/update timestamp sequences are noninverted; 0/86 rows in this *summary* supply `horizontalError` or `depthError`. Each check has an independent denominator, not a fabricated reliability score. Genuine archived `origin` product version pairs additionally offer a conditional WGS84 (or clearly labelled spherical fallback) **distance between source-reported point estimates**. The saved `us6000ue3p` pair is ≈5.89 km by the fallback; this is **not physical earthquake movement, a confidence bound or statistically significant relocation**. Full method and tests: [v0.12 validation protocol](docs/VALIDATION_PROTOCOL_V0.12.md).

The older version-by-version descriptions below are retained as a development audit trail; instructions to *scroll* to History, Passport or the Data Lab refer to their **separate v0.12 pages** listed above.

### For macOS / Linux / technical judges

From the extracted ZIP root:

```bash
python3 -m venv .rivraq-venv
. .rivraq-venv/bin/activate
python -m pip install -r rivraq/requirements.txt
python -m rivraq.launcher
```

To run without automatic browser: `python -m rivraq.launcher --no-browser`. The server binds **loopback only**; it is not deployed publicly.

## The 4 on-screen source journeys

| Button | What you see | What it proves |
| --- | --- | --- |
| **Real USGS capture** (default) | Exactly one **genuine saved USGS-source response** `us6000ue97` (Japan, 29 Nov 2026) | Source byte preservation and absence of invented revisions; uncertainty is missing and remains unknown. |
| **Revision example** | Clearly fictional two-version event with magnitude/depth/position differences | Conditioned math and revision interface; **NOT real USGS history**. |
| **Fetch a live event** | User-supplied actual USGS event ID fetched over HTTPS | On-demand USGS source capture; a repeated unchanged response isn't called a new revision. Internet required for this button. |
| **Import your record** | User-provided USGS-style single-event GeoJSON | Parses/compares new bytes, but **does not certify user-imported origin**. |

**Fifth journey — genuine ComCat product version histories (new v0.9):** Scroll to **Product history** after Compare. Switch among three actual preserved USGS `includesuperseded=true` responses. Across those downloaded response bodies, **15 same-product source/type/code chains contain 38 earlier included product versions**, including actual `origin` position/depth updates. Click each chain and each version to inspect only its source-reported property changes. This does **not** reconstruct historical **whole-event snapshots**, prove a seismic relocation significant, or download linked ShakeMap/gridded file contents. You can explicitly **Capture official history** for a new USGS ID with internet, preserving raw bytes and available HTTP headers separately in local SQLite; identical official replies are deduplicated. The right-hand evidence controls open the exact USGS URL and download the original saved raw GeoJSON bytes. See the [v0.9 validation protocol](docs/VALIDATION_PROTOCOL_V0.9.md) and [source corpus ledger](data/README.md).

**Visual refinement (v0.9):** warmer midnight ink/lavender/aqua/brass gradients, a layered ambient background, larger source timeline cards, low-distraction reading surfaces, keyboard focus, adaptable 900/660/380 px layout rules, and **21 passing explicit color-pair contrast checks**. Full rendered/browser accessibility and device-pixel QA are still outstanding, so these tests are not a WCAG certification.

**Sixth journey — claim-to-evidence inspection and portable signed passport (new v0.10):** In **Product history**, select any product lineage and an actual version. The new **Claim-to-Evidence Engine** automatically checks **eight exact claims**, showing `SUPPORTED`, `NOT_OBSERVED`, `NOT_APPLICABLE`, `INSUFFICIENT_EVIDENCE` or `WITHHELD` with rule prerequisites and original source JSON pointers. A ShakeMap product's magnitude/depth revision is not labelled an **origin estimate** revision. No user-facing fake confidence score is constructed. Export the machine-readable **Evidence Passport JSON** or **signed Evidence Passport ZIP** (passport, original ComCat bytes, manifest, self-issued Ed25519 signature, and signer public key). Load that ZIP back into the same local interface to verify bytes, signature and **all recalculated claims offline**. Deliberately forged verdicts are rejected even after an updated manifest is re-signed with the local key. RIVRAQ's key is **not** a USGS signature, nor does successful recomputation validate geophysical significance. The existing event-capsule format and its verifier remain supported separately. See [v0.10 scientific validation protocol](docs/VALIDATION_PROTOCOL_V0.10.md).

**Visual comfort (v0.10):** deeper atmospheric ink/orchid/sea-glass background with subtle local-data contours, larger history text, a three-step evidence-to-verdict presentation, readable progressive claim cards, 50px export controls, responsive 1000/660/370 px rules and **31 passing static foreground/background contrast checks**. No dependency on external decorative imagery or third-party design templates. Visual/device/browser QA and external user-comprehension testing remain open scientific release gates.

**Seventh journey — Human Experience (v0.11, current):** Click **Read the result first** or **Answer** to land on a 20-second evidence verdict above the source explorer. Its event identifier, saved-view count, source scope, explanation and limitations are derived from the **same report** as the scientific comparison, not from a separately guessed narrative. Switch **العربية / English** in the header for the main journey, real-source/simulation disclaimers, map choice labels and eight inspectable Evidence Passport titles/verdicts; Arabic uses native document RTL, while map coordinates and source hashes remain LTR. Advanced research prose and some provider-generated or dynamically produced diagnostics are still in English; the complete interface has **not** been professionally translation-reviewed. An actual bundled vector illustration, `static/evidence_world.svg`, makes the scientific source→trail→verification motif visible around the page without depicting fake relief or being confused with the real map. Responsive styles cover 320–1920px, map options scroll, and **40 explicit opaque color pairs** pass contrast formulas; in-browser pixel QA, real phones and independent user comprehension still require testing. See [Human Experience validation protocol](docs/VALIDATION_PROTOCOL_V0.11.md).

Export a capsule from any journey, then **SELECT EVIDENCE CAPSULE** to verify its raw-file hashes, Ed25519 manifest signature and recomputed event comparison while disconnected. Export the **signer public key** separately; a fingerprint communicated via a trusted second channel is necessary to establish signer identity. Signature validation is not USGS attestation.

### Geographic context — detailed when online, even without WebGL

The detailed online atlas now uses **MapLibre GL JS v5.21.1 bundled inside the ZIP**, with the license in `rivraq/static/vendor/maplibre/LICENSE.txt`. In v0.4 we incorrectly used a MapLibre v6 `.js` bundle URL even though v6 had removed the UMD build. The map also started in a `hidden` zero-size container. Both integration defects are fixed in v0.5. **The map renderer itself no longer relies on an external CDN**; only live map styles/tiles do.

Map sources: [OpenFreeMap](https://openfreemap.org/) OSM-derived Fiord (dark atlas) and Liberty (street labels), plus an independent **Alternative OSM map** from [VersaTiles](https://versatiles.org/). A primary vector attempt times out after **7 seconds**, tries VersaTiles once, then switches to **Raster streets · no GPU** powered by locally bundled [Leaflet 1.9.4](https://leafletjs.com/) and online OpenStreetMap raster tiles. Select it directly to skip WebGL, too. A further **9-second raster timeout** activates the truthful offline Natural Earth coastline fallback. An existing vector style switch has its own 9-second timeout; no indefinite loading indicator. A raster map is displayed only once its current tile batch completes with at least one successful tile, and partial errors are labelled. The **Terrain relief** option adds 2D elevation hillshade from [Mapterhorn](https://mapterhorn.com/), which is not a shaking, risk, uncertainty or earthquake-depth model. Real tile providers see the requested viewport and browser networking metadata; raw evidence and signatures remain local. No public demo source promises uptime.

When remote mapping is unavailable, **bundled genuine Natural Earth 1:50m coastlines** remain fully usable offline. They are generalized coastlines, not a high-resolution offline road/place/DEM atlas. This release does **not** bundle regional Protomaps PMTiles, offline glyphs/sprites, or the remote provider's geographic tiles; it **does** bundle both MapLibre and Leaflet JavaScript and CSS. High-detail offline regional extraction remains a separate release gate. Follow the [OpenStreetMap Foundation tile policy](https://operations.osmfoundation.org/policies/tiles/): normal interactive viewing, visible attribution, caching and valid browser referer; **no bulk download, prefetch, or guaranteed service**. For public high-volume deployment, arrange appropriate hosting/provider terms.

**Source explorer (new in v0.6):** expand the **86-event source explorer** under the map. It exposes the *actual saved* M4.5+ weekly feed with magnitude threshold, source magnitude methods, depth band and place/ID search. Each event has its genuine event-page URL; selecting it shows actual coordinates, timestamp and magnitude. **Locate on map** shows a separate brass archived-summary point without replacing the current evidence; **Prepare detail capture** merely populates the Live input. A genuine fresh detailed capture remains an explicit network action. The full source is not a historical version archive, and a different event ID is not a source revision. A single raw SHA-256 is shared with the Data Lab for independent audit.

**Visual system (new in v0.6):** Obsidian + Pearl surfaces and legible editorial typography, Iris for user actions, Brass for archival-preview/caveat signals and Sage for positive integrity. A standalone mathematical contrast audit tests **nine foreground/background token pairs** against WCAG-derived thresholds (all pass); this is **not** full WCAG certification or measured preference with human users. `prefers-reduced-motion` and mobile layouts are supported. The upgrade is informed by direct UX inspection of the USGS map and official Copernicus Browser workflow descriptions, not copied product branding. Details and constraints: [v0.6 validation protocol](docs/VALIDATION_PROTOCOL_V0.6.md).

**Scientific Core v2 + Evidence Planet (new in v0.8):** A strict new `scientific_core_v2` object distinguishes exact **Raw Diff** from tracked **Semantic Diff**, and separately fingerprints magnitude/location/depth/method. Field-level classifications preserve intermediate adjacent transitions, including **A → B → A**, even when the endpoint looks unchanged. Official-source revision and measured-estimate gates now check *qualified adjacent same-URL publisher-updated captures*. The optional measurement ledger reads `magError`, `magNst`, location/depth error, `net`, `locationSource` and `magSource` directly from source payloads, with missing values labelled rather than invented. New capsules **sign** the v2 analysis addendum; older valid v1 capsules without it still verify. A real WebGL triangulated Earth draws locally bundled Natural Earth coastlines, orienting a decorative source point on the globe; reduced motion and no-WebGL fallback are supported. A restrained atmospheric background and progressively disclosed panels keep the workflow readable. **This is not a hazard/relocation map or a validated physical model.** See [v0.8 validation protocol](docs/VALIDATION_PROTOCOL_V0.8.md).

**Responsive and integrity refinement (v0.7):** Larger desktop evidence typography and touch-sized map/filter controls; a dedicated horizontally scrollable, keyboard-focusable mobile navigation; single-column workflow under tablet sizes, balanced map/evidence widths, reduced empty space in the event card, and mobile-aware source explorer/Data Lab. The **Scientific Change Passport** distinguishes altered scientific measurements (`magnitude`, method, coordinates, depth) from metadata-only publisher record updates; source timestamps are not seismic measurements. The underlying signed `rivraq-evidence-capsule-v1` protocol remains compatible, including its historical gate key, whose name should not be mistaken for proof of a measured change. A live **Run integrity challenge** action creates a clearly fictional signed capsule and verifies that one modified raw source byte causes a cryptographic rejection. ZIP corruption now gives a controlled evidence error, and frontend, CLI and API share a **10 MB compressed input cap**. Source snapshots remain subject to stricter per-member decompression limits. See [v0.7 validation protocol](docs/VALIDATION_PROTOCOL_V0.7.md).

**Live source-data laboratory (v0.5):** an inspectable section now recomputes five magnitude bins, magnitude-method frequencies, and shallow/intermediate/deep geometry counts from a **single original archived 86-event USGS 4.5+ week feed**. Measured magnitude bins are `48, 30, 5, 1, 2`, method counts are `62 mb, 21 mww, 2 mw, 1 mwr`, and depth counts are `60 under 70 km, 20 from 70–300 km, 6 at/above 300 km`. The feed's `horizontalError` and `depthError` fields are missing from all **86 feed summaries**; that **does not** establish the completeness of individual ComCat detail products or the full USGS database. This is descriptive, not epidemiological, a completeness inference, or an earthquake forecast. A compact source-update elapsed-time label is derived from the selected event's two actual source timestamps, not represented as publication delay or source-version count. All displayed bars are generated from `/api/research/quality`, not prefilled chart values.

**Interface (v0.5):** better visual spacing, evidence hierarchy, map-health diagnostics with provider test links, interactive source-point popups, provider-aware attribution, subtle scroll and card motion and reduced-motion accessibility support. Visual animations are decorative; no artificial science metrics or fake earth structures have been created.

The default flow uses **Capture → Understand → Verify** with a concise evidence decision, real-capture timeline and data-quality analysis hidden behind optional research detail. Selecting Live/Import hides stale evidence until a new record is loaded. A formal `claim_admissibility` object is recomputed and signed with each evidence capsule: four gates decide when real revisions, energy-ratio approximations, location significance, or authenticated publisher-origin claims are supported or withheld. A failed gate is not replaced by a made-up confidence score.

**Local durable captures (v0.4):** `rivraq/history.py` stores exact event bytes and capture metadata in `.rivraq-private/captures.sqlite3` next to the extracted project (override with `RIVRAQ_DATA_DIR`). Genuine HTTP captures and user-provided files are **source-scoped**, not mixed into a single assumed publisher revision chain. A source-unique SHA-256 is deduplicated across restarts. Recent previously fetched events appear in the Live workflow without refetching. At most the last eight source views appear in a comparison; earlier database rows are retained, not silently represented as part of the displayed report. Protect the local database as user data and do not publish it with the ZIP.

**Lineage receipt (v0.4):** use *Download source-to-claim receipt* to export conservative [W3C PROV-O](https://www.w3.org/TR/prov-o/) JSON-LD. It labels original-byte hashes, local capture activities and their derived analysis. The receipt **is not signed** and does not prove official USGS origin. For offline integrity, separately download and verify the Ed25519 capsule.

### Evidence Continuum interface and tiny scientific features (v0.3)

- A coherent hero with the product thesis **“Truth needs a trail.”** The atmospheric blue/amber tracers and archive glass capsule are visibly *decorative*. The coastlines, however, are derived from the very same bundled, real Natural Earth polygons used by the interactive source map. No image-generation assets or made-up geographic features serve as scientific evidence.
- An immediate **observation-context ribbon** uses authentic source-declared `nst`, `gap` (degrees) and `rms` (seconds) where present. The archived `us6000ue97` response includes **52 reporting stations, 73° azimuthal gap, 0.85 s RMS residual and `dmin=0.967°`**. These are observation-geometry and residual metrics, **not accuracy scores, calculated confidence intervals or hazard predictors**. Missing values display “Not supplied”, and invalid inputs are rejected.
- **Copy capture reference** creates a transparent, reproducible citation-like note: event ID, source URL, publisher-updated clock, local acquisition clock, original-byte SHA-256, capture provenance and explicit note about whether any real publisher revision was observed. It is a local *capture reference*, not a canonical USGS citation or attestation. Clipboard access needs a secure local browser context/permission.
- A fifth **Source product lineage** accordion shows ComCat product objects with independently specified type, contributing source, code and update time, parsed from the saved original bytes. The captured real response has one `origin` product record and one `phase-data` product record, **not two old versions of the event**. This prototype displays up to 48 well-formed product objects, not a complete historical source graph.

Primary source documentation: [USGS event terms and feed formats](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php), [ComCat product version semantics](https://earthquake.usgs.gov/data/comcat/products.php), and [USGS processing format field units](https://github.com/usgs/earthquake-processing-formats/blob/master/format-docs/LocationResult.md). The interface uses HTML/CSS/vanilla JS with MapLibre GL for the optional external online 2D atlas, **native WebGL without an engine for the decorative 3D hero**, and native SVG for the offline fallback. No paid AI credits.

## Command-line independent offline verification

After installing dependencies once, execute from the extracted project root:

```bash
python -m rivraq.verify_offline path/to/evidence.zip
python -m rivraq.verify_offline path/to/evidence.zip --trusted-public-key path/to/pinned_public.pem
```

With no independently trusted public key, a capsule may report **valid signature but signer not trusted**. A `pem` from *inside the same ZIP* is **not** independent trust evidence. Export the signing key separately and confirm its fingerprint out-of-band.

## Honest mathematical scope

- SHA-256 of exact original source bytes; Ed25519 signature on a domain-specific sorted-JSON manifest byte protocol **not** RFC 8785 JCS.
- WGS84 inverse geodesic (Karney, GeographicLib) in km when dependency available; a **labelled** spherical Haversine fallback otherwise. Neither result establishes geolocation uncertainty, statistical significance or a shaking footprint. Missing location uncertainty ≠ zero.
- Approximate relative seismic-energy estimate `10^(1.5 * ΔM)` **only** for both magnitudes of the same recognized moment-magnitude method; not shaking intensity, future hazard or actual physical change.
- If source did not supply magnitude, depth, uncertainty or a second genuine capture, the app **withholds** claims. It never invents those values.

## Evidence, research and tests

- [Research master record](docs/RESEARCH_MASTER_2026-11-29.md): primary sources, derivations, experimental hypotheses, threat model, known errors and competition plan.
- [v0.8 validation protocol](docs/VALIDATION_PROTOCOL_V0.8.md): strict source-qualified adjacent comparisons, raw versus semantic fingerprints, source-reported error and method fields, signature compatibility, 3D fallbacks, falsification matrix and QA caveats.
- [v0.7 validation protocol](docs/VALIDATION_PROTOCOL_V0.7.md): evidence ZIP hardening, scientific/metadata distinction, responsive viewport acceptance matrix, actual test outcomes and remaining device/source gates.
- [v0.6 validation protocol](docs/VALIDATION_PROTOCOL_V0.6.md): real source explorer, no-WebGL map fallback, official UX benchmarks, cited scientific visualization research, formal palette contrast audit, map service policy and explicit QA gaps.
- [v0.5 validation protocol](docs/VALIDATION_PROTOCOL_V0.5.md): fixed MapLibre integration failure, alternate tile providers, numerical source-derived data laboratory, risk boundaries and QA status.
- [v0.4 validation protocol](docs/VALIDATION_PROTOCOL_V0.4.md): historical design assumptions and original released limitations; the v0.5 document supersedes the failed CDN implementation.
- [Raw data provenance ledger](data/README.md): exact URLs, SHA-256, captured local clocks, field missingness and data-sampling limitations.
- Research dataset audit at `/api/research/quality` and in the dashboard: **86 distinct** archived 4.5+ USGS events, `mb:62`, `mww:21`, `mw:2`, `mwr:1`; **86/86** lack both horizontal and depth error fields. This describes **only this captured week feed**. Computed from archived bytes by `data_quality.py`, not hardcoded into UI.
- Test runner: `python -m unittest discover -s rivraq/tests -v` (**94** Python logic/API/tamper/map packaging/scientific-core checks as of v0.8); optional JS DOM interactions with isolated test-only `jsdom`: `node rivraq/tests/test_catalog_dom.cjs`, `node rivraq/tests/test_raster_dom.cjs`, `node rivraq/tests/test_claim_dom.cjs` and `node rivraq/tests/test_globe_dom.cjs` (the last uses a mocked GPU). The token contrast audit now covers **14 static opaque color pairs**, not composited gradients. Optional Playwright viewport emulation at widths **320/390/768/1024/1440/1920**: `python -m rivraq.tests.visual_responsive_qa <local-startup-URL>`; this requires a *working Chromium binary*, not just a launcher script. It is **not** a claim of real-device QA.
- API documentation while running: `/api/docs`.

**Not yet completed for submission:** at least two *genuine* observed changed source captures for one real event, representative longitudinal cohort, validated WGS84 runtime on target Windows install, high-detail offline regional vector+DEM assets, independent user study, **on-device Windows browser QA of real online map tiles**, hosted ≤3-minute demo, public GitHub and final eligibility/rules check. No empirical superiority, official endorsement or prize win is asserted.
