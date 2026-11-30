# RIVRAQ Phase 2 — USGS Web-Extracted Revision Corpus

**Observation date:** 30 November 2026. **Scope:** a reproducible research supplement, not a certified USGS raw-response archive and not a completed held-out Claim Engine benchmark.

## What was collected — and what was not

The research workflow queried the [USGS FDSN Event API](https://earthquake.usgs.gov/fdsnws/event/1/) using the frozen historical window **2026-11-15 00:00 UTC (inclusive) to 2026-11-22 00:00 UTC (exclusive)**, `minmagnitude=4.5`, `format=geojson`, `orderby=time`, and `limit=2000`. A third-party browser extraction service returned a JSON text representation of the response from that URL. It contained **107 event features**. The pre-existing deterministic RIVRAQ Phase-2 seed `RIVRAQ-PHASE2-DEC2026-v1` selected **24 different event IDs** across six magnitude/longitude strata, with **zero overlap** against the 86 development-exposed event IDs.

The same third-party web extraction facility was then asked for the exact existing `official_query(event_id)` URL, including superseded ComCat products, for **each of the 24 selected IDs**. All **24 browser-extracted response texts parse as source-style USGS GeoJSON** and their top-level event IDs match the frozen selection. One first retrieval of `us7000tyxc` returned a tool reachability failure; the same ID was retried successfully, **without substituting a different event**. The full extracted JSON text, not summaries of it, is preserved in the supplementary ZIP.

The RIVRAQ ComCat source-history parser detects **436 nested product-version objects** in the 24 event bodies and **81 source/type/code product chains containing historical revisions**. These numbers are *not* 436 separate earthquake observations or 81 independently adjudicated results. They describe structure inside 24 event-response texts and are dependent on the upstream query and parser conventions. The package includes a per-event count and extracted-text SHA-256 for inspection. Historical version identity follows the USGS [ComCat product documentation](https://earthquake.usgs.gov/data/comcat/products.php): `source`, `type`, `code`, and `updateTime`. The [API documentation](https://earthquake.usgs.gov/fdsnws/event/1/) notes that `includesuperseded=true` also includes deleted products.

### Provenance limits: do not overclaim

| Evidence class | Count | Meaning |
| --- | ---: | --- |
| Web-extracted sampling frame event features | 107 | JSON text extracted from an official-query page by a third-party service |
| Deterministically selected distinct event IDs | 24 | IDs exclude all known development cases |
| Usable, ID-matching event JSON browser transcripts | **24 / 24** | Content passed parser and identity checks |
| Same-product historical revision chains in those bodies | 81 | Nested history structures, not independent validation events |
| Original HTTP response bodies independently verified at the byte level | **0** | The browser extraction did not preserve upstream response octets or exact HTTP headers |
| Independently annotated and adjudicated review labels | **0** | No scientific accuracy/error rate has been measured on this holdout |
| Claims run/predictions revealed to external reviewers | **0** | Review blinding preserved; still to run after independent labels |

The SHA-256 values in this ZIP authenticate the **saved browser-extracted text against later local changes only**, **not its USGS authorship**. No USGS digital signature, complete HTTP metadata (`Date`, `ETag`, content encoding, URL finality), acquisition-time HTTP receipt, or byte-for-byte official source comparison was retained by this extraction method. A `metadata.status` field inside JSON is *not* a captured response status line. Each file has an added trailing newline for storage convenience. **Do not import this corpus as grade-A exact-byte original USGS captures**, or use it to issue a source-authenticated Evidence Passport. The word “real” describes source-derived event data, not verified chain of custody.

No hidden statistical claim should be made: the historical week, magnitude cutoff, 2,000-row limit and stratification do not form a globally representative earthquake sample, and zero independent labels means precision, recall, calibration, false-claim rate and significance cannot honestly be estimated. Our validation categories follow [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) principles: measured scope, explicit method and transparent provenance.

## Reproducible package and audit

From the `rivraq/` project checkout, after the explicitly separate private `phase2-web` collection folder is present, run:

```bash
python -m rivraq.tools.phase2_web_scout
```

This recreates `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_NOT_RAW_2026-11-30.zip` containing:

* `selection-frame/USGS_BROWSER_TRANSCRIPT.geojson`: extracted frame JSON text;
* `selection-frame/selection.json`: deterministic selection and exclusions;
* `cases/*.browser-extracted.geojson`: **24 exact saved extraction texts**;
* `source-quality-and-scope.json`: scope, capture limitations and per-case metrics;
* `PACKAGE_MANIFEST.json`: local ZIP member byte counts and SHA-256 digests;
* this `README_AND_EVIDENCE_LIMITS.md`.

The builder recalculates the selected IDs from the frame, refuses missing/extra/substituted case files, checks event ID identity and record bounds, and round-trip-verifies archive member digests. This guards the **local packaging chain**, not upstream authenticity.

The supplementary corpus stays outside the normal public one-click application ZIP: research data is under `.rivraq-private` and deliberately excluded from application packaging, so the 24 cases cannot silently change the old demonstration's provenance or its historically pinned results.

## Next genuine validation gate (5–10 December, proposed)

1. On a machine with direct HTTPS access to `earthquake.usgs.gov`, use `python -m rivraq.phase2_holdout --help` and the frozen original frame/IDs to fetch **actual HTTP response bodies**, capture headers, source URLs, UTC fetch times, redirects and original bytes, and hash them *before* parsing. Compare normalized fields and selected IDs to this scouting corpus; report mismatches instead of quietly replacing records.
2. Freeze the genuine source receipts separately. Check `includesuperseded` revisions by source/type/code/time, handle deletion status and unavailable histories explicitly, and decide whether source text drift needs an exclusion or a time-scoped comparison.
3. Produce **prediction-blind** case packets; obtain independent labels from two genuine human reviewers and adjudicate disagreements using a recorded rule. Do not synthesize reviewers or use the engine's own labels as ground truth.
4. Only then evaluate RIVRAQ Claim Engine on those locked cases and publish a per-claim confusion matrix with appropriate denominators, source/measurement uncertainty, missingness and confidence intervals where estimable. With 24 events, uncertainty will still be substantial.

**Status:** A useful **24-event real-source web reconnaissance dataset** is complete. **Original-byte capture, external human validation and scientific accuracy evidence remain open.** The original prospective protocol is in `PHASE2_REAL_DATASET_VALIDATION_V0.17.md`; it has not been retrospectively changed to make this collection appear fully verified.
