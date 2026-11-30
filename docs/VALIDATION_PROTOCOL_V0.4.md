# RIVRAQ 0.4 — Geography, Evidence, and Comprehension Validation

Status: **implementation and reproducible checks; not a completed independent scientific user study**. 2026-11-29 (Cairo).

## Product thesis, novelty boundaries

**Observed question:** What was captured from a named scientific source, how does it differ from an earlier captured view, what can legitimately be claimed, and how can the evidence be checked after disconnecting?

**Not claims:** earthquake prediction, real-time alerts, shaking footprint, local safety advice, physical epicenter movement, proven publisher signature, proof of a complete official history, or discovery of the very first earthquake version timeline. USGS already publishes a ComCat Event Timeline: https://earthquake.usgs.gov/data/software/.

**Differentiation hypothesis (unproven):** source-byte retention plus local reproducibility, defensible scientific gates, a concise explanation, and accessible geography can reduce unsupported claims and investigation time for a journalist or student reviewing a changing scientific event.

## What was actually implemented in 0.4

| Layer | Shipped | Verification / caveat |
|---|---|---|
| Durable event capture | SQLite stores exact observed event bytes, URL, acquisition clock, SHA-256, available HTTP `Date` / `ETag` / `Last-Modified` / `Content-Type` response headers | Unique `(event, provenance, source URL, hash)`; no background downloads, no invented publisher revisions; local clock is not certified |
| Restored histories | List previously captured official-API events and view them after re-opening the app | `/api/captures`, `/api/captures/{id}`; recent 8 shown, older rows remain in local database |
| Source isolation | USGS live captures are never mixed into a revision series with user imports | Imported and live capsules use separate endpoints |
| Source-to-claim lineage | Downloadable conservative PROV-O/JSON-LD receipt | `@graph` relates each source entity and local capture activity to a derived analysis; neither source provenance nor clock is publisher-signed; receipt itself unsigned |
| Scientific distance | GeographicLib Karney WGS84 inverse geodesic when dependency installed, explicit Haversine fallback otherwise | Geometric distance is never a statistical confidence result |
| Main flow | `Capture → Understand → Verify` with plain-language claim, source-status banner, observed capture timeline, collapsible research details | Selecting import/live hides stale evidence until a fresh record is actually loaded |
| Detailed online map | MapLibre GL with OpenFreeMap OSM style; labels and roads at appropriate zoom levels | Requires external CDN and tile service, must visually verify on actual Windows browser/network |
| 2D relief | Mapterhorn DEM hillshade on request | External terrain service; not source earthquake-depth data, shaking, exposure, or risk; source attribution required |
| Offline fallback | Bundled Natural Earth 1:50m polygon coastline | Real, but *generalized* coast, with no place names, roads, hillshade; cannot be passed off as high-detail offline tiles |

## Primary sources and why they matter

1. USGS [GeoJSON detail format](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php): fields, product grouping, source/updated timestamps.
2. USGS [ComCat developer resources and Event Timeline](https://earthquake.usgs.gov/data/software/): what has already been invented and upstream product metadata.
3. USGS [event product documentation](https://earthquake.usgs.gov/data/comcat/products.php): version, product-code and update semantics.
4. C. F. F. Karney, *Algorithms for geodesics* (2013), implemented via [GeographicLib](https://geographiclib.sourceforge.io/html/python/geodesics.html) for WGS84 distance.
5. [W3C PROV-O](https://www.w3.org/TR/prov-o/) ontology for entity/activity lineage. Current export is a scoped, unsigned PROV-O JSON-LD representation, not a certification standard.
6. [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/) for detailed geospatial rendering.
7. [OpenFreeMap](https://openfreemap.org/) and [quick start](https://openfreemap.org/quick_start/) for named OSM vector basemap. OSM derived data requires visible attribution; free hosted provider has no SLA.
8. [Mapterhorn FAQ](https://mapterhorn.com/faq/) and [MapLibre hillshade example](https://maplibre.org/maplibre-gl-js/docs/examples/3d-terrain/): 2D DEM relief, origin attribution and caching terms.
9. [Protomaps offline MapLibre guide](https://docs.protomaps.com/basemaps/maplibre): future high-resolution *offline* region needs local PMTiles **plus glyphs/sprites** and a documented regional extraction. Not yet included.
10. [OSM standard tile policy](https://operations.osmfoundation.org/policies/tiles/): downloading public raster tiles in bulk for offline use is prohibited. We do not do this.

## Scientific interpretation contract

For two acquired source views A and B of the **same event ID and acquisition-source URL**:

1. Compare preserved raw hashes and publisher-reported update clocks. Two distinct hashes alone do not establish a change in scientific estimates.
2. If `updated_B <= updated_A`, withhold a claim that an ordered *publisher* revision was seen.
3. Compute `ΔM = M_B - M_A` when both are finite and source-provided; **not** physical event change.
4. Approximate relative seismic energy as `10^(1.5 ΔM)` only if magnitudes use exactly the same recognized Mw-family submethod. Never use for physical hazard, losses or shaking, nor methods with unknown comparability.
5. Geographic point separation is WGS84 ellipsoid shortest-surface-distance when GeographicLib exists. This number is NOT a mapped damage footprint, confidence ellipse or statistical significance test.
6. Even if `horizontalError` exists, do not treat it as a standard deviation without inspecting its source definition. To assess a change with a covariance model, a theoretical `Var(Δ) = Var(A)+Var(B)-2 Cov(A,B)` illustrates the missing prerequisite. The present prototype **withholds** relocation significance.
7. Missing error values are unknown, not zero. `nst` station count, `gap` in degrees, `rms` in seconds are source context, not a normalized confidence rating.
8. Local signing proves package integrity under a trusted public key, not official publisher authentication. Source URL and HTTPS download alone do not provide an independently verified USGS digital signature.

## Proposed study 1 — Scientific revision cohort (NOT YET RUN)

**Question:** Over a bounded observation window, which reported fields are revised, and which uncertainty fields are missing in the available feeds and event detail products?

**Register before collecting:** UTC start/end, source endpoints, criteria, event threshold, eligible event IDs, de-duplication key, observation interval, retry/backoff rules, null definitions, time-zone conversion, exclusion reasons.

**Sampling:** Include multiple magnitude strata (rather than only a 4.5+ single rolling-week feed), different regions and event ages. Snapshot all raw HTTP responses, retrieval status and response headers. Report unique events, timepoint count, failures, no-update events and actual changed fields. Do not treat source product objects from a single response as sequential historical event snapshots.

**Calculations:** For category j, missingness `n_missing,j / n_eligible,j`. For event i, update frequency = number of different *observed* source payloads over its capture window. Time-to-observed-change is interval-censored by polling cadence. Do not estimate population prevalence or settling/stability time from convenience samples without uncertainty intervals and appropriate design.

**Current data:** one archived 4.5+ weekly USGS feed with 86 distinct events; horizontal/depth error absent in all 86 *in that feed*. No longitudinal source-to-source change series from real fetched data is included yet. We cannot present findings as a complete catalog fact.

## Proposed study 2 — Human comprehension A/B (NOT YET RUN)

**Target users:** a small formative pilot with 6–8 journalists/students, then a separate powered evaluation only if practical and ethically consented. Do not generalize a formative pilot.

**Between/within-task comparison:** Participants receive matched historical tasks, one with the source's raw event/detail page and one with RIVRAQ, order counterbalanced to avoid practice effects. All real tasks have adjudicated ground-truth answers. Use the same network and time budget and ensure source tasks can run fully offline if compared as offline.

**Primary outcome:** proportion of statements that incorrectly claim a physical earthquake changed, that uncertainty is zero, or that a digital signature came from USGS. Report numerator and denominator.

**Secondary:** median seconds to correctly identify record status/change; task completion, source citation accuracy, accessibility/keyboard completion, self-reported comprehension (secondary, not a substitute for correctness).

**Guardrails:** No real safety advice or live alerts. Synthetic exercises are clearly marked and separate from real data. Record interface/device/network conditions, dropouts and exclusion criteria. Do not publish identifiable participant traces.

## Product QA checklist and release gates

- [x] Import and live mode selector no longer leaves the old selected-mode data displayed.
- [x] Local store retains raw unique snapshots beyond in-process cache lifecycle; duplicate bytes do not become fake revisions.
- [x] User import and official API histories remain separate; each can export a capsule.
- [x] A conservative PROV-O / JSON-LD receipt can be exported.
- [x] WGS84 inverse path implemented with explicit spherical fallback if GeographicLib is unavailable.
- [x] MapLibre, named OSM online style, opt-in 2D DEM hillshade, and Natural Earth offline fallback implemented.
- [ ] Actual paid-free online map service rendered and visually checked in a **real Windows browser with internet**. Build environment cannot fetch CDN map assets.
- [ ] Offline **high-detail** region PMTiles, glyphs and sprites physically bundled; CURRENT offline map remains generalized.
- [ ] Two **genuine** changed official USGS captures collected from the same event and verified after process restart. Mock unit tests are not genuine observations.
- [ ] Longitudinal representative cohort and external reviewer replication.
- [ ] Independent comprehension pilot and mobile/keyboard/screen-reader visual acceptance on Windows.
- [ ] Three-minute demo video, public code and final GenHacks eligibility/timestamp check.

### Honest 3-minute demonstration outline

0:00–0:20 — one question: the source record can change; how do we cite what we actually saw?

0:20–0:55 — show the genuine saved event, real coordinates on the map and that no earlier revision was witnessed.

0:55–1:30 — show an explicitly **synthetic** two-version comparison so viewers understand the interface without believing the event changed in reality.

1:30–2:05 — show a source capture made live only if internet works; if no version changed, say so.

2:05–2:35 — export signed capsule and provenance receipt, disconnect, verify ZIP locally; distinguish signer trust from USGS origin.

2:35–3:00 — point to visible false-claim gates, known limitations, one meaningful next study; no unsupported percentages or case-study success claims.
