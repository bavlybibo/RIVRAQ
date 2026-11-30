# RIVRAQ v0.27 — One-click app + Codex review handoff

## Launch RIVRAQ now

Unzip this package. On Windows, double-click `START_JUDGE_DEMO.bat` for a
read-only three-step science demonstration or `START_RIVRAQ.bat` for the full
eight-route bilingual app. On macOS/Linux run `sh START_JUDGE_DEMO.sh` or
`sh START_RIVRAQ.sh`. The server automatically chooses a free 127.0.0.1 port.
Python 3.10+ is required; the full app may need its first-time dependencies.
No Kiro credits, cloud account or paid model is required.

## Open in Codex

1. Extract the ZIP, then **double-click `OPEN_IN_CODEX.bat`** on Windows (or
   run `sh OPEN_IN_CODEX.sh` on macOS/Linux) if you already have Codex CLI
   installed and signed in. Otherwise open the `rivraq/` directory as a project
   in Codex desktop/IDE. The ZIP is not a Git remote;
   a local Git repo or a hosted GitHub repo should be set up separately when
   desired.
2. Ask Codex to read `AGENTS.md`, `docs/CODEX_PROJECT_HANDOFF.md` and
   `docs/CODEX_TEST_PLAN.md` before editing code.
3. Invoke `$rivraq-scientific-audit` for method/source review or
   `$rivraq-visual-qa` for real Chromium screenshots, Arabic/English RTL,
   responsive widths, keyboard focus, map behavior and 3D hero inspection.
4. From the extracted ZIP root (the folder *containing* `rivraq/`), run:

   ```sh
   python -m rivraq.tools.codex_qa
   python -m rivraq.tools.codex_qa --visual --require-visual
   ```

   If running the second command from *inside* `rivraq/`, use
   `python -m tools.codex_qa --visual --require-visual` instead.

The report and real-browser screenshots, when available, appear outside
the source at `RIVRAQ_CODEX_QA/`. A missing Chromium is a **BLOCKED** result,
not a pass. The test tool does **not** install a browser or publish data.

## Science is still evidence-limited

RIVRAQ preserves observed ComCat product versions. It distinguishes package
integrity, local signer trust, official source authenticity and scientifically
limited claims. The separate November 24-event source-only ZIP was locally
audited but **did not provide external human accuracy labels**. The December
prospective holdout, real independent adjudication, phone QA, public judge
hosting, project-owner license choice, eligible student confirmation and final
Devpost submission remain **open**.

See `rivraq/docs/GENHACKS_SUBMISSION_CHECKLIST.md` for all action gates.
