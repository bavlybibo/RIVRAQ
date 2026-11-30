"""Stage 2 frozen-reference validity, V1 compatibility, V2 metadata and API."""

from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from fastapi.testclient import TestClient

from rivraq.app import app
from rivraq.claim_passport import (BUNDLE_SCHEMA, LEGACY_BUNDLE_SCHEMA, LEGACY_SCHEMA,
                                   SCHEMA, make_passport, make_signed_bundle, verify_signed_bundle)
from rivraq.comcat_revisions import official_query
from rivraq.comcat_store import store_comcat
from rivraq.evidence_corpus import DATA, corpus_inventory, evaluate_reference, _reference_expected
from rivraq.science import EvidenceError


RAW = (DATA / "comcat_us6000ue3p_superseded_2026-11-29.geojson").read_bytes()
BASE = json.loads((DATA / "claim_reference_v2.json").read_text(encoding="utf-8"))
CASE = BASE["cases"][1]


def passport(version=2, headers=None):
    return make_passport(RAW, official_query(CASE["event_id"]),
                         "2026-11-29T19:28:42Z", "official-curated",
                         CASE["source"], CASE["type"], CASE["code"], CASE["update_millis"],
                         version=version, capture_headers=headers)


class EvidenceV2Tests(unittest.TestCase):
    def test_inventory_never_conflates_source_responses_with_product_versions(self):
        inventory = corpus_inventory()
        self.assertEqual(inventory["pinned_source_responses"], 5)
        self.assertEqual(inventory["units"], {
            "product_versions": 71, "product_chains": 33, "revision_chains": 15,
            "earlier_included_product_versions": 38, "summary_features": 86})
        self.assertFalse(any(x["http_headers_preserved"] for x in inventory["sources"]))

    def test_frozen_reference_agreement_and_actual_denominators(self):
        result = evaluate_reference()
        self.assertEqual(result["cases"], 16)
        self.assertEqual(result["distinct_source_responses"], 3)
        self.assertEqual(result["claim_judgments"], 128)
        self.assertEqual(result["mismatched_verdicts"], 0)
        self.assertEqual(result["supported_reference_count"], 37)
        self.assertIn("NOT external", result["evaluation_scope"])

    def test_reference_annotations_are_source_bound_and_separately_checked(self):
        c = dict(CASE)
        c["pointer"] = "/properties/products/origin/2"
        with self.assertRaisesRegex(EvidenceError, "identity or update"):
            _reference_expected(c, json.loads(RAW), BASE["claim_order"], BASE["label_codes"])
        c = dict(CASE)
        c["labels"] = "SIIIWWWW"
        with self.assertRaisesRegex(EvidenceError, "disagrees with raw JSON"):
            _reference_expected(c, json.loads(RAW), BASE["claim_order"], BASE["label_codes"])

    def test_v2_metadata_has_explicit_unrecorded_fields_and_source_hash(self):
        record = passport()
        self.assertEqual(record["schema"], SCHEMA)
        meta = record["capture_metadata"]
        self.assertEqual(meta["source_response_sha256"], hashlib.sha256(RAW).hexdigest())
        self.assertIsNone(meta["http_status_recorded"])
        self.assertEqual(meta["http_response_headers_recorded"], {})
        self.assertFalse(meta["headers_preserved_at_acquisition"])
        self.assertFalse(meta["upstream_signature_verified"])
        self.assertTrue(all("next_action" in c["evidence_gap"] for c in record["claims"]))

    def test_graph_edges_are_dependency_links_not_causes(self):
        record = passport()
        graph = record["evidence_impact_graph"]
        self.assertIn("not causal", graph["interpretation"])
        self.assertEqual(len(graph["nodes"]), 17)
        self.assertIn({"from": "covariance", "to": "claim:statistically_significant_relocation",
                       "relation": "required_or_scope_evidence"}, graph["edges"])
        self.assertFalse(next(n for n in graph["nodes"] if n["id"] == "covariance")["available"])

    def test_v1_signed_bundle_remains_offline_verifiable(self):
        previous = passport(version=1)
        self.assertEqual(previous["schema"], LEGACY_SCHEMA)
        bundle = make_signed_bundle(RAW, previous)
        with zipfile.ZipFile(io.BytesIO(bundle)) as saved:
            self.assertEqual(json.loads(saved.read("manifest.json"))["schema"], LEGACY_BUNDLE_SCHEMA)
        self.assertEqual(verify_signed_bundle(bundle)["claim_recomputation"], "PASS")

    def test_v2_bundle_with_capture_headers_and_verification(self):
        new = passport(headers={"Content-Type": "application/geo+json", "ETag": "abc",
                                "HTTP-Status": "200", "Retrieval-Method": "GET"})
        self.assertTrue(new["capture_metadata"]["headers_preserved_at_acquisition"])
        self.assertEqual(new["capture_metadata"]["http_status_recorded"], 200)
        self.assertEqual(new["capture_metadata"]["retrieval_method_recorded"], "GET")
        bundle = make_signed_bundle(RAW, new)
        with zipfile.ZipFile(io.BytesIO(bundle)) as saved:
            self.assertEqual(json.loads(saved.read("manifest.json"))["schema"], BUNDLE_SCHEMA)
        self.assertEqual(verify_signed_bundle(bundle)["claims_checked"], 8)

    def test_api_corpus_benchmark_and_v2_passport(self):
        with tempfile.TemporaryDirectory() as location, patch.dict("os.environ", {"RIVRAQ_DATA_DIR": location}):
            with TestClient(app) as client:
                sources = client.get("/api/research/corpus")
                benchmark = client.get("/api/research/claim-reference")
                self.assertEqual(sources.status_code, 200)
                self.assertEqual(benchmark.status_code, 200)
                self.assertEqual(benchmark.json()["mismatched_verdicts"], 0)
                result = client.get(f"/api/passport/{CASE['event_id']}", params={
                    "source": CASE["source"], "product_type": CASE["type"],
                    "code": CASE["code"], "update_millis": CASE["update_millis"],
                    "view": "curated"})
                self.assertEqual(result.status_code, 200)
                self.assertEqual(result.json()["schema"], SCHEMA)
                self.assertEqual(len(result.json()["evidence_impact_graph"]["edges"]), 12)

    def test_local_capture_http_metadata_survives_storage_to_passport(self):
        with tempfile.TemporaryDirectory() as location, patch.dict("os.environ", {"RIVRAQ_DATA_DIR": location}):
            store_comcat(RAW, official_query(CASE["event_id"]), "2026-11-29T22:00:00Z",
                         {"HTTP-Status": "200", "Retrieval-Method": "GET",
                          "ETag": "observed-local-test", "Content-Type": "application/geo+json"})
            with TestClient(app) as client:
                result = client.get(f"/api/passport/{CASE['event_id']}", params={
                    "source": CASE["source"], "product_type": CASE["type"],
                    "code": CASE["code"], "update_millis": CASE["update_millis"]})
                self.assertEqual(result.status_code, 200)
                meta = result.json()["capture_metadata"]
                self.assertEqual(meta["http_status_recorded"], 200)
                self.assertEqual(meta["retrieval_method_recorded"], "GET")
                self.assertEqual(meta["http_response_headers_recorded"]["ETag"], "observed-local-test")


if __name__ == "__main__":
    unittest.main()
