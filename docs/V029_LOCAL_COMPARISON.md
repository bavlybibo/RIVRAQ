# Geographic scale and final product refinement

Baseline `f83d681` is clean and locally passing: 248 Python tests, 10 Node
suites, real HTTP, 128 Chromium layouts, 32 axe scans, three-browser mobile/
desktop EN/AR journeys and actual provider/offline transitions. Release
validation `release-validation-20261213T181526Z` passed extraction, offline npm
reinstall, dependencies and Windows first-install/offline-reuse. This baseline
was committed before the following bounded refinement.

| Problem / evidence | Benefit and exact acceptance |
|---|---|
| Yelizovo's 5.911 km separation is only 0.91 screen px at 649.6 km/100 px in the inspected regional map | Add a source-derived local comparison at an explicitly separate equal-axis scale. Geographic marker coordinates never move to create visual spacing. Regional context and its scale remain available. |
| Regional label leader lines can be mistaken for displaced source points | State that only labels are offset. Local point positions come from a declared WGS84 projection; no jitter, fake terrain, uncertainty radius or inferred movement. |
| Six basemap mode controls dominate mobile context | Keep the connection/disconnection action visible and move unchanged layers into a named advanced disclosure. Keyboard, raster fallback and network lifecycle still pass. |
| Deep Evidence/Verify/Research pages repeat the full overview and delay their task | Compact the repeated result on these routes; preserve source identity, verdict, provenance boundary and export. At 390/1440 the claim selector or verification upload is visible within the opening 900 px. |

## Professional reference observations — 13 December 2026

- [NYT Graphics / ai2html examples](https://ai2html.org/examples.html): responsive
  compositions and readable text need different treatment from scaled artwork.
  Use real text and responsive plotting dimensions; no NYT fonts/layout copied.
  This is a public NYT graphics tooling reference, not an invented usability
  evaluation of an inaccessible Upshot article.
- [Financial Times Visual Vocabulary](https://github.com/Financial-Times/chart-doctor/tree/main/visual-vocabulary):
  choose marks for the question and pair graphics with explanation. A two-point
  comparison needs distance/direction and units, not a decorative global chart.
- [ArcGIS Living Atlas: multi-scale mapping](https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/mapping/mapping-in-multi-scale)
  and [large-label basemaps](https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/mapping/a-large-label-version-of-the-human-geography-basemaps):
  content and label density depend on map scale. Distinct regional/local scales
  are named; no detailed geographic features are invented. The Living Atlas
  app itself yielded no readable page text to the web tool.
- [Observable Plot projections](https://observablehq.github.io/plot/features/projections):
  projection choice has specific preservation properties; no projection is
  universally distortion-free. Use one declared center and explicit axes.
- [Linear's interface refinement](https://linear.app/now/behind-the-latest-design-refresh):
  consistent context and restrained navigation should let the active task lead.
  Compact repeated chrome on deep tasks; retain the established RIVRAQ palette.

These are source-attributed principles, not copied assets/code or a change of
visual direction. No new runtime dependency, chart framework or hosted embed.

## Local geometry contract

Use the existing GeographicLib WGS84 inverse between the earlier and selected
valid origin points. With its distance `s` and clockwise-from-north azimuth
`a`, the earlier-centered azimuthal-equidistant coordinates are
`E = s sin(a)` and `N = s cos(a)`. Thus `hypot(E,N) = s`; a WGS84 direct replay
recovers the selected geographic point. Axes share one pixels/km factor.
The [GeographicLib interface](https://geographiclib.sourceforge.io/html/python/interface.html)
defines angle/distance conventions; its
[azimuthal-equidistant reference](https://sources.debian.org/data/main/g/geographiclib/1.21-1/doc/html/classGeographicLib_1_1AzimuthalEquidistant.html)
describes distance and direction preservation from the chosen center.

This is a local comparison diagram without basemap detail, not a global
conformal/equal-area map, ground displacement path, covariance model or
relocation significance test. A joined line connects two estimates only.
Coincident points share one marker; the bearing is undefined. Antimeridian
pairs use the ellipsoidal inverse, never raw longitude subtraction. Missing
coordinates, deleted products or unavailable WGS84 support yield an explicit
unavailable state. A 500 km display limit is a local-view policy, not a
scientific confidence threshold. Original coordinates, bodies, v4 engine,
historical signatures and frozen December protocol remain unchanged.

Acceptance uses source-derived and labelled synthetic tests for WGS84 replay,
coincident points, antimeridian crossing, absent library/coordinates and stale
source state; real screenshots, three browsers, keyboard, reduced motion and
actual online/offline lifecycle are required. The 90-second comprehension
target remains NOT TESTED with humans. November recovery searched the supplied
local RIVRAQ ZIP inventories; no original 24-response archive or receipt set
was found. Its full alias audit remains BLOCKED; no recapture substitutes it.
