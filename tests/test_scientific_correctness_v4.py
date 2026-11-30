"""Phase 1: method-aware numeric truth, missingness and legacy replay gates."""

from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import replace

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.claim_passport import (SCHEMA_V4, canonical, make_passport,
                                   make_signed_bundle, verify_signed_bundle)
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.evidence_corpus import CAPTURE_CLOCKS, _pinned_bytes
from rivraq.science import make_fixture, report_for
from rivraq.tests.test_evidence_contract_v3 import origin_pair, selected_passport


def transition_for(older: dict, newer: dict, *, later_status="UPDATE") -> tuple[dict, dict]:
    raw, versions = origin_pair(older, newer, later_status=later_status)
    report = parse_comcat_archive(raw, official_query("us6000ue3p"), "2026-11-29T22:00:00Z")
    return report["chains"][0]["adjacent_transitions"][0], selected_passport(raw, versions[1], version=4)


def claim_for(passport: dict, identifier: str = "origin_estimate_revision") -> dict:
    return next(x for x in passport["claims"] if x["id"] == identifier)


class ScientificCorrectnessV4Tests(unittest.TestCase):
    def test_event_level_v3_does_not_conflate_method_switch_and_numeric_measurement(self):
        source = replace(make_fixture()[0], provenance="official-api",
                         source_url="https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=test")
        original = json.loads(source.raw)
        updated = original["properties"]["updated"]
        method_only = json.loads(source.raw)
        method_only["properties"].update({"magType": "mww", "updated": updated+1000})
        later = replace(source, raw=json.dumps(method_only).encode(),
                        captured_at="2026-11-29T22:01:00Z")
        report = report_for([source, later])
        self.assertTrue(report["scientific_core_v2"]["claim_gates"]
                        ["measured_estimate_change_observed"]["admissible"])
        modern = report["scientific_core_v3"]
        self.assertFalse(modern["claim_gates"]["measured_estimate_change_observed"]["admissible"])
        self.assertTrue(modern["adjacent_qualified_transitions"][0]["source_method_changed"])
        self.assertFalse(modern["adjacent_qualified_transitions"][0]["qualified_numeric_estimate_changes"])

        magnitude_delta = json.loads(source.raw)
        magnitude_delta["properties"].update({"mag": original["properties"]["mag"]+.3,
                                              "updated": updated+1000})
        later = replace(source, raw=json.dumps(magnitude_delta).encode(),
                        captured_at="2026-11-29T22:01:00Z")
        same_method = report_for([source, later])["scientific_core_v3"]
        self.assertTrue(same_method["claim_gates"]["measured_estimate_change_observed"]["admissible"])
        self.assertIn("magnitude", same_method["adjacent_qualified_transitions"][0]
                      ["qualified_numeric_estimate_changes"])

    def test_method_only_relabel_is_not_measured_estimate_revision(self):
        prior = {"magnitude": "5.0", "magnitude-type": "mb"}
        later = {"magnitude": "5.0", "magnitude-type": "mww"}
        transition, passport = transition_for(prior, later)
        self.assertEqual(transition["reported_magnitude_method_comparison"]["relation"],
                         "CHANGED_REPORTED_METHOD")
        self.assertEqual([x["field"] for x in transition["reported_measurement_method_changes"]],
                         ["magnitude-type"])
        self.assertFalse(transition["reported_qualified_estimate_value_changes"])
        self.assertEqual(claim_for(passport)["verdict"], "NOT_OBSERVED")
        self.assertEqual(claim_for(passport, "tracked_property_revision")["verdict"], "SUPPORTED")

    def test_magnitude_delta_across_different_methods_is_not_directly_comparable(self):
        older, newer = {"magnitude": "5.1", "magnitude-type": "mb"}, {
            "magnitude": "5.5", "magnitude-type": "mww"}
        trans, passport = transition_for(older, newer)
        self.assertEqual(trans["reported_blocked_estimate_value_changes"][0]["field"], "magnitude")
        self.assertEqual(trans["reported_blocked_estimate_value_changes"][0]["why_not_comparable"],
                         "MAGNITUDE_METHOD_CHANGED_REPORTED_METHOD")
        self.assertFalse(trans["reported_qualified_estimate_value_changes"])
        self.assertEqual(claim_for(passport)["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_same_explicit_method_allows_descriptive_magnitude_revision(self):
        trans, passport = transition_for({"magnitude": "5.1", "magnitude-type": "mww"},
                                         {"magnitude": "5.5", "magnitude-type": "MWW"})
        self.assertEqual(trans["reported_magnitude_method_comparison"]["relation"],
                         "SAME_REPORTED_METHOD")
        self.assertEqual([x["field"] for x in trans["reported_qualified_estimate_value_changes"]],
                         ["magnitude"])
        self.assertEqual(claim_for(passport)["verdict"], "SUPPORTED")
        self.assertFalse(passport["scientific_contract_v4"]["limitations"].startswith("Statistically"))

    def test_missing_method_and_conflicting_method_aliases_withhold_magnitude_comparability(self):
        for later in ({"magnitude": "5.8"},
                      {"magnitude": "5.8", "magnitude-type": "mww", "magnitudeType": "mb"}):
            with self.subTest(later=later):
                transition, passport = transition_for({"magnitude": "5.1", "magnitude-type": "mww"}, later)
                self.assertEqual(claim_for(passport)["verdict"], "INSUFFICIENT_EVIDENCE")
                self.assertEqual(len(transition["reported_blocked_estimate_value_changes"]), 1)

    def test_numeric_format_only_is_raw_property_diff_not_new_measurement(self):
        trans, passport = transition_for({"magnitude": "5.0", "magnitude-type": "mww"},
                                         {"magnitude": "5.00", "magnitude-type": "mww"})
        self.assertEqual([x["field"] for x in trans["reported_estimate_format_only_changes"]],
                         ["magnitude"])
        self.assertFalse(trans["reported_qualified_estimate_value_changes"])
        self.assertEqual(claim_for(passport)["verdict"], "NOT_OBSERVED")

    def test_display_truncation_cannot_turn_invalid_source_text_into_measurement(self):
        invalid = '26.1' + ' ' * 86 + 'not-a-number'
        trans, passport = transition_for({'latitude': invalid}, {'latitude': '26.2'})
        self.assertFalse(trans['reported_qualified_estimate_value_changes'])
        self.assertEqual(claim_for(passport)['verdict'], 'INSUFFICIENT_EVIDENCE')
        self.assertEqual(trans['reported_blocked_estimate_value_changes'][0]['why_not_comparable'],
                         'DISPLAY_TRUNCATED_SOURCE_VALUE')

    def test_nonfinite_and_out_of_range_coordinate_text_is_not_scientific_evidence(self):
        cases = [({"magnitude": "NaN", "magnitude-type": "mww"},
                  {"magnitude": "5.4", "magnitude-type": "mww"}),
                 ({"latitude": "1000"}, {"latitude": "24.1"}),
                 ({"longitude": "-999"}, {"longitude": "41"})]
        for before, after in cases:
            with self.subTest(before=before):
                trans, passport = transition_for(before, after)
                self.assertEqual(trans["reported_blocked_estimate_value_changes"][0]
                                 ["why_not_comparable"], "INVALID_OR_UNPARSABLE_ESTIMATE")
                self.assertEqual(claim_for(passport)["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_missing_null_and_zero_are_distinct_in_v4(self):
        trans, passport = transition_for({}, {"latitude": None, "depth": 0})
        self.assertFalse(trans["reported_qualified_estimate_value_changes"])
        self.assertEqual(trans["reported_blocked_estimate_value_changes"][0]
                         ["why_not_comparable"], "MISSING_OR_UNSUPPORTED_VALUE")
        self.assertEqual(len(trans["reported_field_availability_changes"]), 2)
        self.assertEqual(claim_for(passport)["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_valid_coordinate_difference_can_be_described_despite_method_change(self):
        trans, passport = transition_for(
            {"latitude": "24.1", "longitude": "41.3", "magnitude-type": "mb"},
            {"latitude": "24.2", "longitude": "41.3", "magnitude-type": "mww"})
        self.assertEqual([c["field"] for c in trans["reported_qualified_estimate_value_changes"]],
                         ["latitude"])
        self.assertEqual(claim_for(passport)["verdict"], "SUPPORTED")
        self.assertEqual(claim_for(passport, "statistically_significant_relocation")["verdict"],
                         "WITHHELD")

    def test_deleted_version_never_contributes_measurement(self):
        trans, passport = transition_for({"latitude": "24.1"}, {"latitude": "24.3"},
                                         later_status="DELETE")
        self.assertFalse(trans["reported_qualified_estimate_value_changes"])
        self.assertEqual(trans["reported_blocked_estimate_value_changes"][0]
                         ["why_not_comparable"], "DELETED_PRODUCT_VERSION")
        self.assertEqual(claim_for(passport)["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_legacy_v1_v2_v3_canonical_replay_is_byte_identical(self):
        raw = _pinned_bytes("us6000ue3p")
        url = official_query("us6000ue3p")
        clock = CAPTURE_CLOCKS["us6000ue3p"]
        params = (raw, url, clock, "official-curated", "us", "origin", "us6000ue3p", 1795886066040)
        frozen = {
            1: "2f6b43bc3addab76ce890ccbe31499b527fd99dc6480f0b38d94d6a2ef52b379",
            2: "16373a7a3c7f8fbab7dee3d37b8d6e81e124c99850acd7badbe5d94bab62b66a",
            3: "1eecf58424ce7582bb365a7bb7f66b213ef92207bb27e1140fd3457062a99100",
        }
        for version, sha in frozen.items():
            with self.subTest(version=version):
                self.assertEqual(hashlib.sha256(canonical(make_passport(*params, version=version)))
                                 .hexdigest(), sha)

    def test_v4_signed_roundtrip_and_api_opt_in(self):
        raw, versions = origin_pair({"magnitude": "5.1", "magnitude-type": "mww"},
                                    {"magnitude": "5.5", "magnitude-type": "mww"})
        passport = selected_passport(raw, versions[1], version=4)
        self.assertEqual(passport["schema"], SCHEMA_V4)
        verified = verify_signed_bundle(make_signed_bundle(raw, passport))
        self.assertEqual(verified["integrity"], "PASS")
        self.assertEqual(verified["claim_recomputation"], "PASS")
        with TestClient(app) as client:
            params = {"view":"curated", "source":"us", "product_type":"origin",
                      "code":"us6000ue3p", "update_millis":1795886066040}
            self.assertEqual(client.get("/api/passport/us6000ue3p",params=params).json()["schema"],
                             "rivraq-claim-evidence-passport-v2")
            fresh = client.get("/api/passport/us6000ue3p",params={**params,"passport_version":4})
            self.assertEqual(fresh.status_code, 200)
            self.assertEqual(fresh.json()["schema"], SCHEMA_V4)


if __name__ == "__main__":
    unittest.main()
