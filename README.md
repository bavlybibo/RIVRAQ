<div align="center">

<img src="docs/art/rivraq-banner.svg" alt="RIVRAQ — The Evidence Atlas. Truth needs a trail." width="100%">

**When scientific data changes, what can we actually prove?**

[Devpost project](https://devpost.com/software/rivraq) · [Live browser application](https://rivraq.bkyt1145.workers.dev/) · [Download v0.29](https://github.com/bavlybibo/RIVRAQ/releases/tag/v0.29) · [Scientific methods](docs/V029_SCIENTIFIC_METHODS.md) · [Architecture & development](docs/CODEX_PROJECT_HANDOFF.md) · [Quality evidence](docs/V029_RELEASE_GATE.md)

[![Evidence checks](https://github.com/bavlybibo/RIVRAQ/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/bavlybibo/RIVRAQ/actions/workflows/ci.yml)

</div>

> **Release status:** The v0.29 Windows application and the [public browser edition](https://rivraq.bkyt1145.workers.dev/) are available. The hosted edition has passed public navigation, source comparison and claim-inspection smoke checks; complete hosted file round-trip and dependency qualification remain open. Independent human scientific evaluation remains pending.

## Official competition film

[Watch RIVRAQ — GenHacks 2026 (2:50)](https://youtu.be/B9P2csuuLOk)

The film demonstrates the real application, scientific comparison, evidence sufficiency and offline verification. The written documentation below is self-contained.

## One earthquake. Two published estimates.

Scientific records evolve. Measurements are refined, solutions are revised, and the evidence supporting a previous conclusion may change. A difference in the published numbers does not by itself prove a change in the underlying physical phenomenon.

**RIVRAQ** is an offline-first scientific evidence workbench that connects observed source revisions to explicit, inspectable conclusions, identifies missing evidence and preserves the results in portable signed packages. Its implemented domain is USGS earthquake-product revisions.

It is built for potential research, data-journalism, education and scientific-review workflows, rather than earthquake prediction, hazard warnings or generic data visualization.

## A real case: Yelizovo

[USGS event us6000ue3p](https://earthquake.usgs.gov/earthquakes/eventpage/us6000ue3p) provides the demonstration case. Comparing two included versions of the same origin product yields:

| **5.911 km** | **+2.578 km** | **+0.694 s** |
| :--- | :--- | :--- |
| WGS84 separation of published points | Depth-estimate difference | Origin-time estimate difference |

The comparison preserves the actual source coordinates and distinguishes four estimate-field changes from a separate administrative evaluation-status change. It does **not** establish physical movement or statistical significance.

The location distance is an ellipsoidal inverse-geodesic calculation using GeographicLib. Depth and origin-time differences are simple signed differences between the selected and earlier comparable estimates. See the [scientific methods](docs/V029_SCIENTIFIC_METHODS.md) and [local geographic comparison](docs/V029_LOCAL_COMPARISON.md).

## From a changing record to a defensible claim

| Capability | Purpose |
| --- | --- |
| Source revision analysis | Preserve retained source bytes, distinguish product identity and version, and compare qualified values. |
| Evidence Frontier | Explain which prerequisites are missing rather than manufacture confidence. |
| Claim Stability Timeline | Re-evaluate the same rules across included product versions. |
| Critical Evidence Inspector | Run explicitly hypothetical removal tests on evidence; never rewrite historical records. |
| Evidence Passport | Export original source material, structured conclusions and an Ed25519-signed manifest. |
| Offline verification | Recheck package integrity and supported computations without a network connection. |

USGS already provides catalogs and revision histories. RIVRAQ's focus is the integration of revision analysis, evidence sufficiency, traceable conclusions and portable verification—not a claim to have invented event timelines.

## Architecture

```mermaid
flowchart LR
    A[Retained USGS product record] --> B[Version identity and qualification]
    B --> C[Scientific comparisons]
    C --> D[Claim rules and Evidence Frontier]
    D --> E[Claim Stability and evidence trace]
    E --> F[Signed Evidence Passport]
    F --> G[Offline verification]
    B --> H[Geographic context and local comparison]
```

| Layer | Implementation |
| --- | --- |
| Local runtime | Python, FastAPI, Uvicorn, loopback-only launcher |
| Scientific contracts | `comcat_revisions.py`, `scientific_core_v*.py`, `evidence_atlas.py`, `claim_passport.py` |
| Evidence and provenance | `evidence_corpus.py`, `provenance.py`, `capsule.py` |
| Interface | JavaScript, HTML, CSS, MapLibre GL JS, Leaflet; English/Arabic |
| Browser edition (public, qualification ongoing) | `cloud/`: Python engine in a dedicated Web Worker via Pyodide; static assets served by Cloudflare |

The browser edition is designed to keep imported evidence and session signing keys in the tab. Its current implementation uses ephemeral signing identity, bundled public records and imported files; live source acquisition is desktop-only. Offline operation after reload is not established. See [cloud release notes and deployment gate](docs/CLOUD_RELEASE_STATUS.md).

## Start with the verified local release

1. Download [RIVRAQ_v0.29_PRODUCTION_RELEASE.zip](https://github.com/bavlybibo/RIVRAQ/releases/download/v0.29/RIVRAQ_v0.29_PRODUCTION_RELEASE.zip).
2. Extract it into a new folder. Install Python 3.10 or newer if required.
3. On Windows, double-click `START_RIVRAQ.bat`. Initial dependency installation may require internet.
4. Select the included Yelizovo case, compare revisions, inspect evidence and export a Passport. Use Verify to check a saved package.

Release SHA-256 (original v0.29 archive):

```text
124244b5ffb94a6bc4d07fbd5c2c586160e9178a3abae8ffa921df09715d1f51
```

For development, clone into a directory named `rivraq`:

```bash
git clone https://github.com/bavlybibo/RIVRAQ.git rivraq
cd rivraq
python -m pip install -r requirements.txt -r requirements-qa.txt
npm ci --ignore-scripts
cd ..
python -m rivraq.launcher --no-browser
```

From the parent directory, run `python -m rivraq.tools.codex_qa`. With the required Playwright browser installed, run `python -m rivraq.tools.codex_qa --visual --require-visual`. See the [complete test plan](docs/CODEX_TEST_PLAN.md).

## Verification and evaluation

These are the recorded results of the **locked local v0.29 release**, not current hosted CI results or scientific accuracy:

| Gate | Observed local result |
| --- | ---: |
| Python regression tests | 252 passed |
| JavaScript test files | 10 passed |
| HTTP routes | 8 passed |
| Chromium route/viewport/language cases | 128 passed |
| Three-browser route visits | 96 passed |
| Automated accessibility scans | 32, no reported violations |
| Inspected online map captures | 12 |
| Release manifest entries | 233 verified |

Windows WebKit vector maps failed visual inspection; the shipped raster fallback passed. Physical devices, human assistive-technology testing and independent human comprehension are not certified.

[GitHub Actions run 49294157140](https://github.com/bavlybibo/RIVRAQ/actions/runs/49294157140) passed all three jobs after the route-aware QA-server correction: regression, secret scanning and Chromium, including 128 responsive-layout cases, 71 browser-engine parity comparisons, Passport v1–v4 verification, altered-package rejection and in-tab offline checks. This is CI evidence on the generated local asset server, not full hosted file-round-trip or security qualification. The hosted edition independently passed unauthenticated public smoke checks. See [Actions](https://github.com/bavlybibo/RIVRAQ/actions).

**Research status:** The December V2 cohort contains 24 selected events from 87 eligible records, with 192 blank cases per reviewer. No independent labels or accuracy estimate exist yet. The capture was after the event window and the historical November archive is unavailable for a full alias audit. See [collection record](docs/V029_DECEMBER_COLLECTION.md), [protocol](docs/PROSPECTIVE_PROTOCOL_V2_V0.28.md) and [evidence gaps](docs/V029_EVIDENCE_GAPS.md). Private holdout materials are intentionally excluded from publication.

## Trust boundaries

A valid Evidence Passport signature can establish package integrity and cryptographic verification under the relevant key. Trust in a signer requires a separately trusted key. Neither proves publisher authentication, source completeness or scientific truth.

RIVRAQ is independent of USGS and is not an official scientific instrument, earthquake prediction service or hazard warning system.

See [security and vendor history](docs/V029_VENDOR_SECURITY.md), [rights and attribution](RIGHTS_AND_ATTRIBUTION.md), and [scientific limitations](docs/V029_EVIDENCE_GAPS.md).

## Scientific references

- [USGS ComCat](https://earthquake.usgs.gov/data/comcat/) and [Event API](https://earthquake.usgs.gov/fdsnws/event/1/).
- C. F. F. Karney, [Algorithms for geodesics](https://doi.org/10.1007/s00190-012-0578-z), and [GeographicLib](https://geographiclib.sourceforge.io/).
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) and [DQV](https://www.w3.org/TR/vocab-dqv/), used for scoped provenance representation and quality vocabulary.
- [RFC 8032 — EdDSA](https://www.rfc-editor.org/rfc/rfc8032) and [FIPS 180-4 — Secure Hash Standard](https://doi.org/10.6028/NIST.FIPS.180-4).

## Team & development transparency

RIVRAQ was developed for GenHacks 2026 by a three-person team:

- **Bavly Wagyh — Software development and engineering:** implemented the application, integrated its scientific and verification workflows, and developed the software.
- **Galal Ahmed — Scientific research:** led the search for relevant scientific literature and investigated promising research directions, ideas, and the most suitable approaches and solutions for RIVRAQ.
- **Moayad Kandil — Design:** worked on the application's interface, visual identity, and user experience.

### AI assistance disclosure

OpenAI Codex was used solely as a coding assistant for software implementation. It was not used to find or select scientific sources, carry out scientific research, or determine the scientific conclusions. Scientific literature research and exploration of research directions and solutions were conducted by Galal Ahmed; design work was conducted by Moayad Kandil.

See [rights and attribution](RIGHTS_AND_ATTRIBUTION.md) and the [GenHacks submission](https://devpost.com/software/rivraq).

### Development record

The public Git history is a privacy-safe replay of the original development history; source trees, dates and messages were preserved according to the publication handoff, while personal Git identity metadata was removed. Consequently the public and private commit IDs differ. The original v0.29 ZIP remains separately fingerprinted.

The [historical README](https://github.com/bavlybibo/RIVRAQ/blob/7f6cfd1ad63d32a173ce3ce68d2cc8ecb20b7d84/README.md) preserves the earlier release-by-release development record. [All releases](https://github.com/bavlybibo/RIVRAQ/releases).

Public source availability is not a blanket open-source license grant. Third-party terms remain documented in [RIGHTS_AND_ATTRIBUTION.md](RIGHTS_AND_ATTRIBUTION.md).

---

**Scientific estimates change. The evidence behind our conclusions should remain traceable.**

*RIVRAQ — Truth needs a trail.*
