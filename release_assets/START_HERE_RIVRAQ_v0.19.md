# RIVRAQ v0.19 — Research Observatory & Direct-Source Reconciliation

## Start the site

Unzip this entire **app ZIP** into a folder; then on Windows double-click:

- `START_JUDGE_DEMO.bat` for the fast bilingual, read-only judge preview.
- `START_RIVRAQ.bat` for the full eight-page application (first run may install Python packages).

On Linux/macOS use the equivalent `.sh` files. Both detect an available
`127.0.0.1` port and open a local browser. Python 3.10+ is required. No Kiro,
AWS account or paid AI credits are involved.

## Open the new research dataset

Download **both** release archives; the separate
`RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip` contains
24 saved source-derived event JSON text transcripts. Extract it and **double-
click `OPEN_PHASE2_CORPUS.html`**. This is a portable, English/Arabic searchable
observatory with per-case evidence source links. It intentionally stays
outside this app ZIP so that its **third-party web extraction grade** cannot be
mistaken for independently captured official HTTP response bytes.

The saved sample has 24 event bodies, 436 nested product-version objects, 81
same-product revision chains and **zero** direct-HTTP byte-verified responses
or independent reviewer labels at this stage. Source authenticity, user
interpretation and scientific accuracy have **not** been independently proven.

## New source-reconciliation gate

From the parent folder containing both `rivraq/` and the dataset ZIP:

```sh
python -m rivraq.tools.phase2_reconcile --help
python -m rivraq.tools.phase2_reconcile --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip
```

Only when a direct USGS internet connection is available, optionally:

```sh
python -m rivraq.tools.phase2_reconcile --fetch-direct --limit 24 --package RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_VIEWER_V0.19_NOT_RAW.zip
```

This preserves all fixed event IDs and logs genuine HTTP successes/failures
without substitutions. The program separately reports byte equivalence,
semantic JSON equivalence and observed later source changes; it does **not**
automatically establish USGS authenticity or an independent model benchmark.

Read `rivraq/docs/PHASE2_SOURCE_RECONCILIATION_V0.19.md` for the detailed
protocol and `rivraq/docs/PHASE2_REAL_DATASET_VALIDATION_V0.17.md` for the
unchanged human-research and held-out evaluation gates.

## Verify the project

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa
```

The strict fresh QA requires Node/npm and cached dependencies. Where the
offline npm cache lacks a tarball, its explicit `--reuse-local-js-test-deps`
mode tests the relocated source with existing test dependencies, **not**
a fresh npm reinstall. Physical-device, browser-pixel and independent
scientific validation remain open.
