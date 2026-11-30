from __future__ import annotations

import json
import unittest

from rivraq.app import FEED_PATH, FEED_URL
from rivraq.data_quality import audit_feed, catalog_feed
from rivraq.science import EvidenceError


class RealCapturedFeedAuditTests(unittest.TestCase):
    def test_archived_source_hash_and_grain_are_reproducible(self):
        report = audit_feed(FEED_PATH.read_bytes(), FEED_URL, "2026-11-29 saved feed")
        self.assertEqual(report["raw_sha256"], "b175d99a7d540223423fe4cdf7cfad0550a4cb4b0717cea1ebff3957a00da30b")
        self.assertEqual(report["events"], 86)
        self.assertEqual(report["unique_event_ids"], 86)
        self.assertEqual(report["duplicate_event_id_occurrences"], 0)
        self.assertEqual(report["valid_geo_point_rows"], 86)
        self.assertEqual(report["invalid_geo_point_rows"], 0)
        self.assertEqual(report["valid_event_and_update_time_pairs"], 86)
        self.assertEqual(report["updated_before_event_time_rows"], 0)

    def test_missingness_and_methods_are_exact_for_captured_feed_only(self):
        report = audit_feed(FEED_PATH.read_bytes(), FEED_URL, "2026-11-29 saved feed")
        self.assertEqual(report["missing_count_by_property"]["horizontalError"], 86)
        self.assertEqual(report["missing_count_by_property"]["depthError"], 86)
        self.assertEqual(report["missing_count_by_property"]["mag"], 0)
        self.assertEqual(report["magnitude_type_count"], {"mb": 62, "mw": 2, "mwr": 1, "mww": 21})
        self.assertEqual(report["min_magnitude"], 4.5)
        self.assertEqual(report["max_magnitude"], 6.7)
        self.assertIn("not proof of global", report["warning"])

    def test_recomputed_magnitude_and_depth_bands_never_invent_events(self):
        report = audit_feed(FEED_PATH.read_bytes(), FEED_URL, "2026-11-29 saved feed")
        self.assertEqual(report["magnitude_band_count"], {
            "4.5–4.9": 48, "5.0–5.4": 30, "5.5–5.9": 5,
            "6.0–6.4": 1, "6.5+": 2,
        })
        self.assertEqual(sum(report["magnitude_band_count"].values()), report["magnitude_band_observed"])
        self.assertEqual(report["depth_band_count"], {
            "Shallow <70 km": 60, "Intermediate 70–300 km": 20, "Deep ≥300 km": 6,
        })
        self.assertEqual(sum(report["depth_band_count"].values()), report["depth_observed"])
        self.assertEqual(report["depth_observed"], 86)
        self.assertEqual(report["event_time_range_utc_ms"], [1795370604057, 1795965542767])

    def test_catalog_is_exact_source_scoped_summary_not_fake_revisions(self):
        raw = FEED_PATH.read_bytes()
        catalog = catalog_feed(raw, FEED_URL, "archived week")
        self.assertEqual(catalog["mapped_rows"], 86)
        self.assertEqual(catalog["source_rows"], 86)
        self.assertEqual(catalog["excluded_rows"], 0)
        self.assertEqual(len({x["id"] for x in catalog["events"]}), 86)
        self.assertEqual(catalog["raw_sha256"], audit_feed(raw, FEED_URL, "week")["raw_sha256"])
        self.assertEqual([x["time_utc_ms"] for x in catalog["events"]],
                         sorted((x["time_utc_ms"] for x in catalog["events"]), reverse=True))
        for event in catalog["events"]:
            self.assertTrue(-180 <= event["longitude"] <= 180)
            self.assertTrue(-90 <= event["latitude"] <= 90)
            self.assertTrue(event["source_url"].startswith("https://earthquake.usgs.gov/earthquakes/eventpage/"))

    def test_malformed_catalog_coordinates_are_excluded_not_imputed(self):
        doc = {"type": "FeatureCollection", "features": [
            {"id": "event1", "properties": {"mag": 5.0},
             "geometry": {"type": "Point", "coordinates": [230, 91, 10]}},
            {"id": "event2", "properties": {"mag": 4.8},
             "geometry": {"type": "Point", "coordinates": [20, -15, 12]}},
        ]}
        result = catalog_feed(json.dumps(doc).encode(), "source", "test")
        self.assertEqual(result["source_rows"], 2)
        self.assertEqual(result["mapped_rows"], 1)
        self.assertEqual(result["excluded_rows"], 1)
        self.assertEqual(result["events"][0]["id"], "event2")

    def test_audit_reveals_invalid_coordinates_and_nonchronological_source_updates(self):
        doc={"type":"FeatureCollection","features":[
            {"id":"case1","properties":{"time":2000,"updated":1500,"horizontalError":None},
             "geometry":{"type":"Point","coordinates":[220,95,10]}},
            {"id":"case1","properties":{"time":1000,"updated":3000,"horizontalError":1.5},
             "geometry":{"type":"Point","coordinates":[20,-15,11]}},
        ]}
        report=audit_feed(json.dumps(doc).encode(),"source","controlled test")
        self.assertEqual(report["duplicate_event_id_occurrences"],1)
        self.assertEqual(report["valid_geo_point_rows"],1)
        self.assertEqual(report["invalid_geo_point_rows"],1)
        self.assertEqual(report["valid_event_and_update_time_pairs"],2)
        self.assertEqual(report["updated_before_event_time_rows"],1)
        self.assertEqual(report["missing_count_by_property"]["horizontalError"],1)

    def test_valid_two_coordinate_point_does_not_invent_focal_depth(self):
        raw=json.dumps({"type":"FeatureCollection","features":[
            {"id":"twocoord","properties":{"time":1234,"mag":4.8},
             "geometry":{"type":"Point","coordinates":[35,29]}}
        ]}).encode()
        audit=audit_feed(raw,"source","test")
        catalog=catalog_feed(raw,"source","test")
        self.assertEqual(audit["valid_geo_point_rows"],1)
        self.assertEqual(audit["depth_observed"],0)
        self.assertEqual(catalog["mapped_rows"],1)
        self.assertIsNone(catalog["events"][0]["depth_km"])

    def test_single_feature_is_not_wrongly_accepted_as_a_feed(self):
        with self.assertRaisesRegex(EvidenceError, "FeatureCollection"):
            audit_feed(b'{"type":"Feature","features":[]}', "source", "test")

    def test_missing_event_id_fails_instead_of_inventing_one(self):
        bad = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"mag": 5}}]}
        with self.assertRaisesRegex(EvidenceError, "Unidentified"):
            audit_feed(json.dumps(bad).encode(), "source", "test")
