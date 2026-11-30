from __future__ import annotations

import hashlib
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from rivraq.science import EvidenceError, Snapshot, compare_snapshots, great_circle_km, geographic_distance, make_fixture, parse_event, report_for


class ScienceContractTests(unittest.TestCase):
    def setUp(self):
        self.snapshots = make_fixture()

    def changed(self, index, change):
        original = self.snapshots[index]
        document = json.loads(original.raw)
        change(document)
        return replace(original, raw=json.dumps(document).encode())

    def test_explicit_synthetic_fixture(self):
        report = report_for(self.snapshots)
        self.assertTrue(report["synthetic"])
        self.assertEqual(len(report["snapshots"]), 2)
        self.assertTrue(any("SYNTHETIC" in text for text in report["snapshots"][0]["warnings"]))
        self.assertFalse(report["claim_admissibility"]["real_source_revision_observed"]["admissible"])
        self.assertTrue(report["claim_admissibility"]["approximate_energy_ratio"]["admissible"])
        self.assertFalse(report["claim_admissibility"]["cryptographically_authenticated_upstream"]["admissible"])

    def test_claim_gates_are_conditional_and_never_overstate_relocation_significance(self):
        report = report_for(self.snapshots)
        self.assertFalse(report["claim_admissibility"]["statistically_significant_relocation"]["admissible"])
        different_method = self.changed(1, lambda x: x["properties"].update({"magType":"ml"}))
        report = report_for([self.snapshots[0], different_method])
        self.assertFalse(report["claim_admissibility"]["approximate_energy_ratio"]["admissible"])

    def test_real_mathematical_revisions_not_rounded_in_engine(self):
        c = report_for(self.snapshots)["comparison"]
        self.assertAlmostEqual(c["magnitude_delta"], 0.2)
        self.assertAlmostEqual(c["approx_energy_ratio"], 10 ** 0.3, places=11)
        self.assertAlmostEqual(c["depth_delta_km"], 1.5)
        self.assertAlmostEqual(c["spherical_surface_displacement_km"], 0.5201015, places=5)
        self.assertEqual(c["changed_fields"], 6)

    def test_no_energy_ratio_for_other_magnitude_type(self):
        second = self.changed(1, lambda x: x["properties"].update({"magType": "mb"}))
        diff = report_for([self.snapshots[0], second])["comparison"]
        self.assertIsNone(diff["approx_energy_ratio"])
        self.assertIn("withheld", " ".join(diff["flags"]).lower())

    def test_mww_energy_ratio_only_when_both_are_mww(self):
        first = self.changed(0, lambda x: x["properties"].update({"magType": "mww"}))
        second = self.changed(1, lambda x: x["properties"].update({"magType": "mww"}))
        ratio = report_for([first, second])["comparison"]["approx_energy_ratio"]
        self.assertAlmostEqual(ratio, 10 ** .3)

    def test_mixed_mw_methods_withhold_energy_comparison(self):
        second = self.changed(1, lambda x: x["properties"].update({"magType": "mww"}))
        self.assertIsNone(report_for([self.snapshots[0], second])["comparison"]["approx_energy_ratio"])

    def test_implausibly_large_magnitude_is_rejected_safely(self):
        bad = self.changed(0, lambda x: x["properties"].update({"mag": 5000}))
        with self.assertRaisesRegex(EvidenceError, "validation range"):
            parse_event(bad)

    def test_missing_magnitude_withholds_energy(self):
        second = self.changed(1, lambda x: x["properties"].update({"mag": None}))
        result = report_for([self.snapshots[0], second])
        self.assertIsNone(result["comparison"]["approx_energy_ratio"])

    def test_missing_depth_withholds_depth_delta(self):
        second = self.changed(1, lambda x: x["geometry"]["coordinates"].__setitem__(2, None))
        self.assertIsNone(report_for([self.snapshots[0], second])["comparison"]["depth_delta_km"])

    def test_no_mixing_different_events(self):
        second = self.changed(1, lambda x: x.update({"id": "different-event"}))
        with self.assertRaisesRegex(EvidenceError, "one stable event ID"):
            report_for([self.snapshots[0], second])

    def test_same_coordinates_distance_zero(self):
        self.assertEqual(great_circle_km(0, 0, 0, 0), 0)

    def test_haversine_known_distance_approximation(self):
        self.assertAlmostEqual(great_circle_km(0, 0, 0, 1), 111.1950802, places=3)

    def test_geodesic_calculation_never_claims_uncertainty_significance(self):
        distance, method = geographic_distance(0, 0, 0, 1)
        self.assertGreater(distance, 110)
        self.assertLess(distance, 112)
        self.assertIn(method, {"WGS84 Karney inverse", "spherical Haversine fallback"})
        report = report_for(self.snapshots)
        self.assertEqual(report["comparison"]["distance_model"], method)
        self.assertFalse(report["claim_admissibility"]["statistically_significant_relocation"]["admissible"])

    def test_antipodal_points_are_finite(self):
        self.assertAlmostEqual(great_circle_km(0, 0, 0, 180), math.pi * 6371.0088, places=4)

    def test_dateline_crossing_uses_short_way(self):
        self.assertAlmostEqual(great_circle_km(0, 179, 0, -179), 222.3901605, places=3)

    def test_invalid_latitude_rejected(self):
        bad = self.changed(0, lambda x: x["geometry"]["coordinates"].__setitem__(1, 93))
        with self.assertRaisesRegex(EvidenceError, "outside valid"):
            parse_event(bad)

    def test_negative_uncertainty_rejected(self):
        bad = self.changed(0, lambda x: x["properties"].update({"horizontalError": -1}))
        with self.assertRaisesRegex(EvidenceError, "cannot be negative"):
            parse_event(bad)

    def test_non_finite_magnitude_rejected(self):
        bad = self.changed(0, lambda x: x["properties"].update({"mag": float("nan")}))
        with self.assertRaisesRegex(EvidenceError, "finite"):
            parse_event(bad)

    def test_wrong_event_type_rejected(self):
        bad = self.changed(0, lambda x: x.update({"type": "FeatureCollection"}))
        with self.assertRaisesRegex(EvidenceError, "GeoJSON Feature"):
            parse_event(bad)

    def test_bad_source_time_rejected(self):
        bad = self.changed(0, lambda x: x["properties"].update({"updated": "not-a-millisecond"}))
        with self.assertRaisesRegex(EvidenceError, "positive integer"):
            parse_event(bad)

    def test_original_bytes_are_fingerprinted(self):
        report = report_for(self.snapshots)
        for source, parsed in zip(self.snapshots, report["snapshots"]):
            self.assertEqual(parsed["raw_sha256"], hashlib.sha256(source.raw).hexdigest())

    def test_single_capture_has_no_invented_revision(self):
        result = report_for(self.snapshots[:1])
        self.assertIsNone(result["comparison"])

    def test_same_source_updated_timestamp_explicitly_flagged(self):
        second = self.changed(1, lambda x: x["properties"].update({"updated": 1741594440000}))
        flags = report_for([self.snapshots[0], second])["comparison"]["flags"]
        self.assertTrue(any("do not increase" in text for text in flags))

    def test_authentic_observation_context_has_correct_units_not_a_score(self):
        source = Path(__file__).resolve().parents[1] / "data" / "usgs_event_us6000ue97_2026-11-29.geojson"
        record = parse_event(Snapshot(source.read_bytes(), "https://earthquake.usgs.gov/", "2026-11-29T00:00:00Z", "official-curated"))
        context = record["observation_context"]
        self.assertEqual(context["station_count"], 52)
        self.assertEqual(context["azimuthal_gap_deg"], 73)
        self.assertAlmostEqual(context["nearest_station_distance_deg"], .967)
        self.assertAlmostEqual(context["travel_time_residual_rms_s"], .85)
        self.assertNotIn("score", context)
        self.assertIn("not a calibrated uncertainty", context["interpretation"])

    def test_product_records_are_source_identified_not_invented_revisions(self):
        source = Path(__file__).resolve().parents[1] / "data" / "usgs_event_us6000ue97_2026-11-29.geojson"
        record = parse_event(Snapshot(source.read_bytes(), "https://earthquake.usgs.gov/", "2026-11-29T00:00:00Z", "official-curated"))
        products = record["product_provenance"]
        self.assertEqual({p["type"] for p in products}, {"origin", "phase-data"})
        self.assertTrue(all(p["source"] == "us" and p["code"] == "us6000ue97" for p in products))
        self.assertEqual(len(products), 2)
        self.assertIsNone(report_for([Snapshot(source.read_bytes(), "https://earthquake.usgs.gov/", "2026-11-29T00:00:00Z", "official-curated")])["comparison"])

    def test_missing_observation_fields_are_not_imputed(self):
        record = parse_event(self.snapshots[0])
        self.assertEqual(record["product_provenance"], [])
        self.assertIsNone(record["observation_context"]["station_count"])
        self.assertIsNone(record["observation_context"]["azimuthal_gap_deg"])

    def test_invalid_station_metadata_rejected_without_fabricating_quality(self):
        bad_gap = self.changed(0, lambda x: x["properties"].update({"gap": 361}))
        with self.assertRaisesRegex(EvidenceError, "Azimuthal gap"):
            parse_event(bad_gap)
        bad_station = self.changed(0, lambda x: x["properties"].update({"nst": True}))
        with self.assertRaisesRegex(EvidenceError, "station count"):
            parse_event(bad_station)
        bad_rms = self.changed(0, lambda x: x["properties"].update({"rms": -0.4}))
        with self.assertRaisesRegex(EvidenceError, "cannot be negative"):
            parse_event(bad_rms)

    def test_scientific_core_v2_distinguishes_raw_reformat_from_semantic_change(self):
        first = self.snapshots[0]
        same_json = replace(first, raw=json.dumps(json.loads(first.raw), indent=2).encode())
        core = report_for([first, same_json])["scientific_core_v2"]
        self.assertNotEqual(core["raw_sha256"][0], core["raw_sha256"][1])
        self.assertEqual(core["semantic_sha256"][0], core["semantic_sha256"][1])
        self.assertEqual(core["measurement_sha256"][0], core["measurement_sha256"][1])
        self.assertEqual(core["overall"]["classification"], "RAW_FORMAT_OR_UNTRACKED_FIELD_ONLY")

    def test_metadata_only_source_update_is_not_scientific_measurement_change(self):
        first = replace(self.snapshots[0], provenance="official-api", source_url="https://earthquake.usgs.gov/test")
        second = json.loads(first.raw)
        second["properties"].update({"updated": 1741594450000, "status": "reviewed"})
        later = replace(first, raw=json.dumps(second).encode(), captured_at="2025-03-11T13:00:00Z")
        report = report_for([first, later])
        core = report["scientific_core_v2"]
        self.assertEqual(core["overall"]["classification"], "METADATA_ONLY")
        self.assertTrue(core["claim_gates"]["publisher_record_update_observed"]["admissible"])
        self.assertFalse(core["claim_gates"]["measured_estimate_change_observed"]["admissible"])
        self.assertFalse(core["claim_gates"]["energy_estimate_ratio_informative"]["admissible"])

    def test_observation_uncertainty_source_fields_and_validation(self):
        changed = self.changed(0, lambda doc: doc["properties"].update({
            "magError": .12, "magNst": 19, "locationSource": "us", "magSource": "ak", "net": "us"}))
        parsed = parse_event(changed)
        self.assertEqual(parsed["magnitude_error"], .12)
        self.assertEqual(parsed["observation_context"]["magnitude_station_count"], 19)
        self.assertEqual(parsed["location_source"], "us")
        self.assertEqual(parsed["magnitude_source"], "ak")
        self.assertEqual(parsed["network"], "us")
        core = report_for([self.snapshots[0], changed])["scientific_core_v2"]
        self.assertIn("source", core["overall"]["changed_categories"])
        self.assertIn("uncertainty", core["overall"]["changed_categories"])
        for field, bad in (("magError", -1), ("magNst", True)):
            altered = self.changed(0, lambda doc: doc["properties"].update({field: bad}))
            with self.assertRaises(EvidenceError):
                parse_event(altered)

    def test_method_change_withholds_energy_even_if_magnitude_is_equal(self):
        changed = self.changed(0, lambda doc: doc["properties"].update({"magType": "mww"}))
        core = report_for([self.snapshots[0], changed])["scientific_core_v2"]
        self.assertEqual(core["overall"]["classification"], "METHOD_CHANGE")
        self.assertTrue(core["overall"]["method_changed"])
        self.assertFalse(core["claim_gates"]["energy_estimate_ratio_informative"]["admissible"])

    def test_adjacent_transitions_capture_a_b_a_reversion(self):
        first = self.snapshots[0]
        middle = self.changed(0, lambda doc: doc["properties"].update({"mag": 5.9}))
        core = report_for([first, middle, first])["scientific_core_v2"]
        self.assertEqual(core["overall"]["classification"], "IDENTICAL_BYTES")
        self.assertEqual(len(core["adjacent_transitions"]), 2)
        self.assertTrue(all(tr["classification"] == "ESTIMATE_CHANGE" for tr in core["adjacent_transitions"]))

    def test_qualified_middle_revision_is_not_lost_when_estimate_returns(self):
        source = replace(self.snapshots[0], provenance="official-api", source_url="https://earthquake.usgs.gov/earthquakes/feed/v1.0/detail/test.geojson")
        original = json.loads(source.raw)
        first_updated = original["properties"]["updated"]
        middle_doc = json.loads(source.raw)
        middle_doc["properties"]["mag"] += .5
        middle_doc["properties"]["updated"] = first_updated + 1000
        final_doc = json.loads(source.raw)
        final_doc["properties"]["updated"] = first_updated + 2000
        middle = replace(source, raw=json.dumps(middle_doc).encode(), captured_at="2025-03-10T12:30:00Z")
        last = replace(source, raw=json.dumps(final_doc).encode(), captured_at="2025-03-10T12:40:00Z")
        core = report_for([source, middle, last])["scientific_core_v2"]
        self.assertEqual(core["overall"]["classification"], "METADATA_ONLY")
        self.assertTrue(core["claim_gates"]["measured_estimate_change_observed"]["admissible"])
        self.assertTrue(all(t["publisher_update_prerequisites_met"] for t in core["adjacent_transitions"]))
        self.assertTrue(all(t["classification"] == "ESTIMATE_CHANGE" for t in core["adjacent_transitions"]))


if __name__ == "__main__":
    unittest.main()
