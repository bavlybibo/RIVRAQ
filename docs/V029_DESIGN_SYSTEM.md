# Margin & Meridian / production design system

One token sheet: `static/evidence_atlas.css`. Three initial CSS links replace
15: two bundled map renderer sheets and the Atlas sheet. Historical diagnostics
are consolidated, scoped inside `.legacy-workspace`, and loaded only when the
named Advanced source tools disclosure opens. Original DOM IDs, listeners,
verifier and source controls are retained. New layout uses no decorative globe,
glass surface, gradient cards or pseudo-geological illustration.

| Token | Value | Opaque contrast against paper |
|---|---|---:|
| Paper | `#f4f1e9` | Background |
| Ink | `#182c31` | 12.89:1 |
| Secondary text | `#4d6265` | 5.72:1 |
| Source annotation / withheld | `#a5401d` | 5.55:1 |
| Supported within scope | `#246356` | 6.21:1 |
| Keyboard focus | `#005f91` | 6.11:1 |

Ratios use the repository's sRGB contrast function. Automated axe checks inspect
real rendered routes separately. Provider map colors, native OS controls and
human comprehension are not certified by these token ratios. Status always has
text, never color alone. Thin rules divide hierarchy without a wall of cards.

Typography: locally installed Segoe UI/Tahoma/Arial for body and Arabic;
Georgia/Times for Latin editorial headings. No fonts are copied or redistributed;
system font availability varies by platform. Arabic headings use the system
sans stack with greater line height and no artificial letter spacing. No claim
of professional Arabic review. Numeric IDs, dates, coordinates, place names and
JSON pointers are isolated LTR; surrounding controls/layout follow RTL.

Hierarchy: 32–52 px primary Latin result; 29–46 px Arabic result; 23–27 px section
heading; 14–16 px primary explanation; 11–13 px source annotation. The primary
answer/export is intended to fit the opening 900 px viewport at tested widths.
Expert hash/JSON material stays in a disclosure with wrapping/contained overflow.
Spacing follows an 8 px base with 12/16/24/32/48/64 px major separations.

Desktop: map and adjacent version/field ledger. Mobile: one Map/Revisions view
at a time, with the same case context and dedicated Evidence view. Sticky task
navigation retains the event/product/version summary. Case changes disable
exports and clear the previous claim/markers while awaiting the new result.
Native controls and disclosures provide keyboard semantics. Route changes move
focus to the visible task heading; version selection restores focus to the new
version button. Hover never carries essential information.

Maps start with truthful generalized Natural Earth coastlines. Explicit user
activation connects the detailed vector map and visible-area tiles; streets,
relief, alternate provider, raster and offline options remain. Point markers
have no fabricated uncertainty ring. Provider attribution stays on the map;
source points never become hazards or shaking footprints. Reduced motion
disables animation; no continuous 3D renderer is needed for the main task.

## Dependency / license decisions

- No new runtime UI library, font, bundler or chart dependency.
- Existing MapLibre/Leaflet and geography attribution remain in
  `RIGHTS_AND_ATTRIBUTION.md`; provider tiles are requested in a visible viewport,
  not downloaded into a redistributed offline tile pack.
- Added **axe-core 4.14.1**, test-only, MPL-2.0, exact npm lockfile. Not shipped
  as runtime JavaScript. [Upstream](https://github.com/dequelabs/axe-core).
- Used **Prettier 3.10.2**, MIT, as an ephemeral source formatter; no runtime or
  package dependency. No reference artwork/design-system code was copied.
- Existing runtime pins remain unchanged. Fresh install, dependency inventory
  and advisory audit results are retained in the workspace QA artifacts.
