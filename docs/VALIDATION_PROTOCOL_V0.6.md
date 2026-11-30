# RIVRAQ 0.6 — Source Explorer, Resilient Cartography & Evidence-First Visual System

**Implementation:** 29 November 2026 · **Product:** independently built GenHacks Open-track candidate · **Status:** tested local prototype, not a published scientific study or safety instrument.

## 1. What changed and why

The project has a distinctive, testable question: **can a source-aware interface help a person reason accurately about what was actually captured, what changed, and what cannot be inferred?** The product is not a generic earthquake dashboard, a forecasting app, a crowdsourced incident map, or a prior INSIDR product.

| Release decision | Research/observational benchmark | Product implementation | Limit of evidence |
| --- | --- | --- | --- |
| Archive search with source event IDs | [USGS Latest Earthquakes](https://earthquake.usgs.gov/earthquakes/map/) links a navigable event list to an interactive map, with time/magnitude filtering and map layers | 86-event single-capture explorer with source links, magnitude method, depth and name/ID filters; map preview and deliberate optional capture | Archived one-week **summary**, not live global feed, not previous versions |
| Keep maps functional without modern GPU | Directly inspected the live USGS viewer: browser rendered a standard map fallback and reported that graphics acceleration was blocked | Bundled Leaflet 1.9.4 raster street-map path, automatic if WebGL unsupported or both vector providers time out, plus explicit map tab | Raster requires OSM tiles online; provider may rate-limit or be unavailable |
| Context before scientific density | [Copernicus Browser](https://browser.dataspace.copernicus.eu/) documentation presents sources/layers/timelines as discoverable controls | Keep Capture → Understand → Verify primary path; 86-record explorer remains collapsed until requested, so users don't start inside a data table | This is a design comparison, **not** evidence of tested user preference or Copernicus endorsement |
| Distinguish an estimate from uncertainty | Hofman, Goldstein & Hullman, *CHI 2020*, [original study](https://www.microsoft.com/en-us/research/publication/how-visualizing-inferential-uncertainty-can-mislead-readers-about-treatment-effects-in-scientific-results/) and *PNAS* 2023 [preregistered studies](https://pmc.ncbi.nlm.nih.gov/articles/PMC10438372/) | Show point estimates, actual missing fields and `WITHHELD` gates; don't invent confidence bands, source revisions or map shaking polygons | Papers concern statistical displays in other tasks; transfer to scientific provenance remains **our hypothesis** |
| High contrast and restrained motion | [WCAG 2.2](https://www.w3.org/TR/WCAG22/) accessibility contrast and reduced-motion guidance | New Obsidian / Midnight Iris / Pearl / Brass art direction; 9 color-token pairs mathematically audited | Token pairs passing does **not** certify the whole interface WCAG, keyboard, zoom, screen reader or mobile usability |

### Live comparator observation vs our implementation

The USGS viewer was inspected in the connected browser on 29 November 2026. Its event list offered map-area/filter and sort controls; its map displayed a message about blocked graphics acceleration and showed a standard map fallback. This was an external benchmark, **not a test of RIVRAQ actually receiving those same remote map tiles**. RIVRAQ's algorithm was then tested with a *mocked* `maplibregl.supported() === false` and a simulated first raster-tile arrival. The two observations must not be conflated.

## 2. Archived sample and trust boundaries

- Single saved raw JSON input: `rivraq/data/usgs_4p5_week_capture_2026-11-29.json`. The **same bytes** power `/api/research/quality` and new `/api/research/catalog`, with the raw SHA-256 returned in each response. There are **86 USGS summary features**, **86 valid geolocated rows** and **0 discarded** in this capture; this is not an estimated national/global population.
- API rows carry only source-reported `id`, `place`, `mag`, `magType`, `time`, `geometry.coordinates` and a deterministic USGS event-page link. Invalid coordinate ranges or malformed IDs in an alternate input are excluded; unknown depth/magnitude remains `null`.
- Controls support phrase/ID search, reported magnitude threshold, actual method, depth grouping, capped 16-row initial list and incremental Show More. Row inspection does **not** fetch or overwrite detailed evidence. `Locate on map` places a distinct brass preview marker; `Return to evidence event` recenters the real currently selected evidence. `Prepare detail capture` prepopulates the Live workflow but **does not** silently download new source bytes.
- Every source row remains a **summary**. Its eventpage URL is a navigation link, not independently archived detail evidence, and does not prove an older magnitude, revision count, uncertainty or region shaking extent.
- Saved data contains **86/86 missing `horizontalError` and `depthError` summary properties**. This is missingness in one feed snapshot, not a claim that USGS has no event-level uncertainty anywhere. A genuine repeated publisher version still requires at least two correctly scoped actual captures.

## 3. Map resilience: specific state machine

1. Preferred visual path: bundled **MapLibre GL JS 5.21.1**, OpenFreeMap Fiord/Liberty rasterized vector atlas, optional separate Mapterhorn hillshade. Engine loaded from local assets, map container measurable from the start.
2. Vector source failure: after a 12-second time limit, try VersaTiles once; if the second attempt times out, start a **third independent raster transport**.
3. `WebGL` unsupported or local MapLibre missing: start bundled **Leaflet 1.9.4 immediately**, without waiting for vector timeouts.
4. Raster path: request only tiles needed for the currently viewed region from `https://tile.openstreetmap.org/{z}/{x}/{y}.png`; show map only after a successful actual tile arrival. A 12-second absence of tiles triggers final offline fallback. No prefetch, bulk download, external evidence transfer, or caching override. Visible OpenStreetMap attribution is supplied both in Leaflet's controls and RIVRAQ's source footer.
5. Last resort/user-selected offline: locally bundled Natural Earth **1:50m generalized real geographic outline**, without mislabeling it as streets, elevation, exact coastal truth, earthquake shaking, or hazard prediction.

All map modes preserve the currently loaded real evidence and an optional visually different catalog-preview pin while switching styles; changing maps cannot mutate evidence. Map movements display lat/lon/zoom; fullscreen invalidates renderer size. Source map requests reveal approximate viewed geography and networking metadata to the chosen provider. They are not anonymized.

**Usage/legal boundary:** The [OpenStreetMap Foundation raster tile policy](https://operations.osmfoundation.org/policies/tiles/) permits normal viewport-based human viewing under attribution, valid browser headers/referer and caching, but prohibits offline bulk tile downloads and gives **no service-level guarantee**. A localhost hackathon demo should be low-volume. Before offering a publicly trafficked production deployment, secure an appropriate contracted/hosted map provider and ensure identifiable request metadata, licensing and caching. This software does not promise OSMF-hosted tile availability.

**Dependency licenses:** local `static/vendor/maplibre/LICENSE.txt` and `static/vendor/leaflet/LICENSE.txt`. Leaflet distributions are installed in the downloadable ZIP, not fetched from a JS CDN at runtime.

## 4. Visual language — falsifiable rather than arbitrary

**Obsidian** `#121d30` grounds the archival evidence; **Pearl** `#f5f2ee` carries primary prose; **Iris** `#baaaf4` is the deliberate-action signal; **Brass** `#f3d4a3` flags caveats and distinct archived-source previews; **Sage** is reserved for verified integrity state. This discourages conflating geographic appearance, an unverified archive and a successful cryptographic hash.

Computed W3C contrast uses linearized sRGB for each channel with luminance

\[
L=0.2126R_{lin}+0.7152G_{lin}+0.0722B_{lin},\quad
C=(L_{lighter}+0.05)/(L_{darker}+0.05).
\]

| Pair | Contrast | Minimum in audit | Result |
| --- | ---: | ---: | --- |
| Primary text on base | 15.13:1 | 4.5:1 | PASS |
| Secondary body on panel | 10.03:1 | 4.5:1 | PASS |
| Quiet metadata on base | 7.20:1 | 4.5:1 | PASS |
| Action text on Iris | 8.36:1 | 4.5:1 | PASS |
| Scientific caveat text on Brass panel | 6.66:1 | 4.5:1 | PASS |
| Catalog helper on inset | 6.80:1 | 4.5:1 | PASS |
| Catalog description on panel | 10.09:1 | 4.5:1 | PASS |
| Search placeholder | 5.35:1 | 4.5:1 | PASS |
| Focus indicator on base | 12.47:1 | 3.0:1 | PASS |

The actual code calculates these ratios in `python -m rivraq.design.contrast_audit` and unit-tests threshold compliance. Styles respond to `prefers-reduced-motion` and mobile wrapping; **no user research or full WCAG audit was conducted**. Avoid advertising AAA/WCAG certification based only on nine tokens.

## 5. Runtime verification actually performed

| Test | Evidence generated | What it does NOT prove |
| --- | --- | --- |
| `python -m unittest discover -s rivraq/tests -q` | **80 passing** Python science, API, provenance, startup, map-packaging and design checks | Real GPU/online tile availability, independent users or Windows launcher testing |
| `NODE_PATH=/tmp/rivraq-dom-test/node_modules node rivraq/tests/test_catalog_dom.cjs` | Real saved 86-event input; JS DOM filters, 16-row list, selection, source link, map focus, prepared Live workflow and single fetch | CSS pixels, actual human comprehension or external HTTP fetch |
| `NODE_PATH=/tmp/rivraq-dom-test/node_modules node rivraq/tests/test_raster_dom.cjs` | Simulated WebGL unavailable → real code branches to Leaflet → simulated tile-ready → distinct evidence/sample markers → reset/zoom → offline teardown | A successful browser-to-OSM raster tile request |
| `python -m rivraq.design.contrast_audit` | Nine calculated palette-token pairs satisfy their stated thresholds | Whole-page end-to-end accessibility |
| HTTP smoke/packaged ZIP checks | Run separately as a release gate, including health version, API endpoints, static assets, signed capsule and port reservation | External web-server publication, user/device testing |

These tests must be rerun after any release edit. Dependencies for jsdom are **test-only** and not needed to run the product. An actual local Windows Chrome/Edge session at 390px and desktop 1440px with live internet remains a required independent acceptance test. The initial v0.4 map integration bug shows why code review alone is insufficient.

## 6. Research agenda that would materially add novel value

1. **Preregister a provenance-comprehension study**, randomly assign novice/intermediate participants to RIVRAQ vs raw USGS JSON plus ZIP, measure unsupported claims, accurate citations, correct abstentions, false withholding and median completion time. Count per-user clusters; provide effect sizes and confidence intervals. Do not assert improvement based on UI preference alone.
2. **Capture an authentic longitudinal same-event series** through correctly scoped, timestamped official API requests. Distinguish unchanged raw bytes from actual publisher-update timestamps and cross-agency product preference changes. A real, non-simulated revision is the most important scientific demo limitation today.
3. **Calibrate an uncertainty-aware location comparison** from explicitly supplied, validated source covariance/error semantics with appropriate geodesic method; display a covariance-aware uncertainty region only if publisher provides statistically compatible definitions. Do not fit a random radius using nearest-station distance, RMS or a single gap metric.
4. **Audit bias of the fixed M4.5+ seven-day selection** before making any population claim; separately assess temporal completeness, missingness by magnitude method, revised-out-of-band events and regional sourcing. Do not report a Gutenberg–Richter fit or earthquake forecast from this tiny mixed-method sample.
5. **Add high-resolution offline regional map** with explicitly licensed PMTiles/glyph/DEM assets, size budget, coverage boundary and tile integrity manifest. Do not scrape the OSM Foundation public standard tile server.

**Scientific distinction:** research by Hofman et al. warns that an uncertainty representation can itself bias decisions. Therefore our missing-data rendering avoids suggesting a statistical interval where no compatible uncertainty data exists. That is a reasoned design choice and a **testable transfer hypothesis**, not a scientifically proven new equation or a validated benefit in earthquake reasoning.

## 7. Submission-readiness honesty

The project can be locally launched in one action on Windows with Python installed and includes source, data and test materials. **Not yet finished:** genuine independently observed changed USGS revision, representative user study, on-device Windows screenshot/remote map check, public repository, ≤3-minute demo and final hackathon eligibility/rules review. Neither USGS, OpenStreetMap Foundation, Copernicus, W3C nor the cited research authors endorse this prototype.
