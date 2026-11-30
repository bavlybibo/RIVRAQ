# RIVRAQ v0.20 — Claim Survival & Verified Source Acquisition Boundary

## Start in one click

Extract this **entire app ZIP** to a new folder. On Windows double-click:

- **`START_JUDGE_DEMO.bat`** — fast, read-only bilingual judge preview;
  now also includes source-reported value continuity over revisions.
- **`START_RIVRAQ.bat`** — full eight-page application. The **History** page
  contains the new Claim Survival Replay panel. A first run may install Python packages.

On Linux/macOS use the equivalent `.sh` launchers. They automatically select an
available `127.0.0.1` port and open the local browser. Requires Python 3.10+.
No Kiro, paid model or AWS credits are needed.

## What the new feature proves — and does not prove

Choose `us6000ue3p` in **History**, select the revised `origin` product, and
open the fixed-baseline replay. The saved source reports a depth of `188.422`
in the earliest **included** product version and `191` in a later version.
The interface shows a **reported-value difference**, not physical earthquake
movement or statistically significant relocation. The reported magnitude
remains `6.7` with a documented matching `mww` type. The separate public-style
judge preview shows these distinctions without an API or signing key.

Source acquisition now refuses unexpected redirects, altered final URLs and
non-200 HTTP status before any record can be saved. A local SHA-256 digest or
RIVRAQ signature does not establish publisher-issued digital attestation.

## Unfinished validation and eligibility work

- Separate Phase-2 corpus:
  `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip`.
  **24/24 are third-party web-text transcripts**, not independently retained
  original HTTP bodies. **0/24** direct re-fetches and **0 independent human
  adjudications** have been completed in this environment.
- The full app is loopback-only; you must still arrange a safe public read-only
  demo and prepare a video no longer than three minutes.
- This package has **no upstream USGS signature** and is not a warning,
  hazard prediction, or publisher-certified tool.
- Source code publishing license must be chosen by the project owner.

## Inspect or verify

From the directory containing the extracted `rivraq/` folder:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

The reuse flag is only for a machine where the isolated offline npm cache is
incomplete; a strict `npm ci --offline` pass should be attempted first.
See `rivraq/docs/PHASE3_CLAIM_SURVIVAL_V0.20.md` for the replay contract,
research sources, limitations and acceptance tests.
