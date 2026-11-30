# RIVRAQ Phase 2 — Real Dataset & Independent Validation

**Implementation snapshot:** 29 November 2026

**Planned acquisition and human review:** 5–10 December 2026

**Competition:** GenHacks 2026 · independent Open-track student submission candidate

## Status as of this document

**Engineering gates are in place. Scientific collection and independent review
are NOT complete.** The environment running this build cannot obtain original
raw HTTPS bodies from `earthquake.usgs.gov` (connection timed out), and the
December review window has not begun. Nothing from a web-search representation
is reserialized as an alleged USGS source capture. No made-up expert labels,
after-the-fact cherry-picking or synthetic sample results are included.

The proposed selection constants are additionally frozen as a **local
machine-readable research proposal** in
[`data/phase2_preregistration_v0.17.json`](../data/phase2_preregistration_v0.17.json).
It is not yet a third-party-timestamped registration.

| Required unit | Observed qualifying count | Planned target | Status |
| --- | ---: | ---: | --- |
| Previously archived **development** event response bodies | 3 | — | Available; **excluded** from prospective holdout |
| Known/exposed development event IDs (from all saved demo ComCat events, detail view and 86 feed rows) | 86 distinct IDs | All excluded | Verified from pinned original source data |
| Newly captured and hash-verified **held-out** ComCat event responses | **0** | 24 event clusters, if eligible and retrievable | Acquisition pending |
| Validated independent human reviewer pairs | **0** | Two reviewers per case | Not recruited / not observed |
| Adjudicated cases and external false-supported errors | **0** | At most 8 claims × one selected product per captured event | Not computed; **no zero-error claim** |

The distinction in the second row matters: treating the 86 events already
visible in RIVRAQ's real archived weekly-feed explorer as previously unseen
would leak development data into validation. The code now excludes their
IDs **as well as** the three ComCat histories and the separate detailed view.

## Pre-registration: selection units and sampling design

1. **Primary capture grain:** exact HTTP response body of a particular
   official event query, one per selected event. A source product-version,
   a feed-feature row, and an eight-claim review sheet are **not independent
   event samples**.
2. **Prospective selection frame:** a retained, original USGS FDSN event
   GeoJSON `FeatureCollection` queried for an explicit **UTC interval**, with
   `minmagnitude=4.5`, sorted by source event time and limited to 2,000 rows.
   The pipeline refuses an exactly capped 2,000-row response rather than
   silently treating a potentially truncated frame as complete.
3. **Avoid previously exposed events:** exclude all event IDs from every
   saved development source and demonstration feed. The complete development
   exclusion set is source-hashed and frozen with the selection manifest.
4. **Quality screen before selecting:** valid unique event ID, proper event
   time inside the chosen UTC window, finite magnitude ≥4.5, and valid
   longitude/latitude. Count all invalid/excluded records separately.
5. **Deterministic selection:** public fixed seed
   `RIVRAQ-PHASE2-DEC2026-v1`; partition by three magnitude bands
   (4.5–5.4 / 5.5–6.4 / ≥6.5) and longitude (western/eastern hemisphere),
   rank IDs within each stratum by SHA-256(seed + event ID), then round-robin
   across strata for a maximum of **24 event clusters**. Persist frame bytes,
   eligible/selected counts by stratum, and selected IDs *before looking at
   Claim Engine outcomes*. If the frame has fewer than 24 eligible records,
   **report the smaller real denominator** and do not quietly broaden it.
6. **No claim of global prevalence:** selection is conditional on the
   chosen historical window and magnitude cutoff. Deterministic balancing is
   not a calibrated probability sample of earthquakes worldwide.

The [official USGS event service](https://earthquake.usgs.gov/fdsnws/event/1/)
defines the GeoJSON query and product-history flags. The [ComCat product
model](https://earthquake.usgs.gov/data/catalog/products.php) justifies
source/type/code product identity. [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/)
motivates disclosing quality and source scope rather than presenting one
opaque reliability score.

### Fixed initial proposal for the December work window

Use the **historical UTC event interval Nov 15–21 inclusive**, i.e.
`--start 2026-11-15 --end 2026-11-22`, to allow honest full-frame sampling
before the December 5–10 acquisition and review period. The existing
November 29 rolling-week development feed mainly covers a different
window, but **any overlap is still excluded at event ID level**. This is
a sampling proposal, not a claim of an already archived new frame or a
publicly timestamped preregistration.

If changing the window, magnitude cutoff, seed or target after seeing
outcomes, publish a **new protocol version** and treat it as exploratory.

## Real acquisition and local commands

All commands run from the outer folder after extracting the complete ZIP.
Internet is required for the first and third steps, and all newly fetched
data are stored under `rivraq/.rivraq-private/` **outside Git and release ZIPs**.

**1. Download and retain the original selection frame on or after Dec 5:**

```sh
python -m rivraq.phase2_holdout fetch-frame \
  --start 2026-11-15 --end 2026-11-22 \
  --out rivraq/.rivraq-private/phase2-frame-2026
```

This saves the exact original HTTP bytes, a separate local receipt with
observed status/headers/acquisition clock and SHA-256. Failure yields no
substitute dataset. The receipt cannot prove a USGS digital signature.

**2. Freeze the event IDs and publicly anchor the manifest hash before labels:**

```sh
python -m rivraq.phase2_holdout \
  --root rivraq/.rivraq-private/phase2-2026 freeze \
  --frame rivraq/.rivraq-private/phase2-frame-2026/official-frame.geojson \
  --start 2026-11-15 --end 2026-11-22 \
  --seed RIVRAQ-PHASE2-DEC2026-v1 --n 24
```

This creates immutable-on-create `selection.json`, `selection.sha256` and
`sampling-frame-original.geojson`. **Local SHA files are corruption checks,
not independent proof of pre-registration time**. Preserve/publish the
selection digest through a trusted external timestamped repository or OSF
registration before anyone sees prediction outputs.

**3. Fetch the exact selected histories, with an intentionally short delay:**

```sh
python -m rivraq.phase2_holdout \
  --root rivraq/.rivraq-private/phase2-2026 acquire
```

The code requests only canonical `eventid` queries with
`includesuperseded=true` (this also includes deleted products). The USGS API
states it is **mutually exclusive** with `includedeleted` for event-level
deleted-inclusive queries; the program does not combine them. Each source
body and response receipt is saved exactly, and every attempted event ID,
failure and retry is appended to `capture-attempts.jsonl`. It never replaces
an unavailable or uninteresting event with an easier one. Scope currently
excludes obtaining separately linked waveform, XML, ShakeMap grid or PDF
contents.

**4. Verify quality and complete denominators:**

```sh
python -m rivraq.phase2_holdout \
  --root rivraq/.rivraq-private/phase2-2026 audit
```

The audit recomputes SHA-256 and verifies source query, event ID, product
counts, incomplete capture fraction, unique response hashes, events with no
previous product version, deleted statuses and origin-field availability.
`origin_product_versions_in_visible_chains` has a **nested version**
denominator distinct from `event_clusters_captured`.

**Verified local engineering status:** 171 Python unittest methods, nine
jsdom suites, and a fresh-directory release extraction with real loopback
launchers passed. Eight of the Python checks are new Phase-2 **synthetic
fixtures**. They test the validation software, not a genuine new corpus
or real human annotations.

**5. Only after all preselected event captures are accounted for, prepare a
blind human-review packet:**

```sh
python -m rivraq.phase2_holdout \
  --root rivraq/.rivraq-private/phase2-2026 review-packets
```

The packet chooses **one source product lineage per event** using a fixed
rule that prefers `origin`, and eight claims per event. The CSV contains
exact original JSON pointers and source hashes but **no predicted verdict**.
It deliberately refuses packet generation from an incomplete capture set,
as dropping failed cases creates non-random survivorship bias. Two blank
reviewer files and a separate blank adjudication file are created, and
will not be automatically populated or overwritten.

**6. After two genuinely different reviewers provide raw independent
verdicts and an adjudicator resolves differences, evaluate:**

```sh
python -m rivraq.phase2_holdout \
  --root rivraq/.rivraq-private/phase2-2026 evaluate
```

This checks every case against the preserved source bytes, refuses missing
or duplicate case IDs and protocol mismatches, then recomputes a **v4
Passport** on the original record. The output reports raw agreement,
confusion counts, false-supported predictions and denominator, claim-level
coverage and event-cluster count. It explicitly states that human blinding,
credentials, consent and organizational independence are **not automatically
certifiable**. No prediction appears in the review packet.

## Reviewer instructions and independent adjudication

See [the detailed, prediction-blind reviewer guide](PHASE2_REVIEWER_GUIDE_V0.17.md).

Two separate reviewers should assess the original JSON and each of the
eight claim definitions without looking at RIVRAQ results. Give them only:

- `review/cases-no-engine-verdicts.csv` and the exact original source files;
- the reviewer guide and a fixed protocol ID;
- their own `reviewer-a.csv` **or** `reviewer-b.csv` (not the other's labels).

Each fills `reviewer_id`, `verdict` and `annotation_protocol_id`. A third
process fills `adjudication.csv` with a verdict and pseudonymous adjudicator
ID; give a written rationale whenever reviewers disagree. Preserve both raw
labels even after adjudication. No private identifying contact details need
to be published. Store originals safely in a controlled folder.

## Evaluation metrics and scientifically honest interpretation

For adjudicated claim rows (i), prediction \(\hat y_i\) and raw
adjudicated reference \(y_i\), the exact defined **false-supported rate** is

\[
\frac{\sum_i I(\hat y_i=\text{SUPPORTED}\land y_i\ne\text{SUPPORTED})}
     {\sum_i I(\hat y_i=\text{SUPPORTED})}.
\]

When the denominator is zero, report `null` — **never a perfect 0%**.
Separate **supported coverage** is predicted `SUPPORTED` divided by all
reviewed claims. Report per-claim counts, both reviewers' disagreement and
the number of **independent event clusters**; different claims within the
same event are correlated. Do not compute an ordinary IID confidence
interval over eight labels from one event. Once enough independent events
exist, predefine a cluster-bootstrap confidence procedure at event level.

Human accuracy and expert assessment cannot be established from the
synthetic tests in `tests/test_phase2_holdout.py`. They exist only to ensure
broken source bytes, selection leakage, incomplete capture, missing reviews
and tampering cannot silently pass the validation workflow.

## Acceptance gates, 5–10 December

| Date | Deliverable | Can be called complete when |
| --- | --- | --- |
| Dec 5 | Source frame + publicly anchored seed/selection manifest | Exact original source file, receipt, SHA, eligible/excluded strata and selected IDs archived; no engine results inspected |
| Dec 6–7 | New held-out histories | All selected successes **and failures** retained; zero substitutions; quality report with correct event-level denominator |
| Dec 7–8 | Two independent blinded reviews | Two genuine reviewers provide separate, source-based labels, recorded consent and protocol compliance |
| Dec 9 | Adjudication | Conflicts resolved by documented reviewer/process without deleting earlier judgments |
| Dec 10 | Final held-out results | v4 rederived predictions, confusion/coverage/false-supported with event-cluster-aware uncertainty and limitations |

None of the date rows is automatically marked complete by writing this
report. Current externally validated claim accuracy is **unknown**.
