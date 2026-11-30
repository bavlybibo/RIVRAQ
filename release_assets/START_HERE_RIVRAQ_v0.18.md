# RIVRAQ v0.18 — Phase 2 Web Reconnaissance / GenHacks 2026

Unzip the **entire archive** into a new folder. RIVRAQ is an independent
student-built open-source research prototype; it is neither affiliated with
USGS nor an earthquake prediction, alert or hazard-assessment service.

## One-click launch

- **Instant, bilingual, read-only judge preview:** on Windows double-click
  `START_JUDGE_DEMO.bat`; macOS/Linux run `sh START_JUDGE_DEMO.sh`.
  Requires Python 3.10+, no packages, Kiro credits or AWS account.
- **Complete eight-page research workbench:** on Windows double-click
  `START_RIVRAQ.bat`; on macOS/Linux run `sh START_RIVRAQ.sh`.
  May need an internet connection to install Python dependencies on first use.
- Both launch a private server on an OS-chosen free `127.0.0.1` port.

## Distinguish the two evidence levels

The **app ZIP** includes the original development-stage, previously pinned
USGS records, whose local source bytes can be inspected and recomputed.
It also contains the new **web-transcript collection audit tool**, but *not*
the private 24-event scouting corpus.

The separate `RIVRAQ_PHASE2_24_USGS_WEB_TRANSCRIPTS_NOT_RAW_2026-11-30.zip`
contains 107 source-frame features, 24 preserved **browser-extracted** USGS
event-history JSON texts, a deterministic selection manifest and SHA-256
checks. Its parser observed 436 nested product versions and 81 historical
revision chains. **These are not verified exact upstream HTTP bytes.**
The package **does not** constitute official author attestation, an externally
reviewed error-rate benchmark, or a completed prospective validation.

Read `rivraq/docs/PHASE2_WEB_TRANSCRIPT_DATASET_V0.18.md` for complete
methods, source links, unit denominators and explicit acquisition limits.
Read `rivraq/docs/PHASE2_REAL_DATASET_VALIDATION_V0.17.md` for the unchanged
prospective original-byte and human adjudication protocol. Human review and
comparison against independently captured direct-source bytes remain open.

## Verify

From the outer unzipped folder:

```bash
python -m unittest discover -s rivraq/tests -q
python -m rivraq.tools.fresh_environment_qa
```

The second command also needs Node/npm and a functioning dependency cache.
If offline npm tarballs are unavailable but test-only `node_modules` is already
installed in the development directory, the explicitly limited fallback
`python -m rivraq.tools.fresh_environment_qa --reuse-local-js-test-deps`
checks relocated Python/HTTP/browser-independent DOM behavior but **does not**
establish a fresh npm reinstall.
For rights, source attribution and all known limitations see
`rivraq/RIGHTS_AND_ATTRIBUTION.md` and `rivraq/README.md`.
