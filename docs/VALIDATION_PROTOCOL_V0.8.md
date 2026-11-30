# RIVRAQ v0.8 / Scientific Core v2 + evidence planet

**Date:** 29 November 2026 · **Status:** implemented research prototype, not a validated scientific instrument or hazard product.

This document is the v0.8 implementation and falsification contract. It supersedes the *current build* sections of the earlier validation files, but preserves their history, tests and negative findings. The user requested (a) stricter conclusions, (b) a raw/semantic distinction, (c) source/precision/method fields and (d) genuinely 3D, polished but comfortable product art.

## 1. Defined claims and negative controls

| Question | Positive condition | Withheld or corrected case |
| --- | --- | --- |
| Did raw bytes change? | Different SHA-256 over **exact original payload bytes** | Formatting changes alone are *not* scientific changes. |
| Did tracked semantic fields change? | Different declared parsed values across views, including measurement, method, uncertainty, attribution and metadata | This semantic view is **not** exhaustive upstream meaning; untracked content can change silently. |
| Did the main earthquake estimate change? | A change to `magnitude`, `latitude`, `longitude`, `depth_km`, with `mag_type` separately tracked | A changed review status, timestamp, network, uncertainty or station count does not by itself change the main estimate. |
| Was an official-API source update observed? | **At least one adjacent pair** shares the official-API provenance and exact source URL and has an increasing `source_updated` clock | Two imports, saved-curated files, synthetic examples, source mismatch or mere local capture-clock increase do not pass. This still is **not a publisher signature**. |
| Was a source-scoped estimate update observed? | At least one qualifying adjacent pair changed the main estimate or method | A metadata-only official update is not called a changed earthquake estimate. |
| Is a magnitude-energy *approximation* informative? | Both magnitudes supplied, unequal and recognized as the exact **same** moment magnitude method | Mixed methods, missing magnitude, unchanged magnitude or incompatible type → **WITHHELD**. Not proof of physical energy change at the source. |
| Was relocation statistically significant? | Not supported in v0.8 | **Always WITHHELD** without validated covariance, correlated errors, definition of horizontal-error confidence coverage and statistical model. |
| Is upstream USGS provenance cryptographically authenticated? | Not supported in v0.8 | Ed25519 belongs to the **local RIVRAQ** signer. |

The primary methods and uncertainty fields use **USGS source names** as evidence, without inventing missing values: `magType`, `magError`, `magNst`, `horizontalError`, `depthError`, `net`, `locationSource`, `magSource`; context also includes `nst`, `gap`, `dmin`, `rms`, `status`, `updated`. The API parses and validates nonnegative finite error values and station counts. Blank or absent fields become `null`; the human UI says **Not supplied**. The magnitude method is a *model/estimator type*, not a confidence score. Additional field descriptions in [USGS event terms](https://earthquake.usgs.gov/data/comcat/data-eventterms.php) and [USGS CSV field documentation](https://earthquake.usgs.gov/earthquakes/feed/v1.0/csv.php).

## 2. v2 data contract, with old signed capsules preserved

Implemented in `rivraq/scientific_core_v2.py`, added to `report_for` in `rivraq/science.py`:

- `raw_sha256[i]`: SHA-256 of exact `snapshots[i].raw`.
- `semantic_sha256[i]`: SHA-256 of UTF-8 JSON sorted-key, compact canonicalization of **declared parsed fields**. `null` remains `null`. Integral float representation is normalized to the matching integer representation for equivalent numeric values.
- `measurement_sha256[i]`: SHA-256 of the five primary/method fields only. Distinct from the broader semantic digest.
- `adjacent_transitions[i]`: categorized field changes with before/after values, `raw_bytes_changed`, `semantic_fields_changed`, and per-pair `publisher_update_prerequisites_met`.
- `overall`: first-versus-last *endpoint* classification, with adjacent transitions still present even when values return to the start.
- `claim_gates`: publisher-update prerequisite, estimate-update prerequisite, compatible energy approximation, relocation significance withholding.

All category changes are structured, never a composite numerical “trust score”. Priority for a one-line endpoint classification: combined estimate+method → estimate → method → uncertainty/observational evidence → source attribution → metadata → raw-format/untracked-only → identical bytes. A classification like `ESTIMATE_CHANGE` can coexist with changed metadata; the full field list keeps those changes.

**Important reversion control:** for `A → B → A`, the `overall` endpoints can match, **while both adjacent transitions remain listed**. Real-update gates derive from *qualifying adjacent* transitions, not the endpoint alone. This prevents quiet disappearance of intermediate captured updates. The UI makes this distinction explicit.

**Compatibility choice:** the signed ZIP remains `rivraq-evidence-capsule-v1` with its v1 `comparison` and `claim_admissibility` fields unchanged. Newly generated packages add a signed `scientific_core_v2` object, recomputed and checked during offline verification. **Previously created valid v1 capsules without this extension still verify**; their absence is reported with `scientific_core_v2_verified = false`. No attempt is made to upgrade an existing signature silently.

## 3. User-facing evidence and accessibility

The main story uses three levels of attention:

1. **Source → evidence → proof**, shown in the hero and the user flow. The WebGL world is **decorative context** with real locally bundled Natural Earth 1:50m polygon outlines on a triangulated sphere. It is *not* a road/place-label map, earthquake hazard layer, uncertainty ellipse or physically simulated Earth. The source-reported point is projected onto the globe; synthetic point styling differs.
2. **Immediate comparison**, with a plain-English admissibility sentence and a clearly partitioned **Raw Diff / Semantic Diff** panel. Fingerprint details are collapsed until requested. A return to a prior endpoint is called out.
3. **On-demand measurement ledger**, collapsed under the source ribbon and displaying method, source-contributor attribution, magnitude error, number of magnitude stations, horizontal and depth error. Unknown is never zero. The existing detailed OSM/MapLibre/Leaflet map remains independent and navigable.

Global visuals: calm night-indigo → muted orchid → sage palette, thin grid/light fields and a restrained story element (3D perspective evidence vault). The background does not encode scientific magnitude or risk, and no color alone determines whether a claim is allowed.

Renderer constraints: locally bundled JavaScript, **no CDN, 3D engine, Kiro or paid credits**. A finite 64×128 mesh and at-most-1.5 device-pixel-ratio canvas help bound GPU cost. Rotation is slow, and prefers-reduced-motion disables its animation. Only animate while the hero is visible and the page focused. Unsupported or lost WebGL context falls back to the existing offline Natural Earth SVG atmospheric view; the scientific map does not depend on the hero. Responsive rules cover 320/390/660/768/980/1024/1250/1440/1920 px families, with larger reading widths and expandable supporting detail. These are **design rules**, not claims of live device certification.

## 4. Verification matrix and reproducible commands

From the extracted ZIP root, after first-time dependencies:

```bash
python -m unittest discover -s rivraq/tests -q
NODE_PATH=/path/to/jsdom/node_modules node rivraq/tests/test_claim_dom.cjs
NODE_PATH=/path/to/jsdom/node_modules node rivraq/tests/test_globe_dom.cjs
python rivraq/design/contrast_audit.py
python -m rivraq.tests.smoke_browser
```

The JS tests are test-only Node/jsdom helpers and are **not required to run the distributed application**. They use a mocked DOM/GPU; test assertion success does not equal a native Chrome/Edge pixel test. The Python suite checks formatting-only hashes, metadata-only changes, method incompatibility, uncertainty validation, A–B–A transitions and old/new signed capsule verification. A live loopback HTTP smoke checks the source-first app and download/verify/tamper endpoints.

`python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:<your-port>` requires a **working** Playwright + Chromium installation. It checks DOM width and creates screenshots at 320, 390, 768, 1024, 1440 and 1920. If the environment lacks the Chromium binary, report **UNAVAILABLE**—do not report visual-pass. Separate manual mobile Safari/Android Chrome and Windows Edge checks are still needed.

Color contrast: the separate audit uses opaque representative static pairs (five new v0.8 ledger/hero baseline tokens), **not composited translucent gradients**. Full-page contrast, screen readers, visual balance and device performance require real-browser testing.

## 5. Scientific sources and intended falsification

- [USGS earthquake event data terms](https://earthquake.usgs.gov/data/comcat/data-eventterms.php) — distinct reported network, location/magnitude source, station count, error, gap and RMS values.
- [USGS GeoJSON detailed feed format](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php) — exact source transport and missing-field limits.
- [USGS energy and magnitude explanation](https://earthquake.usgs.gov/education/how_much_bigger.php) — approximate (10^{1.5\Delta M}) relationship, not an event-specific uncertainty distribution.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) — the separate unsigned source-to-claim explanation graph.
- [Natural Earth](https://www.naturalearthdata.com/) — public-domain generalized 1:50m physical geography, no roads or seismic physics.
- [Hofman et al., CHI 2020](https://www.microsoft.com/en-us/research/publication/how-visualizing-inferential-uncertainty-can-mislead-readers-about-treatment-effects-in-scientific-results/) — motivates testing how uncertainty communication affects interpretation, **does not** establish product effectiveness.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) — contrast, motion and keyboard criteria for a planned real-user audit.

**Priority research experiment:** pre-register two groups: an ordinary JSON/USGS field viewer versus RIVRAQ v0.8. Blind-label held-out scenarios containing (1) bytes-only, (2) metadata-only, (3) method change, (4) numerical estimate change, (5) missing uncertainty, (6) A–B–A reversion. Primary endpoint = unsupported-claim rate. Secondary = correct source attribution, missing-data comprehension, detection of revisions, time-on-task and task success. Use paired source capture records, evaluate order effects and accessibility; do not claim improvement until measured.

## 6. Release blockers and honest limits

- No **genuinely observed multiple official revisions** were independently acquired for the default archived sample. The two-version demo is fictional and labelled. Unit fixtures exercise the logic, not an event history claim.
- USGS has **not** signed these capsules. A signer public key bundled with its own ZIP does not establish trusted identity.
- Missing covariance and error methodology preclude a statistical significance test; the app is not for hazards, alerting, public safety or earthquake prediction.
- Detailed map streets and place labels depend on external OSM-derived providers; the 3D hero offline coastlines do not substitute for them.
- Visual, accessibility and battery/performance review on physical devices, authentic Windows one-click launch, independent scientific methodology review and a participant comprehension study remain acceptance gates.
