# RIVRAQ 0.14 — Scientific Evidence Expansion & Evidence Studio

Date: 2026-11-29 · Project: RIVRAQ / GenHacks 2026 · Scope: locally reproducible **development research**, not an earthquake warning product.

## 1. What is genuinely new

1. A fixed five-source-body ledger with SHA-256 identity, literal source URLs, grain and capture-clock limitations (`rivraq/evidence_corpus.py`, `GET /api/research/corpus`).
2. A frozen, hand-curated source-field reference file (`rivraq/data/claim_reference_v2.json`) with **16 annotated selections**, distributed across three independently captured event-response bodies. It was authored separately from the output of the Claim Engine.
3. A **separate raw-JSON validator** of each frozen reference selection: it dereferences RFC 6901-style product paths, checks source/type/code/updateTime, checks the adjacent prior version in the raw product array, and independently checks selected scalar property differences. It does not call the Claim Engine to create expected labels.
4. An error audit of all eight claim decisions per reference selection (`GET /api/research/claim-reference`).
5. Evidence Passport **v2**, signed and recomputed offline, with explicit capture-metadata presence/absence, an impact/dependency graph, and an actionable missing-evidence explanation for each claim. Existing signed Passport **v1** packages remain verifiable.
6. A calm, uninterrupted background across all routes; no ambient background drift, redundant rotating orbits or section-reveal effects. An actual locally sourced 3D Earth remains on the landing page. Responsive graph and source audit are shown separately so the user can understand one question at a time.

## 2. Corpus: source-count and measurement grain

| Original saved response body | Grain | Distinct product versions | Distinct product chains | Multi-version chains | Earlier included product versions |
| --- | --- | ---: | ---: | ---: | ---: |
| ComCat `us6000ue3p` | One `includesuperseded=true` event response | 32 | 13 | 8 | 19 |
| ComCat `us6000ucvm` | One `includesuperseded=true` event response | 24 | 12 | 4 | 12 |
| ComCat `us6000ud6h` | One `includesuperseded=true` event response | 15 | 8 | 3 | 7 |
| Event `us6000ue97` | One saved detailed event view | — | — | — | — |
| 4.5+ week feed | One saved rolling-week **summary feed** with 86 features | — | — | — | — |
| **Total (not 157 independent sources)** | **Five raw response bodies** | **71** | **33** | **15** | **38** |

These counts are bounded by the preserved snapshots and `MAX_CHAINS_SHOWN`, not an inventory of all USGS historical records. Both the one-event view and weekly feed are distinct grains. Product versions are **nested inside** the three ComCat response bodies and correlated within events/products. The rolling-week feed is not an exhaustive spatial, temporal, or uncertainty sample. Source URLs and hashes: [`rivraq/data/README.md`](../data/README.md), `GET /api/research/corpus`.

All five files were downloaded from USGS endpoints and saved before this phase. **No new remote bytes were fetched as part of this phase.** The source response bodies are verifiable against pinned hashes, but their original HTTP headers were not archived. The recorded original local file-write clocks are **not publisher-certified acquisition timestamps**. The v2 export explicitly reports those absent fields.

## 3. Labeled evaluation: experimental unit and formulas

Unit (i): one selected product version, bound to a raw JSON pointer. One such selection produces eight claim verdicts (j). The finite reference set was deliberately chosen to cover:

- first included version → no earlier *included* product;
- actual `origin` scalar revisions;
- non-origin product revisions that **must not** be called origin changes;
- two included versions but no change in tracked scalar fields;
- always-withheld claims for absent full-event archives, publisher attestation, joint covariance/test and linked content bytes.

Each source-case label is a **curator-authored rule interpretation of raw properties**, not an external, blind expert opinion, crowd label or proof of algorithmic generalization. A second raw-JSON parser checks annotation consistency; both use the same documented policy and therefore are not wholly independent scientific adjudicators.

Define reference state \(y_{ij}\), engine state \(\hat y_{ij}\), and number of scored decisions \(N\). The exact mismatch rate is

\[
\widehat{E}_{\mathrm{descriptive}}=\frac{1}{N}\sum_{ij}\mathbf 1[\hat y_{ij}\ne y_{ij}].
\]

For the claim `SUPPORTED`, measure potential false positives, not only agreement:

\[
FP_{\mathrm{supported}}=\sum_{ij}\mathbf 1[\hat y_{ij}=\mathrm{SUPPORTED}\land y_{ij}\ne\mathrm{SUPPORTED}].
\]

**Pinned regression result:** 16 selections × eight claims = **128 judgments**, with **0/128 mismatches** and **0 `SUPPORTED` false positives**. Reference class frequencies: 37 `SUPPORTED`, 14 `INSUFFICIENT_EVIDENCE`, 3 `NOT_OBSERVED`, 10 `NOT_APPLICABLE`, 64 `WITHHELD`.

This is **descriptive agreement on a small purposive development sample**, *not* independently measured sensitivity/specificity, a statistically precise 100% accuracy estimate, or an expected future error rate. The 128 decisions are strongly correlated and in several classes mechanically constant by policy. One cannot attach a binomial uncertainty interval treating them as 128 independent trials. There are just **three underlying product-history response bodies**. The absence of a measured error here leaves serious selection bias and unseen failure modes.

The reference is fixed at version 2 and failures are intentionally loud if raw file hash, JSON pointer, product identity or manually annotated verdict no longer agree with the raw source. Engineers can run:

```bash
python -m unittest rivraq.tests.test_evidence_v2 -v
python -m unittest discover -s rivraq/tests -q
```

### Credible next scientific validation (NOT completed)

1. Pre-register scope and inclusion/exclusion criteria; sample fresh independent ComCat events across distinct time windows, networks, product types and revision densities; explicitly avoid choosing only known successful changes.
2. Preserve raw source bytes, observed HTTP status, response headers, retrieval clocks, acquisition route and JSON pointers for each new capture. Attest the **local receipt** distinctly from independently authenticated publisher signatures.
3. Ask two trained reviewers **blinded to Claim Engine outputs** to label source-bound claims independently; record disagreements and resolve them via adjudication. Report inter-rater agreement, disagreements and ambiguity rather than silently replacing labels.
4. Freeze a holdout test set before changing the engine; evaluate at both claim and **cluster/event** levels. Report confusion by claim and product type, supported false positives, abstention/withholding, missingness and sample size; if event clusters are sufficiently numerous, use cluster-aware confidence intervals and sensitivity analyses.
5. Run a preregistered user study testing whether the dependency graph reduces unsupported conclusions and improves evidence-gap understanding. Log time-to-answer, task completion and comprehension errors; randomized allocation and accessible testing are needed before asserting UX effectiveness.

NIST evaluation and independent-review rationale: [AI RMF MEASURE](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/) and [NIST AI trustworthiness characteristics](https://airc.nist.gov/airmf-resources/airmf/3-sec-characteristics/). They guide research design; RIVRAQ is a deterministic rules engine, **not an AI model**.

## 4. V2 passport and export contract

- `schema`: `rivraq-claim-evidence-passport-v2`.
- `subject`: event ID, contributor, type, code and selected update time; previous included version time only when present.
- `original_response`: exact source URL, original raw-body SHA-256, byte count and local provenance **label** (not upstream authentication).
- `capture_metadata`: redundant source hash/byte count for easy display, local capture clock/basis, `acquisition_class`, observed HTTP status/retrieval method **or null when not recorded**, preserved response headers **or an empty object**, and explicit unverified publisher signature.
- `claims[]`: original deterministic gates plus an `evidence_gap` object with `needed`, `next_action`, `why_it_matters`, `is_unverified_or_missing`.
- `evidence_impact_graph`: 17 nodes for evidence/conditions/claims, 12 typed **dependency** edges (`required_or_scope_evidence`), a clear non-causality statement. Its nodes model *the rule engine’s reasoning*, not upstream relationships between seismic phenomena.
- `provenance_graph`: local PROV-O entities/activity derivation view; not upstream-issued IDs.
- `manifest.json`: signed canonical SHA-256 values and local signer notice; Ed25519 signs the local manifest. ZIP contains original source bytes, passport, local public key and signature. v1 bundles remain supported by offline verifier and their historical exact passport byte contract is maintained.

**Threat model:** re-signed manipulated claim output is rejected by verifier-side re-derivation from raw bytes. A local signer may, however, have stored invented/modified acquisition headers, origin labels or local clocks; the local key cannot validate those upstream. The verified result is **local integrity and deterministic replay**, not independent source authenticity or earthquake significance. The signature and graph are not scientific inference engines.

## 5. Claim impact user journey

1. Open **History** → choose one pinned ComCat event → choose a product chain and exact version.
2. Open **Passport**; the already-selected claim passport persists across routes. A three-state aggregate summary is explicitly **not a trust score**.
3. In **Evidence Impact Graph**, choose a claim. See source/prerequisite nodes as present or missing → decision state → one actionable requirement and scientific reason. These are documented rule dependencies, not a physics causal graph.
4. Inspect complete claim cards for original JSON pointers and specific needed proofs. Read **Capture Passport v2** for actual vs unrecorded metadata.
5. Export a signed v2 ZIP, or verify an older signed v1 ZIP offline with the same verification endpoint.
6. Open **Research** for source-grain counts, frozen benchmark denominators, complete hashes, case names and limitations. Optional external USGS links do not assert RIVRAQ controls or authenticates that server.

## 6. Accessibility, layout and visual constraints

- A **single fixed, nonanimated CSS background** spans all eight routes; no route-specific hue shifts, ambient-wash animation or page-entry motion. Decorative spinning/rings/trails are suppressed, while the actual 3D globe remains (with a reduced-motion fallback already implemented).
- Stage-2 panels use comfortable max reading widths, 16px base text, 14–16px explanatory UI, fluid grid columns and `overflow-wrap:anywhere` for 64-character hashes and long source identifiers.
- The dependency graph is deliberately **one selected claim at a time**, rendered in semantic text cards with real form controls, keyboard focus and a responsive vertical fallback below 680px. The page does not use a hairball force graph.
- No generated glyph, art or colour is used as a geophysical measurement. Interactive map tiles are still opt-in-by-opening `/explore` and may disclose IP/location viewport to external providers, clearly stated in the map UI.
- Responsive Chromium emulation is a layout smoke test, **not physical iOS/Android, clinical accessibility certification, or a trained-user usability trial**.

W3C source guidance: [WCAG 2.2 text spacing](https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html), [motion from interactions](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions), [PROV-O](https://www.w3.org/TR/prov-o/). USGS primary semantics: [How Products Work in ComCat](https://earthquake.usgs.gov/data/comcat/products.php), [FDSN Event API](https://earthquake.usgs.gov/fdsnws/event/1/).

## 7. Verification checklist and remaining blockers

- Python API/science/security/legacy-compatibility tests and new Stage-2 unit tests.
- All jsdom frontend suites including Stage-2 bilingual interactions and no-header capture display.
- Chromium actual-layout emulation on routes, viewport widths and English/Arabic; test focus, page visibility and overflow. Keep any failed route screenshots as material QA evidence.
- Verify signed v1 and v2 bundle off-network, reject tampered original bytes and claims.
- Validate screenshot result against the intended calm background, visual hierarchy and small-screen readable graph.

Remaining substantive research: **new independently sourced data beyond five archived bodies; blind human annotation; diverse unseen holdout events; live remote capture from Egypt and physical phones; external user-study evidence**. Those require a separate, consented validation effort and cannot be truthfully replaced by deterministic green regression tests.
