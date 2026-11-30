# RIVRAQ v0.16 — Scientific Correctness / GenHacks 2026

**Unzip the entire archive into a new folder first.** Do not start a launcher
inside the compressed ZIP. This is independent student research software,
not affiliated with USGS; it is not an alert, forecast or hazard assessment.

## See the scientific story quickly

- **Windows:** double-click `START_JUDGE_DEMO.bat`.
- **macOS/Linux:** run `sh START_JUDGE_DEMO.sh` in the extracted folder.
- Requires Python **3.10 or newer**. No Kiro, tokens, Node, or pip install.
- Opens a read-only English/Arabic demonstration in your browser, served only
  from an automatically chosen free `127.0.0.1` port.
- Three exact preserved USGS event responses include 71 individual ComCat
  product versions and nine source-backed walkthroughs. You can inspect
  original JSON pointers, SHA-256 fingerprints, and download exact source bytes.

## Run the full eight-page evidence workbench

- **Windows:** double-click `START_RIVRAQ.bat`.
- **macOS/Linux:** run `sh START_RIVRAQ.sh`.
- On first launch, Python dependencies may need installation from the internet.
  The local 3D context and limited offline geographic outline are bundled;
  high-detail street maps use external tile services only when opened.
- Product history / Passport now uses **scientific contract v4**. It distinguishes
  missing data, deleted product versions, source-reported measurement methods,
  a numerical estimate revision and a formatting-only difference.

## Verify independently

From the outer extracted folder:

```sh
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa
```

The second command requires npm plus an existing offline npm cache, since it
unpacks a fresh release and reinstalls the exact Node test dependency. It also
runs both relocated launchers with real local HTTP checks and a parser in a
clean third-party-free Python environment. `RELEASE_MANIFEST.json`
pins every shipped file. This **does not** establish official USGS authorship,
real-world accuracy, or pixel-perfect results on physical devices.

Read `rivraq/docs/PHASE1_SCIENTIFIC_CORRECTNESS_V0.16.md` for the method rules,
test matrix and unresolved acceptance gates. Source attributions are in
`rivraq/RIGHTS_AND_ATTRIBUTION.md`; GenHacks submission requirements are in
`rivraq/docs/GENHACKS_SUBMISSION_CHECKLIST.md`. Code license, public hosting,
external validation, video and final submission remain owner-managed.
