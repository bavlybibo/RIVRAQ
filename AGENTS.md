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
  privately captured **Dec 5–10 event holdout**. On 13 December 2026, explicit
  user authorization permitted the frozen V2 acquisition: 24/24 selected
  events captured, 192 blank reviewer cases, zero human labels or accuracy
  estimates. See `docs/V029_DECEMBER_COLLECTION.md`. Do not train or tune against
  held-out labels; count event clusters, not nested versions, as independent
  events. The holdout cannot be complete before its UTC window closes.
- Future evaluation uses `RIVRAQ-P2-DEC2026-V2`: December 5 inclusive through
  December 11 exclusive UTC, fixed v2 seed and target 24. The v0.17 November
  proposal is historical. See `docs/PROSPECTIVE_PROTOCOL_V2_V0.28.md`.

## Code map

- `app.py`, `launcher.py`: FastAPI local-only app and available-port launcher.
- `static/evidence_atlas.js`, `static/evidence_atlas.css`, `static/dashboard.html`:
  production Margin & Meridian interface, shared source/product/version context.
  `product_history.js` owns retained-source selection; `dashboard.js` and
  `atlas.js` render offline/consented online maps. Legacy tools stay in a named
  disclosure; they must never overwrite production source points or legend.
- `evidence_atlas.py`: unsigned Frontier/stability/geometry/moment sidecar;
  historical Passport v1–v4 canonical bytes remain compatibility contracts.
- `demo/`: historical read-only source-derived fixtures for compatibility
  regressions. The production release has one application launcher, not a
  separate top-level judge/demo entrypoint.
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
8. Inspect actual loading/error screenshots for stale points, claims and
   exports. The current browser regression holds the first source request and
   rejects any legacy marker/legend before selected coordinates are available.
   Preserve the December exclusion set and Claim Engine hash recorded before
   collection; no cohort data enters development fixtures or release ZIPs.
9. Preserve exact source marker coordinates at both regional and local scales.
   The local WGS84 comparison uses equal km axes, no jitter or inferred movement;
   test coincident/antimeridian pairs. Audit vendored runtime assets separately
   from npm test dependencies. MapLibre is pinned to patched 5.24.1 with its
   `SOURCE.json`; real attribution sanitizer regression must render the probe
   and inspect removed attributes, so CSP cannot conceal an unsafe attribute.
10. Run the explicit live map test with consent using
    `python -m rivraq.tests.release_browser_qa`. Inspect the actual saved map
    pixels, scale and attribution. Windows WebKit uses Leaflet because its
    WebGL layer appeared blank even with 22 features and a live framebuffer.
    See `docs/V029_MAP_RELEASE.md` for the evidence and timeout policy.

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
