from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class RealGeographicLayerTests(unittest.TestCase):
    def test_official_natural_earth_source_archive_is_preserved(self):
        source = ROOT / "data" / "ne_50m_land_source.zip"
        self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                         "0b8e670cf80dce9cbebe2a193bc44ba5602758c22e1fa603980553646d7ff162")
        with zipfile.ZipFile(source) as archive:
            self.assertIn("ne_50m_land.shp", archive.namelist())
            self.assertIn("ne_50m_land.prj", archive.namelist())

    def test_real_world_vector_polygons_with_known_region_instead_of_drawn_fake_map(self):
        path = ROOT / "static" / "data" / "land.geojson"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                         "98853fdd73be9ac1ca202c28873dfdf09a712250d2117f3214d17949ae161850")
        feature_collection = json.loads(path.read_bytes())
        self.assertEqual(feature_collection["type"], "FeatureCollection")
        self.assertGreater(len(feature_collection["features"]), 1_000)
        self.assertTrue(all(f["geometry"]["type"] in {"Polygon", "MultiPolygon"}
                            for f in feature_collection["features"]))
        # The source contains actual Ryukyu / Taiwan region vertices near Naha.
        near_naha = False
        for feature in feature_collection["features"]:
            geometry = feature["geometry"]
            polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
            for polygon in polygons:
                if any(abs(lon - 127.34) < 2 and abs(lat - 26.34) < 2
                       for ring in polygon for lon, lat in ring):
                    near_naha = True
                    break
            if near_naha:
                break
        self.assertTrue(near_naha)

    def test_map_attribution_is_explicit(self):
        readme = (ROOT / "static" / "data" / "SOURCE.md").read_text()
        self.assertIn("public domain", readme)
        self.assertIn("1:50m", readme)
        self.assertIn("not a satellite image", readme)
