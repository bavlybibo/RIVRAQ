# RIVRAQ v0.9 — Genuine ComCat product revision dataset and visual provenance

**Recorded:** 29 November 2026. **Release status:** working local research prototype; not an official USGS service. **Goal:** demonstrate real archived *product-level* evolution without inventing previous full-event snapshots.

## 1. Ground-truth retrieval contract

The official [USGS FDSN event API](https://earthquake.usgs.gov/fdsnws/event/1/) supports `includesuperseded=true` **only when `eventid` is specified**. It returns available superseded and deleted ComCat products in the event GeoJSON. This does **not** mean that an arbitrary past *whole event-page GeoJSON state* can be reconstructed.

Exact saved-query format:

`https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us6000ue3p&includesuperseded=true`

USGS's own [How Products Work in ComCat](https://earthquake.usgs.gov/data/comcat/products.php) identifies a product by **source, type, code, and update time**. A later *version* requires the same `source/type/code` identity and a distinct `updateTime`; a different ShakeMap, origin, contributor, or event identifier is **not** a revision of the same product. The retrieval API may not expose *every* version ever held by any upstream producer; we only claim versions in the retained HTTP response.

## 2. Real archived dataset ledger

All three raw files were downloaded from the official endpoint **on 2026-11-29**. Their body bytes are bundled untouched; exact byte counts and SHA-256 values are pinned in Python regression tests. `captured_at` for these three bundled examples comes from their **local file modification times**, not from preserved HTTP headers or an independent USGS-signed date.

| Real event / file suffix | Raw response bytes | Original response SHA-256 | Same-product version chains | Previous product versions included | Selected field-change transitions |
| --- | ---: | --- | ---: | ---: | ---: |
| `us6000ue3p` / `comcat_us6000ue3p_superseded_2026-11-29.geojson` | 278,120 | `766eee06965a9280067ab64029037ad94747f16a106ed40712b1196cdfe402e5` | 8 | 19 | 17 |
| `us6000ucvm` / `comcat_us6000ucvm_superseded_2026-11-29.geojson` | 181,083 | `6657165fc27286c45f49b22154c43bcd0e687e8ab39c38591b780e73b64a43ab` | 4 | 12 | 8 |
| `us6000ud6h` / `comcat_us6000ud6h_superseded_2026-11-29.geojson` | 120,797 | `2aa455513c3c9556fe2bae36e39dbac12b4c1b15743ae27244e954f28a972aea` | 3 | 7 | 4 |
| **Bundle total** | **580,000** | **Three separate independent fingerprints** | **15** | **38** | **29** |

These figures are descriptive counts **within these three bounded saved HTTP responses**; they are not estimates of global revision rates, coverage, or USGS data quality. The three events were purposively selected because their actual response exposes useful version chains. No representativeness claim.

## 3. A case you can personally reproduce

Within the saved `us6000ue3p` USGS response, choose `origin / us / us6000ue3p`. Two included versions of *this same source product* report:

| Product-reported property | Earlier product | Later product |
| --- | --- | --- |
| Magnitude | `6.7` (`mww`) | `6.7` (`mww`) |
| Latitude | `53.7187` | `53.7048` |
| Longitude | `158.0792` | `157.9928` |
| Depth | `188.422` km | `191` km |
| Evaluation status | `preliminary` | `confirmed` |

This **does establish** that the retained official response includes differing product-property reports for the same product identity. It **does not establish** that the hypocenter physically moved, that a statistically significant relocation occurred, that uncertainty narrowed, or that the earlier value was the earliest ever published. The `updateTime` timestamps are product-submitted chronology, while the local capture clock is the later downloader timestamp; neither is an authenticated upstream signature.

## 4. Explicit and falsifiable calculations

Let `P` be the list of raw product objects in one captured ComCat response. Define identity key `K(p)=(source,type,code)`, and product version key `V(p)=(source,type,code,updateTime)`.

1. Deduplicate only identical `V` keys. List versions per `K` in ascending reported `updateTime`.
2. `genuine_version_chains = Σ_K [number_of_versions(K) > 1]`.
3. `superseded_product_versions = Σ_K max(0, number_of_versions(K) − 1)`. This is a **count of earlier included versions**, not a formal status classification for each item.
4. For each adjacent pair, `changed_fields = {f in tracked_property_set: earlier[f] ≠ later[f]}`. Missing (`null`) and a supplied zero or number are distinct. Only a clearly declared subset of scalar `properties` is compared, and the full comparison coverage is **not claimed**.
5. `raw_sha256 = SHA256(raw HTTP response body bytes)`; **no JSON reserialization** is used when downloading the archived body. A product-object hash over canonicalized JSON is a secondary object fingerprint, not a signature by USGS.

Separate **Raw Diff** and **Semantic Diff** in the main event comparison do not automatically gain older full-event snapshots just because the product inspector found versions. This is an intentionally enforced science boundary.

## 5. Source acquisition, durable evidence and limits

| Action | Behavior | Evidence boundary |
| --- | --- | --- |
| Select one of three cases | Loads bundled actual response bytes and source-relative product chains, offline | Only downloaded-once response body, no original HTTP header record |
| Enter a USGS event ID and capture | Sends an explicit HTTPS request to a fixed official endpoint with `includesuperseded=true` | Internet required; upstream errors remain errors, no fake historical data |
| Save new reply | Saves `raw` byte BLOB, source URL, SHA-256, acquisition timestamp and available `Date/ETag/Last-Modified/Content-Type` to SQLite | HTTP headers may be absent and are not independently signed attestations |
| Repeat identical reply | Unique `(event_id,source_url,sha256)` avoids counterfeit new versions | Repeated acquisition is not a different source version |
| Download original bytes | Returns saved raw BLOB unchanged | Exact local integrity reproducible with SHA-256; source signature still unverified |
| Inspect version timeline | Displays same-product chronological object versions and declared changed scalar property fields | Linked `.xml`, ShakeMap grids, PDFs and `contents` bytes were not downloaded |

The bundled three cases remain separately retrievable as pinned **`view=curated`** copies even after a newer official acquisition for the same event ID. The case picker also shows locally retained **official capture** cards after a restart. Clicking a case retrieves that *particular* retained view, and its **Download original bytes** link includes the matching view selection. This prevents an archived SHA-256 and a newly captured body from being accidentally mixed in the same visual proof.

The prototype rejects event ID patterns containing URLs, slash-paths, query injection or other non-ID characters before requesting the official service. The source response has a **5 MB** body limit; product counts are bounded at **5,000**; larger records are rejected rather than silently truncated. The visible list limits at most 120 chains and openly exposes the omitted count. Local storage uses `RIVRAQ_DATA_DIR` when configured or the private `.rivraq-private` folder. Historical product records never get written as fake main-event capture rows.

## 6. Scientific error controls and documented tests

1. **Positive pinned-source check:** all three SHA-256 strings, response sizes and observed chain counts must match exact bundled bytes.
2. **Positive true-version check:** `us6000ue3p` / `origin` / `us` preserves the two distinct reported depth/position/status values above.
3. **Negative product-identity control:** place two otherwise identical source objects into different *product-type* lists; the parser must report **zero** multi-version same-product lineages.
4. **Negative duplicate control:** duplicate an identical `source/type/code/updateTime` entry; it must not create a historical version.
5. **Negative source-mismatch/control:** JSON event ID and official query URL disagreement, invalid response shape, invalid IDs and oversize responses must fail.
6. **Persistence/replay control:** save real source bytes to private SQLite; reload exact bytes, deduplicate a repeated response and verify the raw download route.
7. **Transport failure control:** simulated unreachable official endpoint must yield an explicit error and must never silently return a bundled case as a successful new network acquisition.
8. **Frontend behavior control:** isolated DOM test drives a *real-origin-derived* fixture, chronology, selected field changes, missing-earliest caveat, source hash, input validation and offline fallback.

## 7. UX quality and limitations

The new **Product history** section is a self-contained, optional step between Compare and Verify. It offers three obvious case cards, an official-event lookup, 3 numerical counts, an inspectable product list, an interactive chronological timeline, selected field comparisons and two primary provenance actions (**original source** and **download saved bytes**). Comparing product versions never changes the selected event or map center in Explore.

Visual design uses a restrained **midnight-ink / lavender / soft aqua / warm brass** spectrum with atmospheric layered gradients and fine orbit/grid accents. Brass indicates historical/source attention, aqua describes reported source changes, lavender indicates navigation/selection; explanations remain words, not colors alone. Larger typography and generous spacing are intended to lower reading cost. On widths below 900 px, the inspector becomes vertical; below 660 px case cards stack, the input/button become full width and field diffs become two-column stacked blocks; below 380 px actions stack. Focus states, keyboard-operable native buttons and `prefers-reduced-motion` follow the existing responsive code.

The deterministic sRGB contrast suite now checks **21** selected token pairs. These are specifically scoped foreground/background tokens, not an automatic WCAG certification of gradients, rendered fonts, dynamic maps or actual device screenshots. **Native headless Chromium was unavailable in this environment**; real 320/390/768/1024/1440/1920 viewport pixel QA, live OSM tile imagery, Windows one-click launch and user-comprehension studies remain explicit release gates. No UX preference or clinical/seismic-risk improvement has been empirically established.

## 8. Primary references

- [USGS Event Web Service — API parameters](https://earthquake.usgs.gov/fdsnws/event/1/) (`includesuperseded`, `eventid`, GeoJSON, deleted products).
- [USGS — How Products Work in ComCat](https://earthquake.usgs.gov/data/comcat/products.php) (product identity, version updates and preference).
- [USGS — GeoJSON Detail Format](https://earthquake.usgs.gov/earthquakes/feed/v1.0/geojson_detail.php) (event/detail product shape).
- [W3C — PROV-O](https://www.w3.org/TR/prov-o/) (formal provenance vocabulary, useful as a future export target).
- [W3C — WCAG 2.2](https://www.w3.org/TR/WCAG22/) (contrast ratios, focus and keyboard requirements).

This work is an independently developed research prototype. The official references define API facts; the 3 cases, calculations, hashes and negative controls are RIVRAQ's locally reproducible observations. Attribution is not an endorsement by USGS.
