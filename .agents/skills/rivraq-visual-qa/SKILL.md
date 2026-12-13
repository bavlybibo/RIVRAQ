---
name: rivraq-visual-qa
description: Inspect and test RIVRAQ's actual responsive appearance and interactions in Chromium, including mobile, desktop, Arabic RTL, keyboard focus, maps, 3D globe, reduced motion and evidence display. Use for UI changes, accessibility reviews, screenshots and release readiness.
---

# Visual and interaction verification

1. Read `AGENTS.md` and `docs/CODEX_TEST_PLAN.md` before starting. Do not
   substitute DOM unit tests, mockups or generated artwork for screenshots of
   the running project.
2. From the parent directory, run:

   ```bash
   python -m rivraq.tools.codex_qa --visual --require-visual
   ```

   This starts the local-only app on an available port, runs real HTTP and
   science/UI tests, then captures route/locale/viewport screenshots and
   checks the live map activation lifecycle. Inspect `RIVRAQ_CODEX_QA/`.
3. Check actual 320/360/390/430/768/1024/1440/1920 widths for all eight routes
   in **English and Arabic** (128 cases). Current implementation is exercised
   by `tests/atlas_browser_qa.py` through the documented wrappers.
   Confirm no horizontal clipping, visible labels, sensible spacing, correct
   RTL, accessible contrast, focus after navigation and working offline map.
4. Inspect actual browser images of the answer-first source workspace, the map's
   online vs offline controls, source/product chain selection, Passport proof
   path, verify result, research warnings, sticky headers and mobile menus.
   The production Atlas has no decorative globe hero. Review optional legacy
   assets separately; retained files are not evidence they run in the core UI.
   Inspect initial loading/error and source-switch screenshots for stale
   markers, legends, verdicts or exports; verify the result before geometry.
5. Run a reduced-motion and keyboard-only pass; test loading/empty/error
   states. Then repeat critical journeys on actual Android and iOS devices
   if release claims device support. Browser viewport emulation is *not*
   physical-device certification.
6. Record screenshots and failures in `RIVRAQ_CODEX_QA/`, along with a
   concise severity, reproduction path, affected route/width/language and
   expected behavior. Never claim pass when Chromium did not start.
7. Retain raw axe scans and incomplete checks; zero automated violations does
   not certify WCAG or human screen-reader usability. Distinguish CSS viewport
   reflow equivalence, real browser UI zoom, desktop WebKit and physical iOS.
   Inspect actual online provider tiles separately from synthetic lifecycle
   fixtures. A failed probe stays in the audit trail after a successful retest.
8. Review both geographic scales: local comparison and regional context.
   Exact source points must never be displaced for legibility. Test coincident
   coordinates, antimeridian crossing, grid scale, label-offset disclosure and
   source/version synchronization. Advanced layer controls stay discoverable;
   test the visible primary connect/disconnect action. Deep-task selectors and
   upload controls must appear within the first 900 px at 390/1440 EN/AR.
9. For map renderer upgrades, verify exact package integrity and vendored asset
   hashes, then rerun all three browser engines and the actual attribution
   sanitizer probe. Its text must render and both adjacent unsafe attributes
   must be absent; script non-execution alone is insufficient under CSP.
10. With external map use authorized, run `python -m rivraq.tests.release_browser_qa`.
    Review both sizes and languages in each engine. Check geographic pixels
    outside DOM markers, control overlap, attribution, scale and offline return.
    A tile response and positive feature count can coexist with a blank canvas.

Refer to `docs/CODEX_TEST_PLAN.md` for what is automated versus manual and
the acceptance threshold. Do not enable external map-network calls without
acknowledging the user-visible provider request.
