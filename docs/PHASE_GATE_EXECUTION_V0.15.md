# RIVRAQ — phase execution, scientific contract and unresolved gates

**Snapshot:** November 29, 2026 | **Software:** 0.15.0 | **Competition:** GenHacks 2026, Open track *proposed, organizer may reclassify*.

The goal is a falsifiable, provenance-aware prototype; no unrecruited reviewers,
unretrieved source response, inaccessible mobile device, or absent deployment is
ever represented as successfully tested. "Completed" below means **local code
and tests** only. Original copyright/licensing and real-world validation are
distinct acceptance gates.

## Current status by phase

| Phase | Local implementation and objective test | External or human acceptance required |
| --- | --- | --- |
| **0 — Governance & reproducibility** | Git baseline `6a11d9d`, tag `v0.14.0-audited-baseline`; pinned original response hashes; original-code rights explicitly **unlicensed** pending owner decision; third-party credits; deterministic release ZIP with per-file SHA-256; CI definition. | Owner chooses original-source license; authentic eligibility and start-date evidence; public remote setup and CI run. |
| **1 — Reliability & safety** | 149 Python tests, nine jsdom suites; no-GPU and raster fallback tests, loopback-only server, forbidden external-Origin protections, optional map-tile notice and 8-route focus handoff. Zero-dependency read-only preview starts on a free port. | Actual Chromium layout automation could not execute in this runtime: browser binary absent; no physical device, assistive-technology or live map-provider verification. |
| **2 — Real source corpus** | Five pinned original USGS response bodies: 3 ComCat histories, 1 event view, 1 rolling-week feed. 71 nested product versions / 33 same-product lineages / 15 with earlier versions; 86 one-feed rows. New bounded raw-body acquisition and HTTP metadata receipt tools. | Prospective independent captures, recorded actual upstream headers, larger sampling frame and adversarial corpus **NOT captured**. |
| **3 — Scientific claim-to-evidence engine** | v3 four-state field availability, comparable changes, status/deletion, conditional geodesic, same-product observed lineage, eight-claim reproducible local Passports, Ed25519 ZIP replay and v1/v2 compatibility. Synthetic & pinned regression cases pass. | Independent seismological calibration and interpretation review; external validity unknown. |
| **4 — Human experience** | English/Arabic read-only 3-step walkthrough with exact downloads and withheld claims; full 8-page bilingual app retains local 3D context and optional detailed MapLibre map. Keyboard semantics and reduced-motion CSS included. | Real mobile screenshot checks, accessible screen reader observations, localization research sessions, quantitative user success tests. |
| **5 — External validation research** | Prospective source protocol, dual-reviewer blind-label schema, original-label preservation, anti-leakage checks, descriptive false-supported & coverage metrics with denominators. | Recruit consenting independent reviewers, preregister freeze, run participant study, blinded adjudication and statistical analysis: **NOT DONE**. |
| **6 — Submission readiness** | Rule/rights checklist, release packaging, working local evidence viewer, inspectable source, presentation outline and 3-minute demo specification. | Owner chooses rights, publishes GitHub and demo, records and uploads real video, completes Devpost and personally confirms eligibility. **Not submitted.** |

## Primary research model: what exactly is being measured?

Let an event-response body be \(B_e\), a saved byte sequence with
\(h_e=\mathrm{SHA256}(B_e)\). Each product instance is keyed by
\((source,type,code,updateTime)\), while a candidate product lineage is keyed
by the first three values. This corresponds to the [USGS ComCat documented
product identity model](https://earthquake.usgs.gov/data/catalog/products.php).
Pair only adjacent versions already **inside a single saved response**; they are
not themselves independent HTTP captures or full earlier event pages.

For a tracked property \(f\), the v3 engine records:

- **Field state** \(s_f\in\{ABSENT,NULL,UNSUPPORTED\_TYPE,PRESENT\}\).
- **Comparable value change** \(M_f\) only when both states are PRESENT,
  value differs and neither version has a deletion status.
- **Availability change** \(A_f\) whenever the reported states differ; this
  is **not** automatically evidence of a changed numerical estimate.
- **Status transition** separately, including deletion; linked-product file
  bytes are not assumed to have been downloaded.

For two nondeleted `origin` point estimates with valid coordinates, the
WGS84 inverse geodesic describes the separation of **reported estimates**.
There is **no significance test** from distance alone. A hypothetical paired
horizontal-covariance model would need the covariance of their difference:

\[
\Sigma_\Delta=\Sigma_2+\Sigma_1-C-C^{\mathsf T},\qquad
T=\Delta^{\mathsf T}\Sigma_\Delta^{-1}\Delta.
\]

Here \(C=\operatorname{Cov}(x_2,x_1)\) describes dependence between estimates.
If *valid Gaussian, coordinate, covariance and model assumptions* were separately
justified, \(T\) could be evaluated against an appropriate reference
distribution. These archived top-level origin properties **do not provide the
joint uncertainty needed**, so the engine **withholds** statistical significance.
See [QuakeML origin uncertainty model](https://quake.ethz.ch/quakeml/QuakeML2.0/BasicEventDescriptionDiscussion).

The signed ZIP supports the independently checkable operation
`RIVRAQ signer signature valid?`; it does **not** answer `USGS signed this
body?`. The provenance model follows the distinctions in [W3C PROV-O](https://www.w3.org/TR/prov-o/):
source entity → local capture activity → derived product observation → v3 claim,
without inventing upstream publisher attestations.

## External experiment: preregister before running

1. Construct a prospective holdout of event **clusters**, stratified by product
   contributor, event time, magnitude, product family and region. Freeze
   selection, archive retrieval failures, and exclude all three development
   events (`us6000ue3p`, `us6000ucvm`, `us6000ud6h`).
2. Two separate reviewers label original bytes and claim definitions while
   blinded to engine verdicts. Preserve both raw labels and adjudication;
   document consent, expertise and deviations.
3. Compare each v3 claim verdict with the adjudicated verdict. Report
   **false-supported rate** as supported-by-engine but not supported-by-reference
   divided by all engine-SUPPORTED claims. Report coverage separately, never
   with an invented all-purpose accuracy score.
4. For uncertainty, calculate interval estimates with the **event** as the
   clustering unit, e.g. a prespecified cluster bootstrap when there are
   enough events, and Wilson bounds for appropriate independent Bernoulli
   margins. Do **not** interpret zero errors among a few correlated product
   versions as population-level certainty.
5. User-study primary outcome: binary correct identification of the allowed
   conclusion and its missing evidence. Secondary outcomes: task time,
   overconfident incorrect change claims, perceived clarity and confidence.
   Counterbalance interfaces/events to reduce ordering confounds; recruit
   real participants and preregister minimal practical difference/sample size.

## Engineering verification (local)

```bash
python -m rivraq.demo.build
python -m unittest discover -s rivraq/tests -q
cd rivraq
npm ci --ignore-scripts
npm test
```

Latest local result **149/149 Python unittest methods** and **9/9 Node DOM
suites** passed. The test suites include synthetic missingness, deletion,
ambiguous duplicate product IDs, corrupted signatures/source bytes, conserved
original JSON pointers, cross-version Passport replay and Arabic switching.
The corpus and test fixtures are not a blinded accuracy study. A Chromium-based
visual regression test was **attempted** here but the installed launcher lacks
the actual Chrome/Chromium executable; do not claim the responsive pixel gate
or physical-device checks passed.

## Release acceptance / security

- Source and all original archived bytes are pinned and checked before build.
- `RELEASE_MANIFEST.json` records path, size, exact SHA-256 for every file.
- Archive excludes `.git`, `node_modules`, `.rivraq-private`, private SQLite,
  local credentials and keys. Bundled MapLibre and Leaflet license texts remain.
- Static preview needs no CDNs, API tokens or browser storage, reads only local
  JSON files and uses a server binding strictly to `127.0.0.1`.
- Full app's optional online map **does** transmit map requests to external
  tile hosts after user navigation; offline fallback is available.

## Sources and competition requirements

- [GenHacks official rules](https://genhacks-open.devpost.com/rules): student
  age 13+, project started inside competition window after Nov 1, AI/library
  disclosures, ownership rights and no reuse of prior projects.
- [GenHacks overview](https://genhacks-open.devpost.com/): equal 25% Impact,
  Technical Execution, Creativity and Presentation; 3-minute embedded video,
  public source code, Dec 26 2026 at 5 PM EST deadline.
- [USGS product semantics](https://earthquake.usgs.gov/data/catalog/products.php),
  [USGS FDSN event service](https://earthquake.usgs.gov/fdsnws/event/1/),
  [QuakeML origin metadata](https://quake.ethz.ch/quakeml/QuakeML2.0/BasicEventDescriptionDiscussion),
  [W3C PROV-O](https://www.w3.org/TR/prov-o/).

**Responsible conclusion:** the delivered prototype demonstrates source-scoped
revisions and explicit epistemic boundaries. It does **not yet** demonstrate
generalizable scientific performance, user-study advantage, trusted publisher
authenticity, hosted availability or a completed competition submission.
