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
3. Check actual 320/360/390/430/768/1024/1440/1920 widths for Overview and
   Explore, plus 390/1440 for every other route, in **English and Arabic**.
   Confirm no horizontal clipping, visible labels, sensible spacing, correct
   RTL, accessible contrast, focus after navigation and working offline map.
4. With a real browser, manually inspect Overview hero/planet, the map's
   online vs offline controls, source/product chain selection, Passport proof
   path, verify result, research warnings, sticky headers and mobile menus.
5. Run a reduced-motion and keyboard-only pass; test loading/empty/error
   states. Then repeat critical journeys on actual Android and iOS devices
   if release claims device support. Browser viewport emulation is *not*
   physical-device certification.
6. Record screenshots and failures in `RIVRAQ_CODEX_QA/`, along with a
   concise severity, reproduction path, affected route/width/language and
   expected behavior. Never claim pass when Chromium did not start.

Refer to `docs/CODEX_TEST_PLAN.md` for what is automated versus manual and
the acceptance threshold. Do not enable external map-network calls without
acknowledging the user-visible provider request.
