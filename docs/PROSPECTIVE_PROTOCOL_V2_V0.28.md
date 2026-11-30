# Prospective protocol amendment — v0.28 / 30 November 2026

This is a **local, pre-data protocol amendment**, not an externally registered
study or an accuracy result. The November retrospective archive, original
v0.17 proposal and all source/result bytes remain unchanged.

The audit found that `evaluate_blind_review` previously checked the protocol
identifier and HTTP acquisition grade but accepted arbitrary sampling dates,
seed and target. Moreover, `phase2_preregistration_v0.17.json` describes a
November event frame and a December work schedule. That file cannot establish
a new December event holdout. A synthetic regression demonstrated that its
November window reached scoring preparation under the old admission path.

The new executable admission policy is:

| Field | Required value |
| --- | --- |
| Annotation protocol | `RIVRAQ-P2-DEC2026-V2` |
| Event-frame start, inclusive | `2026-12-05T00:00:00Z` |
| Event-frame end, exclusive | `2026-12-11T00:00:00Z` |
| Selection seed | `RIVRAQ-PHASE2-DEC2026-v2` |
| Requested maximum | 24 distinct event clusters |
| Actual sample | All available eligible selections up to 24; no failure substitution |
| Frame acquisition | Strict local HTTP-200/exact-URL/no-redirect receipt, after the window closes |
| Prediction rules | Claim Engine v4; no tuning against heldout labels |
| Human review | Two genuinely independent blinded reviewers and a distinct adjudicator |

December 5–10 is explicitly **inclusive in UTC**. The complete frame cannot be
admitted before **11 December 00:00 UTC / 02:00 Cairo**. Generic selection
replay is retained for historical and practice work; it cannot bypass the
fixed prospective score gate. Protocol-mismatched review workbooks are marked
practice only. The machine-readable policy is
`data/phase2_prospective_protocol_v0.28.json`; regression checks keep it aligned
with `phase2_holdout.py`.

After the UTC window closes, the owner can explicitly authorize acquisition
and run the following from the directory containing `rivraq/`:

```sh
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 fetch-frame --start 2026-12-05 --end 2026-12-11 --out .rivraq-private/dec2026-frame-v2
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 freeze --frame .rivraq-private/dec2026-frame-v2/official-frame.geojson --start 2026-12-05 --end 2026-12-11 --seed RIVRAQ-PHASE2-DEC2026-v2 --n 24
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 acquire
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 audit
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 review-packets
# Only after actual independent labels and adjudication:
python -m rivraq.phase2_holdout --root .rivraq-private/dec2026-v2 evaluate
```

Before data collection, externally document the protocol/code version and
reviewer independence if an independent prospective study is intended. A local
Git commit, hash, receipt or reviewer pseudonym does not prove publication
time, publisher authorship, expertise, blinding, independence or consent.
Keep reviewer files and signing identities private.

Preserve source-change, local-integrity-control and fixed-WITHHELD families
separately. False support uses supported predictions as its denominator and
is `null` when that denominator is zero. Report affected event clusters
separately from correlated claim rows. Nominal Cohen kappa can be undefined;
neither agreement nor a zero observed mismatch rate establishes scientific
truth or generalization. No IID confidence interval over nested claim rows is
justified by this implementation.

**Observed at this audit: zero prospective event captures, zero genuine
external reviewer pairs and zero external accuracy estimates.** Synthetic
regressions exercise the workflow only. The developer/AI assistant cannot
stand in for either independent reviewer or adjudicator.
