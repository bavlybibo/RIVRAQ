---
name: rivraq-scientific-audit
description: Audit RIVRAQ scientific claims, ComCat product-version data, source receipts, Evidence Passports, human-review design and validation denominators. Use for research, dataset additions, claim-rule changes, provenance, accuracy evaluation and reviewer studies.
---

# Scientific evidence audit

1. Read `AGENTS.md`, `docs/CODEX_PROJECT_HANDOFF.md` and the relevant current
   methods document before editing science or claims.
2. Identify the unit: raw HTTP body, individual event, source/type/code product
   chain, nested product version, adjacent transition, claim row or reviewer.
   State numerator and denominator; never treat nested observations as IID.
3. For direct source data, verify exact official URL, HTTP 200 without
   redirects, preserved bytes, receipt metadata, event identity, product keys,
   hash and capture timing. Distinguish locally authenticated *storage* from
   externally authenticated *publisher*. Never silently re-fetch or replace a
   failed event with another ID.
4. For claim changes, test missing values, null, deleted products, out-of-order
   versions, measurement-method incompatibility and changed-source boundaries.
   Separate semantic field differences, raw-byte differences, and scientifically
   qualified estimate comparison.
5. For the planned external review, freeze sampling/protocol before new data,
   blind reviewers to model output, require two actual independent reviewers
   and third-party adjudication, then report source-change, hash control and
   fixed-WITHHELD guardrails separately. Undefined fractions stay null.
6. Re-run source and science tests from the parent folder:

   ```bash
   python -m unittest discover -s rivraq/tests -q
   python -m rivraq.tools.codex_qa
   ```

7. Deliver a claim ledger: **statement → supporting exact file/source → unit →
   method → uncertainty → falsification test → status**. Use `OBSERVED`,
   `SYNTHETIC`, `PENDING` or `BLOCKED` explicitly. Never invent missing review
   labels or claim a prospective score from November reconnaissance data.
8. For v0.29, read `docs/V029_SCIENTIFIC_METHODS.md` and
   `docs/V029_DECEMBER_COLLECTION.md`. The unsigned Atlas trace is distinct
   from signed historical Passports. Frontier is a prerequisite-set operation,
   timeline states are adjacent-version replay, and critical-evidence knockouts
   are synthetic sensitivity, never causal evidence or calibrated confidence.
9. The authorized December V2 cohort is captured privately, not reviewed.
   Recheck actual receipts, frozen selection/exclusions and blank packet hashes
   without running predictions. Never import heldout records into app examples,
   tune claim rules on them, overwrite source bodies/protocols, or package
   reviewer files. Record late acquisition and lack of external registration;
   date-window closure alone never establishes scientific validation.
10. Local comparison uses the WGS84 inverse azimuth/distance in an
    earlier-centered equidistant plane. Verify uniform axes, source coordinates,
    coincident and antimeridian cases. Never jitter geography, confuse label
    offsets with marker locations, or present a connecting line as physical
    earthquake movement. See `docs/V029_LOCAL_COMPARISON.md`.
11. Compare the release manifest against the precollection engine files,
    protocol, frame, selection and source-only workbook. Hash the blank CSVs
    separately. The November archive and its full alias audit remain BLOCKED
    until the original bytes can be checked. Keep private packets outside the ZIP.

For details, consult `docs/PHASE2_QUALITY_AND_EVALUATION_V0.26.md` and
`docs/GENHACKS_SUBMISSION_CHECKLIST.md` only when the task calls for them.
