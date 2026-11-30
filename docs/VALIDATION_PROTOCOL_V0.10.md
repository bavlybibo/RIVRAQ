# RIVRAQ v0.10 — Claim-to-Evidence Engine & signed Evidence Passport

**Implementation date:** 29 November 2026. **Scope:** local USGS ComCat product-level evidence inspector. **Position:** independent research prototype, not endorsed by USGS, not an earthquake warning/hazard model or certified trust service.

## 1. Why the engine exists

The v0.9 archive contains three actual saved USGS ComCat `includesuperseded=true` response bodies with **15 same-product version chains** and **38 earlier included product versions**. That is sufficient to establish that **specific contributed product fields were revised**. It is not automatically evidence that (a) a complete earlier event was reconstructed, (b) a user's geophysical event moved, (c) the reported difference is statistically significant or (d) USGS signed a RIVRAQ artifact.

In a user's 2026-11-29 v0.9 screenshot, a **ShakeMap** version comparison contains product-property magnitude `3.7` → `6.9` and depth `5.0` → `197.4`. These are real displayed **ShakeMap product properties**, but cannot be automatically promoted to a revised **origin-product earthquake estimate**. The v0.10 engine makes that distinction falsifiable. Official USGS source material defines `origin` as basic hypocenter and magnitude parameters, while ShakeMap is a separate product: [USGS product types](https://earthquake.usgs.gov/data/products/) and [product version identity](https://earthquake.usgs.gov/data/comcat/products.php).

## 2. Data model and formal verdict contract

Input is **one pinned raw ComCat GeoJSON response** with source URL, acquisition clock and provenance label, plus a selected `source`, `product_type`, `code` and `update_millis`. The engine re-parses the source bytes and resolves **exactly that included product version**, not a free-text user claim. The local data parser adds `source_json_pointer` to each product, pointing to the precise original product object in `/properties/products/<type>/<index>` using RFC 6901 escaping (`~0` and `~1`). The pointer is not a new upstream URL or a comprehensive source archive.

Available machine verdicts:

- `SUPPORTED`: specific declared tests found the necessary evidence **within scope**.
- `NOT_OBSERVED`: the tested evidence does not show a tracked field change. This is not proof of no other change.
- `INSUFFICIENT_EVIDENCE`: required preceding product version is not included.
- `NOT_APPLICABLE`: an inapplicable product type was selected (e.g., ShakeMap for the **origin** estimate gate).
- `WITHHELD`: stronger evidence or a verified method is missing, and the system refuses to assert the claim.

There is **no numeric trust or confidence score**. This is an explicit prerequisite system, not a supervised classifier or a probabilistic seismic model. In pseudocode:

```text
selected = exact source/type/code + exact update_millis in retained response
prior = immediately preceding included same-product version, if any
changed = declared tracked scalar fields differing between (prior, selected)
origin_change = changed intersects {latitude, longitude, depth,
                                    magnitude, magnitude-type, eventtime}

same_product_revision   = SUPPORTED iff prior exists
tracked_fields_changed  = SUPPORTED iff prior exists and changed is nonempty
origin_estimate_changed = NOT_APPLICABLE if selected.type != "origin"
                       else SUPPORTED iff prior exists and origin_change
                       else NOT_OBSERVED / INSUFFICIENT_EVIDENCE
significant_relocation  = WITHHELD (no validated covariance + predeclared test)
whole_event_history     = WITHHELD (superseded products != prior event GeoJSON)
USGS_attestation        = WITHHELD (no publisher signature verified)
linked_content_analysis = WITHHELD (external contents not downloaded)
```

The eight exact identifiers produced by `rivraq/claim_passport.py` are:

| Claim ID | Question and strict boundary |
| --- | --- |
| `raw_body_integrity` | Can we recompute the SHA-256 for these retained raw bytes? Not publisher-authenticity proof. |
| `same_product_revision` | Is there a previous included version of the same **source/type/code**? |
| `tracked_property_revision` | Did any **selected scalar property fields** change? Not entire product-content diff. |
| `origin_estimate_revision` | For `type=origin` only, did reported origin-estimate fields change? Not a physical movement. |
| `reconstructed_whole_event_history` | Deliberately withheld: no old whole-event GeoJSON reconstructed. |
| `statistically_significant_relocation` | Deliberately withheld: no validated joint uncertainty/covariance model or preregistered test. |
| `upstream_publisher_authentication` | Deliberately withheld: no verified USGS digital attestation. |
| `linked_product_contents_analysed` | Deliberately withheld: grids, XML and other linked files were not downloaded. |

Each verdict includes `required_checks` with explicit true/false conditions, `missing_prerequisites`, `evidence` pointing to the exact source response hash and product-object JSON pointer, and an explanatory English sentence. The UI presents a summary first, and reveals prerequisites on demand.

## 3. Portable Evidence Passport layout

At the moment a user selects a product version, RIVRAQ exposes a machine-readable `rivraq-claim-evidence-passport-v1` object. It includes:

1. `subject`: event and the precise contributing source, product type/code, selected update time and earlier included time, if any.
2. `original_response`: exact official query URL, acquisition clock, provenance label, source byte count and SHA-256. This is **local acquisition metadata, not certified by USGS**.
3. `observations`: actual adjacent changed scalar fields and source JSON pointers.
4. `claims`: eight stable, inspectable verdicts with prerequisites, evidence references and missing prerequisites.
5. `verdict_counts`: descriptive counts of each status, never a trust score.
6. `provenance_graph`: compact W3C PROV-O-aligned JSON-LD with `prov:Entity`, `prov:Activity`, `prov:used`, `prov:wasDerivedFrom` and `prov:wasGeneratedBy`. Local fragment identifiers model **RIVRAQ's** derived source-to-claim chain. They are not upstream-issued product URIs. No full SHACL/JSON-LD interoperability certification is claimed.

Optional signed ZIP members (precisely five, names fixed):

```text
manifest.json                  App-specific sorted UTF-8 canonical JSON
manifest.ed25519.sig           Ed25519 signature over exact manifest bytes
signer_public.pem              Self-issued RIVRAQ public signing key
passport.json                  Machine-readable claim/evidence passport
source/comcat-original.geojson Original archived source response bytes, unchanged
```

The manifest explicitly covers SHA-256 digests of `passport.json`, the original raw GeoJSON and the public key. Signing uses existing local RIVRAQ Ed25519 identity. RIVRAQ's canonicalization contract is **not RFC 8785 JCS**, and the local signer does **not** authenticate USGS upstream data or independent key identity. RFC 8032 is the normative [Ed25519 reference](https://www.rfc-editor.org/rfc/rfc8032.html).

## 4. Offline verifier: more than a signature check

The verifier enforces 10 MB compressed upload limits, fixed member names, no duplicates, per-member uncompressed limits (raw ComCat max 5 MB, passport max 200 KB, manifest max 16 KB), valid strict JSON, Ed25519 signature, canonical manifest/passport bytes, and **exact digest checks for all signed components**.

Then it takes the included original GeoJSON and independently **recomputes all eight claims and source pointers** from the selections embedded in the signed passport. If any result differs, the package fails even if somebody used the local key to re-sign a **different unsupported verdict**. This does **not** stop somebody from creating a separately sourced, self-signed but misleading record; that is why upstream provenance, signer anchoring and scientific truth remain separate gates.

Verifier result reports:

- ZIP integrity / signature check status;
- independently recomputed claim count;
- signer key fingerprint and whether it matches this particular machine's local anchor;
- explicit `upstream_source_signature = NOT VERIFIED / NOT PROVIDED`;
- the exact selected product identity and update time.

The existing `rivraq-evidence-capsule-v1` format for full-event snapshots is **unchanged**; the passport has its own schema, endpoints and verification path. No older valid ZIP is silently reclassified as a claim passport.

## 5. Endpoints and user workflow

| Operation | Local endpoint | User-facing action |
| --- | --- | --- |
| Inspect verdicts | `GET /api/passport/{event_id}` + `view,source,product_type,code,update_millis` | Automatically on selecting an included product version |
| Export JSON | Same GET route | Download machine-readable Evidence Passport |
| Export signed ZIP | `GET /api/passport/bundle/{event_id}` with same selected-query fields | Download passport plus original source and self-issued signature |
| Verify offline | `POST /api/passport/verify`, raw ZIP body, ≤10 MB | Pick a downloaded ZIP inside local RIVRAQ |

The `view=curated` path is pinned to the bundled saved original USGS response; `view=latest` uses separately persisted newer user-captured response bytes. They are never mixed in the same passport or downloaded source. Missing/invalid source identities are rejected with HTTP 422. Transport errors and source parse errors never become fabricated claims. Source URLs are server-resolved from previously saved validated official URLs, not user-supplied arbitrary remote addresses.

## 6. Actual evidence case and regression behavior

On `us6000ue3p`, `source=us,type=origin,code=us6000ue3p`, selecting the later included version yields **4 `SUPPORTED` and 4 `WITHHELD`**: original bytes can be hashed; there is a previous same-product origin; some tracked scalar fields changed; some actual origin fields changed. The engine still withholds previous whole-event reconstruction, significance, upstream digital authentication and linked content analysis.

Selecting the *earliest included version* yields `INSUFFICIENT_EVIDENCE` for the historical and change gates. Selecting an actual `shakemap` chain yields `NOT_APPLICABLE` for the origin-estimate claim even if ShakeMap's own magnitude/depth properties differ. No product-type substitution is silently admitted.

Automated tests cover:

- pinned real response body, source pointer dereference into actual original JSON and PROV-O graph shape;
- first included version, same-origin product vs ShakeMap, unknown source/type/code/time selection;
- signed ZIP creation/verification, explicit local signer anchoring;
- one altered original byte and one altered passport verdict, both rejected;
- **forged semantic verdict with an updated manifest and newly calculated local Ed25519 signature**, rejected after raw-source recomputation;
- HTTP JSON inspection, ZIP export and binary upload verification, including invalid inputs;
- curated-vs-newly-saved response separation after a newer capture;
- frontend rule-card status transitions and link binding to selected time/view;
- complete Python/DOM unit suites plus real loopback HTTP smoke.

## 7. Human-centered visual interface

The v0.9 user screenshots showed a compact but dense history inspector with very small source labels and a ShakeMap version comparison that could be mistaken for a primary earthquake change. v0.10 adds an optional layer **directly after the product version timeline**: one clear headline, selected source identity, three simple verdict counters, rule cards that expand only when needed, a warm signed-passport download action, and a local ZIP-check box. The main event map is not modified by selecting an archive case.

The visual system adds gently layered **night-sky teal/orchid light, faint source-orbit contours, pearl text and warm brass caution accents**. It uses CSS only; no huge background download, no fake geographic map, no ungrounded model visualization. Important history text is increased to approximately **13–16 px**; the new claim introduction is 16 px; main controls are at least 50 px high. Responsive layouts use 1000/660/370 px breakpoints and respect `prefers-reduced-motion`. Selection/verdict meaning is always conveyed by text, not solely by color.

The audit expands from 21 to **31 explicit sRGB contrast token pairs**; these cover representative text/background and focus pairings, **not rendered gradients, third-party maps, device-pixel layouts or comprehensive WCAG conformance**. Native Chromium was missing from this runtime; real-device visual checks and user-research outcomes must remain open.

## 8. Pre-registration proposal — proving usefulness, not inventing success

A future study can compare RIVRAQ against raw ComCat JSON and the official event viewer using the same source cases. **Primary endpoint:** rate of unsupported scientific claims per participant/task, especially interpreting ShakeMap product-property magnitude as an origin estimate. Secondary measures: correct source attribution, time to accurate answer, recall of missing prerequisites, selected source identity and successful offline passport verification. Randomize UI order; balance scientific and non-scientific participant backgrounds; use a predetermined scoring rubric and report confidence intervals, sample size and exclusion rules transparently. This is a **proposed evaluation**, not a completed experiment or peer-reviewed finding.

### Primary references

- [USGS How Products Work in ComCat](https://earthquake.usgs.gov/data/comcat/products.php) and [USGS Data Products](https://earthquake.usgs.gov/data/products/) — product identity and source/estimate distinction.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) — `Entity`, `Activity` and `wasDerivedFrom`/`used` vocabulary.
- [IETF RFC 8032](https://www.rfc-editor.org/rfc/rfc8032.html) — Ed25519 local signature algorithm.
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/) — focus and contrast design references, not a claim of certification.
- [USGS Event API](https://earthquake.usgs.gov/fdsnws/event/1/) — original `eventid` and `includesuperseded` behavior.

**Hard scientific boundary:** portable local integrity and recomputable claim gates are **not** publisher signatures, uncertainty-aware earthquake relocation, a validated physical model, seismic monitoring, or an established human-understanding improvement.
