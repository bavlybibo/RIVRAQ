# Rights, source provenance and disclosure

## Rights decision pending

The RIVRAQ team's **original application code** does not yet have an explicitly selected open-source license. No MIT, Apache or GPL grant should be inferred from the presence of a public repository, a Devpost submission, or this document. The project is publicly source-available, with original application rights reserved unless the project owner explicitly grants a separate license. No new reuse permission is granted by this clarification; third-party terms remain separate.

## Separately licensed / public domain material

| Component | Provenance | Reuse terms / limitations |
|---|---|---|
| MapLibre GL JS 5.24.1 | Bundled `static/vendor/maplibre/` | BSD-3-Clause; retain bundled `LICENSE.txt`. Exact package integrity and asset hashes: `SOURCE.json`. |
| Leaflet | Bundled `static/vendor/leaflet/` | See bundled `LICENSE.txt`, retain copyright notice. |
| Natural Earth 1:50m land | `data/ne_50m_land_source.zip`; simplified GeoJSON derived mechanically | Public domain; upstream and SHA-256 recorded in `static/data/SOURCE.md`; 1:50m is **not** high-resolution terrain or earthquake shaking. |
| USGS earthquake source responses | Five exact saved public source bodies in `data/` | FDSN/event/feed URL and SHA-256 recorded in `data/README.md`. Original HTTP headers not retained; local files **are not** publisher-signed. Attribute USGS and respective contributing networks. |
| Remote basemap tiles | Optional MapLibre/Leaflet map provider links configured in UI | Provider retains its own terms and attribution; explicit detailed-map activation discloses IP and map viewport. Offline fallback remains available. |
| axe-core 4.14.1 | Exact npm development dependency, `package-lock.json` | MPL-2.0; test-only accessibility scanner, not loaded or bundled into production UI. |
| jsdom and its npm dependency graph | Exact development lockfile | Test-only; installed package license files apply. No `node_modules` in release. |

Official primary sources: [USGS FDSN](https://earthquake.usgs.gov/fdsnws/event/1/), [Natural Earth terms](https://www.naturalearthdata.com/about/terms-of-use/), [MapLibre license](https://github.com/maplibre/maplibre-gl-js/blob/main/LICENSE.txt), [Leaflet license](https://github.com/Leaflet/Leaflet/blob/main/LICENSE), [axe-core license](https://github.com/dequelabs/axe-core/blob/develop/LICENSE).

v0.29's original editorial layout uses installed system fonts, no copied
reference artwork or font distribution. Design references and transformed
principles are documented in `docs/V029_DESIGN_RESEARCH.md`. No new runtime UI
dependency was introduced. The privately captured December cohort and blank
review packets are outside this distribution; see `docs/V029_DECEMBER_COLLECTION.md`.

## Team & development transparency

RIVRAQ was developed for GenHacks 2026 by a three-person team:

- **Bavly Wagyh — Software development and engineering:** implemented the application, integrated its scientific and verification workflows, and developed the software.
- **Galal Ahmed — Scientific research:** led the search for relevant scientific literature and investigated promising research directions, ideas, and the most suitable approaches and solutions for RIVRAQ.
- **Moayad Kandil — Design:** worked on the application's interface, visual identity, and user experience.

### AI assistance disclosure

OpenAI Codex was used solely as a coding assistant for software implementation. It was not used to find or select scientific sources, carry out scientific research, or determine the scientific conclusions. Scientific literature research and exploration of research directions and solutions were conducted by Galal Ahmed; design work was conducted by Moayad Kandil.

The disclosure above matches the [submitted Devpost project](https://devpost.com/software/rivraq). There is **no requirement to use Kiro, AWS, paid AI credits or a hosted model**. The RIVRAQ project is separate from prior team projects; its provenance should be stated truthfully, and no old project source code should be silently repurposed.

The [GenHacks rules](https://genhacks-open.devpost.com/rules) allow APIs, libraries, templates and AI tools when disclosed, require work to start after November 1, 2026, and disallow copied work. Git in this workspace was initialized on November 29, 2026: it proves the local baseline was recorded **on that date**, not when every pre-existing source line was first authored. Preserve earlier release ZIPs and any original build logs for chronology.

## Project meaning and safety

RIVRAQ is a **scientific evidence-analysis prototype**, not an earthquake early warning service, earthquake prediction model, emergency instruction system, official USGS product or endorsement. A valid local Ed25519 signature proves the package and RIVRAQ claim re-derivation under a local signing key, not upstream authenticity or scientific truth. Maps and 3D Earth are geographic context, not probability, intensity, risk or uncertainty maps.
