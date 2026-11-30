"""Actual archived source regression and adversarial ComCat product fixtures."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.comcat_revisions import (MAX_COMCAT_BYTES, official_query,
                                     parse_comcat_archive)
from rivraq.comcat_store import (index_comcat, load_latest_comcat, store_comcat)
from rivraq.science import EvidenceError


DATA = Path(__file__).resolve().parents[1] / "data"
REAL_CASES = {
    "us6000ue3p": ("766eee06965a9280067ab64029037ad94747f16a106ed40712b1196cdfe402e5", 8, 19),
    "us6000ucvm": ("6657165fc27286c45f49b22154c43bcd0e687e8ab39c38591b780e73b64a43ab", 4, 12),
    "us6000ud6h": ("2aa455513c3c9556fe2bae36e39dbac12b4c1b15743ae27244e954f28a972aea", 3, 7),
}


def real_bytes(event_id: str) -> bytes:
    return (DATA / f"comcat_{event_id}_superseded_2026-11-29.geojson").read_bytes()


class ComCatRevisionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.private = tempfile.TemporaryDirectory()
        self.addCleanup(self.private.cleanup)
        update = patch.dict(os.environ, {"RIVRAQ_DATA_DIR": self.private.name})
        update.start()
        self.addCleanup(update.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_three_actually_saved_earthquake_products_have_pinned_real_byte_digests(self):
        for eid, (expected_hash, chains, older) in REAL_CASES.items():
            with self.subTest(event=eid):
                source = real_bytes(eid)
                self.assertEqual(hashlib.sha256(source).hexdigest(), expected_hash)
                result = parse_comcat_archive(source, official_query(eid), "2026-11-29T22:00:00Z", "official-curated")
                self.assertEqual(result["genuine_version_chains"], chains)
                self.assertEqual(result["superseded_product_versions"], older)
                self.assertTrue(result["claim_gates"]["previous_product_versions_present"])
                self.assertFalse(result["claim_gates"]["old_whole_event_snapshots_reconstructed"])
                self.assertEqual(result["raw_sha256"], expected_hash)

    def test_real_origin_product_has_two_version_clocks_and_reported_field_changes(self):
        eid = "us6000ue3p"
        data = parse_comcat_archive(real_bytes(eid), official_query(eid), "2026-11-29T22:00:00Z")
        origin = next(chain for chain in data["chains"] if chain["type"] == "origin" and chain["source"] == "us")
        self.assertEqual(len(origin["versions"]), 2)
        self.assertEqual(origin["versions"][0]["reported_properties"]["depth"], "188.422")
        self.assertEqual(origin["versions"][1]["reported_properties"]["depth"], "191")
        fields = {change["field"] for change in origin["adjacent_transitions"][0]["reported_property_changes"]}
        self.assertTrue({"latitude", "longitude", "depth", "evaluation-status"}.issubset(fields))
        self.assertFalse(origin["adjacent_transitions"][0]["content_bytes_compared"])
        geometry = origin["adjacent_transitions"][0]["reported_origin_separation"]
        self.assertIsNotNone(geometry)
        self.assertAlmostEqual(geometry["reported_surface_separation_km"],5.89,delta=.06)
        self.assertIn(geometry["distance_model"],("WGS84 Karney inverse","spherical Haversine fallback"))
        self.assertFalse(geometry["uncertainty_model_available"])
        self.assertIn("not physical movement",geometry["interpretation"])

    def test_non_origin_and_invalid_origin_fields_cannot_manufacture_a_geodesic(self):
        eid="us6000ue3p"
        original=json.loads(real_bytes(eid))
        products=original["properties"]["products"]
        origin_versions=products["origin"]
        altered=[dict(item,properties={**item.get("properties",{}),"latitude":"unknown"}) for item in origin_versions if item.get("source")=="us"]
        original["properties"]["products"]={"origin":altered}
        report=parse_comcat_archive(json.dumps(original).encode(),official_query(eid),"2026-11-29T22:00:00Z")
        chain=next(c for c in report["chains"] if c["type"]=="origin")
        self.assertIsNone(chain["adjacent_transitions"][0]["reported_origin_separation"])

    def test_product_type_or_source_change_cannot_create_fake_historical_version(self):
        original = json.loads(real_bytes("us6000ue3p"))
        product = original["properties"]["products"]["origin"][0]
        original["properties"]["products"] = {"origin": [product], "shakemap": [dict(product)]}
        raw = json.dumps(original).encode()
        result = parse_comcat_archive(raw, official_query("us6000ue3p"), "2026-11-29T22:00:00Z")
        self.assertEqual(result["genuine_version_chains"], 0)
        self.assertEqual(result["distinct_product_chains"], 2)

    def test_duplicate_same_product_version_is_deduplicated(self):
        doc = json.loads(real_bytes("us6000ue3p"))
        one = doc["properties"]["products"]["origin"][0]
        doc["properties"]["products"] = {"origin": [one, one]}
        report = parse_comcat_archive(json.dumps(doc).encode(),official_query("us6000ue3p"),"2026-11-29T22:00:00Z")
        self.assertEqual(report["distinct_product_versions"], 1)
        self.assertEqual(report["duplicate_version_objects"], 1)

    def test_bounded_invalid_mismatched_and_nonfinite_inputs_are_rejected(self):
        raw = real_bytes("us6000ue3p")
        with self.assertRaises(EvidenceError):
            parse_comcat_archive(raw,official_query("us6000ucvm"),"2026-11-29T22:00:00Z")
        with self.assertRaises(EvidenceError):
            parse_comcat_archive(b"{}",official_query("us6000ue3p"),"2026-11-29T22:00:00Z")
        with self.assertRaises(EvidenceError):
            parse_comcat_archive(b"x" * (MAX_COMCAT_BYTES+1),official_query("us6000ue3p"),"2026-11-29T22:00:00Z")
        with self.assertRaises(EvidenceError):
            official_query("https://another.example/evade")

    def test_saved_real_raw_bytes_replay_with_no_duplicate_rows(self):
        eid="us6000ucvm"; raw=real_bytes(eid); url=official_query(eid)
        first,new=store_comcat(raw,url,"2026-11-29T22:00:00Z",{"Date":"Sat, 29 Nov 2026 22:00:00 GMT"})
        self.assertTrue(new)
        again,new2=store_comcat(raw,url,"2026-11-29T22:03:00Z")
        self.assertFalse(new2)
        self.assertEqual(again["durable_history"]["unique_source_responses_saved"],1)
        self.assertEqual(load_latest_comcat(eid)[0],raw)
        self.assertEqual(index_comcat()[0]["event_id"],eid)

    def test_offline_demo_dataset_and_original_raw_download(self):
        cases=self.client.get("/api/comcat/cases")
        self.assertEqual(cases.status_code,200)
        self.assertEqual(len(cases.json()["curated_cases"]),3)
        eid="us6000ue3p"
        result=self.client.get(f"/api/comcat/case/{eid}")
        self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()["genuine_version_chains"],8)
        fetched=self.client.get(f"/api/comcat/raw/{eid}")
        self.assertEqual(fetched.status_code,200)
        self.assertEqual(fetched.content,real_bytes(eid))
        self.assertEqual(self.client.get("/api/comcat/case/us99999999").status_code,404)

    def test_pinned_curated_and_user_retained_bytes_never_cross_the_same_proof_view(self):
        eid="us6000ue3p"
        changed=json.loads(real_bytes(eid))
        changed["properties"]["place"]="TEST-ONLY changed response place"
        later_raw=json.dumps(changed,ensure_ascii=False).encode()
        store_comcat(later_raw,official_query(eid),"2026-11-29T23:05:00Z")
        pinned=self.client.get(f"/api/comcat/case/{eid}?view=curated").json()
        latest=self.client.get(f"/api/comcat/case/{eid}").json()
        self.assertEqual(pinned["raw_sha256"],REAL_CASES[eid][0])
        self.assertNotEqual(pinned["raw_sha256"],latest["raw_sha256"])
        self.assertEqual(latest["place"],"TEST-ONLY changed response place")
        self.assertEqual(self.client.get(f"/api/comcat/raw/{eid}?view=curated").content,real_bytes(eid))
        self.assertEqual(self.client.get(f"/api/comcat/raw/{eid}").content,later_raw)

    @patch("rivraq.app._open_official")
    def test_live_official_response_is_captured_exactly_without_fake_fallback(self, mock_open):
        eid="us6000ue3p"
        class Response:
            headers={"Date":"Sat, 29 Nov 2026 22:00:00 GMT","Content-Type":"application/json"}
            status=200
            def geturl(self):return official_query(eid)
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self,_limit):return real_bytes(eid)
        mock_open.return_value=Response()
        result=self.client.post("/api/comcat/fetch",json={"event_id":eid})
        self.assertEqual(result.status_code,200)
        self.assertTrue(result.json()["new_raw_response"])
        self.assertEqual(result.json()["report"]["raw_sha256"],REAL_CASES[eid][0])
        self.assertEqual(self.client.get(f"/api/comcat/raw/{eid}").content,real_bytes(eid))
        again=self.client.post("/api/comcat/fetch",json={"event_id":eid})
        self.assertFalse(again.json()["new_raw_response"])
        self.assertEqual(again.json()["report"]["durable_history"]["unique_source_responses_saved"],1)
        self.assertIn("includesuperseded=true",mock_open.call_args.args[0].full_url)
        self.assertEqual(self.client.get(f"/api/comcat/case/{eid}?view=curated").json()["provenance"],
                         "official-curated", "pinned bundle must stay independently inspectable")
        self.assertEqual(self.client.get(f"/api/comcat/raw/{eid}?view=curated").content,real_bytes(eid))
        self.assertEqual(len(self.client.get("/api/comcat/cases").json()["locally_captured_events"]),1)
        self.assertEqual(self.client.get(f"/api/comcat/case/{eid}?view=invalid").status_code,422)

    @patch("rivraq.app._open_official",side_effect=URLError("offline"))
    def test_failed_live_fetch_never_silently_substitutes_curated_source(self,_mock):
        result=self.client.post("/api/comcat/fetch",json={"event_id":"us6000ue3p"})
        self.assertEqual(result.status_code,503)
        self.assertFalse(index_comcat())

    @patch("rivraq.app._open_official")
    def test_comcat_invalid_effective_url_and_status_never_stored(self, mock_open):
        eid = "us6000ue3p"
        reply = mock_open.return_value.__enter__.return_value
        reply.read.return_value = real_bytes(eid)
        for status, actual in ((200, "https://different.invalid/a"), (206, official_query(eid))):
            with self.subTest(status=status):
                reply.status = status
                reply.geturl.return_value = actual
                reply.read.reset_mock()
                result = self.client.post("/api/comcat/fetch", json={"event_id": eid})
                self.assertEqual(result.status_code, 502)
                reply.read.assert_not_called()
                self.assertFalse(index_comcat())

    def test_fetch_validates_event_id_before_network(self):
        result=self.client.post("/api/comcat/fetch",json={"event_id":"//example.org"})
        self.assertEqual(result.status_code,422)
