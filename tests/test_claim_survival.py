"""Real-source and adversarial regression for fixed-baseline assertion replay."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import unittest

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.claim_survival import replay_origin_assertions
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.science import EvidenceError


EVENT = "us6000ue3p"
RAW = (Path(__file__).resolve().parents[1] / "data" /
       f"comcat_{EVENT}_superseded_2026-11-29.geojson").read_bytes()


def source_report():
    return parse_comcat_archive(RAW, official_query(EVENT),
                                "2026-11-29T20:00:00Z", "official-curated")


def origin_chain(report):
    return next(chain for chain in report["chains"] if chain["type"] == "origin"
                and chain["source"] == "us" and len(chain["versions"]) > 1)


def replay(report):
    chain = origin_chain(report)
    return replay_origin_assertions(report, source=chain["source"],
                                    product_type=chain["type"], code=chain["code"])


class ClaimSurvivalTests(unittest.TestCase):
    def test_actual_source_depth_and_coordinates_are_reported_differences_only(self):
        result = replay(source_report())
        self.assertEqual(result["source_sha256"], source_report()["raw_sha256"])
        self.assertEqual(len(result["versions"]), 2)
        first, latest = result["versions"]
        self.assertEqual(first["field_assertions"][1]["current_reported"], "188.422")
        checks = {row["field"]: row for row in latest["field_assertions"]}
        self.assertEqual(checks["depth"]["current_reported"], "191")
        self.assertEqual(checks["depth"]["status"], "REPORTED_VALUE_DIFFERS")
        self.assertEqual(checks["latitude"]["status"], "REPORTED_VALUE_DIFFERS")
        self.assertEqual(checks["longitude"]["status"], "REPORTED_VALUE_DIFFERS")
        self.assertEqual(checks["magnitude"]["status"], "AGREES_WITH_BASELINE")
        self.assertEqual(result["latest_status_counts"]["REPORTED_VALUE_DIFFERS"], 3)
        self.assertFalse(result["scientific_significance_test_performed"])
        self.assertFalse(result["upstream_signature_verified"])
        self.assertFalse(result["complete_previous_event_snapshots"])

    def test_method_change_cannot_be_displayed_as_comparable_magnitude(self):
        report = deepcopy(source_report())
        versions = origin_chain(report)["versions"]
        versions[1]["reported_method_fields"]["magnitude-type"] = "mb"
        checks = {row["field"]: row for row in replay(report)["versions"][-1]["field_assertions"]}
        self.assertEqual(checks["magnitude"]["status"], "INCOMPARABLE_METHOD")

    def test_missing_deleted_and_same_numeric_value_are_distinguished(self):
        report = deepcopy(source_report())
        versions = origin_chain(report)["versions"]
        versions[1]["reported_properties"]["depth"] = "188.4220"
        checks = {row["field"]: row for row in replay(report)["versions"][-1]["field_assertions"]}
        self.assertEqual(checks["depth"]["status"], "AGREES_WITH_BASELINE")
        del versions[1]["reported_properties"]["depth"]
        checks = {row["field"]: row for row in replay(report)["versions"][-1]["field_assertions"]}
        self.assertEqual(checks["depth"]["status"], "INSUFFICIENT_EVIDENCE")
        versions[1]["status"] = "DELETE"
        checks = replay(report)["versions"][-1]["field_assertions"]
        self.assertTrue(all(item["status"] == "WITHDRAWN_PRODUCT" for item in checks))

    def test_other_product_types_not_recast_as_origin(self):
        report = source_report()
        chain = next(chain for chain in report["chains"] if chain["type"] == "shakemap")
        result = replay_origin_assertions(report, source=chain["source"],
                                          product_type=chain["type"], code=chain["code"])
        self.assertFalse(result["applicable"])
        self.assertEqual(result["versions"], [])

    def test_unlisted_identity_refused(self):
        with self.assertRaises(EvidenceError):
            replay_origin_assertions(source_report(), source="us", product_type="origin", code="made-up")

    def test_api_same_curated_bytes_and_bounded_input(self):
        chain = origin_chain(source_report())
        with TestClient(app) as client:
            url = f"/api/comcat/replay/{EVENT}"
            params = {"source": chain["source"], "product_type": chain["type"],
                      "code": chain["code"], "view": "curated"}
            result = client.get(url, params=params)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.json()["latest_status_counts"]["REPORTED_VALUE_DIFFERS"], 3)
            self.assertEqual(client.get(url, params={**params, "code": "fake"}).status_code, 422)
            self.assertEqual(client.get(url, params={**params, "view": "wrong"}).status_code, 422)


if __name__ == "__main__":
    unittest.main()
