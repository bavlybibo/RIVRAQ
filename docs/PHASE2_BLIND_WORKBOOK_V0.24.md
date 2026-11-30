# RIVRAQ v0.24 — Method-Governed Blind Source Review

**Dated:** 2026-11-30. **Status:** reviewer-assistance software implemented
and tested on explicitly synthetic acquisition fixtures. **No real
independent human annotations or newly captured prospective study responses
have been added.**

## Decision: why this gate comes before more visual features

The current critical path to a scientifically defensible GenHacks entry is:

1. Reconcile the fixed 24-event web-extracted reconnaissance corpus with
   strict original HTTP receipts; **currently 0/24 recaptures**.
2. Independently acquire and freeze the *different* prospective official
   Dec 5–10 sampling frame, select up to 24 new event clusters without
   developer-exposed IDs, acquire each selected original source response,
   and retain every failure without replacing event IDs.
3. Present source-only evidence to two human reviewers without exposing
   the v4 Claim Engine's outputs, then independently adjudicate conflicts.
4. Evaluate correlated claim rows grouped by event clusters and publish
   denominators/errors/uncertainty restrictions; never extrapolate from
   the developer-curated reference or the synthetic tests.
5. Only then prioritize public demo polish, full physical-device testing,
   source licenses, video, GitHub and final submission.

Step 3 previously provided only blank CSV rows, source hashes and JSON
pointers. A reviewer needed to locate the precise nested product, inspect
the retained version objects, compare original values without accidental
mixing of different product identities, then correctly match the eight
case identifiers. That manual friction is a **high-risk annotation-quality
failure mode**. It is not evidence of a bug in USGS data or of an actual
mistake by a reviewer; it is an inspectable design risk identified before
the human study is conducted.

## Delivered implementation

`rivraq/review_workbook.py` generates a deterministic UTF-8 static HTML
workbook after `audit_captures()` positively verifies the previously saved
source bodies and exact acquisition receipts. `prepare_blind_review()` now:

1. Reuses the verified source audit when producing the original packet rows.
2. Checks its eight source-question IDs against the separately held
   preregistered review-claim inventory.
3. Displays each selected exact `(event_id, source, type, code,
   update_millis)` **once per event** with the preceding included version,
   if present; **not** an invented earlier complete event snapshot.
4. Displays source-reported product properties in a captioned data table
   with scoped row/column headers, missing/null differentiated, and explicit
   selected/earlier `UPDATE`/`DELETE` status and update timestamps.
5. Includes source JSON pointers, exact raw body SHA-256, locally retained
   GeoJSON link, optional external query link, eight plain-language review
   questions and their `case_id` values. No engine verdicts are calculated,
   predicted or included.
6. Marks imported sampling frames `PRACTICE ONLY` and locally observed
   strict HTTP-200 frames as **locally recorded, publisher-unattested**.
7. Saves an independent local SHA-256 of the workbook. Before scoring any
   labels, the evaluator reconstructs the workbook from the retained
   source, demands byte-identical content and matching digest, then checks
   the case CSV and separate reviewer files. Any content drift fails closed.

The HTML has no scripts, external stylesheets, remote fonts, images,
automatic HTTP requests or form submissions. It carries an inline content
security policy, carefully escapes all source-provided text, and uses a
readable dark palette, responsive two-column claim cards and a nested
scrollable table when a very narrow screen cannot fit all source columns.
These are **code-level accessibility design choices**, not a passed physical
browser/mobile screen-reader test.

**Freeze discipline:** `evaluate_blind_review()` deliberately regenerates
the exact workbook bytes from the current installed implementation. If a
future code/UI release changes the workbook template, an existing completed
review may be rejected *even when the source evidence is unchanged*.
Therefore record and retain the exact source-code commit/release alongside
each review study and evaluate with that pinned version. Do not edit or
regenerate the completed historical workbook just to make a newer version
pass. Template version migration is a separate future protocol decision;
this conservative v0.24 gate preserves original review context.

## Source and sample grain

| Entity | Correct unit | Non-equivalent thing |
|---|---|---|
| Prospective sample | One event cluster / event ID | A product object or claim row |
| Captured evidence | One exact saved GeoJSON response per selected event | Web-extracted text or a synthetic event |
| Selected comparison | Same source/type/code with distinct update millis | Different contributors' unrelated products |
| Review unit | One selected product/version and one claim question | A statistically independent earthquake for each question |
| Human verdict | Two independent reviewer CSV entries plus external adjudication | An engine verdict or fabricated label |

The workbook counts selected targets with an earlier included version and
those without. A blank prior pointer means *none included in this saved
query*, **not** that the upstream historical event never had a prior
revision. No supplied response by USGS is treated as a signed claim about
the correctness of our own code.

## Falsification and integrity checks

- Existing full Phase-2 suite still rejects incomplete source capture,
  altered raw bytes, missing HTTP status, redirection, unverified sampling
  frame scoring, mismatched reviewer packet and improper adjudicator IDs.
- New synthetic tests render a single-version example without inventing
  an earlier product, show nonzero and missing source fields as distinct,
  verify all eight prompts/IDs and label the unverified frame as practice.
- A deliberately malicious product-property value containing an `<img>`
  error handler and a case ID containing `<script>` remain **escaped text**,
  never executable markup. The CSP forbids scripts/network subresources.
- Swapped source JSON pointers, nonexistent event references or differing
  update times inside one 8-claim group fail rather than showing a mixed
  or forged comparison.
- A modified saved HTML workbook blocks `evaluate_blind_review()` even
  if all CSVs are otherwise filled, unless the original source-generated
  byte-identical workbook is restored.
- Source hash, case IDs and workbook bytes remain reproducible across
  repeated runs from identical saved source input. The local hash proves
  *consistency with this package*, not publisher authenticity or prior
  public commitment to the review.

The positive test corpus uses synthetic event IDs with an **explicitly
mocked** HTTP response object plus one real archived ComCat response copied
under those synthetic identifiers. No mock capture is packaged as new USGS
acquisition evidence, and no model-generated reviewer label enters the
public study.

### Local executed gates (Nov 30)

| Gate | Recorded result | Valid scope |
|---|---|---|
| Complete Python source/API/research suite | **211 passed** | Includes 3 new synthetic workbook protocol tests |
| Frontend Node DOM/state suite | **10 passed** | No real browser layout |
| Live HTTP application smoke | **PASS**, all 8 routes and signed-passport checks | Same execution environment, private loopback |
| Reviewer-workbook opaque palette | **5/5** explicit pairs ≥4.5:1 | Static sRGB tokens only |
| Relocated ZIP source QA | **211 Python, 10 DOM, 182 source files verified**, full and read-only local servers both respond | JavaScript test dependencies reused from current installation |
| Chromium desktop/phone layout | **NOT TESTED** | Local executable absent and cloud browser isolated from loopback |
| Real external reviewer and original-source holdout | **NOT CONDUCTED** | No real independent sampling/reviewer claims |

The separate strict offline npm install check previously failed because an
`xmlchars` archive was missing from the local npm cache; no fresh offline
`npm ci` success is implied. `--reuse-local-js-test-deps` verifies only the
relocated source and tests using the present machine's test dependency tree.

## Primary literature and design rationale

- [USGS ComCat — How Products Work](https://earthquake.usgs.gov/data/catalog/products.php):
  versions share `source`, `type`, `code`; distinct update times select
  versions, while preferred products and source contributors are separate
  concepts. The workbook does not show unrelated types as revisions.
- [USGS Product Distribution System Overview](https://usgs.github.io/pdl/userguide/system_overview.html):
  source/type/code/update identities, multiple contributing networks,
  product updates/deletions and the original distributed product scope.
- [W3C WAI Tables Tutorial](https://www.w3.org/WAI/tutorials/tables/):
  caption, `th`, and `scope` express the relationship between original
  field names and side-by-side observations to assist navigation.
- [Cohen (1960)](https://doi.org/10.1177/001316446002000104):
  nominal inter-reviewer agreement is calculated *later*, only when
  distinct human choices exist; the workbook itself contains no labels.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/):
  retaining explicit source/derivation context does not authenticate
  USGS as the signer of our exported proof.

## What remains open / do not declare done

- 0/24 direct HTTP original-response recaptures of fixed reconnaissance.
- 0 new event clusters acquired from a separately frozen prospective
  original HTTP frame; the Dec 5–10 window has not begun.
- 0 actual blinded external reviewers/adjudicators or credential/consent
  proofs. The software checks CSV structure, not real human independence.
- No event-cluster-aware generalization error claim or uncertainty band.
- No real browser-pixel/physical-device review of this new standalone HTML
  in the current local cloud sandbox, and no public hosted judge URL.
- Owner still selects original code license and finishes GitHub, video,
  student/region eligibility, complete Devpost form and final Submit.

**Gate status:** source-only reviewer preparation ready **for controlled
practice and eventual genuine future capture**. The external scientific
study and publication-submission gates remain **open**.
