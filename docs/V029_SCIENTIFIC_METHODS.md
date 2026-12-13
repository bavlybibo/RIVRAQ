# Evidence Atlas: scientific methods and falsification ledger

The Atlas trace is `rivraq-evidence-atlas-trace-v1`, an **unsigned sidecar**.
The separately downloaded Passport v4 ZIP retains its established signed
schema. No frozen source, historical canonical report or prospective protocol
was edited. Reuse of a parsed response is internal; signed output is checked
byte-for-byte against the existing v4 derivation in regression tests.

| Claim / unit | Exact evidence and method | Missingness / falsification / status |
|---|---|---|
| Original body integrity / one response | SHA-256 of `_pinned_bytes` or exact uploaded bytes; `original_response` in Passport | Mutated source/claim ZIP rejected; **OBSERVED locally**, not USGS authorship |
| Product revision / one source/type/code identity | `comcat_revisions.py` sorts retained `updateTime` and preserves status, pointer and normalized product-object hash | First included version cannot establish a prior revision; conflicting identities/timestamps rejected; **OBSERVED**, not full historical event states |
| Tracked differences / adjacent pair | Explicit declared scalar-property field set; raw normalized product-object digest remains distinct from tracked semantics and qualified numeric inference | Absent/null/invalid/deleted/truncated values never become zero; method-only/format-only differences are not measurements; adversarial tests; **OBSERVED contract** |
| Origin estimate revision / adjacent origin pair | Existing Passport v4 gates, valid comparable fields and magnitude-method identity | Different/missing methods withhold magnitude comparison; non-origin products not applicable; **OBSERVED descriptive change**, not independent accuracy |
| Surface point separation / two origin coordinate pairs | `Geodesic.WGS84.Inverse(...)[s12]`, meters and km; exact reported decimal text and JSON pointers exported | Invalid/deleted/truncated pairs withhold distance. Missing GeographicLib gives an explicitly labelled spherical fallback. No covariance/inference model: significance **WITHHELD** |
| Moment estimate ratio / compatible Mw pair | `Mw=(2/3)(log10(M0[N m])-9.1)` implies `M0,2/M0,1=10^(1.5*(Mw2-Mw1))` | Requires finite nondeleted untruncated values and identical recognized reported moment methods. **Not measured radiated energy**, shaking, hazard or physical change to an earthquake |
| Evidence Frontier / one claim | Typed prerequisite registry in `evidence_atlas.py`; for each mandatory path P and available set E, missing is `P minus E` | No confidence score, probability or invented effort weight. All current paths are mandatory, non-substitutable; no fictitious alternatives. Acquiring evidence permits testing, not positive support |
| Claim Stability / one retained product chain | Existing v4 verdicts replayed at every included version against its adjacent earlier included version; changes include exact pointer, object hash, fields, method audit and status | No interpolation or undiscovered versions. Changed fields are dependencies/co-occurrences, **not proven causes**. Nested versions are not independent event samples |
| PROV-O / local derivation | Raw entity → software replay activity → trace entity; local software agent; original body SHA included | Local URNs, not upstream-issued IDs. No claim that USGS authenticated the graph. Vocabulary use, not a standards certification |
| Scoped quality / one retained source | Source identity, tracked-field completeness, local clock, method comparability, included coverage and independent-review status | Separate DQV measurements, no combined score. Independent validation remains `NOT_COMPLETED` |

The featured Kamchatka origin pair has two included versions and four qualified
estimate-field differences. Its WGS84 distance is about 5910.8647 m. Both
reported magnitudes are the same `mww`, so its moment estimate ratio is 1.0.
This is a source-derived example, not a generalization result. The trace stores
full calculated precision, while the UI rounds distance to 0.001 km; reported
decimal precision is not physical location accuracy.

Independent replay read the original GeoJSON's US/origin/us6000ue3p objects
at `/properties/products/origin/2` (earlier) and `/properties/products/origin/0`
(selected), bypassing the Atlas/parser calculations. GeographicLib 2.1
`Geodesic.WGS84.Inverse` gives **5910.86472323884 m**. Decimal subtraction
`191 - 188.422` gives **+2.578 km**. Offset-aware datetime subtraction between
`2026-11-28T13:15:06.781Z` and `2026-11-28T13:15:07.475Z` gives **+0.694 s**.
These are selected minus earlier **reported estimates**. The unsigned trace's
`estimate_deltas` includes only existing v4-qualified depth/time changes;
missing, deleted or invalid fields do not become zero. UI rounds these
descriptive quantities to three decimals and keeps significance withheld.

`evaluation-status` changes from `preliminary` to `confirmed`; `review-status`
remains `reviewed` in both products. These are administrative properties, not
a fifth estimate-field change or independently reviewed scientific truth.
The UI ledger separates scientific fields from methods/administration.
[USGS event-field definitions](https://earthquake.usgs.gov/data/comcat/data-eventterms.php)
explain depth and origin-time units and limits. A descriptive subtraction does
not establish common uncertainty, covariance, physical movement or a valid
relocation significance test.

The all-version replay reuses one parsed source and is bounded to 400 included
versions per selected product. Larger chains return a clear error; the original
source remains accessible. The existing parser's omitted-chain count remains
in its report. No missing chain/version is synthesized.

Critical-evidence sensitivity remains the existing bounded
`evidence_criticality.py` implementation: remove the preceding product or one
qualified field on one side in an ephemeral copy, then recompute exactly three
v4 source-change claims. It tests at most eleven scenarios. Raw-integrity
claims are excluded because the simulated bytes necessarily differ. A lost
supported verdict identifies rule sensitivity to that artificial deletion;
it is not a causal effect, a new publisher revision, minimal proof of all
possible evidence combinations, uncertainty estimate or independent validation.
Six `tests/test_evidence_criticality.py` cases cover unique-field dependence,
multiple-field redundancy, method-only changes, deletion/first versions,
original-source immutability and invalid API selection. Original bytes and
signed outputs are never changed by these knockouts.

## Inputs and export boundaries

Five frozen source bodies remain pinned. Three history events contribute 71
product objects in 33 chains, including 15 revised chains. These units differ
from the 86 summary-feed rows. Source bodies and included JSON objects are not
interchangeable: original per-version HTTP byte differences are unavailable
when only nested objects in one retained body exist. The trace explicitly says
`raw_version_bytes_comparison: NOT_AVAILABLE`; normalized object hashes do not
pretend otherwise.

Uploaded ComCat GeoJSON is `user-provided`. Its expected query URL is derived
from the event ID as context, not authenticated source identity. Its local
clock records inspection time, not an original HTTP receipt. Uploads are not
stored in the official capture database. They remain in the browser session
and can be exported in a signed v4 package with that unverified provenance.
Files without inspectable products are rejected by the Atlas; the existing
whole-event importer remains in the explicitly separate advanced tools.

Historical API keys such as `approx_energy_ratio` remain compatibility fields
for old signed capsules. Current Atlas output uses `seismic_moment_estimate_ratio`;
current whole-event UI wording also identifies moment estimates. Historical
signed bytes are never silently rewritten to adopt new terminology.

## Primary sources and tests

- [USGS product identity/status](https://earthquake.usgs.gov/data/catalog/products.php)
- [USGS magnitude types and unit convention](https://www.usgs.gov/programs/earthquake-hazards/magnitude-types)
- [USGS magnitude differences](https://www.usgs.gov/faqs/why-do-usgs-earthquake-magnitudes-differ-those-published-other-agencies)
- [Karney inverse geodesics](https://link.springer.com/article/10.1007/s00190-012-0578-z)
- [PROV-O](https://www.w3.org/TR/prov-o/) and [DQV](https://www.w3.org/TR/vocab-dqv/)

`tests/test_evidence_atlas.py` contains sixteen source/adversarial/API regressions:
actual archived replay, compatible moment semantics, changed/missing methods,
deleted/null/invalid/truncated data, coordinate rejection, A→B→A adjacency,
Frontier's non-observation rule, guardrails/provenance, unchanged v4 bytes and
unverified local import/export without official persistence, qualified depth/time
differences and missingness, WGS84 local direct replay, antimeridian, coincident
points and unavailable local-view states. The declared local projection and
equal-axis display policy are in `V029_LOCAL_COMPARISON.md`. Existing science,
tamper, source-integrity and frozen-protocol tests continue to execute.
