# RIVRAQ — Codex project handoff and engineering specification

**v0.29 current production:** `static/dashboard.html` loads the bilingual
Evidence Atlas (`evidence_atlas.js/.css`). Margin & Meridian is the implemented
direction; retain it and the existing application. Source/product/version is
shared through `product_history.js`; map/revisions/evidence/export use that
identity. `evidence_atlas.py` supplies unsigned Frontier and adjacent-version
claim stability without changing v1–v4 signatures. Full legacy tools are a
named optional disclosure, not a second demo. See `V029_PRODUCT_AUDIT.md`,
`V029_DESIGN_RESEARCH.md`, `V029_SCIENTIFIC_METHODS.md`, `V029_RELEASE_GATE.md`.

On 13 December the user authorized official V2 collection. Twenty-four events
were captured privately with strict receipts; 192 blank source-only reviewer
cases were generated without predictions. No labels or accuracy results exist.
The protocol and November files remain unchanged. The original November
24-response archive is not available in this workspace for fresh replay.
See `V029_DECEMBER_COLLECTION.md` for dates, hashes and limitations.

**v0.28 update:** real Windows Chromium gates and corrective work are recorded
in `ENGINEERING_SCIENTIFIC_AUDIT_V0.28.md`. Future scoring uses the amended
`RIVRAQ-P2-DEC2026-V2` December event protocol; the original v0.17 proposal and
November result files remain historical. Physical devices, genuine external
reviews and hosted CI remain separate gates. Earlier test counts below are
dated checkpoints, not the current release result.

**Baseline:** v0.26 scientific core, 30 November 2026. **Scope of this file:**
portable team context, architectural map, product requirements and acceptance
criteria. This is not certification, peer review or an external scientific
accuracy report. The current release's change log is in `README.md`.

## 1. Why RIVRAQ exists

Public scientific records can be updated, superseded or deleted. A user who
notices a changed earthquake estimate needs to know **which source product
version actually changed, what data supports that statement, what cannot be
inferred, and how to preserve inspectable evidence for another person**.

RIVRAQ's differentiator is an **evidence-limited workflow**, not another
earthquake map or AI-generated explanation. The core loop is:

1. Inspect preserved ComCat event/product source bytes.
2. Choose a same-source/type/code chain and two *observed included* versions.
3. Show raw-vs-semantic differences and field/method-qualified comparisons.
4. Convert narrow source claims into verifiable, explainable evidence verdicts.
5. Export and independently replay locally signed Evidence Passports; disclose
   missing evidence and trust limits.

Do not merge this project concept with past unrelated projects, including
INSIDR. Do not automatically add AI or cloud dependencies.

## 2. Architecture and ownership

| Layer | Main paths | Ownership / boundary |
| --- | --- | --- |
| Local service | `app.py`, `launcher.py` | Loopback-only FastAPI; OS-selected free port; bounded public data access |
| Full product UI | `static/dashboard.html`, `static/evidence_atlas.js`, `static/evidence_atlas.css` | Eight compatible routes, AR/EN, shared evidence journey, offline geography |
| Geographic view | `static/atlas.js`, `static/hero_globe.js`, `static/data/`, `static/vendor/` | Real map provider activated by request; offline map/globe fallback; not hazard prediction |
| Judge experience | `demo/index.html`, `demo/app.js`, `demo/data.json`, `demo/launcher.py` | Read-only 3-step source-derived walkthrough; no private key |
| Source ingestion/history | `official_http.py`, `comcat_revisions.py`, `comcat_store.py`, `research_capture.py` | Exact received response, receipt, source identity, version history |
| Science and claims | `science.py`, `scientific_core_v2.py`, `scientific_core_v3.py`, `claim_passport.py`, `claim_survival.py`, `evidence_criticality.py` | Method-aware, conservative claims; never claim physical event significance without support |
| Signed evidence | `capsule.py`, `provenance.py`, `verify_offline.py` | Local integrity and key trust; no USGS publisher signature asserted |
| Research method | `phase2_holdout.py`, `human_validation.py`, `review_workbook.py`, `tools/phase2_source_quality.py` | Retrospective source quality separated from prospective blind adjudication |
| Quality gates | `tests/`, `tools/codex_qa.py`, `tools/fresh_environment_qa.py`, `tools/release.py` | Unit, DOM, HTTP, optional real Chromium, package replay |

The route map is **Overview → Explore → Compare → History → Passport → Lab →
Verify → Research**. Not every user must visit every route. Judge flow must
remain short: choose an event → observe the change → inspect why the claim is
supported/withheld.

## 3. Data and trust boundaries

| Data set | Exists? | Valid use | Inadmissible use |
| --- | --- | --- | --- |
| Three pinned curated demo histories | **Yes** | Demonstrate actual included product versions and source-bound reasoning | Claim full historical event reconstruction |
| November 24-event direct-USGS source-only archive | **Historically reported; original archive unavailable here** | Historical results only until original bytes/receipts supplied | Claim fresh replay or external predictive accuracy |
| Browser-extracted November reconnaissance texts | **Yes, separately distributed** | Compare semantic JSON with original-source bytes | Claim byte-for-byte original HTTP preservation |
| December 5–10 event-frame/receipts | **Yes, privately captured Dec 13 under fixed V2** | Blinded review preparation, exact-byte integrity replay | Tune rules, claim human validation or substitute November cases |
| Two independent blinded raters + independent adjudicator | **No** | Future external evidence evaluation | Invent ratings, consensus or Cohen's kappa result |

Source chain identity is `(source, type, code)` **within the retained event**.
The revision timestamp/status is evidence about a product version, not a
complete previously published event response. Event count (24) and nested
version count (436) have different sampling units. Compare magnitude values
only if the recorded measurement methods admit comparison; missingness and
deletion are not numeric changes.

### Scientific claim families

- `source_change`: three source-dependent, testable change claims.
- `local_integrity_control`: one deterministic local byte/hash replay check.
- `fixed_scope_guardrail`: four WITHHELD-by-design claims about whole-event
  history, relocation significance, upstream publisher identity and linked
  product contents. These must not inflate model accuracy.

For observed family `g`, the descriptive false-support fraction is

\[
F_g=\frac{\#\{i\in g: \hat y_i=SUPPORTED,\ y_i\ne SUPPORTED\}}
          {\#\{i\in g:\hat y_i=SUPPORTED\}}.
\]

Report `null` if denominator is zero. Event-cluster denominators remain
separate; do not imply IID confidence intervals from multiple claim rows.
Full method and limitations: `PHASE2_QUALITY_AND_EVALUATION_V0.26.md`.

## 4. User-facing requirements

| ID | User problem | Minimum verifiable acceptance |
| --- | --- | --- |
| UX-01 | First-time visitor doesn't know where to begin | One clear primary investigation path; empty/error/provenance states understandable in AR and EN |
| UX-02 | Geographic context is hard to read | Real basemap when explicitly requested and available, named map layers/attribution, usable offline fallback and honest uncertainty |
| UX-03 | Too much density on narrow screens | 320–1920 CSS pixels without horizontal overflow; long labels wrap; 44px-equivalent touch target where feasible |
| UX-04 | Arabic text and interaction are confusing | Correct RTL layout, sensible bidi isolation for hashes/IDs, keyboard/focus/navigation compatibility |
| UX-05 | Motion distracts or causes discomfort | Respect `prefers-reduced-motion`; no essential information behind 3D/motion |
| UX-06 | User cannot tell evidence from assertion | Every claim has verdict, precise source/version pointer, missing-evidence explanation and export path |
| UX-07 | User wants quick local evaluation | Free-port automatic one-click launch and read-only judge demo, with no Kiro, paid API or account dependency |

Do not add motion, 3D effects, map overlays or experimental features without a
demonstrated task benefit, performance budget and fallback.

## 5. Scientific and security requirements

| ID | Requirement | Fail condition |
| --- | --- | --- |
| SCI-01 | Source receipts identify canonical HTTPS URL, final exact URL, 200 status, UTC capture, source bytes and SHA-256 | Missing/contradictory receipt silently accepted |
| SCI-02 | Raw-byte, semantic and qualified-field differences remain distinct | UI labels ordinary reformatting as new science |
| SCI-03 | Product-version lineage and deleted/missing/method-incompatible values preserved | Revision fabricated or missing treated as zero |
| SCI-04 | Signature verifier separates package integrity, local public-key trust and upstream authenticity | UI claims USGS certified package |
| SCI-05 | External prediction evaluation is prospective, blinded and family/event-aware | Self-labeled cases or fixed guardrails reported as verified model accuracy |
| SEC-01 | Local-only server, bounded imports and outbound-source allowance | Unexpected remote bind, redirect-follow, SSRF or huge unbounded response |
| SEC-02 | Package contains no local private key, signing credential, reviewer PII, `.env` or personal DB | Sensitive material in release ZIP |
| REP-01 | Release ZIP reopens elsewhere and verifies file hashes | Existing filesystem path or untracked dependency required for run |

## 6. Current evidence status (30 November)

**Observed:** 24 preserved original-response/receipt pairs in the separate
November archive; 17/24 events have included previous products, 12/24 have
included origin comparisons, 436 nested versions, 81 revised chains and 7
deleted versions. These are descriptive source observations.

**Verified locally as of v0.26:** 217 Python tests, ten Node DOM suites,
relocated local ZIP/package and loopback HTTP smoke. **Not completed:** real
Chromium screenshot gate in this environment, physical Android/iOS review,
new prospective cohort, actual independent scientific review, public CI or
hosted demonstration. Later `RIVRAQ_CODEX_QA/REPORT.json` may supersede
  engineering test counts but must not erase scientific missingness. The first
  executable Codex gate observation is in `CODEX_QA_BASELINE_2026-11-30.md`.

## 7. Work order — no arbitrary feature creep

1. **P0 — Visual truth gate:** run real browser matrix and inspect screenshots;
   fix blocking overflow, contrast, focus, map/planet visibility, RTL.
2. **P0 — Evidence clarity:** make each claim traceable and keep missing data
   explicit. Reject UI wording that overstates science.
3. **P1 — External study:** complete separate prospective frame after UTC
   window, directly capture original responses, collect and adjudicate genuine
   blinded expert ratings, then report family-level errors.
4. **P1 — Judge readiness:** public repo/license, transparent source link,
   hosted read-only demo, 3-minute English walkthrough and submission review.
5. **P2 — Refinements only with measured benefit:** performance, offline
   accessibility and researcher-assisted workflows. Run the same gates after
   each change.

## 8. Competition constraints

GenHacks 2026 is a student hackathon. Current supplied rules describe a new
project built within the Nov 1–Dec 26 window, an Open track, GitHub source,
up-to-3-minute demo video, Devpost project writeup and a final submission.
Impact, Technical Execution, Creativity and Presentation each count for 25%
in the supplied rubric. Recheck live official terms at submission time:

- [GenHacks overview](https://genhacks-open.devpost.com/)
- [GenHacks full rules](https://genhacks-open.devpost.com/rules)
- `GENHACKS_SUBMISSION_CHECKLIST.md`

Individual student/age/territory/prize eligibility and submission actions
require the actual participant. A draft project is not final submission.

## 9. Codex handoff prompt

Open the **`rivraq/` Git repository root**, ensure `AGENTS.md` is present,
then give Codex this request:

> Read `AGENTS.md`, `docs/CODEX_PROJECT_HANDOFF.md`,
> `docs/CODEX_TEST_PLAN.md` and `docs/CODEX_SKILLS.md`. First run the baseline
> scientific, DOM and HTTP QA. Then execute `$rivraq-visual-qa` with a real
> local Chromium and inspect screenshots in Arabic and English. Prioritize
> P0 scientific overclaims, blocked map/RTL/focus flows and actual overflow.
> Make minimal tested fixes, re-run the gate and report PASS / FAIL / BLOCKED,
> with exact routes, screenshots and source references. Do not fabricate any
> external review or prospective accuracy result.
