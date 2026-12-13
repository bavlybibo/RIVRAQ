"""Guard against the exact v0.4 regression: MapLibre v6 removed its UMD JS.

This verifies the packaged asset and measurable initial map container, not
remote tile uptime or successful browser GPU initialization.
"""

from pathlib import Path
import hashlib
import json
import unittest


STATIC = Path(__file__).resolve().parents[1] / "static"


class MapRendererPackagingTests(unittest.TestCase):
    def test_bundled_leaflet_raster_fallback_and_no_webgl_route(self):
        bundle = STATIC / "vendor" / "leaflet" / "leaflet.js"
        self.assertGreater(bundle.stat().st_size, 100_000)
        self.assertTrue((STATIC / "vendor" / "leaflet" / "leaflet.css").is_file())
        self.assertTrue((STATIC / "vendor" / "leaflet" / "LICENSE.txt").is_file())
        page = (STATIC / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn('id="leaflet-map" class="leaflet-layer"', page)
        self.assertIn('id="view-raster"', page)
        engine = (STATIC / "atlas.js").read_text(encoding="utf-8")
        self.assertIn('loadLocalScript("/static/vendor/leaflet/leaflet.js")', engine)
        self.assertNotIn('<script defer src="/static/vendor/leaflet/leaflet.js"', page)
        self.assertIn('window.maplibregl.supported()', engine)
        self.assertIn('beginRaster("WebGL is blocked or unsupported.', engine)
        self.assertIn('https://tile.openstreetmap.org/{z}/{x}/{y}.png', engine)
        self.assertIn('© OpenStreetMap contributors', engine)

    def test_bundled_umd_maplibre_engine_and_license(self):
        bundle = STATIC / "vendor" / "maplibre" / "maplibre-gl.js"
        self.assertGreater(bundle.stat().st_size, 600_000)
        self.assertIn("5.24.1", bundle.read_text(encoding="utf-8")[:2000])
        receipt=json.loads((bundle.parent/"SOURCE.json").read_bytes())
        self.assertEqual(receipt["version"],"5.24.1")
        self.assertEqual(set(receipt["files"]),{"maplibre-gl.js","maplibre-gl.css","LICENSE.txt"})
        for name,expected in receipt["files"].items():
            self.assertEqual(hashlib.sha256((bundle.parent/name).read_bytes()).hexdigest(),expected)
        self.assertTrue((STATIC / "vendor" / "maplibre" / "maplibre-gl.css").is_file())
        self.assertTrue((STATIC / "vendor" / "maplibre" / "LICENSE.txt").is_file())

    def test_correct_script_order_and_visible_size_container(self):
        page = (STATIC / "dashboard.html").read_text(encoding="utf-8")
        self.assertIn('id="maplibre-map" class="maplibre-layer"', page)
        self.assertNotIn('id="maplibre-map" class="maplibre-layer" hidden', page)
        engine = (STATIC / "atlas.js").read_text(encoding="utf-8")
        self.assertIn('loadLocalScript("/static/vendor/maplibre/maplibre-gl.js")', engine)
        self.assertNotIn('<script defer src="/static/vendor/maplibre/maplibre-gl.js"', page)
        self.assertIn('window.RivraqAtlas?.begin?.();', (STATIC / "page_router.js").read_text(encoding="utf-8"))
        self.assertIn('id="map-retry"', page)
        style = (STATIC / "polish.css").read_text(encoding="utf-8")
        self.assertIn(".maplibre-layer.is-ready", style)
        self.assertIn("opacity:0", style)
        self.assertIn('container:"maplibre-map"', engine)
        self.assertNotIn("maplibre-gl@6.20.0/dist/maplibre-gl.js", engine)
        self.assertIn('tiles.openfreemap.org/styles/fiord', engine)

    def test_data_laboratory_derives_values_in_browser(self):
        ui = (STATIC / "dashboard.js").read_text(encoding="utf-8")
        self.assertIn("quality.magnitude_band_count", ui)
        self.assertIn("quality.magnitude_type_count", ui)
        self.assertIn("quality.missing_count_by_property.horizontalError", ui)

    def test_viewport_and_touch_accessibility_contract(self):
        page = (STATIC / "dashboard.html").read_text(encoding="utf-8")
        style = (STATIC / "art_direction.css").read_text(encoding="utf-8")
        self.assertIn('name="viewport" content="width=device-width,initial-scale=1"', page)
        self.assertIn('aria-label="Project pages"', page)
        self.assertIn('data-page-link="passport"', page)
        self.assertIn('data-page-link="lab"', page)
        for breakpoint in (1250, 980, 660, 440):
            self.assertIn(f"@media(max-width:{breakpoint}px)", style)
        self.assertIn(".mobile-section-nav a {display:inline-flex", style)
        self.assertIn("min-height:44px", style)
        self.assertIn(".explore-grid,.insight-grid,.verify-section {grid-template-columns:minmax(0,1fr)}", style)
        self.assertIn(".map-controls button {width:44px;height:44px}", style)
        self.assertIn(".context-note {margin:18px 0 16px", style)

    def test_verification_demo_and_capsule_size_are_consistent(self):
        page = (STATIC / "dashboard.html").read_text(encoding="utf-8")
        script = (STATIC / "dashboard.js").read_text(encoding="utf-8")
        self.assertIn('id="run-tamper-check"', page)
        self.assertIn('id="diff-passport-tags"', page)
        self.assertIn("file.size > 10_000_000", script)
        self.assertIn('"/api/verification-challenge"', script)


if __name__ == "__main__":
    unittest.main()
