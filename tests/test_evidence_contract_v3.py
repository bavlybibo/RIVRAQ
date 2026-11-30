"""Adversarial epistemic boundaries and signed V3 compatibility checks."""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.claim_passport import (SCHEMA, SCHEMA_V3, make_passport,
                                   make_signed_bundle, verify_signed_bundle)
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.science import EvidenceError


ORIGINAL = (Path(__file__).resolve().parents[1] / "data" /
            "comcat_us6000ue3p_superseded_2026-11-29.geojson").read_bytes()
EVENT_ID = "us6000ue3p"
URL = official_query(EVENT_ID)


def origin_pair(earlier_properties, later_properties, *, later_status="UPDATE"):
    source = json.loads(ORIGINAL)
    items = [x for x in source["properties"]["products"]["origin"] if x["source"] == "us"]
    assert len(items) == 2
    items.sort(key=lambda item: item["updateTime"])
    items[0]["properties"] = earlier_properties
    items[1]["properties"] = later_properties
    items[1]["status"] = later_status
    source["properties"]["products"] = {"origin": items}
    return json.dumps(source, ensure_ascii=False, separators=(",", ":")).encode(), items


def selected_passport(raw, item, version=3):
    return make_passport(raw, URL, "2026-11-29T22:00:00Z", "official-curated",
                         item["source"], "origin", item["code"], item["updateTime"], version=version)


class ScientificContractV3Tests(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        env = patch.dict(os.environ, {"RIVRAQ_DATA_DIR": private.name})
        env.start()
        self.addCleanup(env.stop)

    def test_conflicting_objects_at_identical_version_identity_cannot_be_silently_dropped(self):
        source = json.loads(ORIGINAL)
        item = source["properties"]["products"]["origin"][0]
        alternate = json.loads(json.dumps(item))
        alternate["properties"] = {"magnitude": "999"}
        source["properties"]["products"] = {"origin": [item, alternate]}
        with self.assertRaisesRegex(EvidenceError, "Conflicting ComCat objects"):
            parse_comcat_archive(json.dumps(source).encode(), URL, "2026-11-29T22:00:00Z")

    def test_missing_null_and_zero_are_distinct_observation_states(self):
        raw, items = origin_pair({}, {"latitude": None, "depth": 0})
        chain = parse_comcat_archive(raw, URL, "2026-11-29T22:00:00Z")["chains"][0]
        before, after = chain["versions"]
        self.assertEqual(before["reported_field_states"]["latitude"], "ABSENT")
        self.assertEqual(after["reported_field_states"]["latitude"], "NULL")
        self.assertEqual(after["reported_field_states"]["depth"], "PRESENT")
        transition = chain["adjacent_transitions"][0]
        self.assertFalse(transition["reported_measured_value_changes"])
        self.assertEqual({x["field"] for x in transition["reported_field_availability_changes"]},
                         {"latitude", "depth"})
        self.assertIsNone(transition["reported_origin_separation"])
        passport = selected_passport(raw, items[1])
        self.assertFalse(passport["scientific_contract_v3"]["origin_estimate_value_changed"])

    def test_newly_available_coordinate_is_not_supported_as_changed_estimate(self):
        raw, items = origin_pair({"longitude": None}, {"longitude": "127.4"})
        v2 = selected_passport(raw, items[1], version=2)
        v3 = selected_passport(raw, items[1], version=3)
        v2_origin = next(x for x in v2["claims"] if x["id"] == "origin_estimate_revision")
        v3_origin = next(x for x in v3["claims"] if x["id"] == "origin_estimate_revision")
        self.assertEqual(v2_origin["verdict"], "SUPPORTED")
        self.assertEqual(v3_origin["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertTrue(v3_origin["evidence_gap"]["is_unverified_or_missing"])
        self.assertEqual(v3["schema"], SCHEMA_V3)
        self.assertEqual(v2["schema"], SCHEMA)

    def test_true_comparable_origin_revision_can_be_observed_without_significance(self):
        raw, items = origin_pair({"latitude": "26.1"}, {"latitude": "26.2"})
        report = parse_comcat_archive(raw, URL, "2026-11-29T22:00:00Z")
        self.assertEqual(report["chains"][0]["adjacent_transitions"][0]
                         ["reported_measured_value_changes"][0]["field"], "latitude")
        passport = selected_passport(raw, items[1])
        claims = {claim["id"]: claim["verdict"] for claim in passport["claims"]}
        self.assertEqual(claims["origin_estimate_revision"], "SUPPORTED")
        self.assertEqual(claims["statistically_significant_relocation"], "WITHHELD")
        self.assertEqual(len(passport["observed_product_lineage_graph"]["edges"]), 1)
        self.assertIn("No observed cross-product dependency",
                      passport["observed_product_lineage_graph"]["limitations"])

    def test_deleted_origin_version_has_no_measured_relocation(self):
        raw, items = origin_pair({"latitude": "26.1", "longitude": "127.3"},
                                 {"latitude": "26.2", "longitude": "127.4"},
                                 later_status="DELETE")
        transition = parse_comcat_archive(raw, URL, "2026-11-29T22:00:00Z")["chains"][0]["adjacent_transitions"][0]
        self.assertTrue(transition["status_transition"]["deleted_version_involved"])
        self.assertIsNone(transition["reported_origin_separation"])
        self.assertFalse(transition["reported_measured_value_changes"])
        passport = selected_passport(raw, items[1])
        self.assertFalse(passport["scientific_contract_v3"]["origin_estimate_value_changed"])

    def test_v3_cryptographic_roundtrip_and_existing_v1_v2_compatibility(self):
        raw, items = origin_pair({"latitude": "26.1"}, {"latitude": "26.2"})
        for version in (1, 2, 3):
            with self.subTest(version=version):
                passport = selected_passport(raw, items[1], version=version)
                bundle = make_signed_bundle(raw, passport)
                result = verify_signed_bundle(bundle)
                self.assertEqual(result["integrity"], "PASS")
                self.assertEqual(result["claim_recomputation"], "PASS")
                with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
                    self.assertEqual(json.loads(archive.read("passport.json"))["schema"], passport["schema"])

    def test_api_exposes_v3_opt_in_without_breaking_v2_default(self):
        from rivraq.comcat_revisions import parse_comcat_archive
        chain = next(c for c in parse_comcat_archive(ORIGINAL, URL, "2026-11-29T22:00:00Z")["chains"]
                     if c["type"] == "origin" and c["source"] == "us")
        selection = {"view": "curated", "source": chain["source"], "product_type": chain["type"],
                     "code": chain["code"], "update_millis": chain["versions"][-1]["update_millis"]}
        with TestClient(app) as client:
            v2 = client.get(f"/api/passport/{EVENT_ID}", params=selection)
            v3 = client.get(f"/api/passport/{EVENT_ID}", params={**selection, "passport_version": 3})
            self.assertEqual(v2.status_code, 200)
            self.assertEqual(v3.status_code, 200)
            self.assertEqual(v2.json()["schema"], SCHEMA)
            self.assertEqual(v3.json()["schema"], SCHEMA_V3)
            signed = client.get(f"/api/passport/bundle/{EVENT_ID}",
                                params={**selection, "passport_version": 3})
            self.assertEqual(signed.status_code, 200)
            self.assertEqual(client.post("/api/passport/verify", content=signed.content).status_code, 200)
            self.assertEqual(client.get(f"/api/passport/{EVENT_ID}",
                                        params={**selection, "passport_version": 99}).status_code, 422)
