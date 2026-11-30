# RIVRAQ v0.21 — Critical Evidence Inspector

## One-click Windows preview

Extract the **entire** ZIP into its own folder. Double-click:

- `START_JUDGE_DEMO.bat` — the fastest read-only bilingual judge experience, with actual pinned USGS-source records, reported-value history, and new **clearly simulated evidence-removal tests**.
- `START_RIVRAQ.bat` — the full eight-page local app. Open **History** to choose a saved real ComCat source product, then **Passport** to inspect scientific claim prerequisites and the new **Evidence Stress Test**. A first run may install Python requirements.

Linux/macOS: use the matching `.sh` files. Python 3.10+ is required. The launchers select an available loopback port and open the browser; no Kiro, AWS credits or paid AI are required.

## What the demo adds

The claim engine now asks: "If the selected source's earlier product or a specific measurement were missing, which supported *source-level* claim would stop being justified?"

Each test is **synthetic**, computed only in a temporary working copy, and never presented as a historical USGS record. The saved original source bytes remain unchanged. The sample uses real included ComCat product versions; a change in reported origin *estimate* is not an actual physical relocation, a significance test or a publisher-signed result. A deleted record or absent method is not assumed to be a valid measurement.

The static judge preview has three immutable original source responses, nine selected product lineages and 25 temporary controlled removal scenarios. These are correlated and deliberately **not** independent scientific validation observations.

## Open quality and submission steps

- The separate 24-case research-data collection remains **third-party browser-extracted JSON text**, **0/24** direct original HTTP captures, **0** independently adjudicated scientific labels. Do not relabel that collection as publisher-authenticated source evidence.
- No public hosted app is asserted. You still need a judge-ready read-only URL and a video no longer than three minutes.
- The owner must choose the source-code license, confirm current student/age/region eligibility and finish final Devpost submission. A Devpost draft alone is not submission.
- Browser DOM tests do **not** establish actual screen-pixel, keyboard-device or physical-phone review.

## Verify after extracting

From the directory **containing** `rivraq/`:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps
```

Read `rivraq/docs/PHASE3_CRITICAL_EVIDENCE_V0.21.md` for the formal claim-loss definition, bounded scenarios, official sources, non-causal limitations, and future independent validation design.
