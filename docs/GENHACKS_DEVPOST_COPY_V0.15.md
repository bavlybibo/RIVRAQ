# RIVRAQ — Historical GenHacks submission draft (v0.15)

> **Archived draft only.** This document preserves the v0.15 planning record and its then-unpublished status. It is not the current submission or release. See the [submitted Devpost project](https://devpost.com/software/rivraq), [current README](../README.md), and [submission checklist](GENHACKS_SUBMISSION_CHECKLIST.md). The historical test counts and planned links below are not current claims.

**Project name:** RIVRAQ — Truth Needs a Trail

**Elevator pitch (under 200 characters):**
An evidence investigator for changing earthquake records: see exactly what the source revised, what can be reproduced, and what the data cannot prove.

**Suggested track:** Open (organizers may reassign; discuss possible Environmental fit with organizers first).

## About the project

### Inspiration

Public scientific records do not remain static. Analysts refine earthquake
locations, contributing networks submit improved estimates, and downstream
products are updated. A number changing on a public page can look definitive,
even when the underlying source record cannot justify that interpretation.

We asked a different question: **What would it take for anyone to inspect a
scientific change, recover the exact evidence, and know where the conclusion
must stop?**

### What RIVRAQ does

RIVRAQ is an offline-first scientific evidence investigator. In its local
application, people can explore earthquake-event records, compare observation
fields, inspect revisions in source-contributed ComCat products, and export
signed, independently replayable Evidence Passports.

In the read-only judge preview, a three-step investigation lets anyone:

1. Choose one of **three genuine archived USGS event responses**.
2. Compare adjacent versions of a **specific source/type/code product**—rather
   than assuming a previous *whole-event page* existed.
3. Inspect the supporting and missing prerequisites for **eight falsifiable
   claims**, including claims deliberately **withheld** when the source cannot
   establish them.

Every preview case identifies its original response byte hash, product JSON
pointer and official source URL. Users can download the preserved original
source bytes. The interface works in Arabic and English.

### How we built it

- Python/FastAPI backend and local first-party analysis pipeline.
- Reproducible SHA-256 source-body pinning and bounded ComCat product parser.
- Claim Engine v3 distinguishing raw source bytes, same-product historical
  versions, comparable reported value differences, missing fields and deletion.
- Conditional WGS84 geodesics describing separation between *reported
  earthquake-location estimates*, never physical earthquake movement.
- Ed25519-signed local ZIP Passports with offline verification and independent
  trust-anchor checking. Signing locally does not authenticate USGS.
- Responsive HTML/CSS/JavaScript, bilingual controls, a decorative 3D Earth,
  optional interactive maps with disclosed external tile requests, and a
  standalone read-only preview that needs only Python's standard library.

The source archive retains **five pinned original USGS response bodies**.
Inside the three included ComCat event bodies are **71 product versions** in
33 same-product lineages, 15 of which contain earlier versions. A fourth
source is a saved 86-row one-week event-summary feed, and the fifth is a
single saved detailed event. These are **not independent samples of 71 events**
and are **not proof of worldwide accuracy**.

### What makes the science disciplined

RIVRAQ separates an observation from an inference. New field availability is
not a revision of a previous measured value. Changes to the analyst's
estimated point location are not motion of a physical earthquake. A location
distance without a defensible joint covariance model is not proof of a
statistically significant relocation. The system also tracks when a product
has been deleted or when its linked documents have not been analyzed.

Evidence contracts carry reasons for each verdict and show what additional
evidence would be required to elevate it. The exact archived response bytes
can be inspected without trusting a screenshot or a generated summary.

### Challenges and what we learned

The hardest engineering challenge was *scope*. A ComCat response may contain
several earlier product versions, but this does not reconstruct the entire
historical earthquake page. We also discovered and corrected a display bug
in which old contract metadata could make a present field appear absent.
That reinforced our decision to test the evidence *shown to the user* as
well as the backend scientific logic.

We learned to keep two different questions separate: whether a locally
exported claim package was reproduced intact, and whether a third-party
publisher authenticated the source itself. The first is supported by the
local hash/signature workflow; the second requires independent upstream proof.

### What works now and what comes next

Our current release passes **149 Python tests and nine browser-DOM test
suites**, including source-integrity, ambiguous revisions, unavailable
fields, signature tampering, and bilingual case selection. The local Git
baseline and release file hashes are recorded for reproducibility.

The next research gates are an independently sampled future ComCat capture
cohort, blinded labels from two real reviewers, preregistered source-to-claim
error analysis, actual device/assistive-technology reviews, and a controlled
user study. **We have not run those external experiments yet and do not claim
measured superiority or official USGS endorsement.**

### Data, attribution, and transparency

Original data: USGS earthquake FDSN/event and ComCat services, with exact
source URLs and hashes in the repository. W3C PROV-O informs provenance;
QuakeML and USGS product documentation inform uncertainty and version
semantics. Open-source dependencies include MapLibre GL JS, Leaflet, FastAPI,
Uvicorn, Cryptography, GeographicLib and jsdom. Development includes **AI
coding assistance (ChatGPT/Codex)**, with source and scientific claims
reviewed against deterministic tests. No Kiro/AWS or paid model integration is
required.

RIVRAQ is a student research prototype, **not an earthquake warning system,
forecast, risk assessment or official USGS service**.

## Built with tags (choose only those accepted by Devpost)

`python`, `fastapi`, `javascript`, `html5`, `css3`, `geojson`, `usgs`,
`comcat`, `geographiclib`, `cryptography`, `ed25519`, `sha256`, `maplibre`,
`leaflet`, `webgl`, `w3c-prov`, `quakeml`, `bilingual`, `offline-first`,
`scientific-visualization`, `jsdom`.

## Try it out links — owner to fill in, no fake URLs

- **Public working demo:** NOT PUBLISHED. Local static folder: `rivraq/demo/`.
- **Public GitHub repository:** NOT CREATED. Local Git repo exists.
- **Video demo (YouTube/Vimeo, <=3 minutes, embedding enabled):** NOT RECORDED.

## 3-minute honest demo shot list (record a real screen)

| Timeline | Exact interaction | Claim judges can verify |
| --- | --- | --- |
| 00:00–00:20 | Hero + 3/71/15 distinct-unit counters | Problem and why provenance matters |
| 00:20–00:45 | Select archived event and `origin` product | Real product identity, not fake old event pages |
| 00:45–01:15 | Show comparable reported field changes; explain availability | Difference vs newly supplied information |
| 01:15–01:40 | Switch claim to *statistically significant relocation* | WITHHELD despite coordinate differences |
| 01:40–02:05 | Show selected JSON pointer, original SHA-256, download | Exact source-level reproducibility |
| 02:05–02:25 | Switch to Arabic and another product | Accessibility and broad practical audience |
| 02:25–02:45 | Open full local app, inspect Passport and signature caveat | Engineering contribution and verification |
| 02:45–03:00 | Show methods + what is not validated | Disciplined conclusion; future research |

**Critical filming rule:** do not splice non-functional mockups into the
recording or say that a source body was publisher-signed. Do not say a remote
demo or external user study exists until it really does.
