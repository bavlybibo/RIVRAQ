# RIVRAQ v0.28 — Audited local evidence workbench

Extract the entire ZIP into a new folder. Double-click **START_JUDGE_DEMO.bat**
for the read-only three-case walkthrough, or **START_RIVRAQ.bat** for the full
eight-route English/Arabic workbench. Python 3.10+ is required; Windows Python
3.14 is the tested runtime. The full app installs its tested dependency pins
into a private environment on first use. This first installation needs internet.
The judge preview needs only Python. Both servers reserve a free loopback port.

On macOS/Linux use `sh START_JUDGE_DEMO.sh` or `sh START_RIVRAQ.sh`; those
platforms have not been physically tested in this Windows audit.

The release keeps the original five source bodies and generated judge data
unchanged. The full app uses WGS84 where installed; the deterministic static
preview retains its explicitly labelled spherical distance model.

Read `rivraq/docs/ENGINEERING_SCIENTIFIC_AUDIT_V0.28.md` and
`rivraq/docs/CODEX_TEST_PLAN.md` for evidence, commands and limitations.
Local Chromium emulation is separate from physical Android/iOS testing.
No independent scientific accuracy result or USGS attestation is claimed.

The November retrospective data is separate from the future December cohort.
The new V2 protocol admits December 5–10 inclusive UTC events only; its frame
cannot be complete before December 11 at 00:00 UTC (02:00 Cairo). No prospective
captures or genuine external reviews were collected by this audit.

Project-owner licensing, eligibility, public code link, video and final
competition submission remain separate. Nothing was published or deployed.

For technical QA from this extracted root:

```sh
python -m pip install -r rivraq/requirements.txt -r rivraq/requirements-qa.txt
python -m playwright install chromium
cd rivraq
npm ci --ignore-scripts
python -m tools.codex_qa --visual --require-visual
```

Use the environment's real Python executable if a Windows Store alias is
unavailable. A missing browser is BLOCKED; screenshots must be inspected.
