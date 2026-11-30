"""Counterfactual sensitivity is explicitly distinct from source evidence."""

from __future__ import annotations

import hashlib
import unittest

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.evidence_corpus import CAPTURE_CLOCKS, _pinned_bytes
from rivraq.evidence_criticality import SCHEMA, inspect_critical_evidence
from rivraq.tests.test_evidence_contract_v3 import origin_pair


def inspect_fixture(earlier: dict, selected: dict) -> dict:
    raw, _ = origin_pair(earlier, selected)
    url = official_query("us6000ue3p")
    chain = parse_comcat_archive(raw, url, "2026-11-29T22:00:00Z")["chains"][0]
    return inspect_critical_evidence(raw, url, "2026-11-29T22:00:00Z",
                                     "official-curated", "us", "origin", "us6000ue3p",
                                     chain["versions"][-1]["update_millis"])


class EvidenceCriticalityTests(unittest.TestCase):
    def test_one_qualified_field_is_critical_to_origin_claim(self):
        result = inspect_fixture({"depth": "188.422"}, {"depth": "191"})
        self.assertEqual(result["schema"], SCHEMA)
        self.assertEqual(result["original_verdicts"]["origin_estimate_revision"], "SUPPORTED")
        self.assertEqual(result["scenarios_tested"], 3)
        self.assertEqual(result["supported_claims_sensitive"],
                         ["origin_estimate_revision", "same_product_revision", "tracked_property_revision"])
        for case in result["scenarios"]:
            self.assertEqual(case["status"], "EVALUATED")
            self.assertIn("origin_estimate_revision", case["supported_claims_lost"])
            self.assertTrue(case["synthetic_input"])
        self.assertNotIn("raw_body_integrity", result["original_verdicts"])
        self.assertTrue(result["original_bytes_preserved"])

    def test_multiple_qualified_fields_redundancy_is_not_mislabelled(self):
        result = inspect_fixture({"depth": "188", "latitude": "24.1"},
                                 {"depth": "191", "latitude": "24.2"})
        self.assertEqual(result["scenarios_tested"], 5)
        field_cases = [case for case in result["scenarios"] if case["removed_field"]]
        self.assertEqual(len(field_cases), 4)
        for case in field_cases:
            self.assertEqual(case["simulated_verdicts"]["origin_estimate_revision"], "SUPPORTED")
            self.assertNotIn("origin_estimate_revision", case["supported_claims_lost"])
        self.assertIn("origin_estimate_revision", result["scenarios"][0]["supported_claims_lost"])

    def test_method_only_change_is_not_scientific_evidence_to_ablate(self):
        result = inspect_fixture({"magnitude": "5.2", "magnitude-type": "mb"},
                                 {"magnitude": "5.2", "magnitude-type": "mww"})
        self.assertEqual(result["original_verdicts"]["origin_estimate_revision"], "NOT_OBSERVED")
        self.assertEqual(result["scenarios_tested"], 1)
        self.assertNotIn("origin_estimate_revision", result["supported_claims_sensitive"])

    def test_first_version_and_deleted_successor_cannot_invent_measured_history(self):
        raw, _ = origin_pair({"depth": "1.0"}, {"depth": "2.0"}, later_status="DELETE")
        url = official_query("us6000ue3p")
        chain = parse_comcat_archive(raw, url, "2026-11-29T22:00:00Z")["chains"][0]
        args = (raw, url, "2026-11-29T22:00:00Z", "official-curated", "us",
                "origin", "us6000ue3p")
        first = inspect_critical_evidence(*args, chain["versions"][0]["update_millis"])
        self.assertEqual(first["scenarios_tested"], 0)
        self.assertEqual(first["original_verdicts"]["origin_estimate_revision"], "INSUFFICIENT_EVIDENCE")
        later = inspect_critical_evidence(*args, chain["versions"][1]["update_millis"])
        self.assertEqual(later["scenarios_tested"], 1)
        self.assertEqual(later["original_verdicts"]["origin_estimate_revision"], "INSUFFICIENT_EVIDENCE")
        self.assertNotIn("origin_estimate_revision", later["supported_claims_sensitive"])

    def test_real_archived_source_is_immutable_and_reproducible(self):
        event_id = "us6000ue3p"
        original = _pinned_bytes(event_id)
        url = official_query(event_id)
        clock = CAPTURE_CLOCKS[event_id]
        digest = hashlib.sha256(original).hexdigest()
        report = parse_comcat_archive(original, url, clock, "official-curated")
        chain = next(row for row in report["chains"] if row["type"] == "origin" and
                     row["source"] == "us" and row["code"] == event_id)
        parameters = (original, url, clock, "official-curated", "us", "origin",
                      event_id, chain["versions"][-1]["update_millis"])
        first = inspect_critical_evidence(*parameters)
        self.assertEqual(first, inspect_critical_evidence(*parameters))
        self.assertEqual(first["original_source_sha256"], digest)
        self.assertEqual(hashlib.sha256(original).hexdigest(), digest)
        self.assertFalse("simulated_source" in first)
        self.assertEqual(first["selection"]["event_id"], event_id)

    def test_curated_api_and_bad_selection(self):
        with TestClient(app) as client:
            query = {"source": "us", "product_type": "origin", "code": "us6000ue3p",
                     "update_millis": 1795886066040, "view": "curated"}
            response = client.get("/api/passport/criticality/us6000ue3p", params=query)
            self.assertEqual(response.status_code, 200, response.text[:200])
            self.assertEqual(response.json()["schema"], SCHEMA)
            self.assertTrue(response.json()["synthetic_only"])
            self.assertEqual(client.get("/api/passport/criticality/us6000ue3p",
                                        params={**query, "view": "invalid"}).status_code, 422)
            self.assertEqual(client.get("/api/passport/criticality/us6000ue3p",
                                        params={**query, "code": "wrong"}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
