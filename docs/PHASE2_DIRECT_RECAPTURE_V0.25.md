# RIVRAQ v0.25 — Original-HTTP Reconciliation & Blind-Review Gate

**Acquisition date:** 2026-11-30 UTC. **Scope:** the *previously frozen* 24-event
November reconnaissance sample, **not** the prospective December holdout.
**Status:** original-byte recapture and content reconciliation complete;
external accuracy validation **not** complete.

## 1. Research question and unit of analysis

Can the 24 earlier *browser-extracted text* records be reconciled to separately
observed original HTTPS response bodies from the official USGS ComCat API,
without treating formatting differences as scientific revisions or claiming
the USGS authenticated our local files?

- **Sampling unit:** one distinct earthquake event ID from the frozen
  `2026-11-15` to `2026-11-22` UTC browser-transcript selection.
- **Acquisition unit:** one exact HTTP 200 body for
  `https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=…&includesuperseded=true`.
- **Nested correlated units:** source/type/code/updateTime product-version
  objects. These are **not** additional independent earthquakes.
- **Not estimated:** general population accuracy, false-support probability,
  scientific significance of a revised earthquake location, USGS digital
  signature, and prospective held-out Claim Engine performance.

The [official API definition](https://earthquake.usgs.gov/fdsnws/event/1/)
states that `includesuperseded` includes superseded and deleted products and
cannot be combined with `includedeleted`. The
[ComCat product documentation](https://earthquake.usgs.gov/data/catalog/products.php)
defines product-version identity by source, type, code and update time.

## 2. Observed result, with exact denominators

| Source/provenance check | Observed | Meaning |
| --- | ---: | --- |
| Fixed event IDs selected before recapture | 24 | No replacements after acquisition attempts |
| Direct original HTTP bodies saved | **24 / 24** | Each has its own content-addressed local `.geojson` and receipt |
| Receipts with observed HTTP 200, GET, exact URL and no redirect | **24 / 24** | Locally observed transport metadata, not USGS signatures |
| Distinct raw response SHA-256 values | **24** | 24 separately hashed retained event bodies |
| Exact original bytes equal to old *web-extracted text* | **0 / 24** | Not proof of changed scientific content; whitespace/serialization may differ |
| Decoded JSON structurally equal | **24 / 24** | Canonical decoded JSON matches for the same event IDs |
| Comparable nested product versions in each corpus | **436** | Total nested versions across 24 events, not 436 events |
| Product identities newly added/missing | **0 / 0** | No structural version-identity divergence in this comparison |
| Same-version JSON payload differences | **0** | None observed in the 436 compared objects |
| Independent human adjudications | **0** | This experiment is **not** an externally labeled accuracy study |
| New December prospective selected/captured holdout events | **0** | The separately planned sampling frame has not yet ended |

The old package was validated unchanged by local manifest SHA-256 replay;
`phase2_reconcile.py` now explicitly accepts its historical manifest schema
from before `source_acquisition_grade` was introduced. No frozen source bytes
or prior manifest fields were rewritten or silently promoted to an authenticated
source grade. The source archive and the direct reconciliation report retain
the exact original-response SHA-256 values for every event.

**Interpretation:** `24/24` JSON agreement is strong evidence that the earlier
extracted *data content* was faithfully represented at the two observed
timepoints, **for these 24 cases**. It is not a proof that those old text bytes
were the original HTTP octets, nor that the official provider signed this
evidence, nor that future/new events will agree.

## 3. Reproduction and independent audit

From the directory above the `rivraq` Python package:

```bash
python -m rivraq.tools.phase2_reconcile \
  --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip \
  --captures rivraq/.rivraq-private/phase2-direct/captures \
  --output rivraq/.rivraq-private/phase2-direct/new-replay.json
```

The `--output` path must be unused because reports are never silently
overwritten. The separate evidence archive includes the original web ZIP,
all 24 direct HTTP bodies/receipts, a replayable reconciliation JSON, and a
per-file SHA-256 manifest; it can be unpacked without network access.

Three comparisons are deliberately separated:

1. **Raw:** `direct_bytes == web_extracted_bytes`.
2. **Semantic JSON:** both JSON objects serialize identically with sorted keys,
   compact separators and disallowed nonfinite values.
3. **Product lineage:** compare `(source, type, code, updateTime)` and canonical
   JSON of the matching product objects, with counts of added/missing/differing
   units. Event summary and geometry are compared separately.

The reconciling code now rejects saved receipts with missing/wrong request
method, redirect observation, HTTP status, effective URL, capture clock,
publisher-attestation flag, or response-header metadata; simple self-reported
receipts remain locally recorded evidence, not cryptographically attested USGS
origins.

## 4. Separate prospective blind review — **NOT YET PERFORMED**

The actual prospective validation protocol remains independent of the
reconciled November cases. It samples a *new* frame for
`[2026-12-05 00:00 UTC, 2026-12-10 00:00 UTC)` after the window closes,
using the fixed seed and event-cluster selection rules. Starting v0.25, a
capture receipt timestamp **before** the exclusive end of that window is
rejected as an incomplete sampling frame. Timestamp evidence still depends
on the local machine clock; it is not third-party preregistration.

After the frozen December frame and selected direct HTTP bodies exist:

1. Audit every selected receipt, response hash and event ID; retain failures,
   do not replace inconvenient events with easier ones.
2. Generate source-only `reviewer-workbook.html`, cases CSV and **blank**
   reviewer/adjudicator sheets; the workbook contains no engine predictions.
3. Obtain two human reviews **independently** under one signed-off protocol;
   do not share engine outputs or the other reviewer's labels before freezing.
4. Have a separate adjudicator document conflicts and rationale; preserve
   self-reported identities, role constraints and any credentials evidence.
5. Only after the genuine human labels exist, replay the Claim Engine and
   report claim-row and earthquake-cluster denominators separately, including
   false-support counts, agreement and uncertainty limitations.

**Stop condition:** no real independent labels means **no external accuracy
number**, regardless of how many synthetic tests or validated source bodies
exist. An external statistician/domain expert should review inference and
generalization limits before making population claims.

## 5. Technical checks and remaining risks

- Python regression run after these changes: **214 passed**, including
  historical-source-archive replay, strict receipt refusal and early-frame
  rejection. JavaScript DOM run: **10 passed**.
- Archived raw source and receipt pairs are locally integrity-checkable;
  upstream authorship is **not** digitally attested.
- Original historical whole-event GeoJSON responses were **not** retrieved;
  superseded nested products are not a complete historical event snapshot.
- Two external reviewers and a distinct adjudicator are **not recruited or
  verified** by software; their independence must be documented externally.
- Real phone/browser pixel testing, public GitHub, hosted URL, video and
  actual Devpost submission remain separate release gates.

**Release decision:** the November reconnaissance provenance gate is **PASS,
WITH PUBLISHER-ATTESTATION CAVEAT**. The independent prospective Claim Engine
validation gate is **BLOCKED — source window/human reviews still pending**.
