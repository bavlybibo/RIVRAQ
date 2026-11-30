# RIVRAQ v0.22 — Phase 2 source admission and retrospective correctness audit

**Status: implementation and local QA completed 2026-11-30; external scientific validation NOT completed.**

## Why this gate mattered

An adversarial review of the older acquisition and bilingual interpretation paths uncovered two substantive defects that local "happy path" testing could miss:

1. **Provenance acceptance gap (high):** research-capture and prospectively sampled-frame tools previously used the default URL opener, which could automatically follow a redirect before inspecting the final URL, and treated a missing HTTP status as acceptable in some branches. This could let a future source file acquire a locally recorded official-source provenance label without positively observing `HTTP 200`. **No evidence was found that the bundled source bodies are altered**; this is an upstream *admission-rule* vulnerability, not proof of historic data tampering.
2. **Arabic interpretation error (high):** a selected `origin` product with a valid earlier version but **incomparable magnitude methods** could show a generic "earlier version missing" sentence. Additionally, some Arabic labels equated any qualified origin estimate change (including magnitude or depth) with a change of the epicenter, although the v4 engine explicitly avoids such a physical claim.

These fixes close two ways in which the scientific message could become stronger, or different, than the actual evidence.

## New acceptance contract

The new `official_http.fetch_exact_json()` is shared by both Phase-2 raw-event and sampling-frame collectors:

| Admission check | Required outcome | Failure action |
|---|---|---|
| Endpoint | Canonical `https://earthquake.usgs.gov/fdsnws/event/1/query?…` | Reject |
| Redirect policy | No automated redirect follow-up | Reject redirected response; no destination fetch |
| Effective URL | Exact same URL as caller's canonical request | Reject |
| Status | Explicit integer HTTP `200` | Reject absent, `206`, `3xx`, string `"200"` or other codes |
| Content-Type | If present, JSON-compatible declared type | Reject HTML/plain text |
| Body | Nonempty and below the applicable 5 MB cap | Reject over-limit or empty |
| Source status | HTTP source only, not publisher-authenticated | Record `publisher_signature_verified=false` |

No successful acquisition result is synthesized on network failure. Local exact-byte SHA-256 and HTTP headers are reproducibility context, **not** upstream publisher signatures or independently timestamped proof.

### Retrospective receipt gate

- New research receipts explicitly record the observed status, exact final URL and no-redirect policy.
- Research profiling now separates **strict** receipts from **older/uncertain** receipts. Existing uncertain receipts are not silently upgraded.
- A Phase-2 holdout source receipt must contain the above acquisition evidence to enter the official-source grade; a manually supplied JSON file stays `USER_SUPPLIED_UNVERIFIED_FRAME` even when its content and event IDs are valid.
- The holdout auditor rejects capture receipts missing observed `200`, exact URL and no-followed-redirect evidence before declaring event coverage complete.
- Practice reviewer packets may still be built from an unverified frozen input, clearly identified as such. **An independent official-source evaluation is blocked** unless the selected frame and captures meet the source admission gates. Repeated simulation is not scientific validation.
- Adjudicator identity must be distinct from both initial reviewers. Identities, credentials and true blinding still require offline coordination and cannot be validated by a CSV file.

Any previously saved local receipt without these newer fields must stay **unverified under the stricter contract**; a new captured source body/receipt in a new research folder is required rather than backfilling or rewriting its old acquisition metadata. This is deliberate preservation of provenance history, not evidence deletion.

### Language repair

Arabic claims now use the actual v4 verdict and selected observations. The user can distinguish:

- `SUPPORTED`: qualified differences in reported origin estimates (which may be magnitude, depth, latitude, longitude or event time).
- `NOT_OBSERVED`: no qualified comparable revision; a formatting or method-only change is not promoted to a changed estimate.
- `INSUFFICIENT_EVIDENCE` with a prior version: the prior version **exists**, but missing/invalid/deleted values or incompatible reported methods block comparability.
- `INSUFFICIENT_EVIDENCE` without a prior version: no earlier included same-product version is available.
- `NOT_APPLICABLE`: a non-`origin` product is not an origin-estimate revision.

These conclusions are descriptive; none proves the earthquake physically moved, a prediction, USGS signing or a statistically significant relocation.

## References independently checked

- [USGS FDSN Event service specifications](https://earthquake.usgs.gov/fdsnws/event/1/) and [USGS API parameter schema](https://earthquake.usgs.gov/fdsnws/event/1/swagger.json): documented GeoJSON queries, `includesuperseded` and deleted-products scope.
- [USGS PDL sending products](https://usgs.github.io/pdl/userguide/sending.html): `(source,type,code,update time)` identifies a version; a `DELETE` is itself a distributed product update.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/): separate acquisition and derivation entities/activities; it does not furnish an upstream digital signature for our locally retained bytes.
- [GenHacks 2026 official rules](https://genhacks-open.devpost.com/rules): submissions must be built after November 1 and are due December 26, 2026 at 5:00 PM Eastern, **December 27 at 00:00 Cairo**. Student, age and eligibility checks remain personal owner tasks.

## What the QA really establishes

The synthetic regression harness exercises missing/noninteger status, `206`, `302`, off-host final URL, unexpected content type, byte bound, empty input, no-redirect construction, a real local HTTP redirect never fetching its target, valid UTC capture clocks, refusal to write failed acquisitions, rejection of ambiguous legacy receipts, source-frame provenance downgrade, and distinct adjudicator rule. **205 Python tests and 10 UI/DOM suites passed locally**. Existing source-body bytes and static judge counts are unchanged.

**Unfinished gates:** The *existing* 24-event external reconnaissance corpus remains third-party web-extracted JSON text, **0/24 direct original HTTP recaptures and 0 independent adjudications**. That corpus is **separate** from the future prospective holdout sampling frame of up to 24 new event clusters. The former can be reconciled by original event ID, while the latter must be newly frozen and acquired under its own protocol. Neither is currently a completed externally adjudicated benchmark. No measured generalization error, confidence intervals, public original-source timestamp attestation, live hosted judge session, physical phone QA or independent source-author verification is claimed.

## Next sequence (do not mark achieved early)

| When | Gate | Evidence that will close it |
|---|---|---|
| Nov 30–Dec 4 | Harden scientific integrity and UX | This v0.22 admission review; full local source/DOM tests; independent device QA remains open |
| Nov 30–Dec 4 | Reconcile existing source reconnaissance | Attempt original HTTP recapture of the **fixed 24 web-extracted event IDs** separately; do not relabel web text as original HTTP bytes |
| Dec 5–10 | Freeze & capture prospective genuine holdout | Official sampling frame and up to 24 **newly selected** event clusters, with fresh source receipts/hashes, independent of the earlier 24-text reconnaissance; no replacement of failed event IDs |
| After complete capture | Two prediction-blind independent reviewers | Separate completed label files, reviewer identities verified outside code, disagreement rationales, adjudication log |
| Before Dec 26 | Judge evidence and delivery | Event-cluster-aware error counts; public read-only hosted demo tested incognito; <=3-minute video; source link, rights/license and final Devpost Submit |

Run all local checks from the directory **containing** `rivraq/`:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.demo.build
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

Run `npm test` inside the project directory. The reuse flag is *not* a fresh `npm ci --offline` installation. Real Chromium screenshot tests and independently administered human-review sessions remain separate criteria.
