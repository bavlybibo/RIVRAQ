"""Deterministic token-level design accessibility checks."""

from pathlib import Path
import unittest

from rivraq.design.contrast_audit import PAIRS, audit_pairs, contrast_ratio
from rivraq.review_workbook import _CSS as WORKBOOK_CSS


class AccessibilityColorAndMotionTests(unittest.TestCase):
    def test_palette_text_and_focus_pairs_meet_w3c_thresholds(self):
        for result in audit_pairs():
            with self.subTest(pair=result["name"]):
                self.assertTrue(result["pass"], f'{result["name"]}: {result["ratio"]}:1')

    def test_color_math_works_for_known_endpoints(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#ffffff"), 21.0, places=4)
        self.assertAlmostEqual(contrast_ratio("#ffffff", "#ffffff"), 1.0, places=4)

    def test_ui_files_include_audited_colors_and_motion_option(self):
        root = Path(__file__).resolve().parents[1] / "static"
        css = "\n".join((root / name).read_text(encoding="utf-8") for name in
                        ("art_direction.css", "scientific_stage.css", "revision_phase.css", "passport_phase.css", "human_experience.css", "experience_pages.css")) + "\n" + WORKBOOK_CSS
        for _, foreground, background, _ in PAIRS:
            with self.subTest(color=foreground):
                self.assertIn(foreground, css)
                self.assertIn(background, css)
        self.assertIn("prefers-reduced-motion:reduce", css)
        page = (root / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn('href="/static/evidence_atlas.css"', page)
        self.assertEqual(page.count('<link rel="stylesheet"'), 3)
        self.assertIn('legacy_workspace.css', (root / 'evidence_atlas.js').read_text(encoding='utf-8'))
        for foreground in ('#182c31', '#4d6265', '#a5401d', '#246356', '#005f91'):
            self.assertGreaterEqual(contrast_ratio(foreground, '#f4f1e9'), 4.5)
        self.assertIn('id="product-history"', page)
        self.assertIn('id="passport-stage"', page)
        self.assertIn('id="catalog-search"', page)
        self.assertIn('id="catalog-depth"', page)
        self.assertIn('id="catalog-method"', page)


if __name__ == "__main__":
    unittest.main()
