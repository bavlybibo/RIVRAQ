# RIVRAQ v0.26 — Source Quality, Evaluation Families & Protocol Lock

**Date:** 2026-11-30 UTC. **Scope:** the separate fixed November 24-event
reconnaissance archive already captured directly via official HTTPS in v0.25.
**Status:** descriptive data-quality replay and future human-review safeguards
implemented. **No prospective December study, actual independent annotators,
or external Claim Engine accuracy measurement has occurred.**

## Decision and why it matters

Do **not** treat eight different evidence-contract questions as eight
equivalent scientific predictions. Four are conservative source-scope
prohibitions in Claim Engine v4 (`WITHHELD` by design), one is a local hash
replay control, and only three are source-variation questions. Reporting
overall reviewer agreement on all eight as scientific accuracy would
obscure which source-dependent reasoning actually works.

The correct acceptance criteria are:

1. Independently reconstruct the **descriptive** quality profile from a
   complete, manifest-checked source-only archive, with explicit event and
   nested-product denominators.
2. In the *future* heldout study, report separate claim-family and per-claim
   false-support fractions and reviewer agreement; retain the legacy pooled
   result for diagnostics **only**, with a no-scientific-accuracy warning.
3. Reject annotations citing an unexpected protocol ID or changing the
   adjudicator identity across rows; preserve genuine reviewers' labels
   without automatic substitution or fabricated decisions.

## Real November source-quality result (not independent engine validation)

The verified input is
`RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip`.
The new `phase2_source_quality.py` replays its complete file inventory,
individual SHA-256 checksums, exact event receipts, canonical HTTP scope,
source structure and reconciliation counts before calculating metrics.
The source-derived JSON snapshot `data/phase2_24_source_quality_v0.26.json`
ships with the source release so readers can inspect all denominators without
installing Python. **It is a derived artifact**, not an independent upstream
record: to reproduce it, obtain the separately distributed source-only ZIP
whose SHA-256 appears in the JSON, then rerun the auditor.

| Measure | Observed numerator / denominator | Scientific interpretation |
| --- | ---: | --- |
| Captured event-response bodies | **24 / 24** | Different event IDs in one fixed November sample |
| Valid source-reported longitude/latitude | **24 / 24** | Source point coordinates, not area or uncertainty footprints |
| Events with >=1 included previous product version | **17 / 24** | Source product history in the retained response |
| Events with >=1 `origin` adjacent revision | **12 / 24** | At least one same-source/type/code origin chain contains a comparison |
| All nested product versions | **436** | Correlated objects nested in 24 response bodies |
| Distinct product chains | **127** | Source/type/code identities, not events |
| Chains with previous included versions | **81 / 127** | Some history exists, not full-event snapshots |
| Visible origin product versions | **44** | All 44 have source-reported latitude, longitude, magnitude and depth values |
| Adjacent `origin` version comparisons | **15** | 15 within-event product transitions across the cohort |
| Origin transitions with a qualified estimate-field difference | **15 / 15** | A tracked field changed under v4 comparison rules, not earthquake movement |
| Blocked origin magnitude differences due to changed reported method | **1** | The numeric difference must not become a comparable-magnitude claim |
| Deleted product versions across source bodies | **7** | Deletion is a source status; don't turn missing data into zero |
| Parser-omitted chains | **0** | This corpus was not truncated at the 120-visible-chain display limit |
| External human adjudications | **0** | No accuracy, agreement or expert-validation result can be reported |

Other descriptive event facts: observed source event timestamps range
from **Nov 15 to Nov 21 UTC**; event-to-local-capture lag is **8.80 / 11.89 /
15.25 days** (minimum / median / maximum). Source-reported magnitudes range
**4.5–6.8**; the event-summary magnitude types are `mww` **12**, `mb` **11**,
`md` **1**. This is **retrospective**, and these fractions must not be
generalized to all earthquakes or all ComCat events: the 24-event sample
is bounded to its original magnitude/time/stratification and acquisition
conditions.

No estimate of earthquake relocation significance, hazard, accuracy of
USGS products or upstream signed provenance follows from these counts.

## Claim-family evaluation mathematics

The eight source claims are now partitioned as follows:

| Family | Claim IDs | Valid headline use |
| --- | --- | --- |
| `source_change` (3) | `same_product_revision`, `tracked_property_revision`, `origin_estimate_revision` | Report genuine source-dependent evidence decisions |
| `local_integrity_control` (1) | `raw_body_integrity` | Show that retained local bytes replay against their local hash |
| `fixed_scope_guardrail` (4) | `reconstructed_whole_event_history`, `statistically_significant_relocation`, `upstream_publisher_authentication`, `linked_product_contents_analysed` | Confirm conservative *withholding* by design; never inflate predictive accuracy |

For each family `g` and external, source-bound, independently adjudicated
case row `i`, define `p_i` as the rederived v4 verdict and `y_i` as the
adjudicated verdict. The descriptive false-support fraction is:

\[
F_g = \frac{\sum_{i \in g} \mathbf{1}[p_i=\mathrm{SUPPORTED}\ \land\ y_i\ne\mathrm{SUPPORTED}]}{\sum_{i\in g}\mathbf{1}[p_i=\mathrm{SUPPORTED}]}
\]

When its supported-prediction denominator is zero, `F_g=null`, not zero.
Because multiple claim rows come from one event, each family also reports
the number of distinct event clusters with supported predictions and with
**any** falsely supported claim. There is no unjustified IID confidence
interval or claim that reviewer agreement proves scientific truth.

Cohen's unweighted nominal kappa is computed **separately for each observed
family** in addition to the pre-existing per-claim and diagnostic pooled
views. A fixed WITHHELD category can yield undefined kappa even with 100%
agreement. Kappa is not a measure of reviewer independence or expert quality.
See [Cohen (1960)](https://journals.sagepub.com/doi/10.1177/001316446002000104).

**Synthetic regression illustrating the risk:** with one false supported
source-change decision, one correct hash-control decision and four correctly
WITHHELD guardrails, a pooled false-support fraction is **1/2**, but the
source-change family is **1/1**. That is a **constructed test fixture**, not
a RIVRAQ observed accuracy or error rate.

## Reviewer and adjudicator gate

For the **future December prospective sample** only:

- The fixed protocol ID is `RIVRAQ-P2-DEC2026-V1`; any other ID fails scoring.
- Two distinct reviewer pseudonyms must be used consistently across all cases.
- One distinct adjudicator pseudonym must be used consistently across cases;
  disagreement requires a rationale and no row may be omitted.
- Source-only workbook content/digest and retained response bytes are replayed
  before labels are read into evaluation; no model outputs are shown to raters.
- The human project owner still must verify actual independence, domain
  expertise, informed participation and any conflict of interest separately.

Software can check declared identifiers, not whether individuals genuinely
reviewed the records without influence. The owner and an AI assistant who
developed the evaluator cannot represent external independent reviewers.

## Reproduction and acceptance

From the parent folder of `rivraq/`:

```bash
python -m rivraq.tools.phase2_source_quality \
  --archive RIVRAQ_PHASE2_24_DIRECT_USGS_EVIDENCE_2026-11-30_SOURCE_ONLY.zip \
  --output RIVRAQ_PHASE2_24_SOURCE_QUALITY_V0.26_REPLAY.json

python -m unittest discover -s rivraq/tests -q
```

The JSON output is source-derived and inspectable; the archive itself retains
the original local HTTP receipts and raw bodies. The earlier archived ZIP is
unchanged. The prospective Dec 5–10 UTC frame cannot be admitted as a
complete interval before the window ends. **Next real blocker:** acquire that
separate new cohort after Dec 10, collect two actual external blind human
reviews and adjudication, and evaluate without retuning the model on heldout
answers.

This release's reproducibility check independently compared a newly generated
quality report to the frozen JSON snapshot and found **identical SHA-256**
`22244241da82cd360d8c6d97cd70efad7c21a21df87d68fa1c73b157f74b9196`.
An adversarial synthetic test also rewrote a reported JSON-equality verdict
and recalculated the outer archive inventory; the profiler rejected the
inconsistent claim after re-reading both underlying source bodies.
