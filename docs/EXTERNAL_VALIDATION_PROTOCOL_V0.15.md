# External validation — protocol prepared, NOT yet conducted

**Revision:** 2026-11-29. **Applies to:** RIVRAQ Evidence Contracts v3 and new ComCat source captures.

## Source corpus definition

- Unit of capture: **one** HTTP response returned by `https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=...&includesuperseded=true`.
- Unit of history: one ComCat product lineage `(source,type,code)` with repeated `updateTime`.
- Unit for conservative independent sample-size reasoning: **event cluster**, not nested product versions or eight claim rows.
- 3 development source events (`us6000ue3p`, `us6000ucvm`, `us6000ud6h`) are irrevocably **excluded from holdout**. The single current 4.5+ weekly feed is not a globally representative sampling frame.
- Freeze a prospective selection frame before reading engine outputs; stratify by event origin time, region, contributor, product types, magnitude/revision density. Record retrieval failures and empty/missing histories instead of replacing them with convenient successes.

## Acquisition command (requires permitted Internet)

From the parent of `rivraq/`:

```bash
python -m rivraq.research_capture USGS_EVENT_ID --output-dir rivraq/.rivraq-private/research-captures
```

The script downloads canonical, bounded original bytes, validates the event ID, stores one content-addressed GeoJSON and a receipt with any observed HTTP status/date/ETag/last-modified/content-type, capture clock and raw SHA-256. It makes **no** upstream signature claim. On fetch/network failure it returns an error without making up substitute bytes. The hidden private directory is excluded from Git by default.

## Human annotation protocol: must happen independently

1. Save the full preregistered question definitions, version, event inclusion/exclusion, source pointers and known five verdict states *before* annotators see the system output.
2. Recruit **two different reviewers**, ideally at least one seismological or scientific-data domain expert, and expose them to original source bytes, ComCat documentation and the claim wording — but **not RIVRAQ predictions**.
3. Keep reviewer IDs pseudonymous; collect informed consent and do not publish personal contact details.
4. Record both raw labels verbatim. If they disagree, retain both and adjudicate with a reviewer/procedure that is documented; never silently overwrite the original judgments.
5. Only then compute engine predictions from preserved holdout raw bytes and compare them with adjudicated labels using `rivraq.human_validation.evaluate_external_labels`.
6. Report event clusters, per-claim confusion, false-supported rate with its denominator, abstention/coverage, raw reviewer agreement, ambiguous cases and sample-selection limitations. Do **not** call this independent accuracy unless reviewer independence and protocol compliance are checked outside the code.

### Required annotation fields (one assessment unit)

`case_id`, `event_id`, `source`, `product_type`, `code`, `update_millis`, `claim_id`, `reviewer_a`, `reviewer_b`, `reviewer_a_verdict`, `reviewer_b_verdict`, `adjudicated_verdict`, `annotation_protocol_id`.

The evaluator rejects duplicates, unrecognized verdicts, same reviewer ID twice, development-event leakage and false claims that two agreeing reviewers were arbitrarily overridden. It does **not** prove human blinding or expertise; neither can be synthesized by machine.

## Intended original research: preregistered user study

Two user groups see the **same** event cases/prompts: baseline USGS timeline/source inspection and RIVRAQ Evidence Contracts v3. Measure time-to-supported-answer, incorrect strong earthquake-change statements, identification of missing evidence and confidence. Human participants, assignment method, sample size and consent require real execution. Never infer significance from a tiny convenience pilot.

## Related literature

- [Rosler, Stein & Hough, 2022](https://doi.org/10.3389/feart.2022.988098) — version stability in seismological data products.
- [Thompson et al., 2020](https://doi.org/10.1785/0220190207) — interconnected USGS products and update propagation.
- [USGS ComCat API](https://earthquake.usgs.gov/fdsnws/event/1/) — product history query semantics.
- [QuakeML origin uncertainty](https://quake.ethz.ch/quakeml/docs/PR?action=AttachFile&do=get&target=QuakeML-BED-20080225.pdf) — covariance/ellipse data semantics.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) and [W3C Data Quality Vocabulary](https://www.w3.org/TR/vocab-dqv/) — lineage and quality metadata.
