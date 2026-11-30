# RIVRAQ v0.20 — Claim Survival Replay & Source Acquisition Gate

**Date:** 2026-11-30 · **Competition:** GenHacks Open track candidate · **Status:** implemented locally, external science/device validation pending.

## Why this is a product contribution, not merely a timeline

USGS already publishes the [ComCat Event Timeline](https://earthquake.usgs.gov/data/timeline/).
RIVRAQ does not claim to have invented showing revised products. Its narrower
question is: **does a first-included, precisely identified, source-reported
origin value agree with later included versions of that SAME product?** It
integrates this answer with claim prerequisites, source limits, exact raw-body
hashes, and independent local Evidence Passport recomputation.

The [official ComCat product identity](https://earthquake.usgs.gov/data/comcat/products.php)
is `(source, type, code, updateTime)`; same `(source,type,code)` defines a
version series. The first version included in today's response is **not proof
of the earliest historically published version**. No complete older GeoJSON
event state is manufactured from nested product records.

## Mathematical contract — descriptive, never significance

For the first included version `v0` and another included version `vi`,
RIVRAQ evaluates exactly four optional **origin** scalar fields:
`magnitude`, `depth`, `latitude`, `longitude`.

For finite reported numeric values, let `x_f(v)` be the value for field `f`:

```
AGREES_WITH_BASELINE    if x_f(v0) = x_f(vi), with magnitude methods established equal
REPORTED_VALUE_DIFFERS  if x_f(v0) != x_f(vi), and applicable reported methods permit descriptive comparison
INCOMPARABLE_METHOD     if source-reported magnitude types are absent or differ,
                        or conflicting location-method values are actually reported
INSUFFICIENT_EVIDENCE   if either required finite numeric scalar is missing/invalid
WITHDRAWN_PRODUCT       if the selected included product version is deleted
BASELINE_OBSERVATION    at the first included numeric version
```

Numeric equality uses finite `decimal.Decimal` conversion so differences in
display formatting (e.g. `188.422` versus `188.4220`) are not fabricated
revisions. Method comparisons are conservative: even when the four reported
scalars compare, unknown joint covariance, acquisition biases, depth
constraints, station geometry, and mixed underlying processing pipelines
prevent a statistical relocation claim. If a location algorithm is **not**
reported, a changed value remains *only a reported-value difference*; it
cannot be elevated to a scientifically comparable relocation estimate.
Product deletion is not a physical movement. Non-`origin` products return
`applicable=false` and are never relabelled as hypocentral changes.

Use the [USGS origin-product references](https://earthquake.usgs.gov/data/products/)
for field scope. The peer-reviewed discussion of differing method definitions
and catalog stability is [On the documentation, independence, and stability of
widely used seismological data products](https://doi.org/10.3389/feart.2022.988098).

## Source chain reliability gate

Both `/api/comcat/fetch` and `/api/usgs/fetch` now use a bounded fixed-host
helper. Before reading or storing the response:

1. URL is generated only from a validated event ID and the pinned official host.
2. Redirects are rejected *before a follow-up outbound request*.
3. The observed final response URL must exactly match the requested canonical URL.
4. Observed HTTP status must be strictly integer `200`.
5. Response body must satisfy existing byte limits and parser identity contracts.
6. Available Date/ETag/Last-Modified/Content-Type plus status/method are retained.

This makes origin misattribution from silently followed redirects harder; it
does **not** mean the publisher digitally signed the response. The separately
packaged 24-event third-party web-text corpus is unchanged and **not**
promoted to an original HTTP capture.

## API & UI

`GET /api/comcat/replay/{event_id}?source=us&product_type=origin&code=...&view=curated`

Returns a source SHA-256, exact product identity, an ordered included-version
series, per-field baseline/current reported values and states, source JSON
pointers, plus separate caveats. Inputs outside the saved identity fail with
`422`; the endpoint does not access external sites or mutate persisted evidence.

The full `/history` UI displays a low-distraction field selector and all
observed source values with their true states. RTL Arabic/English translations
are regenerated when language changes. The **read-only static judge preview**
now renders the same source-derived four-field summary from pinned local
`demo/data.json`, with no private signing material or remote fetch.

## Tested locally versus still unknown

**Engineering QA:** real archived ComCat origin values; equality vs reported
revision; changed/unreported magnitude method; withdrawn source versions;
missing field; non-origin exclusion; unlisted product rejection; exact-source
HTTP refusal cases; DOM snapshots of visible version states and language
transitions; deterministic static demo builder.

**External validation still not done:** 0/24 independently re-fetched original
HTTP responses for the held-out study; 0 independent human reviewer labels;
no calibrated claim error rate; no full browser-pixel/real-phone QA; no
publisher-issued USGS signature. Do not claim otherwise in Devpost.

## Next research gates

1. Re-fetch the frozen 24 IDs at the **original HTTP-body grain**, preserve
   status/headers/UTC acquisition context and compare drift without replacing
   the web-transcript sample.
2. Keep the 24-case holdout frozen. Add a separately labelled **adversarial
   revision challenge** covering available origin revisions, deleted products,
   method changes and missingness; do not select favorable cases after results.
3. Acquire genuine prediction-blind labels from two human reviewers and
   document adjudication. Measure false-supported decisions and abstention
   with explicit event-level dependence and denominators.
4. Conduct a short task-based comparison against the existing USGS timeline:
   can untrained users correctly identify *what the source does not prove*,
   and can they independently verify the exported claim? Record completion
   rates, errors and timings without suggesting causality from a tiny sample.
5. Complete hosted Chromium, keyboard, Arabic RTL and physical mobile checks;
   publish only a safely bounded read-only judge demo without server signing
   keys or personal local databases.
