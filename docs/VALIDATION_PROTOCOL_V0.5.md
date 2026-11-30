# RIVRAQ 0.5 — Detailed Map Recovery, Source-Driven Data Lab, Motion & Evidence UX

**Version:** 0.5.0 · **Implementation date:** 2026-11-29 · **Status:** implemented with explicit external-service validation still open.

This document supersedes the map integration claims in `VALIDATION_PROTOCOL_V0.4.md`. Nothing below certifies external map-provider uptime or a scientific discovery.

## 1. Observed failure, root cause and correction

The user reported that, despite having internet connectivity, RIVRAQ displayed only Natural Earth coastline geometry. Inspection found two concrete implementation bugs:

1. `v0.4/atlas.js` loaded `https://unpkg.com/maplibre-gl@6.20.0/dist/maplibre-gl.js`. **MapLibre v6 removed the UMD `.js` bundle; v6 provides an ES module `.mjs` instead.** The requested script path therefore cannot provide `window.maplibregl`. Primary evidence: [MapLibre v5-to-v6 migration guide](https://maplibre.org/maplibre-gl-js/docs/guides/v5-to-v6-migration-guide/), [official introduction](https://maplibre.org/maplibre-gl-js/docs/).
2. MapLibre was initialized in `<div id="maplibre-map" hidden>`. The site's `[hidden]{display:none!important}` made the map container have **zero layout dimensions**. The renderer requires a measurable viewport. The new `<div>` remains full-size during startup and is visually covered by the legitimate local coastline via `opacity:0` until map `load`.

**Changed:** MapLibre `v5.21.1` **UMD JS + CSS bundled locally**, including its BSD-3-Clause license. Real OSM vector tiles come from OpenFreeMap's Fiord/Liberty styles, with a user-selectable **VersaTiles alternate**. After a 12-second unresolved primary load, the app attempts VersaTiles once; after an unresolved alternate load it keeps the bundled map and explains the failure. A user can retry. Map controls preserve attribution. `maplibregl.supported()` checks WebGL. External providers may be blocked, delayed, changed, or unavailable despite a functional internet connection.

**Deliberate limitation:** No live source tile response from either external provider was end-to-end verified in an actual networked Windows browser during this environment-only coding turn. A locally bundled UMD file, JavaScript parse checks, static contract tests and loopback HTTP checks **do not prove** tiles render on the user's machine. This is a testable release gate.

## 2. Actual data used; exact arithmetic

Archived feed: `data/usgs_4p5_week_capture_2026-11-29.json`; original from the USGS *M4.5+ past-week* GeoJSON summary feed, not a population census. SHA-256:

`b175d99a7d540223423fe4cdf7cfad0550a4cb4b0717cea1ebff3957a00da30b`

The `/api/research/quality` endpoint reparses the original bytes at request time. The UI makes bars from that JSON. Descriptive counts in this particular captured feed:

| Statistic | Data-derived value | Restriction |
| --- | ---: | --- |
| Rows / unique IDs | 86 / 86 | One feed capture only |
| M 4.5–4.9 | 48 | Magnitude types mixed; counts, not rates |
| M 5.0–5.4 | 30 | Same feed |
| M 5.5–5.9 | 5 | Same feed |
| M 6.0–6.4 | 1 | Same feed |
| M ≥6.5 | 2 | Same feed |
| `magType: mb / mww / mw / mwr` | `62 / 21 / 2 / 1` | Do not interpret type counts as measurement precision |
| Focal depth under 70 km | 60 | Geometry-derived; shallow category |
| 70–300 km | 20 | Intermediate category |
| ≥300 km | 6 | Deep category |
| Missing horizontal error in **feed summaries** | 86 / 86 | Not proof of global source uncertainty or missingness in full detail products |
| Missing depth error in **feed summaries** | 86 / 86 | Missing value ≠ zero value |

Simple logic: for each valid reported magnitude \(m_i\), count the unique observed values in disjoint bins \([4.5,5.0),[5.0,5.5),\ldots,[6.5,+\infty)\). The bin counts must sum to the number of numeric magnitudes; otherwise investigate. Depth categories similarly follow the [USGS shallow/intermediate/deep classification](https://www.usgs.gov/programs/earthquake-hazards/determining-depth-earthquake). No magnitude-frequency Gutenberg–Richter \(b\)-value or fitted probability is estimated because a one-week selection and mixed magnitude methods do not justify a stable, complete catalog analysis.

The event card's **time from event to source update** equals `(source_updated - event_time)` when both timestamps parse and the difference is nonnegative. This duration is not a measured USGS initial-publication latency, a source capture interval or proof that the event was revised.

**Real detailed-event source:** `data/usgs_event_us6000ue97_2026-11-29.geojson`. The saved event has station count 52, azimuthal station gap 73°, RMS travel-time residual 0.85 s, depth 38.29 km, reported magnitude 5.0 `mww`, and two distinct ComCat product types (`origin`, `phase-data`). Its current saved response is **one** captured version. No past revision is invented from the product count. For field interpretations, use the [USGS ANSS ComCat documentation](https://www.usgs.gov/programs/earthquake-hazards/anss-comprehensive-earthquake-catalog-comcat-documentation) and [ComCat product lifecycle](https://earthquake.usgs.gov/data/comcat/products.php).

## 3. Research boundary: science vs experience design

The RIVRAQ research question is about **evidence communication**: Can visibly separated source origin, byte integrity, signer identity, scientific compatibility and missingness reduce false inferences compared with a conventional event summary?

There is no completed controlled study, so RIVRAQ does **not** claim this is already proven. A pre-registered within-subject study could test a minimum of these tasks:

- Classify an archived **single response** as one observation versus an observed real source revision.
- Identify when missing horizontal error means **unknown** rather than zero.
- Distinguish ComCat `origin`/`phase-data` products from captured event versions.
- Recognize a point epicenter as distinct from a shaking/damage footprint.
- Differentiate locally verifiable SHA-256 and Ed25519 signer signatures from independently authenticated USGS publisher identity.

Primary dependent measure: **unsupported-claim rate** (participant selected an inference not established by supplied evidence) with blinded answer key. Secondary: task completion time, source comprehension score, SUS usability rating, and self-reported confidence calibration. Predefine exclusions, sample size and analysis; record user prompts and order to assess practice effects. Do not report an uplift without collecting results.

Scientific restrictions:

- Horizontal WGS84 distance can establish separation of two reported coordinates, **not** statistical significance. Covariance and proper model assumptions are required.
- Station azimuthal gap is observation geometry; RMS is the travel-time residual dispersion. **Neither** is an automatic 0–100 confidence score.
- Approximate energy ratio \(10^{1.5\Delta M}\) is exposed only for two compatible observed moment-magnitude method estimates, with explicit limitations. [USGS relative energy relationship](https://earthquake.usgs.gov/education/how_much_bigger.php).
- SHA-256 equality checks a byte string; local Ed25519 signatures authenticate only the **local key** (if separately pinned), not the upstream USGS origin. A locally issued capture timestamp is not a certified publication timestamp.
- The project does not provide seismological forecasts, public warnings or personal safety advice.

## 4. Map-provider provenance and acceptable use

| Layer | Actual source | Shown as | What it cannot assert |
| --- | --- | --- | --- |
| Default geographic atlas | [OpenFreeMap Fiord](https://openfreemap.org/quick_start/) | OSM-derived street/place vector labels | Earthquake intensity, error radii |
| Street mode | [OpenFreeMap Liberty](https://openfreemap.org/quick_start/) | OSM-based streets & labels | Verified boundaries of hazards |
| Alternative mode | [VersaTiles demo server](https://docs.versatiles.org/guides/use_tiles_versatiles_org) | Independent OSM tile host | Guaranteed uptime or scientific terrain truth |
| Relief mode | [Mapterhorn DEM](https://mapterhorn.com/) | Elevation-based 2D hillshade | Seismic depth, risk or shaking |
| Offline fallback | [Natural Earth 1:50m](https://www.naturalearthdata.com/) | Real generalized coastlines | Road-level detail, local street names |

The [VersaTiles terms](https://versatiles.org/terms/) explicitly warn that the volunteer demo server has no SLA and may change. Do not mass-download public [OSM standard tiles](https://operations.osmfoundation.org/policies/tiles/). This ZIP caches no provider tile sets. Opening map modes sends the current viewport to the relevant provider; a signed local capsule never uploads its bytes to those map services.

## 5. Interaction & visual checks

- Navigation prioritizes **Capture → Understand → Verify**, with research details progressively disclosed.
- Detailed online map retains a real, source-reported coordinate marker. Marker popup explains its meaning and limitations. Prior marker only appears when **observed** source coordinates differ.
- Map engine status, provider selection, retry and external style-test links are visible and keyboard-accessible. No misleading silent fallback.
- Data lab charts use counts, source fingerprint and explicit sample scope, not interpolated fake performance values.
- Scroll reveal, gradients, slow orbital motion, understated bar entrance and marker pulse provide visual polish but convey **no scientific values**. `prefers-reduced-motion: reduce` disables animation/transitions.
- CSS supports large desktop, tablet, and narrow phone layouts. Color, focus indicators and source mode state are retained.

## 6. Regression and release gate matrix

| Test | Status in this coding turn |
| --- | --- |
| Packaged MapLibre v5.21.1 BSD-licensed asset exists locally | **Pass**: package distribution extracted and pinned |
| Map div initially has measurable dimensions rather than `hidden` | **Pass**: DOM/CSS contract test |
| No request for MapLibre v6 nonexistent UMD URL | **Pass**: static contract test |
| Archived source SHA-256, 86 IDs, 5 magnitude bins, 3 depth bins | **Pass**: unit tests |
| Source comparison, claim gates, history, receipt, capsule tampering | **Pass**: existing Python test suite |
| JavaScript syntax and local endpoints | Run via release commands below |
| Online street/label tiles in user's Windows browser | **Not yet verified here**; must see `Detailed map connected` in UI |
| VersaTiles automatic fallback under a simulated failed OpenFreeMap endpoint | Manual browser fault-injection still required |
| Desktop/mobile screenshot and keyboard review | **Not yet visually signed off**; headless GPU browser unavailable in current build environment |
| Independent observer/error comprehension study | Planned, **not conducted** |
| Real older/latest USGS changed response comparison | Need future two distinct real captures of same event |

Run after extraction:

```bash
python -m unittest discover -s rivraq/tests -v
node --check rivraq/static/atlas.js
node --check rivraq/static/dashboard.js
python -m rivraq.tests.smoke_browser
```

Then **on user's connected Windows machine**: start with `START_RIVRAQ.bat`, watch the map health row, verify Fiord street/place labels render, switch to Liberty and VersaTiles, pan/zoom, open the marker popup, check terrain separately, disable network then switch Offline, and test repeat online retry. If the status names a provider failure, the style-test links isolate tile network reachability from the local program. Do not claim success until those screens have been observed.

## 7. Next valuable scientific/product increment

The strongest next data contribution is a **genuine longitudinal event-version cohort** captured via the official API at fixed intervals, with retained HTTP metadata, exact raw hashes and strict source identity checks. Pre-register a comparison rule (same event ID, source lineage and comparable magnitude method), do not equate absent changes with permanent immutability, and separately quantify how often selected fields changed *in the observed retention window*. This would let RIVRAQ report empirical revision counts with denominators — rather than demos that merely look scientific.
