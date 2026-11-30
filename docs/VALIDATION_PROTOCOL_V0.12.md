# RIVRAQ v0.12 — Focused Pages & Source-Quality Science

**Implementation:** 29 November 2026 · **Current prototype:** 0.12.0 · **Track:** GenHacks Open.

## Product decision: one question per route

The v0.11 single scrolling page required crossing unrelated scientific material to complete common tasks. v0.12 divides the same local source state into eight independent, directly addressable workspace pages:

| Local URL | The question the page answers | Source-scoped responsibility |
| --- | --- | --- |
| `/` | What do we actually know? | A concise result, explicit limitation, next-action cards |
| `/explore` | Where is the reported event? | Source selection, map, recorded fields and provenance |
| `/compare` | Did the source or measurement change? | Raw and semantic fingerprints, qualified source comparison |
| `/history` | Which real product versions exist? | Retained ComCat source/type/code lineage, download of exact bytes |
| `/passport` | What evidence permits each assertion? | Eight independently computed claims and locally signed passport |
| `/lab` | How well populated is this captured feed? | Exact dataset checks, source-linked 86-feature filterable catalog |
| `/verify` | Can I independently verify the local export? | Signature, source digest, recomputed verdicts, tamper challenge |
| `/research` | How can I check the assumptions? | Sources, methods, quality warnings, scientific exclusions |

**Implementation:** FastAPI serves the same document directly on each explicit path; a small History API router switches sections without reloading and moves the *original DOM nodes* for Lab and Passport to standalone page containers. This preserves existing listeners, filters, selected source, current product version, and in-memory proof state. Browser back/forward works, route cards have a programmatically indicated `aria-current="page"`, and map dimensions refresh on re-entry. Desktop side-rail and mobile sticky horizontal routes are separate navigation surfaces. W3C's [ARIA26](https://www.w3.org/WAI/WCAG21/Techniques/aria/ARIA26) and [multiple navigation routes](https://www.w3.org/WAI/tutorials/menus/multiple-ways/) are primary design guidance. No framework bundle, external session, or AI tool is needed.

**Design:** Retain the genuine bundled `evidence_world.svg` graphic and add modest moving color wash (disabled under `prefers-reduced-motion`), atmospheric page-specific hue, clear page context, a four-card action grid, and clearer reading surfaces. The existing external MapLibre/OSM and bundled Natural Earth geography remain the only map views; background illustration never represents geography or measured hazard.

## Source-quality experiment: exact denominators

Run `audit_feed()` directly against retained `usgs_4p5_week_capture_2026-11-29.json`, with the original SHA-256 **`b175d99a7d540223423fe4cdf7cfad0550a4cb4b0717cea1ebff3957a00da30b`**. This is **one archived rolling-week summary**; it is not a random sample of USGS or all global earthquakes.

| Recomputed check | Observed | Definition; no extra claim |
| --- | ---: | --- |
| Feature rows | 86 | Raw GeoJSON features in this one saved feed |
| Unique event IDs | 86/86 | Distinct source identifiers, duplicates = 0 |
| Valid reported point coordinates | 86/86 | GeoJSON Point; finite longitude ∈ [−180,180], latitude ∈ [−90,90] |
| Noninverted paired source timestamps | 86/86 | Both `time` and `updated` numeric; `updated >= time`; not third-party certified chronology |
| Summaries with a supplied `horizontalError` | 0/86 | Source property missing or null in every saved feature; *not* an accuracy estimate of zero |
| Summaries with a supplied `depthError` | 0/86 | Not enough information for uncertainty inference |
| Source magnitude methods | 62 `mb`, 21 `mww`, 2 `mw`, 1 `mwr` | Do not pool mixed methods as if equivalent revisions |

The validation UI deliberately has **no combined score**; each check names its denominator. Invalid or missing coordinate rows are counted and excluded from the mappable catalog rather than imputed. GeoJSON Point features with only longitude/latitude remain mappable with `depth_km=null`, and a separate `depth_observed` count never invents missing depth. Negative-time inversions are reported, not silently repaired. Synthetic adversarial tests include duplicate IDs, out-of-range points, a backward source update timestamp and a valid two-coordinate point without depth.

See USGS [GeoJSON Summary versus Detail](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php) and [ComCat definitions](https://www.usgs.gov/programs/earthquake-hazards/anss-comprehensive-earthquake-catalog-comcat-documentation). In particular, summary nullability must not be conflated with missing evidence from *every* detailed product.

## New conditional geometry: reported origin point-estimate separation

For two adjacent versions from the **same** ComCat `(source, type, code)` chain, and only when `type = "origin"` and both products provide finite, valid latitude and longitude:

1. Use the inverse geodesic on WGS84 if GeographicLib is installed; otherwise label a spherical Haversine fallback with radius 6371.0088 km.
2. Report the geodetic surface separation between **source-reported point estimates**; add the selected algorithm name.
3. If any input is missing, invalid, nonorigin, or out of bounds, return `null` and make no numeric claim.
4. Never interpret the length as a physical displacement of tectonic material, a shaking footprint, confidence ellipse, hazard area, or statistically significant earthquake relocation.

For the actual retained `us6000ue3p` USGS origin version pair: earlier `(53.7187, 158.0792)`, later `(53.7048, 157.9928)` (latitude, longitude), depth `188.422 → 191 km`, both magnitude 6.7 `mww`. **Calculated surface separation ≈ 5.89 km (spherical fallback in the runner);** the executable UI labels its exact active algorithm and does not assign uncertainty. WGS84 and spherical results will not be numerically identical. This is a transparent descriptive transformation of source fields, **not a new physical seismological finding**. Source product versions are identified by the [official USGS Products Documentation](https://ghsc.code-pages.usgs.gov/hazdev/pdl/userguide/products/); geodesic algorithm: [GeographicLib geodesics](https://geographiclib.sourceforge.io/geod.html).

## Scientific/UX acceptance gates

- **Automated:** 117 Python tests, seven Node jsdom test scripts, 45 exact opaque color-pair checks; loopback HTTP smoke serves all eight routes and checks actual source-derived quality counts, genuine origin geometry, signed portable passport verification and tamper rejection.
- **Responsive intent:** 320px minimum, 390px handset, tablet, laptop and desktop side-rail breakpoints; mobile tab strip scrolls horizontally rather than dragging the full document with it. `prefers-reduced-motion` disables new page entrance and ambient motion.
- **Preserved original evidence:** same pinned source hashes for 3 ComCat bodies, 15 genuinely versioned product chains and 38 older product objects, 86 summary source rows, separate event-level history and signed canonical claim computation.
- **Not yet passed:** actual Chromium pixel/overflow screenshot audit unavailable in this runtime (installed executable points to a missing Chromium binary). Cross-browser and real phone map/touch inspection, accessibility audit with assistive tech, native Arabic research terminology review and user comprehension study are outstanding.
- **Pre-registered study hypothesis:** short task-specific routes, explicit missingness fractions and labelled descriptive geodesics reduce time-to-correct-source and unsupported inference relative to an equivalent scrolling source-JSON baseline. Randomize users, pre-register primary accuracy outcome, report effect sizes and confidence intervals, avoid claiming results in advance.

All computed provenance and claim exports are still **local-signature integrity**, not USGS-signed attestations. This product is not a disaster alert, forecast, or authoritative hazard map.
