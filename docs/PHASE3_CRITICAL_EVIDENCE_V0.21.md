# RIVRAQ v0.21 — Critical Evidence Inspector / bounded sensitivity analysis

**Research status:** local implementation and regression QA, **not** peer-reviewed discovery, external validation, or independently verified publisher attestation. Nov 30, 2026.

## The user question

"The product version changed; which conclusion would stop being justified if a specific supporting record or measurement disappeared?"

Version 0.20 replayed reported values across included versions. This iteration adds an **explicit counterfactual missing-data stress test**, presented next to the Evidence Impact Graph. Its purpose is a *diagnostic of our own limited deterministic inference rules*, not a mathematical statement about causal dependencies in earthquakes.

The new `/api/passport/criticality/{event_id}` endpoint and read-only `demo/data.json` both use the source's actual selected product and the exact v4 Passport engine. The dashboard binds both HTTP results by the **same original-response SHA-256**; if the source changes while responses are in flight, it declines to display a mismatched sensitivity verdict. The static judge journey is built offline from the three pinned real USGS response bodies without private signing credentials.

## Operational definition

Let \(S\) be the unchanged saved source response, \(c\) one of the three tracked *source-level* claims, and \(f_c(S)\) the deterministic v4 claim verdict, **not** the truth of a geophysical hypothesis. For each permitted removal operation \(a_i\), construct an **ephemeral** synthetic response \(S_i' = a_i(S)\). We report:

\[
L_i=\{c: f_c(S)=\mathrm{SUPPORTED}\;\wedge\;f_c(S_i')\ne\mathrm{SUPPORTED}\}.
\]

- The source body is copied in memory. The original bytes, pinned SHA-256, saved source file, signed Passport and data archive are untouched.
- Run one removal at a time: the **immediately preceding included same-source/type/code product object**, or one selected comparable estimate field on the earlier/selected side.
- Only fields **already qualified by v4** can be removed in field tests; magnitude method-only changes, formatting-only changes, deleted product measurements, nonfinite/unavailable values never become qualified inputs by merely being enumerated here.
- At most one prior-product knockout and two sides × up to five named origin fields; result is bounded to **11** synthetic scenarios, even if other untracked properties exist.
- Recompute the *same* v4 rules for each transient copy. Compare only `same_product_revision`, `tracked_property_revision`, and `origin_estimate_revision`; do **not** compare `raw_body_integrity`, whose meaning would be tautological for newly reserialized synthetic bytes.
- Report `UNASSESSABLE` if a synthetic input fails the scientific contract; do not silently equate it with no effect. When no earlier included version exists, report zero assessed scenarios, not fabricated history.
- Each result carries the original SHA-256, selected product identity, original JSON Pointer, scenario kind, explicit `synthetic_input`, baseline verdicts, *hypothetical* verdicts, and exact set of previously supported claims that lost support.

**Critical caveat:** if *two fields* independently qualify under the rule, removing either single field may leave the combined `origin_estimate_revision` supported by the other. That demonstrates the **Boolean rule's sensitivity under one deletion**, not independence of physical measurements, scientific robustness across all missing-data patterns, or proof that the upstream observation was true. Removing the prior product may expose a still-earlier included product; it is not necessarily equivalent to an unavailable prior-event record.

## Sources, relevance and boundaries

| Source | What it supports | What it does not support |
|---|---|---|
| [USGS — How products work in ComCat](https://earthquake.usgs.gov/data/comcat/products.php) | Separate source/type/code/version objects; product properties and linked file metadata. | Earlier complete event-state reconstruction, publisher signing of our ZIP, or observed geophysical relocation. |
| [USGS PDL — System overview](https://usgs.github.io/pdl/userguide/system_overview.html) | Product identity includes source, type, code and update time; different contributors and product types coexist. | Treating different product types as interchangeable scientific measurements. |
| [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) | Data-quality measurements and provenance should have explicit, documented meaning and context. | A standardized W3C endorsement of our own new scenario metric; this prototype does **not** claim DQV conformance. |
| [W3C PROV-O](https://www.w3.org/TR/prov-o/) | Conceptual distinction between source entities, processes and generated interpretations. | Upstream-issued source attestations. |
| [NIST TN 1830 — Software performance measurements](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1830.pdf) | Experimental results and robustness depend on tested settings; sensitivity is a bounded, question-specific probe. | General performance or accuracy extrapolation from limited test scenarios. |
| [Sensitivity Analysis and Model Validation (NCBI Bookshelf)](https://www.ncbi.nlm.nih.gov/books/NBK543636/) | Sensitivity analysis and validation answer distinct questions about assumptions/generalizability. | Evidence that an unvalidated software system has accurate real-world predictions. |

Our method is **an engineering adaptation** of scenario-based sensitivity testing. It is not a peer-reviewed novel equation, model of earthquake movement, causal intervention, missingness mechanism estimator, or statistical significance test. Its novelty at prototype level is **user-inspectable, replayable claim-rule fragility tied to exact retained product-version pointers**.

## Evidence measured in this release

- **3** archived actual USGS ComCat source responses retained unchanged; **9** selected historical product lineages in the static judge preview. Their version objects within the same response are **correlated**, not nine independent validation samples.
- **25** synthetic removal scenarios generated deterministically from those nine selected lineages: 9/1/1 for the first case, 9/1/1 for the second, and 1/1/1 for the third. These are **not observed USGS revisions** and are never included as real capture records.
- **197 Python tests and 10 JavaScript/DOM suites** passed after implementation. New Python tests address a single critical numeric field, multiple qualifying fields, magnitude-method-only disagreement, deleted product/first-version handling, exact-source immutability, and scoped endpoint failures. JavaScript tests cover bilingual rendering, first-version no-prior behavior, source-hash drift refusal, and source-backed static demo.
- The sample corpus includes an archived real-case depth update from `188.422` to `191` on an `origin` product; deleting its sole eligible field in an isolated test can remove support for the narrower reported-origin-estimate-revision claim. It **cannot** prove earthquake movement or which value is scientifically correct.

## Remaining experimental quality gates

1. Independently recapture the **fixed 24 Phase-2 event IDs** as actual HTTP source bodies with original response receipts; currently **0/24** directly recaptured. Browser-extracted JSON is kept at a lower provenance grade.
2. Freeze human-judge reference labels **without model leakage**, have two reviewers independently label each event and adjudicate disagreements. **0** independent labels at release.
3. Evaluate on source-event cluster units rather than 25 artificial deletion variants; publish denominators, confusion matrix, errors and inter-rater agreement separately.
4. Pre-register multiple-field removal scenarios and missingness assumptions if claiming robustness beyond one-at-a-time rules. Track computational limits and changed-version selection.
5. Run actual desktop/mobile Chromium screen inspection, including keyboard focus, responsive widths, Arabic/RTL line breaks, and source switching while requests race. Passing jsdom DOM contracts is not pixel QA.
6. Obtain a public read-only hosted URL and <=3-minute walkthrough; owner must decide source code license, verify student/region eligibility and finish Devpost submission.

## Reproducibility

From the directory **containing** the `rivraq/` folder:

```sh
python -m rivraq.demo.build
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
python -m rivraq.tools.release
```

Run `npm test` **inside** `rivraq/`. The reuse flag checks relocated app and Node tests using pre-existing package dependencies; unlike a successful strict offline `npm ci`, it is not a fresh dependency installation guarantee. Source files and generated `data.json` are committed with their original source-body files unchanged.
