# RIVRAQ v0.23 — Scientific Evaluation Denominators, Reviewer Agreement and UI Truthfulness

**Date:** Nov 30, 2026. **Status:** evaluation tooling and local interface
implemented; no prospective external evaluation or human-review data collected.

## 1. The scientific defect class closed

One real earthquake-event response may generate many product versions and
multiple claim judgments. A misleading evaluation can divide the number of
mistakes by every correlated claim row and later describe those rows as
independent seismic observations. A second problem is reporting raw reviewer
agreement as though it excludes agreement expected from marginal category
frequencies. This update makes both decisions inspectable without inventing
data, probabilities or independent reviewers.

The scoring code still accepts **only** externally supplied adjudicated rows
after the data-admission and development-event-exclusion gates. It never
generates human labels or an external performance estimate from saved
developer examples. The five verdicts (`SUPPORTED`, `NOT_OBSERVED`,
`INSUFFICIENT_EVIDENCE`, `NOT_APPLICABLE`, `WITHHELD`) are **nominal categories**.
No ordered distance between them is postulated.

## 2. The added statistics and denominators

Let `y_i` be the adjudicated reference label, `p_i` the deterministic v4
engine verdict, and `e(i)` the event ID for assessment row `i`. With the set
of all reviewed rows `R`:

\[
F_R=\frac{\sum_{i\in R}\mathbb{1}[p_i=\mathrm{SUPPORTED}\land y_i\ne\mathrm{SUPPORTED}]}{\sum_{i\in R}\mathbb{1}[p_i=\mathrm{SUPPORTED}]}.
\]

The row-level fraction is `null` when no prediction is `SUPPORTED`. It is a
**descriptive correlated-row ratio**; it is not a binomial sample estimate of
population error and receives no ordinary IID confidence interval.

Let `E` be the unique set of selected event IDs and `E_S` those with at
least one supported prediction. The cluster-aware summary reports:

\[
F_E=\frac{\sum_{e\in E_S}\mathbb{1}[\exists i:e(i)=e,\ p_i=\mathrm{SUPPORTED},\ y_i\ne\mathrm{SUPPORTED}]}{|E_S|},
\quad F_{E,all}=\frac{\#\text{events with any false support}}{|E|}.
\]

`F_E=null` if `|E_S|=0`, rather than deceptively returning zero. All
numerators/denominators and per-event counts are exposed; they must not be
confused with iid earthquake sampling probabilities. Correlated claims from
the *same* event are grouped under that one event. The pre-registration's
magnitude/hemisphere stratification and source-window coverage need separate
design weights before anyone extrapolates to the world.

For the two independent-review columns `a_i,b_i`, unweighted nominal Cohen's
coefficient is:

\[
p_o=\frac{1}{N}\sum_i\mathbb{1}[a_i=b_i],\quad
p_e=\sum_{v\in V}\frac{n_{A,v}}{N}\frac{n_{B,v}}{N},\quad
\kappa=\frac{p_o-p_e}{1-p_e}.
\]

When `p_e=1`, return `kappa=null` and a code explaining the degenerate
single-category case. Outputs include raw agreement and `p_e`, with a
separate per-claim breakdown. **Kappa is not reviewer independence, expertise
verification, adjudicator quality or a performance metric for the engine**;
prevalence can affect its interpretation. Aggregated across distinct claim
types, kappa is descriptive only because claim rows share event clusters.

The evaluator now rejects empty/mixed protocol IDs and inconsistent reviewer
identity or role assignments across one defined two-person study. An
independent adjudicator and conflict rationale remain required by the outer
review-packet workflow. Real blinded assignment, qualifications and actual
human independence cannot be verified solely by identifiers in a CSV.

## 3. Synthetic falsification examples (tests, NOT real label data)

An explicitly mocked test contains **4 claim rows in 3 event clusters**. Two
false-support rows belong to *one* earthquake event. The expected row ratio
is `2/3`, while the event-level fraction among two clusters with positive
predictions is `1/2`, and the fraction among all three clusters is `1/3`.
Separate tests exercise `kappa=1` with varied agreeing categories,
`kappa=-1` for systematic opposing choices, and undefined kappa for a
single identical category. Protocol mixing and reviewer-identity swaps fail
closed. These are correctness **fixtures**, not measurements of RIVRAQ's
external accuracy or human-reliability performance.

## 4. Calm user-facing status and access

The `/research` page now provides a dated source/review-status panel in
English/Arabic with three stable counters: `3` locally retained archived
ComCat event-response examples, `0/24` original HTTP direct recaptures of
the *fixed* web-extracted reconnaissance sample, and `0` independently
adjudicated event clusters. The original web transcripts are **not** raw
HTTP source bytes; the future prospective source frame is a different study.
The panel links to the original kappa paper and explains the event-cluster
denominator in plain language. It is a **Nov 30 release snapshot**, not a
live telemetry feed; update it only after saving independently auditable
receipts and protocol records.

CSS cards stack at <=650px and avoid narrower-scene horizontal card rows;
six explicit opaque sRGB foreground/background pairs pass >=4.5:1 contrast
audit. Real rendered text clipping, RTL, tile styling, keyboard-only browser
journeys and physical phone performance remain **not tested** in this build.

## 5. Web and executable evidence boundaries

The official [GenHacks rules](https://genhacks-open.devpost.com/rules) were
visually opened in Chromium: student entrants 13+, permitted tools with
appropriate disclosure, and submission close on Dec 26, 2026, 5pm Eastern
(Dec 27 midnight Cairo). Individual Egyptian residence/student/prize
eligibility requires the entrant's own confirmation.

The browser review machine could **not reach the local app** at an ephemeral
`127.0.0.1` port (`ERR_CONNECTION_REFUSED`) because the browser and executor
are in isolated environments. The executor has a `/usr/bin/chromium` launcher
but its target `/opt/codex/browsers/chromium` was absent. This means actual
viewport screenshots and live vector-map tile sessions were **not** exercised.
Opening the workspace's `file://` demo directly was also refused by the
browser's explicit URL security policy; no indirect workaround was attempted.
Actual checks rerun against **v0.23** in this environment:

| Gate | Observed result | Boundary |
|---|---|---|
| Python research/API/release regression | **208 passed** | Includes synthetic falsification fixtures; not independent science |
| Frontend Node/jsdom contracts | **10 suites passed** | DOM/state only, no rendered pixels |
| Real same-environment HTTP | **PASS**, all 8 deep-link routes, data/endpoints, signed-passport verification | Isolated loopback, not hosted multi-user QA |
| New opaque contrast pairs | **6/6 passed**, all >=4.5:1 | Does not cover translucent pixels or all map colors |
| Unpacked ZIP in fresh directory | **208 Python + 10 DOM suites**, 178 source manifest entries verified; local full-app and static-demo servers both answered HTTP | Python dependencies inherited from interpreter; JS test dependencies symlinked from current machine |
| Strict `npm ci --offline` in fresh directory | **BLOCKED**: missing cached `xmlchars@2.2.0` tarball (`ENOTCACHED`) | Not a JavaScript test failure; network-reinstall reproducibility remains unproved |
| Browser render/mobile/map provider session | **NOT TESTED** | Isolated browser cannot access the local service; executable absent |

`python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps` is the
successful *relocated-source* verification, **not** an independently installed
OS/dependency-stack test. A subsequent real-browser/phone session and a
fresh-network-install pass must be attached before claiming full device QA.

## 6. Research and official sources

1. Cohen, J. (1960). *A Coefficient of Agreement for Nominal Scales*,
   *Educational and Psychological Measurement*, 20(1), 37–46.
   [DOI: 10.1177/001316446002000104](https://doi.org/10.1177/001316446002000104).
   Original nominal kappa form adapted directly; no new scientific theory
   or proprietary statistical result is claimed.
2. [USGS — How Products Work in ComCat](https://earthquake.usgs.gov/data/catalog/products.php):
   product source/type/code and per-version update times are not independent
   whole-earthquake observations.
3. [USGS FDSN Event service](https://earthquake.usgs.gov/fdsnws/event/1/):
   event-level query parameters and superseded product scopes.
4. [W3C PROV-O](https://www.w3.org/TR/prov-o/): data source, derivation and
   entity provenance concepts; no implication of a USGS digital signature.
5. Davison and Hinkley-style IID bootstrap is **not applied** to correlated
   claim rows. Cluster-aware resampling, if used in later studies, must
   be registered and justified against the sampling frame; see
   [Bootstrapping Clustered Data (JRSS B, 2007)](https://doi.org/10.1111/j.1467-9868.2007.00593.x)
   for methodological context rather than a validated RIVRAQ CI.

## 7. Unfinished external gates

1. Recapture the **fixed 24** web-text event IDs as exact direct original
   HTTP responses with strict receipts. Current verified count: **0/24**.
2. Separately acquire and freeze the **prospective** source frame with a
   fresh source receipt, select up to 24 event clusters, retain failures and
   never replace hard-to-access selections.
3. Obtain two **real** blinded independent labels and a third adjudicator;
   keep credentials/independence proof outside the code, with logged conflicts.
4. Publish denominators, errors and limits on unseen earthquake events;
   never report a passing developer-held-out fixture as external accuracy.
5. Run real Chromium and physical mobile checks on the extracted application
   and public hosted judge preview; inspect Arabic/RTL, 320–1920px layout,
   keyboard focus, map provider failures and network-consent controls.
6. Owner completes GitHub/licence/recorded walkthrough, Devpost entry and
   actual final submission before the deadline.

Build/QA commands are in `release_assets/START_HERE_RIVRAQ_v0.23.md`.
