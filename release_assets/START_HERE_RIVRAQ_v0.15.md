# RIVRAQ v0.15 — source-backed research preview

Extract the ZIP to a new directory before launching. RIVRAQ is an independent
student prototype, not affiliated with USGS, and not an emergency-warning tool.

## Fastest judge demo (no pip install, local and read-only)

- **Windows:** double-click `START_JUDGE_DEMO.bat`.
- **macOS/Linux:** `sh START_JUDGE_DEMO.sh` from the extracted outer folder.
- Needs Python 3.10+; opens your default browser on a free `127.0.0.1` port.
- Includes three genuine preserved ComCat event-response files, 71 nested
  product versions, 15 revised product chains and nine worked examples.
- Inspect source-reported changes, limited claim verdicts, original source
  JSON pointers and exact downloadable file bytes. Arabic/English included.

## Complete eight-page RIVRAQ application

- **Windows:** double-click `START_RIVRAQ.bat`.
- **macOS/Linux:** `sh START_RIVRAQ.sh`.
- First run may need internet to install pinned Python packages. Full app
  includes locally signed Evidence Passports and an optional online basemap;
  external map tiles may reveal IP/viewport to their providers if opened.

## Verification and limits

Run `python -m unittest discover -s rivraq/tests -q` from the outer folder.
`RELEASE_MANIFEST.json` lists every shipped file's SHA-256. The archive
excludes local signing keys, private source-capture databases, Git internals
and Node dependency folders. Original-source HTTP headers or a USGS signature
are **not** preserved. Prospective external validation and a public hosted
demo are **not** claimed.

Complete citations, rights, code disclosure and scientific limitations live
in `rivraq/RIGHTS_AND_ATTRIBUTION.md`, `rivraq/data/README.md`,
`rivraq/docs/PHASE_GATE_EXECUTION_V0.15.md` and the main `rivraq/README.md`.
