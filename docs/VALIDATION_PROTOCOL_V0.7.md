# RIVRAQ 0.7 — Responsive Evidence, Scientific Change Passport and Verification Hardening

**Build date:** 29 November 2026 · **Scope:** local GenHacks Open-track prototype · **Scientific status:** falsifiable research tool; not a published scientific study, hazard advisory, or official USGS product.

This is a release acceptance ledger. A passed code test is **not** claimed to be a successful physical-phone rendering, internet tile-provider SLA, longitudinal USGS capture or a validated human-comprehension result.

## 1. Defects investigated and implemented corrections

| Observed or reproducible defect | Mechanism/root cause | v0.7 action | Evidence / caveat |
| --- | --- | --- | --- |
| Corrupted DEFLATE member could trigger HTTP 500 | `zipfile.read()` could raise `zlib.error`, outside the app's typed exception boundary | `safe_read()` converts corrupt ZIP member read failures into `EvidenceError`; API returns 422 | Corrupted DEFLATE regression in Python capsule and HTTP API tests |
| CLI accepts 2–10 MB ZIP; web uploader rejected above 2 MB | Three independent size constants diverged | Shared **10,000,000-byte** cap: `MAX_CAPSULE_BYTES`, streamed bounded API request, browser file precheck | A valid approx. 2.5 MB capsule verifies through API; raw snapshot/member limits still enforced |
| A publisher-update clock change looked like a changed *scientific* estimate | Previous UI inherited a broad source-revision admissibility flag | Distinct measured field set `{magnitude, mag_type, latitude, longitude, depth_km}`; **Scientific Change Passport** and hero wording distinguish metadata-only vs changed estimates | jsdom test covers both cases; **signed capsule-v1 gate protocol not changed**, preserving older verification; gate key needs v2 renaming |
| Raster map shown after the first tile despite other failed tiles | A `tileload` alone does not establish complete viewport success | Wait for tile-layer `load` event plus at least one successful tile; show partial-failure status | Mocked Leaflet DOM transition passes; **not proof of provider success** |
| Browser could wait ~36 seconds before offline map | Sequential 12s + 12s + 12s map phases | 7s primary vector, 7s alternate vector, 9s raster worst-case **23s**, earlier fallback for missing WebGL; 9s active style-switch timeout | Code-level and mocked state transitions verified; provider latency can vary |
| Event card wastefully stretched empty space beside map | Auto margin on bottom contextual warning + taller map | Content-sized warning and balanced desktop columns; explicit responsive map heights | User-supplied screenshots motivated change; exact physical-pixel layout still needs independent browser QA |
| Wide-screen text and secondary source data felt too small | Compact fixed typography and panel spacing | Larger desktop titles, rows, map labels and action target sizes; source Data Lab hierarchy | CSS breakpoint contract tested; human readability still unmeasured |
| Mobile main navigation disappeared | Header links hidden at ≤660px with no equivalent | Visible sticky horizontal, scrollable **Explore / Compare / Verify / Research** navigation with ≥44px touch targets | DOM existence, semantic labels and CSS checks pass; on-device touch/VoiceOver/TalkBack pending |
| Users had to trust an unobserved verification claim | Result was a technical ZIP status only | Optional **Run integrity challenge**: sign **synthetic** two-view example, change a raw member by one appended byte without resigning, demand verifier rejection | Real HTTP endpoint verifies `PASS` original and rejection of altered member; no claim of USGS attestation |

### Important limits of the fixes

- The 10 MB limit is a bound on the *compressed uploaded capsule*. Each ZIP member is bounded to 1.1 MB uncompressed; the aggregate must not exceed 10 MB, ZIP names cannot duplicate, and the manifest is verified before trusting source data. This avoids treating a 10 MB zip bomb as a valid archive.
- A **source-record update** may include only `updated` timestamps or review metadata. It must not be advertised as a changed measurement, physical earthquake movement, or statistically significant relocation.
- The verification challenge illustrates **local content integrity** and tamper sensitivity. If an adversary can replace both a capsule and its unpinned signer key, valid cryptography alone cannot authenticate the publisher. USGS did not sign this ZIP.
- The live detailed map is internet-dependent; the bundled Natural Earth coastlines are **generalized**, not actual high-resolution street names, relief, a shaking footprint or licensed offline OSM raster cache.

## 2. Responsive composition contract

| CSS viewport family | Intended composition | Specific high-priority checks | Status |
| --- | --- | --- | --- |
| 320px (small phone) | Single-column source tabs and event/card; horizontally scrollable stage navigation; map controls ≥44px | No document-wide horizontal scrolling; map overlays separate; clear CTA | Rules/unit contracts present; real browser **not run** |
| 390px (phone) | Full-width map, event card below, large labels, scrollable navigation | Map coordinate/readout never obscures active controls | Rules present; physical phone **not run** |
| 768px (tablet) | Single-column map and event, 2-column source picker where space allows | No overlapping hero/card; data filters retain adequate space | Rules present; tablet browser **not run** |
| 1024px (laptop/tablet landscape) | Two-column evidence/map where ≥980px; smaller right-card minimum; data panels adapt | No truncated event fields or unsupported infinite scroll | Rules present; browser **not run** |
| 1440px (standard desktop) | Dominant map paired with readable event, data lab under | No large empty event gap, map rendered at usable scale | User-provided earlier desktop screenshot inspected; **new build not visually rendered** |
| 1920px (large monitor) | Max-width 1680px content, larger titles, restrained text line length | Usable reading size, not an extremely dense dashboard | CSS rules present; new viewport render **not run** |

**Automated acceptance helper:** `python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:<port>` collects `scrollWidth`, major container geometry, overflow candidates and PNG viewport screenshots at all six widths. It deliberately blocks external HTTPS tiles for *layout* QA and selects the offline basemap. It uses optional Playwright and a **real Chromium binary**. In this executor, `/usr/bin/chromium` exists only as a wrapper and fails because `/usr/lib/chromium/chromium` is missing; therefore **no new Chromium viewport screenshots or geometry results were produced**. The helper exits with `2` for unavailable browser, not false PASS. The earlier user-supplied Windows screenshots are genuine visual evidence for v0.6, not v0.7.

Before sending a final competition demo: test **real Windows Edge/Chrome** at 320, 390, 768, 1024, 1440 and 1920 desktop-equivalent widths; Safari iPhone (including dynamic viewport/rotation); Android Chrome (touch/pinch, fixed mobile nav, file uploads), Windows at 125%/150% display scaling, keyboard-only route and zoom 200%, then reduced-motion screen-reader smoke. Capture screenshots with exact build `/health` **0.7.0**. Real external map tiles must be explicitly exercised, including style switch, server offline, no-WebGL, retry, attribution and a fresh event capture.

## 3. Verification performed in this build environment

| Gate | Test | Outcome |
| --- | --- | --- |
| Backend/science/security | `python -m unittest discover -s rivraq/tests -q` | **86 passed**, including compressed/corrupted ZIP rejection, 2.5 MB upload, bounded import and synthetic byte tamper |
| Live local server | `python -m rivraq.tests.smoke_browser` | **PASS** loopback ephemeral port, saved USGS source and catalog, source observations, signed ZIP verification, endpoint tamper rejection, v0.7 stage nav |
| Archive source explorer | `NODE_PATH=<jsdom-dir> node rivraq/tests/test_catalog_dom.cjs` | **PASS** 86 actual source rows, filters, catalog marker, source link, capture workflow separation |
| Map state machine | `NODE_PATH=<jsdom-dir> node rivraq/tests/test_raster_dom.cjs` | **PASS** mocked WebGL denial/raster tile readiness, distinct map markers, teardown/timeout |
| Change-label semantics | `NODE_PATH=<jsdom-dir> node rivraq/tests/test_claim_dom.cjs` | **PASS** metadata-only ≠ measurement change, scientific estimate wording, synthetic separation, mobile nav markup |
| Code syntax | `node --check` on dashboard/atlas JS | **PASS** |
| Color token contrast | `python -m rivraq.design.contrast_audit` | **9/9 PASS** for the stated color-token pairs, **not** complete WCAG certification |
| New full-browser visual audit | `python -m rivraq.tests.visual_responsive_qa` | **BLOCKED** missing functional Chromium binary; no test success claimed |
| Internet map in target Windows browser | Manual Edge/Chrome OSM tile load | **UNVERIFIED for this build** |

## 4. Scientific protocol and mathematical restraint

For two genuinely saved observations (A, B), the default comparison reports Δ in *estimated* source fields, and their computed WGS84 distance only when valid numerical coordinates exist. `source_updated` and review state can change without altering any estimate. The effective displayed measurement-change set is:

\[
S=\{\text{magnitude},\text{mag\_type},\text{latitude},\text{longitude},\text{depth\_km}\},
\quad N_S=\sum_{f\in S}\mathbf 1[A_f\ne B_f].
\]

When (N_S=0), the user sees **metadata-only update** (if the source gate qualifies) or **no tracked scientific change**, **not** a changed earthquake. A change of magnitude *method* is shown explicitly because comparing raw numbers across `mb` vs `mww` would conflate estimators. Approximate relative radiated energy \(10^{1.5\Delta M}\) is already gated to comparable recognized moment-magnitude types; it is **not** intensity, damage, relative hazard or actual released energy precision. Without comparable published location covariance/error semantics, a WGS84 displacement has **no statistical significance test**; the significance gate remains withheld.

The archived authentic **86-event** 4.5+ seven-day USGS feed is an observed selected sample; all **86 summary rows** lack the relevant horizontal/depth error values. This missingness applies only to the retained rolling-week summary, not individual detailed ComCat products or worldwide completeness. The included **single genuine detailed capture** is not a real longitudinal revision history. Distinct genuine first/second source versions must still be acquired, timestamped and audited separately.

Primary source/standards for interpreting the existing mathematical claims and map/data behaviors:

- [USGS ComCat data model](https://www.usgs.gov/programs/earthquake-hazards/anss-comprehensive-earthquake-catalog-comcat-documentation) and [product version lineage](https://earthquake.usgs.gov/data/comcat/products.php).
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) for the distinct **unsigned** source-to-claim receipt; this is not a public certificate of trust.
- [USGS earthquake energy approximation](https://earthquake.usgs.gov/education/how_much_bigger.php) for the limited magnitude-to-energy intuition, not a validated local risk model.
- [GeographicLib geodesic algorithms](https://geographiclib.sourceforge.io/) and the explicit sphere fallback in `science.py`.
- [Hofman et al., CHI 2020, uncertainty display](https://www.microsoft.com/en-us/research/publication/how-visualizing-inferential-uncertainty-can-mislead-readers-about-treatment-effects-in-scientific-results/), plus [preregistered 2023 uncertainty interpretation studies](https://pmc.ncbi.nlm.nih.gov/articles/PMC10438372/). They establish **research motivation**, not measured RIVRAQ benefit.
- [WCAG 2.2](https://www.w3.org/TR/WCAG22/) for accessibility acceptance, and [OSMF raster tile policy](https://operations.osmfoundation.org/policies/tiles/) for internet-usage constraints.

## 5. Unresolved launch/submission gates in priority order

1. **Real cross-device visual/accessibility QA** on the user's Windows, Android and iOS browsers with screenshots, keyboard/zoom, upload interaction, overflow checks and actual internet map labels. This build has a helper but no false emulator PASS.
2. **Two genuinely distinct saved USGS responses for the same real event** if available, plus verified source-response chronology and a defensible scientific-change story. Do not invent one merely to satisfy a demo narrative.
3. **Source integrity across trust boundary**: independent pinning/public distribution of project key fingerprint; ideally publisher-authenticated upstream source when/if available. Local Ed25519 alone only confirms local capsule consistency.
4. **Empirical comprehension trial** against an appropriate comparison view with preregistered primary endpoint, errors/abstentions and uncertainty intervals. No superiority or scientific novelty established by current code tests.
5. **Submission artifacts**: public source repository after secret review, ≤3-minute working demo video, Devpost descriptions/track/eligibility and final GenHacks rule check. No external publication or submission was performed in this development pass.

**Release decision:** v0.7 is a stronger locally functional, verifiable prototype, with material, explicitly tested security/semantics fixes. It is **not** production-ready, visually certified on every device, an authenticated publisher archive, a scientifically validated earthquake-warning system or a guaranteed hackathon winner.
