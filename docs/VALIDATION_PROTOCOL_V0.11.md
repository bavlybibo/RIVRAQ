# RIVRAQ v0.11 — Human Experience: design, falsifiability and device QA

**Date:** 29 November 2026. **Status:** implemented, automated DOM/HTTP/static token tests passed; rendered Chromium and genuine physical-device testing **unavailable in the present execution environment**. This document does not claim WCAG certification, a proven usability effect, a real-world hazard forecast or publisher authenticity.

## 1. Design problem observed, not merely proposed

The supplied screenshots of v0.10 showed approximately two issues:

1. Eight inspectable claims, technical pointers, hashes and downloads occupied much of the viewport. A non-specialist could struggle to find the actual conclusion before encountering the machine-level evidence. This is a **qualitative screen inspection**, not a measured user failure rate.
2. An almost uninterrupted dark surrounding field contained background gradients but no salient site-wide narrative artwork. More decorative opacity alone would not fix that distinction.

The new design preserves the full scientific engine but changes the ordering: **plain-language answer → source/map → qualified comparison → real ComCat product history → eight claim passports → offline validation → methods**. The new top answer exposes the most important missing conclusion rather than asserting anything that the underlying record cannot support.

## 2. Strict evidence contract

The answer panel consumes exactly the **existing** `renderReport(report)` payload. It reads the latest saved snapshot's source scope and `report.comparison`, with the existing admissibility gates:

| State | UI explanation | Explicit exclusion |
|---|---|---|
| One saved response | A prior full-event source revision has not been established | One snapshot must not be turned into invented before/after data |
| User selects synthetic demo | Controlled simulated exercise | No real earthquake or USGS revision is claimed |
| Official publisher update qualified and scientific estimate change observed | Captured source-estimate revision | Revised model output is not earthquake motion |
| Official publisher update qualified but no primary estimate change | Publisher record update without a qualifying primary-estimate change | Metadata-only update is not a new seismic estimate |
| Otherwise differing captures | Difference is visible, official revision qualification withheld | Byte or field difference is not independently verified source authenticity |

The prominent limitation explicitly withholds a publisher-issued signature and statistically significant relocation. The latest selected event ID remains visible. The separate ComCat product history does **not** replace the selected event in Explore and does **not** reconstruct a full-event earlier snapshot.

**Non-interference test:** switching EN↔AR must never change report data, map coordinates, selected product version, scientific thresholds, numerical claims or raw hashes. It only changes presentation text and document direction. Downloaded JSON/ZIP stays in the original machine-readable schema.

## 3. Visual system / why it is an actual background

- **Bundled artwork:** `static/evidence_world.svg` is a complete local SVG scene, served by the app. Left-side connected observations become flowing paths, and right-side concentric verification rings close the visual narrative. There is no raster download, stock photograph, remote art request or license uncertainty.
- **Clear decorative boundary:** artwork is marked `aria-hidden` in HTML and explicitly described as **not** geography. The actual event map is a separate MapLibre atlas / Leaflet raster fallback / offline Natural Earth 1:50m outline.
- **Page placement:** viewport-fixed `.evidence-world-background` under the page content, plus a bounded, lightly overlaid use inside the new answer panel; it remains visible in page gutters and section gaps. It is not an overlay atop scientific map tiles.
- **Depth hierarchy:** primary result uses light text on a deep indigo panel; uncertainty is textual, not encoded by color alone. Three facts are grouped in cards with visible labels. Progressive technical details remain expandable.
- **Typography:** headline and answer are intentionally larger; secondary labels and map controls have clearer touch areas. No essential operation depends on the ambient animation, which remains subdued and respects reduced motion.

The 40 curated opaque sRGB foreground/background pairs in `rivraq/design/contrast_audit.py` pass their specified WCAG 2.2 formula thresholds, including **nine new v0.11 pairs**. Examples computed during implementation: answer headline `13.54:1`; explanatory body `11.57:1`; main CTA `12.10:1`; keyboard focus pair `11.75:1`. These are **token pairs only**. They do not test translucent compositing, custom tile label colors, actual font rasterization, or the whole page.

Primary standards:

- [W3C WCAG 2.2 — contrast, headings, keyboard and input](https://www.w3.org/TR/WCAG22/)
- [W3C Internationalization — structural RTL markup](https://www.w3.org/International/questions/qa-html-dir)
- [W3C WAI — navigable page structure and landmarks](https://www.w3.org/WAI/tutorials/page-structure/)

## 4. English / Arabic behavior and limits

The visible language control changes the `<html lang>` and `<html dir>` attributes between `en/ltr` and `ar/rtl`, stores a local preference, updates the prominent answer and the existing comparison together, and translates major static controls, source choices, map choices, headings, verification steps and passport claim names, statuses, prerequisites and descriptions. A source identifier, scientific coordinates, hash, URL, time and original field key remain in LTR/isolation where appropriate to prevent bidirectional corruption.

**Scope warning:** this is a curated Arabic technical translation of the principal journey, **not certified full bilingual coverage**. Long research prose, detailed diagnostics emitted by third-party map engines and some application-generated source lists remain in English; translation of scientific uncertainty terminology has not been validated by professional Arabic-speaking seismologists. Subsequent steps should translate every diagnostic explicitly from source identifiers rather than blindly translating hashes or API responses.

### Bidi and contrast regression tests

`rivraq/tests/test_human_experience_dom.cjs` asserts:

- English boot, Arabic control and correct `lang=ar`, `dir=rtl`, `aria-pressed`, persistent preference;
- Source-provenance wording and simulator disclosure survive switching;
- The existing scientific-claim title and explanation, and passport claim labels, switch back to their exact English semantics;
- A previously completed verification result is **not erased** by toggling language;
- Map renderer gets a resize request after direction change, without switching maps, results or coordinates;
- The actual bundled SVG file is present and referred to by the stylesheet.

## 5. Map/device verification matrix — observed versus pending

| Test layer | What was exercised | Result |
|---|---|---|
| Backend map/source contract | Source events, genuine Natural Earth land polygons, local map assets, original report IDs | **Automated tests pass** |
| No-WebGL raster resilience | Simulated MapLibre unsupported → Leaflet/OpenStreetMap tiles → load/failure → offline fallback; controls and markers | **jsdom tests pass with mocks**, not a pixel-level browser test |
| Bilingual document direction / map-safe CSS | EN and AR changes with CSS rules isolating map, coordinates and raw hashes | **DOM/stylesheet checks pass**; visual LTR/RTL edge cases need browser QA |
| Responsive viewport matrix | Automated script prepared for **320, 360, 390, 430, 768, 1024, 1440, 1920px × EN/AR**, including overflow, screenshot and map-coordinate checks | **Not executed**: executable Chromium unavailable in the current environment |
| Real physical phones/tablets | iPhone Safari, Android Chrome, Windows Chrome/Edge at device scale and with touch | **Not tested**; require access to devices |
| Production external map tiles | MapLibre online atlas, OSM labels, relief terrain, raster and credit attribution under user connection | Actual online availability **not independently validated here**; fallback remains a separate real layer |
| Accessibility | Static contrast pairs, programmatic labels, keyboard focus CSS, reduced motion | **Partial checks**; screen-reader and keyboard-only walkthroughs still pending |

### Run the repeatable checks

```bash
python -m unittest discover -s rivraq/tests -q
NODE_PATH=/tmp/rivraq-dom-test/node_modules node rivraq/tests/test_human_experience_dom.cjs
python -m rivraq.tests.smoke_browser
python -m rivraq.design.contrast_audit
```

The `NODE_PATH` location above exists only in the development runner. On a new machine, install `jsdom` separately in a disposable environment or run the Python/HTTP tests without it.

For actual Chromium screenshots, start the app, copy its printed `http://127.0.0.1:PORT`, then:

```bash
python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:PORT
```

With Playwright and a compatible Chromium installed, that script captures each size in English and Arabic, reports bounding boxes, page overflow, map visibility and direction into `RIVRAQ_QA_RESPONSIVE/`. **Successful script completion would be viewport emulation, still not physical-device certification.** Do not fabricate screenshots or say this test has passed when the browser cannot launch.

### Required human checks before judging/demo

- Windows Chrome and Edge at 100% and 200% browser zoom; 360px Android Chrome; 390px iOS Safari; 768px tablet portrait; 1440px desktop.
- In each: locate the answer within 20 seconds, operate language toggle twice, traverse keyboard-only, see source badge, see a readable map or honest offline fallback, follow explanatory links, download/verify the signed passport.
- Stress test 200% font zoom, long Japanese/Russian event place, 64-character hash, 3-digit magnitudes and long Arabic localized source names; check there is no hidden clipping or unexpected scroll.
- Confirm map labels and attribution only appear for **actual** provider tiles, and that the offline outline never masquerades as a complete road/terrain map.
- Toggle OS reduced motion, disable WebGL, block external tiles, force a slow connection, and test imported unverified data and the synthetic simulator independently.

## 6. Scientific user-study proposal (not yet performed)

The new evidence hierarchy is an **untested research hypothesis**: showing an explicit, qualified conclusion before technical detail will reduce unsupported inference without diminishing provenance inspection.

**Preregistration proposal:** recruit at least 36 non-expert participants, randomly assign them to raw-JSON/older-panel-first versus answer-first RIVRAQ, balancing language choice and baseline scientific literacy. Use identical source-backed tasks: single capture, metadata-only difference, genuine same-product revision, synthetic example, missing-covariance relocation. Ask for three standardized judgments per task: (a) was a source update really observed, (b) did a measured value change, and (c) is the difference statistically significant or digitally attested? Ground truth comes from the explicit source record and claim gates, not a subjective impression.

**Primary outcome:** fraction of unsupported claims made by each participant across tasks, pre-defined with a scoring rubric. Secondary outcomes: task completion time, correct attribution of official versus local signer, confidence calibration, readability rating, and correct recovery of source provenance. Analyze one aggregate per participant; preregister the exact metric and use a two-sided randomization/permutation test and participant-bootstrap 95% interval. Declare practical improvement thresholds in advance; do not select a convenient threshold after seeing responses. Record task language, browser and screen width; report all exclusions. **There are currently zero observed participants and no demonstrated causal advantage.**

## 7. Release decision / next gates

v0.11 can be distributed as an explicitly labelled prototype with offline source/revision analysis and a much clearer bilingual primary journey. It cannot honestly be described as fully translated, independently WCAG-audited, successfully tested on physical phones, geophysically validated for relocation significance, or empirically proven easier for everyone. Gate further marketing or contest demo claims on the missing tests above.
