# RIVRAQ — Blind external reviewer instructions (Phase 2)

**Protocol ID:** `RIVRAQ-P2-DEC2026-V1`

**v0.26 evaluation distinction:** The eight questions are *not* eight
equivalent predictions. The first is a local hash self-consistency control;
the next three inspect source-dependent changes; the final four are source
scope guardrails normally WITHHELD by design. Do not interpret agreement on
predetermined safety refusals as external Claim Engine accuracy. The scorer
now requires this **exact** protocol ID and one consistent third adjudicator.
See [family definitions and separate denominators](PHASE2_QUALITY_AND_EVALUATION_V0.26.md).

**Project:** independent student prototype; USGS provides underlying public
event data but does **not** endorse the application or these annotations.

**v0.25 scope guard (Nov 30):** The 24 old November reconnaissance events have
now been directly recaptured and reconciled, **but are not the separate
December prospective holdout**. Do not use their 24/24 JSON agreement or any
existing RIVRAQ demo cases as blinded engine accuracy data. Source acquisition
for the planned December frame may only be admitted after its exclusive
`2026-12-10T00:00:00Z` endpoint, with new selected event IDs and strict HTTP
receipts. No real reviewer or adjudicator labels have been collected yet.

## Blinding and task

You are evaluating limited claims about what a preserved ComCat event
response **actually shows**, not whether RIVRAQ is impressive or whether
an earthquake moved. Do not open a RIVRAQ predicted Passport, verdict page,
or the other reviewer's labels until your own decisions are locked.

For each case, inspect `source_json_pointer` and `earlier_json_pointer`
inside the original retained GeoJSON and cross-check the exact
`source_sha256`. A blank `earlier_json_pointer` means **no earlier included
version was proven by this query**, not that no earlier version ever existed.
The `event_id`, `(source, product_type, code)`, and `update_millis` define
the only product version under review.

## Verdict vocabulary

- `SUPPORTED`: all specified prerequisites for this narrow claim are present.
- `NOT_OBSERVED`: the relevant two source versions can be inspected, but the
  described observed change is absent.
- `INSUFFICIENT_EVIDENCE`: an essential prerequisite/version/value is absent
  or incompatible; deciding true/false would overclaim.
- `NOT_APPLICABLE`: the claim's entity type does not match the selected
  product (e.g., origin estimate for a ShakeMap-only product).
- `WITHHELD`: the source format does not provide the particular evidence
  needed to prove this broader claim, such as publisher-issued attestation
  or statistically tested relocation.

## Eight claim questions

1. `raw_body_integrity` — Can a hash of the original locally preserved bytes
   be recomputed and matched? This does **not** prove USGS digitally signed it.
2. `same_product_revision` — Are there two actual adjacent included products
   with matching `source`, type and `code` and distinct update times?
3. `tracked_property_revision` — Do tracked *source-property representations*
   differ between those two versions? A method or text change may count here
   but **not** as a changed numerical measurement.
4. `origin_estimate_revision` — Only for `origin` products: is there a
   comparable source-estimate revision? Require nondeleted versions and
   valid present numeric/time fields. Magnitude changes must have the same
   explicitly reported magnitude type (e.g., `mb` versus `mww` is not a
   directly comparable numerical change). `5.0` and `5.00` are numerically
   equivalent. A method-only change must not satisfy this claim.
5. `reconstructed_whole_event_history` — Is there a separately retained
   complete earlier **event response**? Product versions nested in one query
   are **not** complete historical event pages.
6. `statistically_significant_relocation` — Are valid joint location
   uncertainty/covariance and an appropriate preregistered statistical test
   available? Point-estimate distance alone does not prove significance.
7. `upstream_publisher_authentication` — Is a genuine independently verified
   digital attestation by the upstream publisher included? SHA-256 and a
   self-issued RIVRAQ signature are not such proof.
8. `linked_product_contents_analysed` — Were actual linked products (XML,
   grids, PDFs etc.) fetched, preserved and scientifically inspected?
   Mere URLs in ComCat are not evidence that the contents were analysed.

## Independent review mechanics

0. **v0.24 reading aid:** Keep `review/` next to `captures/` in the frozen
   study folder. Open `review/reviewer-workbook.html` locally. Its two columns
   display **source-provided properties**, the selected and earlier included
   product status/update time, and a link to the original saved GeoJSON.
   There are **no engine answers** in the HTML; do not use the app's Passport
   page before locking your annotations. The banner distinguishes an
   unverified user-supplied practice frame from a locally captured HTTP-200
   frame. The HTML itself is read-only: make selections in your assigned CSV.
   The paired `.sha256` file and final scoring gate detect accidental page
   modification but do not establish USGS digital authenticity.
1. In your assigned `reviewer-*.csv`, keep each `case_id` unchanged. Fill a
   stable pseudonymous `reviewer_id` (not an email or legal name), one exact
   `verdict` and the `annotation_protocol_id` from the top of this document.
2. Do not sort or delete rows to discard difficult cases. Do not ask the
   program for a verdict, look at the other's labels or share your answers
   until both raw sheets are frozen.
3. Report ambiguous source semantics, inaccessible source files, expertise
   and potential conflicts to the adjudicator; do not create evidence that
   was not retained. Independent domain expertise and real consent must be
   confirmed by the human project owner separately.
4. The adjudicator fills `adjudication.csv` with each `case_id`, one
   `adjudicated_verdict`, a pseudonymous `adjudicator_id` and `rationale`
   whenever the two reviewers disagree. Keep both original review sheets.
5. Only after frozen decisions are collected should the owner run
   `python -m rivraq.phase2_holdout ... evaluate`. The software rejects
   missing cases and reviewer mismatches, but it cannot certify blinding,
   consent or researcher independence.
6. Separately record the reviewer's real expertise/affiliation check,
   declaration of not having seen predictions, review start/finish timestamps,
   any conflicts of interest and the immutable code commit/workbook checksum.
   Keep identifying details outside the public source-only research archive;
   preserve only pseudonyms in the CSV. An AI assistant or team member who
   helped design the Claim Engine is **not** an independent external reviewer.

## Underlying science

- [USGS FDSN API and superseded/deleted query semantics](https://earthquake.usgs.gov/fdsnws/event/1/)
- [How products work in ComCat](https://earthquake.usgs.gov/data/catalog/products.php)
- [USGS magnitude types](https://www.usgs.gov/programs/earthquake-hazards/magnitude-types)
- [QuakeML event and origin uncertainties](https://quake.ethz.ch/quakeml/QuakeML2.0/BasicEventDescriptionDiscussion)

Your scope is a **source-evidence label**. Do not transform it into earthquake
hazard prediction, an independent publisher certification, or a significance
claim without its required external evidence.
