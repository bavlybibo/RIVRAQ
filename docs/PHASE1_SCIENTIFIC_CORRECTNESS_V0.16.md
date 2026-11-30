# RIVRAQ — Phase 1 / Scientific Correctness acceptance record

**Implemented and locally evaluated:** 29 November 2026

**Planned review window:** 1–4 December 2026

**Build:** v0.16.0 · GenHacks 2026, proposed Open track

This document records what the current code actually proves, including
negative results and required external work. No future-dated experiment is
described as having run. The official [GenHacks rules](https://genhacks-open.devpost.com/rules)
and [judging criteria](https://genhacks-open.devpost.com/) govern submissions;
these scientific checks are development gates, not an award guarantee.

## Question and falsifiable scientific hypotheses

RIVRAQ asks whether a reader of an evolving USGS ComCat record can make a
*correctly scoped* claim about what a scientific source changed, while
retaining enough source evidence to replay the decision.

| Hypothesis | A failing counterexample | Enforced gate |
| --- | --- | --- |
| H1: missingness is not a measurement | `latitude` changes from absent/null to `0` | Distinct `ABSENT`, `NULL`, `UNSUPPORTED_TYPE`, `PRESENT`; no qualified estimate delta |
| H2: deletion is not an estimate | a deleted version carries a different numeric `depth` | Record deletion/status only; block estimate inference |
| H3: measurement methodology constrains comparison | magnitude changes from `mb=5.1` to `mww=5.5` | Record raw and magnitude-method change, **withhold** a directly comparable magnitude delta |
| H4: representation is not scientific change | `5.0` → `5.00` under unchanged type | Raw property difference and format-only record; no numerical revision |
| H5: valid location difference is descriptive only | a few kilometers between source-reported origin coordinates | Report source-estimate separation without geophysical movement or statistical significance |
| H6: legacy signed statements are reproducible | new parser fields unexpectedly rewrite old signed Passport bytes | Independently fixed SHA-256 of canonical v1/v2/v3 before v4; offline signed round trips |
| H7: another directory is not an assumed working environment | a bundled source path, local dev dependency or package cache quietly disappears | Extract ZIP, verify hashes, run relocated Python/Node tests and no-third-party parser |

These are deterministic **software correctness claims**. They are not
estimates of prediction accuracy on unseen earthquake records.

## Source model and scientific boundaries

The official [USGS How Products Work in ComCat](https://earthquake.usgs.gov/data/catalog/products.php)
describes products contributed by different seismic networks. We identify
an observed product lineage by `(source, product type, code)` and order
included versions by their reported `updateTime`. A product version remains
**nested in one actual captured event-response body**, not an independently
archived prior whole-event page. Every relevant JSON pointer and source SHA-256
remains available for inspection.

The [USGS Event API](https://earthquake.usgs.gov/fdsnws/event/1/) documents:

1. `eventid` selects a particular catalog event;
2. `includesuperseded=true` retrieves superseded **and deleted products**;
3. `includedeleted=true` additionally allows deleted *events* (and products),
   **but is mutually exclusive with** `includesuperseded`.

We caught and corrected a nonconforming combined-flag request during primary
source review. `official_query(event, include_deleted=False)` requests product
history; the alternative `include_deleted=True` requests deleted-inclusive
event status **without superseded product history**. The local acquisition
receipt explicitly records which query scope was used. Both modes are query
capabilities; no additional real response was fetched in this phase. A
retained deleted product is not proof that a deleted whole-event history is
fully reconstructible.

### An explicit comparison contract

For adjacent, non-deleted versions of a product, each field has the state

\[
S_f \in \{\text{ABSENT},\text{NULL},\text{UNSUPPORTED\_TYPE},\text{PRESENT}\}.
\]

Let `parse_f` be the relevant unit-aware parser. A descriptive estimate
revision for a tracked numerical/time field is admitted **only if**

\[
Q_f = I(\text{same product identity})\,
      I(\text{both nondeleted})\,
      I(S_{f,1}=S_{f,2}=\text{PRESENT})\,
      I(\text{valid parse}_1\land\text{valid parse}_2)\,
      I(\text{parse}_f(v_1)\ne\text{parse}_f(v_2))\,
      K_f.
\]

`K_f` is `1` for supported coordinate/depth/UTC-time comparability and for
**magnitude only when the two explicitly source-reported magnitude labels
match**, case-insensitively, without contradictory aliases. If the magnitude
method/type is missing, ambiguous, or switched, `K_magnitude=0`. Labels such
as `mb` and `mww` use different USGS measurement approaches; [USGS Magnitude
Types](https://www.usgs.gov/programs/earthquake-hazards/magnitude-types)
and [Why magnitude estimates differ](https://www.usgs.gov/faqs/why-do-usgs-earthquake-magnitudes-differ-those-published-other-agencies)
explicitly caution against assuming all reported numbers have identical
meaning. **Matching a reported type is a necessary, not sufficient, condition
for scientific calibration:** station sets, processing software, error models
and downstream method changes may still differ. RIVRAQ asserts only an
observed source-numeric revision, *not* comparability of full uncertainty
distributions or a physical change in the event.

The parser recognizes finite `latitude ∈ [-90,90]`,
`longitude ∈ [-180,180]`, finite magnitude/depth, and timezone-qualified
ISO-8601 `eventtime` / `origin-time`. It does **not** silently turn `NaN`,
`Infinity`, unparseable dates, ambiguous aliases or undeclared units into
scientific measurements. `0` is a valid numeric value distinct from absent;
identical parsed numbers with different string formatting are not new values.
More refined depth units and partial uncertainty metadata require later
validation against a larger independent corpus.

### What the output means

| Distinct output | Meaning | Forbidden inference |
| --- | --- | --- |
| `reported_property_changes` | Exact differences among tracked raw source-property representations | Measurement necessarily changed |
| `reported_field_availability_changes` | Presence/null/type state differs | Missing value is numeric zero |
| `reported_measurement_method_changes` | Source-declared method field differs | Method change equals numerical estimate change |
| `reported_qualified_estimate_value_changes` | Valid descriptive numeric/time revision under this limited contract | Scientific significance or a causal event change |
| `reported_blocked_estimate_value_changes` | A value-like raw difference lacks prerequisites | A zero, false or valid same-method conclusion |
| `reported_estimate_format_only_changes` | Parse-equivalent values have different source strings | Numerical revision |
| `status_transition` | Source version `DELETE`/`DELETED` state | Deleted product is a measured origin position |

The v4 Passport `origin_estimate_revision` claim returns **SUPPORTED** only
for an origin-type product with a qualified difference; **NOT_OBSERVED** for
available comparable fields with no numeric change; and
**INSUFFICIENT_EVIDENCE** when apparent differences are blocked. Its separate
`tracked_property_revision` can be SUPPORTED at the same time as an
insufficient/not-observed estimate claim: **raw revision and scientific
conclusion are intentionally different questions**.

The two-source-capture scientific evaluation has a distinct `scientific_core_v3`
addendum. Its observational unit is a **publisher-updated event-response pair
with compatible source URL**, not a nested ComCat product-version pair. It
preserves the older v2 signed result and overrides its former method-only
false-positive *in the newer gate*. Do not merge those two historical grains.

### Location and uncertainty

For source-reported origin coordinates, we compute a geodesic separation of
two **point estimates** with WGS84/Karney when GeographicLib is present, or
explicitly label the spherical fallback. A distance alone does **not** give
a confidence bound or show motion of the earthquake. QuakeML's [origin and
uncertainty model](https://quake.ethz.ch/quakeml/QuakeML2.0/BasicEventDescriptionDiscussion)
exposes additional uncertainty terms absent here. With properly transformed
paired position covariances, a potential statistic would need

\[
\Sigma_\Delta=\Sigma_1+\Sigma_2-C-C^{\mathsf T},\qquad
T=\Delta^{\mathsf T}\Sigma_\Delta^{-1}\Delta.
\]

Because neither cross-covariance `C` nor a justified reference model is
available in these selected sources, **RIVRAQ does not calculate or publish
`T` or its significance**. No manufactured `p` value or confidence percentage.

## Version/replay safety

The original `rivraq-claim-evidence-passport-v1`, `-v2`, and `-v3` canonical
JSON bytes, signed bundles and claim replay are retained; v4 is a new opt-in
API schema and the default **UI** schema. The public read-only judge data
uses v4. The API retains default v2 for older integrations.

For the same immutable pinned USGS body, selected `us6000ue3p` `origin`
product and capture clock, fixed canonical-output SHA-256 regression values:

| Historical schema | Expected exact canonical Passport SHA-256 |
| --- | --- |
| v1 | `2f6b43bc3addab76ce890ccbe31499b527fd99dc6480f0b38d94d6a2ef52b379` |
| v2 | `16373a7a3c7f8fbab7dee3d37b8d6e81e124c99850acd7badbe5d94bab62b66a` |
| v3 | `1eecf58424ce7582bb365a7bb7f66b213ef92207bb27e1140fd3457062a99100` |

SHA-256 here checks the **app's own sorted-key JSON serialization**, not
the RFC 8785 canonical JSON standard or any USGS-issued signature. A local
Ed25519 signature authenticates the local signing key **only after that key
has been independently trusted**. Same-source hash and an HTTPS URL are not
upstream content attestation.

## QA acceptance matrix and actual results

| Gate | Current observation | Status |
| --- | --- | --- |
| Missing/null/zero/unsupported/invalid numeric | Explicit adversarial synthetic fixtures, differentiated outcomes | **PASS — local** |
| Deleted product and numeric revision | Deleted blocks scientific estimate; status remains evidence | **PASS — local** |
| Method-only switch / different types / conflicting aliases / format-only | Separate raw changes, blocked or not-observed scientific claims | **PASS — local** |
| Same declared magnitude type, finite difference | v4 source-reported descriptive change can be supported | **PASS — local** |
| v1/v2/v3 signed historical replay | Three pinned canonical digests; old two-field capsule still verifies | **PASS — local** |
| v4 Passport signed replay | Mutations detected, claim recomputation rerun | **PASS — local** |
| Exact selected real-source files | Three preserved body hashes and 71 nested versions retained | **PASS — local** |
| Full application unit/integration tests | **163 Python tests** | **PASS — local** |
| English/Arabic DOM and preview regressions | **9 Node/jsdom suites** | **PASS — local** |
| Fresh archive in an unrelated directory | Manifest verified, Python/Node suites re-run, both one-click entrypoints answer actual localhost HTTP, separate third-party-free parser | **PASS — local** |
| Entirely new Python packages fetched via pip | Runtime dependencies already installed for test suite | **NOT TESTED** |
| Actual Chromium layout across routes and widths | Added CI browser job with Playwright and generated screenshot artifacts | **CONFIGURED; NOT RUN IN THIS ENVIRONMENT** |
| Independent expert labels / physical devices | Not recruited or observed | **NOT TESTED** |
| Live external deleted-event fetch | Opt-in query/parser contract tested on fixtures only | **NOT CAPTURED** |

Local command sequence from the unpacked ZIP's outer directory:

```sh
python -m unittest discover -s rivraq/tests -q
cd rivraq
npm ci --offline --ignore-scripts
npm test
cd ..
python -m rivraq.tools.fresh_environment_qa
```

The fresh-directory test verifies each manifest digest, reruns the full Python
suite using the current installed interpreter, **starts both the relocated
full-app launcher and read-only preview launcher and checks their HTTP responses
on their newly selected free ports**, reinstalls Node test packages
in a new directory using locally cached tarballs, then creates a new Python
`venv` without pip or inherited third-party site packages. Its **stdlib-only
parser** verifies the real pinned ComCat corpus and that geodesy selects the
truthfully named fallback. Per [Python `venv` documentation](https://docs.python.org/3/library/venv.html),
the virtual environment has separately isolated packages; that does not mean
the full FastAPI application was pip-installed into an empty Python environment.

The [official Playwright CI procedure](https://playwright.dev/python/docs/ci)
was used to configure `.github/workflows/ci.yml` to install matching Chromium
and OS dependencies before running `tools/ci_browser_gate.py`. It exercises
56 full-route combinations (route, viewport, language) plus six judge-preview
widths, source selection, bilingual direction, claim display, horizontal
overflow and screenshot artifacts. **The workflow has not been triggered or
observed on hosted GitHub Actions**; installing the test is not a pass. Nor
does desktop browser emulation certify actual phones/assistive technologies.

## Actual research limitations and decisions for Dec 1–4

1. **Dec 1 — schema/units review:** independently review raw USGS product
   property dictionaries and the actual semantics of `magnitude-type`,
   `magnitude-method` and location methods across different networks. Require
   primary documentation or observed field evidence before changing any
   interpretation. Freeze a new dataset before testing it.
2. **Dec 2 — adversarial deleted/missing corpus:** capture permitted official
   event IDs with explicit receipts, including distinct query modes and
   deletion cases. Record HTTP status, errors and response clocks without
   overwriting previous observations; do not count nested versions as new
   HTTP samples. Do not run unbounded API scraping.
3. **Dec 3 — external build/browser:** push the existing CI definition to an
   owner-approved repository, inspect Chromium screenshots and failures,
   repeat on real phone and keyboard/screen reader, and correct any errors.
4. **Dec 4 — reproducible acceptance:** freeze exact held-out source bodies,
   run reviewer-blinded claim labels, reconcile false-supported claims with
   explicit denominator/cluster units, and write pass/fail evidence.

All four dates are **planned activities**, not backdated completed work.
Publication, competition eligibility, original code license, external
expert sign-off and Devpost submission remain the owner's responsibilities.
