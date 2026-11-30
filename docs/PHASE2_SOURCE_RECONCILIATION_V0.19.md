# RIVRAQ Phase 2 — Source Reconciliation & Human-Ready Corpus v0.19

**Prepared:** 30 November 2026 · **Competition:** GenHacks 2026 / student Open track candidate · **Research protocol:** `RIVRAQ-P2-DEC2026-V1`

## Research question

Can RIVRAQ distinguish a locally saved representation of a scientific record from an independently re-fetched HTTP response and from the scientific *meaning* of its included versioned products, without claiming false publisher authenticity or accuracy?

The **new tool answers the local verification part**. The 24-event browser-scout corpus remains **not original-HTTP-byte-verified**. A direct HTTPS retest and human study are still required before evaluating Claim Engine performance.

## Current evidence ledger

| Unit | Actual count | Meaning |
| --- | ---: | --- |
| Historical-week feed events surfaced by third-party web extraction | 107 | Explicit UTC Nov 15–21 and M4.5+ API frame |
| Frozen distinct held-out event identifiers | 24 | Zero overlap with 86 development-exposed IDs |
| Valid JSON event response **web-text transcripts** | 24 | Structurally parsed; NOT authenticated original HTTP bytes |
| Nested ComCat product-version objects | 436 | Dependent entries *inside* the event responses |
| Same `(source, type, code)` chains with prior versions | 81 | Dependent historical chains; 17 of the 24 events have at least one |
| Product entries marked deleted | 7 | Status supplied by the exported web-text corpus |
| Independently re-fetched original HTTP response bodies | **0** | Direct HTTPS to USGS timed out in this environment (8 s test) |
| Independently completed reviewer/adjudicator records | **0** | No measured model false-support rate or scientific accuracy |

The [USGS Event API](https://earthquake.usgs.gov/fdsnws/event/1/) documents query scope and `includesuperseded` (which includes deleted products); the [ComCat identity model](https://earthquake.usgs.gov/data/comcat/products.php) defines `source`, `type`, `code`, `updateTime`. Reporting source integrity, completeness and quality limitations separately is consistent with [W3C DQV](https://www.w3.org/TR/vocab-dqv/).

## What is newly implemented

### 1. End-to-end ZIP audit independent of the builder

`rivraq.tools.phase2_reconcile.verify_web_package()` **replays** the archived member inventory, member hash/size, member path safety, sample selection from the saved frame, each event ID, 24 source parses, 436 nested versions, 81 chains and each recorded per-case statistic. Reject duplicate members, path traversal, symlinks, extra or substituted events, altered case contents, mismatched source grade and attempts to promote a browser transcript to a direct authenticated record. A locally consistent archive still cannot prove upstream author identity.

### 2. Separate evidence tiers and drift classes

For an independently obtained direct HTTP capture, preserve the local original response body, source URL, HTTP status, headers, acquisition clock and digest using `rivraq.research_capture` (source signing remains unverified). `rivraq.tools.phase2_reconcile` then compares each fixed event against the web transcript and reports:

| State | Interpretation |
| --- | --- |
| `NOT_RECAPTURED` | No separately captured response exists; do **not** mark missing data as a match |
| `EXACT_STORED_BYTES_MATCH` | Exact saved transcript and direct raw body bytes match locally; still **not** USGS signature verification |
| `JSON_CONTENT_MATCH_ONLY` | Distinct bytes but equivalent strict JSON values; e.g. whitespace/serialization differences |
| `SOURCE_CONTENT_DIFFERENCE` | Parsed JSON values differ; inspect time-dependent upstream revisions and normalization rather than calling it corruption automatically |

Each source-difference record also counts added product-version identities, missing identities and content changes **within an otherwise identical version identity**, plus changes in event-level summary/geometry. It never calls a new product-version identity a confirmed real-world physical change. Per-event comparison keeps the earthquake as the dependent sampling cluster.

### 3. Live recapture command, bounded and opt-in

Extract the **separate data ZIP** into a working folder, preserving the names. On a computer that has direct internet access to `earthquake.usgs.gov`, from the folder containing `rivraq/` and the ZIP:

```sh
# First safely inspect the existing web package and missing direct-source status:
python -m rivraq.tools.phase2_reconcile --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip

# When ready, capture the same 24 fixed event IDs directly, with a pause between requests:
python -m rivraq.tools.phase2_reconcile --fetch-direct --limit 24 --delay-seconds 1.5 \
  --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip

# For an immutable new report file:
python -m rivraq.tools.phase2_reconcile \
  --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip \
  --output rivraq/.rivraq-private/phase2-direct/reconciliation-first.json
```

The `--fetch-direct` option is **never implicit**. It uses the pinned event IDs (no replacements), attempts each only once when no receipt exists, saves failures to `direct-attempts.jsonl`, protects existing captures, and rejects two conflicting receipt versions for the same event until the user explicitly chooses a timepoint. The tool needs direct internet access; it does not scrape search snippets and pretend the returned text is the original response body. A non-signed HTTPS response is a local acquisition, not upstream cryptographic attestation.

When a query response changes with time, the change itself is not an error: report the acquisition time and product-identity-level delta. A longitudinal conclusion requires multiple independently retained response bodies, not just multiple products nested in one later response.

### 4. Human experience: open in one click

The separate research ZIP now includes **`OPEN_PHASE2_CORPUS.html`**: a static offline bilingual English/Arabic, RTL-aware corpus observatory. Unzip the data and double-click this file; no hosting, Kiro credits, browser plugins or JS dependencies are required. It shows the exact 24-case sampling scope, four real counts, source uncertainty, search/magnitude filters, revision-depth sorting, a compact source inspection panel, local transcript downloads, and links to official query URLs. Its abstract evidence path is **not a real Earth map or invented geography**, and it does not submit any engine predictions. Reduced-motion and 580/980px layouts are included; DOM interaction tests are not a substitute for actual pixel/device QA.

## Independent validation that remains open

1. Directly re-fetch and verify **all 24** event HTTP bodies and the source sampling frame. Reconcile changed products and timestamps while preserving all acquisition receipts, not replacing the old web transcript silently.
2. Produce 8 prediction-blind claim questions per one objectively selected source product per event, **only after** eligible direct-source capture is complete. Current review-packet generation is intentionally gated.
3. Recruit two genuine independent human reviewers, confirm expertise/consent/conflicts and independent work, preserve their CSVs, adjudicate disagreements, then run `phase2_holdout evaluate` only on source-replayed data.
4. Report support/withheld confusion counts, false-supported coverage, denominators, event-cluster dependence, missingness and uncertainty. A 24-event case series does not license global-earthquake prevalence inference.
5. Browser-pixel, physical mobile device, real Arabic-language comprehension and assistive technology checks remain a separate QA gate. A `chromium` wrapper was detected but its executable was not installed at the expected path, so no genuine screenshot/viewport QA was completed here.

**Do not put fake reviewer verdicts into GenHacks submission material.** What can be claimed today is a transparent, individually replayable 24-case source-derived web-transcript dataset, code and QA for independent direct recapture, and a usable research explorer. The original Phase-2 fixed sample and exclusion rule remain unchanged.
