# v0.29 design research and decision

2 December 2026. Original implementation, no reference screenshots, artwork,
brand layout or third-party component code copied. These are documentation
observations, not a comparative usability study. No new UI runtime dependency.

| Reference / inspected documentation | Specific choice, strength and limitation | Transformed principle / rights |
|---|---|---|
| [Datawrapper](https://www.datawrapper.de/docs/category/getting-started) | Separates title/description, annotations and map types; authoring documentation rather than evidence verification | A sentence before a visual; explicit source caption. No hosted embed or copied assets. |
| [MapLibre examples](https://maplibre.org/maplibre-gl-js/docs/examples/) | Separate navigation, scale and attribution controls; interaction needs GPU/network fallbacks | Keep existing BSD-3-Clause bundled renderer; opt-in visible-area tiles and an honest coastline fallback. |
| [OpenRefine facets](https://openrefine.org/docs/manual/facets) | Reversible filtering with matching/total counts and retained row identity; dense for new users | Case/product selection retains source identity; never confuse a filtered subset with new independent evidence. No code reused. |
| [GOV.UK Details](https://design-system.service.gov.uk/components/details/) | Optional detail is revealed using a named disclosure; hiding essential instructions is inappropriate | Native details for hashes/technical appendix, primary answer/export always visible. No component code copied. |
| [Carbon data tables](https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines) | Structured headers and explicit formatting/expansion; wide comparison tables need space | A compact field/before/after ledger, horizontally scrollable only when necessary. No React dependency or Carbon styling. |
| [WAI APG](https://www.w3.org/WAI/ARIA/apg/patterns/) | Defines disclosure, status and keyboard semantics; ARIA alone does not prove usability | Native controls, visible focus, selected states conveyed in text; test accessibility tree and keyboard. W3C terms remain linked. |
| [USWDS typography](https://designsystem.digital.gov/components/typography/) | Typesetting is a system of measure, hierarchy and rhythm; a Latin-first reference cannot establish Arabic quality | Comfortable reading measure; system Arabic font fallback, generous Arabic line height, semantic headings. No font/code copied. |
| [Observable Plot accessibility](https://observablehq.github.io/plot/features/accessibility) | Labels/descriptions expose marks to assistive technology; a visual chart still needs a useful reading order | Native chronological version buttons plus textual claim states, no inaccessible canvas plot; Plot not installed. |
| [USGS product documentation](https://earthquake.usgs.gov/data/catalog/products.php) | Source/type/code/update-time hierarchy separates products and versions; technical terminology needs explanation | Exact identity remains next to the version strip; ordinary-language summary precedes raw terminology. Public science reference, not endorsement. |

## Three original directions

Scores 1–5 are a documented design judgment, not measured participant results.
Weights: task utility 30%, scientific honesty 25%, distinctiveness 20%,
accessibility 15%, performance 10%.

| Direction | Utility | Honesty | Distinctive | Accessible | Performance | Weighted |
|---|---:|---:|---:|---:|---:|---:|
| **Margin & Meridian**: paper field journal, ink rules, orange marginal notes, map and adjacent evidence ledger | 5 | 5 | 5 | 5 | 5 | **5.00** |
| **Night Instrument**: charcoal instrument, dense amber coordinates, timeline as console | 4 | 5 | 3 | 4 | 5 | 4.15 |
| **Source Chronicle**: large editorial story, sequential full-width version chapters, small locator | 3 | 5 | 5 | 4 | 5 | 4.25 |

Selected **Margin & Meridian**. Chronicle makes repeat version comparisons too
linear; Night Instrument resembles the existing dashboard. The selected design
keeps geography prominent, comparison compact and unsupported claims explicit.
No approval is needed for this reversible implementation choice.

## Wireframes before implementation

Desktop: masthead + language / case context strip / large result sentence with
adjacent export action / map (roughly 60%) + version strip and field ledger
(40%) / named Evidence Frontier and Claim Stability disclosures / technical
appendix. Case context persists across the eight compatible deep links.

Mobile EN: masthead → case selector → result → Download / Verify → Map and
Revisions buttons → one selected investigation view → Evidence Frontier →
Claim Stability → optional technical appendix. No nested vertical scroll.

Mobile AR mirrors inline layout and reading order. Timestamps, source place
names, IDs, JSON pointers and coordinates use isolated LTR spans. Content is
Modern Standard Arabic; an independent Arabic reviewer has not participated.

Acceptance: answer and primary action in first 900 px at 390/1440; one selected
case/product/version across routes; map never auto-connects; every changed
verdict can be traced to an observed source version; optional detail cannot
erase limitations. Measure actual browser output, not this wireframe.
