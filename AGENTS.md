# RIVRAQ — Repository instructions for Codex

Read this file before modifying the project. **Evidence integrity and honest
validation outrank new features, polish and hackathon presentation.**

## Product contract

- RIVRAQ is a **local, offline-first scientific-record evidence workbench** for
  observed USGS ComCat product histories. It is not earthquake prediction,
  earthquake alerting, hazard scoring, an official USGS application, or an
  independently validated scientific instrument.
- Keep distinct: (1) raw source-body integrity, (2) local signing-key trust,
  (3) upstream publisher authenticity, and (4) defensible scientific inference.
  A local SHA-256 or Ed25519 verification never proves USGS authorship.
- Never describe product-history versions as complete historical whole-event
  snapshots. Never infer a statistically significant physical relocation from
  two coordinate estimates or compare magnitudes across incompatible methods.
- Real missing, null, deleted, stale, method-incompatible, or unverifiable data
  must remain explicit. Never fabricate a response, source receipt, reviewer,
  case, event, validation score, screenshot, or test pass.
- Three frozen demo examples are distinct from the 24-event **November
  retrospective reconnaissance archive**, which is distinct from the still
  uncollected **Dec 5–10 prospective holdout**. Do not train or tune against
  held-out labels; count event clusters, not nested versions, as independent
  events. The holdout cannot be complete before its UTC window closes.
- Future evaluation uses `RIVRAQ-P2-DEC2026-V2`: December 5 inclusive through
  December 11 exclusive UTC, fixed v2 seed and target 24. The v0.17 November
  proposal is historical. See `docs/PROSPECTIVE_PROTOCOL_V2_V0.28.md`.

## Code map

- `app.py`, `launcher.py`: FastAPI local-only app and available-port launcher.
- `static/`: eight-route bilingual user interface and map/planet assets.
- `demo/`: read-only, source-derived three-step judge experience.
- `comcat_revisions.py`, `scientific_core_v*.py`, `claim_passport.py`,
  `human_validation.py`, `phase2_holdout.py`: evidence and inference contracts.
- `tools/`: release, direct-source replay, prospective capture and QA drivers.
- `tests/`: Python science/security/integration and Node DOM contracts.
- `data/`: frozen public fixtures; `.rivraq-private/` is **private and excluded**.
- `docs/`: methods, research limitations, submission and handoff instructions.

For component ownership, inputs, trust boundaries and current gates see
`docs/CODEX_PROJECT_HANDOFF.md`. For the exact QA commands and release standard
see `docs/CODEX_TEST_PLAN.md`.

## Repeatable tasks

From the **parent directory** containing `rivraq/`:

```bash
python -m rivraq.launcher --no-browser
python -m rivraq.tools.codex_qa
python -m rivraq.tools.codex_qa --visual --require-visual
```

The last command requires a **real installed Playwright-compatible Chromium**;
it must report `BLOCKED`, not `PASS`, if no executable launches. Running from
the project directory is also supported by the QA driver. For interactive
Windows launch, use `START_RIVRAQ.bat` from the extracted release ZIP.

## Engineering workflow / definition of done

1. Read the current source and user-facing claim before changing behavior;
   write a narrow acceptance criterion and identify provenance implications.
2. Make the smallest reversible change. Never edit frozen source-response
   bytes, pinned hashes or historic result files to make an assertion pass.
3. Add/adjust tests that would fail on the original defect; use genuine
   source-derived fixtures or visibly labelled synthetic ones.
4. Run Python tests, Node DOM tests and real loopback smoke. For UI changes,
   run English/Arabic Chromium screenshot-and-overflow QA at the documented
   viewports; inspect output images, keyboard focus, motion, map controls and
   contrast. If browser unavailable, state `BLOCKED` with a follow-up owner.
5. Review privacy, source attribution, accessibility, mobile scrolling and
   the semantic meaning of every on-screen claim.
6. Verify release extraction and manifest hashes, and never ship `.env`, keys,
   private review data, caches or local databases.
7. Report **observed evidence** and precise limitations; do not mark external
   reviewers, physical devices, hosted CI, Devpost submission or official
   validation complete on the strength of local tests.

## Repository skills

Use `$rivraq-scientific-audit` for provenance, datasets, claim accuracy and
external-review tasks. Use `$rivraq-visual-qa` for UI, map, responsive, RTL and
release visual QA. Their source files are in `.agents/skills/`.

## Scope and safety

- Do not upload captured bodies, private research, credentials or signing keys
  to public issue trackers, browsers or CI without an explicit reviewed scope.
- New downloads from official sources must be explicitly requested and use
  exact HTTPS URL, response status/headers, redirect rejection, bounded size,
  acquisition time and stored **original bytes** before any parsing.
- A public GitHub push, live hosting, a third-party message and a competition
  submission require the user's separate direction and necessary account access.
- Avoid uncontrolled feature expansion. A proposed feature needs a user
  problem, verifiable evidence, failure mode and an explicit acceptance test.
