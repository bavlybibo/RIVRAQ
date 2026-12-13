# December V2 acquisition record — 13 December 2026

This records authorized collection, not an independent validation result.
The frozen protocol file `data/phase2_prospective_protocol_v0.28.json` and
`PROSPECTIVE_PROTOCOL_V2_V0.28.md` remain unchanged, including their historical
pre-execution status. This separate document records what actually happened.

## Precollection and sampling

The user's 13 December instruction explicitly authorized public official-USGS
records for the documented protocol. Before the first request, a private
`PRECOLLECTION.json` recorded the code revision, Claim Engine v4 file hash,
protocol hash, every frozen data-file hash, development exclusions, intended
query and limitations. No heldout data or labels entered development fixtures.

V2 dates are December 5 inclusive through December 11 exclusive UTC, minimum
reported magnitude 4.5, seed `RIVRAQ-PHASE2-DEC2026-v2`, target at most 24 event
clusters. Ranking and magnitude/longitude-stratum round robin use the existing
unmodified selection implementation. The frame returned 87 records; all 87
were eligible. The exclusion inventory contains 86 development-exposed event
IDs, including archived summary rows and detailed demonstration cases.
Selected overlap with that inventory is **zero**. All 24 selected events were
captured; there were no failed-event replacements or alternate easier cases.

Exact frame URL:

`https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2026-12-05T00%3A00%3A00&endtime=2026-12-11T00%3A00%3A00&minmagnitude=4.5&orderby=time&limit=2000`

The provider's endtime is inclusive; the unmodified local selector enforces
the protocol's exclusive boundary. No record at that boundary was admitted.
Source: [official FDSN parameter documentation](https://earthquake.usgs.gov/fdsnws/event/1/).

## Observed receipts and integrity

- Frame received at **2026-12-13T17:36:21.903926+00:00** (19:36 Cairo).
- Event responses: **17:36:22.302956Z–17:37:58.986724Z** on December 13.
- Each request used the exact canonical HTTPS URL and an observed HTTP 200,
  rejected redirects, bounded the response, and retained original body bytes,
  byte count, SHA-256, source URL, local acquisition clock and observed
  Date/ETag/Last-Modified/Content-Type headers when present.
- Event scope is `eventid=<selected ID>&includesuperseded=true`; no incompatible
  `includedeleted` flag, reconstructed prior HTTP responses or linked grids.
- Frame SHA-256: `c1c5f5fbb78ab1676d3e8133181d6ad6c52f1dc82abc6a07ad2d5fa88e110895`.
- Frozen selection SHA-256: `9b0acbd10236e2f2c46009c81375b80a337852caef1b3971f858baa6a5a1b110`.

Read-back verification rederived selection from original bytes, verified all
24 exact response hashes/receipts, checked exclusions and proved the original
frozen files and Claim Engine hash unchanged. Locally recorded HTTPS receipts
are not publisher-issued cryptographic attestation or independently trusted time.

## Reviewer preparation and blinding

The existing source-only generator produced 192 cases: eight declared questions
for one prespecified product per event, with 192 blank rows each for reviewer A,
reviewer B and adjudication. Five of those selected products have an earlier
included version; 19 do not. Those are source inventory counts, not verdicts.

`reviewer-workbook.html` contains exact source pointers and reported properties,
no engine conclusions, JavaScript or network dependencies. Its SHA-256 is
`c6fbddd3e6837b45cef1bd9dfdc40ba057762536ad3231b5d8b1f1feffb0fd36`.
The workbook was rederived identically while the engine prediction entrypoint
was patched to raise on use. All reviewer identity, verdict, protocol and
adjudicator fields remain blank. **Zero human reviewers, zero adjudications,
zero engine predictions on the cohort and no accuracy estimate.**

Private location relative to the workspace parent:
`.rivraq-private/dec2026-v2/cohort/review/`. Original responses and receipts are
in the adjacent `captures/`; frame, selection, precollection and verification
records remain in the private research tree. They are excluded from the
application and audit ZIPs. Do not email, publish or add them to app examples.
Reviewers must be genuinely distinct and blinded; software cannot establish
their expertise, consent or independence. No reviewer contact was initiated.

## Deviations and remaining evidence

Collection occurred December 13, after the event window, rather than as daily
captures. This is compatible with V2's post-window frame rule, but cannot
recover complete event responses as they existed on December 5–10. Later
catalog revisions or removals can affect what is available at acquisition.
The existing local protocol was not externally registered or independently
timestamped before collection. No claim of external preregistration is made.

The November 24-event retrospective reconnaissance remains separate; its
historical results/protocols were not edited and its missing original archive
was not replaced through a new query. Claim rules must remain frozen against
this December cohort. Family-specific agreement, supported-denominator false
support, event-cluster counts and nominal kappa may be calculated only after
actual independent labels/adjudication pass the existing admission gate.
No independent sample count or confidence interval is inferred from nested
versions or the 192 correlated claim cases.

## Independent preserved-file lock audit

A second script reimplemented eligibility, SHA-256 ranking and stratum round
robin directly from the saved frame, without importing the Claim Engine or
calling its selector. It reproduced 87 eligible and the exact same 24 selected
events. Every response's primary ID matched its selected ID, receipt, exact
query URL and source hash. The saved development sources contain 86 primary
IDs and 100 distinct primary/alternative IDs; the selected frame plus response
objects contain 26 distinct identifiers. Intersection and selected alias
collisions are both zero. The [USGS event terms](https://earthquake.usgs.gov/data/comcat/data-eventterms.php)
define event IDs and associated IDs; product codes are not silently treated
as event aliases.

Across the 24 original bodies the independent raw-object inventory counts
166 distinct product versions in 73 source/type/code chains, 28 chains with
multiple included versions and eight events with such a chain. Zero deleted
versions and zero identical duplicate objects were observed; conflicting same
identity/version objects were checked and absent. These are correlated
inventory units, not claim predictions or independent sample counts.

All 24 receipts contain observed Date, Last-Modified and Content-Type headers;
none retained an ETag because none was observed. Local handling clocks are
2.217–3.658 seconds later than the recorded server Date, not independent time
attestation. The engine files match the precollection Git revision and all
frozen data/protocol bytes match v0.28. The exact private dataset manifest is
`.rivraq-private/dec2026-v2/DATASET_MANIFEST.json`, SHA-256
`1b4bf6c9a7c4584a49cc8ddf607078cbe476a310b00abfd66b078bc62e77316c`.
The distributable audit contains its fingerprint and aggregate counts, not the
private records or reviewer files.

The complete alternative-ID inventory of the missing original November
24-event archive cannot be reconstructed from its aggregate results. That
part remains **BLOCKED**. Zero overlap here means zero against the preserved
development sources, not an invented audit of unavailable November bytes.
