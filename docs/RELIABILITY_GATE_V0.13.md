# RIVRAQ v0.13 — Reliability Gate: routing, maps, focus, local HTTP boundary

**Release date:** 29 November 2026 · **Project:** GenHacks 2026 Open track · **Scope:** reliability and human experience; no change to scientific estimators or retained source bytes.

## User-facing contract

1. **Overview `/`:** the Evidence Planet returns as a genuine WebGL 3D sphere when WebGL is available. It uses **real bundled Natural Earth 1:50m coastlines** and locally rendered lighting. A GPU-less browser gets a **2D orthographic shaded-sphere fallback** using the *same* coastline polygons; this is explicitly disclosed in the globe caption. No tile provider is contacted for this hero.
2. **Explore `/explore`:** the real detailed map starts only **when this route is opened**, after layout is visible. Its MapLibre and Leaflet renderers are loaded from **bundled files on demand**. Leaving Explore tears down the active third-party tile renderer and stops its retry timers; reopening resumes the selected map for the current viewport. It tries OpenFreeMap vector styles, VersaTiles if the initial vector provider fails, then a no-WebGL OpenStreetMap raster map and finally the honest Natural Earth outline. The provider's availability or acceptance of a local origin is outside RIVRAQ's control.
3. **Network disclosures:** a visible notice identifies each possible third-party service, explains viewed-area requests and separates **source evidence kept locally** from the map tiles. The **Offline outline** mode stops *subsequent* tile requests; opening Explore may have already initiated an initial tile request. The scene of the 3D hero is never scientific hazard or terrain measurement.
4. **Focus and navigation:** all eight direct URLs and back/forward remain usable; route changes transfer keyboard focus to the newly visible page heading. Overview re-entry explicitly refreshes the 3D globe dimensions; Explore re-entry refreshes map dimensions. Sticky navigation has scroll offsets and visible focus.
5. **Responsive safety:** page and card widths explicitly allow content to shrink; long fingerprints wrap; map-view controls scroll *inside* their strip rather than widening the full document; reduced-motion handling remains active.
   The 1.6 MB bundled Natural Earth polygon data loads on demand only for Overview/Explore, and the download promise is shared across route visits.
6. **Local API boundary:** the server binds only to `127.0.0.1` on an OS-selected free port. HTTP `Host` is restricted to loopback names (plus `testserver` for unit testing); `/api/*` rejects mismatched `Origin` and `Sec-Fetch-Site` values `cross-site` / `same-site`. This reduces browser-driven local API attacks and DNS rebinding exposure. It is **not network-grade authentication** and should never be deployed as an untrusted shared server.

## Reproducible acceptance gates

**Executed in the build environment (29 November 2026):** **122/122 Python unittest checks passed; all seven browser-free Node DOM suites passed; 56/56 Chromium route × viewport × language cases passed with no page-level horizontal overflow or missing 3D planet frame.** A separate live Chromium request-observation gate verified that opening History skips large globe geometry, zero third-party tile requests on Overview, activation on Explore, map suspension/offline teardown and the return of the globe. Local HTTP smoke verified the eight deep URLs, original source bytes and signed-package verification. Chrome engine fallback is visually inspected but real hardware, iOS Safari and Android remain untested.

| Gate | Executable evidence | What it does **not** establish |
| --- | --- | --- |
| Core + signed export + local security | `python -m unittest discover -s rivraq/tests -q` | Independent USGS publisher signature, correctness of earthquake hazard interpretation |
| Browser-free route/focus state | `node rivraq/tests/test_page_router_dom.cjs` (with test-only `jsdom`) | Actual assistive technology behavior |
| WebGL and orthographic fallback wiring | `node rivraq/tests/test_globe_dom.cjs` (mock GPU / canvas) | Visual pixels or real hardware acceleration |
| Vector/raster fallback state | `node rivraq/tests/test_raster_dom.cjs` (mock tile events) | External map service uptime or license approval |
| Real HTTP process | `python -m rivraq.tests.smoke_browser` | Country-by-country provider connectivity |
| Real Chromium page screenshots & overflow | Launch local server, then `RIVRAQ_BROWSER_EXECUTABLE=<actual Chromium binary> python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:<port>` | Physical iOS/Android rendering; screen-reader task studies |

### Visual QA design

`visual_responsive_qa.py` now tests **56 unique route × width × language combinations**, covering all eight routes at 390px and 1440px in English/Arabic and the Overview/Explore routes at 320, 360, 390, 430, 768, 1024, 1440 and 1920px. It checks each **active** page, actual horizontal document overflow, readable route dimensions, Arabic RTL, source coordinate formatting and the 3D planet container. It saves evidence screenshots and geometry as separate temporary QA files. When the browser is absent, it returns code 2 and states that **no** viewport check was run.

The prior v0.12 script opened only `/` and clicked `#view-offline` inside a hidden `/explore` page, producing a timeout unrelated to the real map. This false test path is replaced.

### Network/privacy boundary and direct observation

- Initial Overview uses the **local** static renderer and `land.geojson`. Loading saved source JSON from local FastAPI does not contact tile services.
- Entering Explore is the user action enabling the detailed provider request. The first visible viewport may be transmitted via requests to `tiles.openfreemap.org` / `tiles.versatiles.org`, terrain requests to `tiles.mapterhorn.com` if terrain selected, or raster requests to `tile.openstreetmap.org` if the raster mode/fallback is used. As with normal web maps, the provider can observe client IP and requested tile coordinates; RIVRAQ does not transmit saved raw USGS source bytes to tile services.
- RIVRAQ does **not** prefetch/cache bulk third-party tiles; browsers should respect their normal HTTP cache headers and show OSM attribution. Do not use this prototype for industrial-scale map traffic.
- User-provided imports are explicitly marked as **unauthenticated** until independently checked. RIVRAQ's Ed25519 key signs locally produced packages only.

## Security and accessibility references

- [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) — fetch-metadata and Origin protections for browser requests.
- [MDN: Sec-Fetch-Site](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site) — distinction between same-origin and cross-site request context.
- [W3C WCAG 2.2 — 2.4.11 Focus Not Obscured](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum) and [2.4.7 Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible) — rationale for route-heading focus and sticky-nav offsets.
- [OpenStreetMap Raster Tile Usage Policy](https://operations.osmfoundation.org/policies/tiles/) — attribution, normal cache headers, no prefetch/bulk downloads.
- [Natural Earth](https://www.naturalearthdata.com/) — bundled generalized real land geography, **not** full-resolution streets, elevation or risk.

## Still requiring human-device verification

Test on actual **Windows Chromium/Edge**, Firefox, Safari on iPhone and Android Chrome: GPU lost/restored behavior; map gestures and keyboard wheel controls; 200–400% zoom; speech output and user comprehension in Arabic and English; long RTL source identifiers; offline transitions during a pending raster request; and tile availability from the actual Egyptian network. Automated viewport emulation is only an important intermediate acceptance gate.

**Scientific boundary:** all USGS provenance, byte hashes, retained versions, statistics and conditional WGS84/spherical geometry rules remain as documented in [VALIDATION_PROTOCOL_V0.12.md](VALIDATION_PROTOCOL_V0.12.md); this release does not invent a better uncertainty measure, publisher signature or physically observed relocation.
