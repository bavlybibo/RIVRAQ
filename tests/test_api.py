from __future__ import annotations

import json
import hashlib
import os
import tempfile
import unittest
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.error import URLError

from fastapi.testclient import TestClient

from rivraq.app import app, LIVE, LOCK, CURATED
from rivraq.science import make_fixture


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, {"RIVRAQ_DATA_DIR": self.tmp.name})
        env.start()
        self.addCleanup(env.stop)
        with LOCK:
            LIVE.clear()
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_home_and_assets(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Truth needs", page.text)
        self.assertIn("a trail.", page.text)
        self.assertIn("Natural Earth", page.text)
        self.assertIn("no terrain or hazard", page.text)
        self.assertEqual(self.client.get("/static/dashboard.css").status_code, 200)
        self.assertEqual(self.client.get("/static/vision.css").status_code, 200)
        self.assertEqual(self.client.get("/static/dashboard.js").status_code, 200)
        self.assertEqual(self.client.get("/static/atlas.js").status_code, 200)
        self.assertEqual(self.client.get("/static/atlas.css").status_code, 200)
        self.assertEqual(self.client.get("/static/art_direction.css").status_code, 200)
        self.assertEqual(self.client.get("/static/catalog.js").status_code, 200)
        self.assertEqual(self.client.get("/static/vendor/leaflet/leaflet.js").status_code, 200)
        self.assertEqual(self.client.get("/static/vendor/leaflet/leaflet.css").status_code, 200)
        self.assertEqual(self.client.get("/static/data/land.geojson").status_code, 200)
        self.assertIn("Data quality", page.text)

    def test_real_source_is_the_default_selected_evidence_path(self):
        page = self.client.get("/").text
        self.assertIn('id="mode-saved"', page)
        self.assertIn('id="mode-demo"', page)
        self.assertIn('id="claim-gates"', page)
        self.assertIn('id="hero-land"', page)
        self.assertIn('id="copy-reference"', page)
        self.assertIn('id="product-records"', page)
        script = self.client.get("/static/dashboard.js").text
        self.assertIn('loadMode("saved")', script)
        self.assertIn("/static/data/land.geojson", script)
        self.assertIn("captureReference(report)", script)

    def test_official_week_feed_data_quality_audit(self):
        result = self.client.get("/api/research/quality")
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["events"], 86)
        self.assertEqual(result.json()["missing_percent_by_property"]["horizontalError"], 100.0)

    def test_catalog_is_source_scoped_and_not_a_fake_revision_archive(self):
        result = self.client.get("/api/research/catalog")
        self.assertEqual(result.status_code, 200)
        data = result.json()
        self.assertEqual(data["mapped_rows"], 86)
        self.assertEqual(data["source_rows"], 86)
        self.assertEqual(len(data["events"]), 86)
        self.assertTrue(all("source_url" in row and "id" in row for row in data["events"]))
        self.assertNotIn("revision_count", data)
        self.assertTrue(all("previous_magnitude" not in row for row in data["events"]))
        self.assertEqual(data["raw_sha256"], self.client.get("/api/research/quality").json()["raw_sha256"])

    def test_demo_metadata_never_claims_official_data(self):
        result = self.client.get("/api/demo").json()
        self.assertTrue(result["synthetic"])
        self.assertEqual(len(result["snapshots"]), 2)
        self.assertEqual(result["snapshots"][0]["provenance"], "synthetic")

    def test_saved_real_usgs_source_is_exact_raw_and_not_a_fake_revision(self):
        result = self.client.get("/api/official-curated")
        self.assertEqual(result.status_code, 200)
        report = result.json()
        self.assertFalse(report["synthetic"])
        self.assertEqual(len(report["snapshots"]), 1)
        self.assertIsNone(report["comparison"])
        self.assertFalse(report["claim_admissibility"]["real_source_revision_observed"]["admissible"])
        self.assertFalse(report["claim_admissibility"]["statistically_significant_relocation"]["admissible"])
        source = report["snapshots"][0]
        self.assertEqual(source["id"], "us6000ue97")
        self.assertEqual(source["provenance"], "official-curated")
        self.assertIn("earthquake.usgs.gov", source["source_url"])
        self.assertEqual(source["raw_sha256"], hashlib.sha256(CURATED[0].raw).hexdigest())
        self.assertIsNone(source["horizontal_error_km"])
        self.assertIn("uncertainty", " ".join(source["warnings"]))

    def test_real_captured_source_capsule_verifies_offline(self):
        issued = self.client.get("/api/capsule/curated")
        self.assertEqual(issued.status_code, 200)
        verified = self.client.post("/api/verify", content=issued.content)
        self.assertEqual(verified.status_code, 200)
        data = verified.json()
        self.assertEqual(data["integrity"], "PASS")
        self.assertEqual(data["event_id"], "us6000ue97")
        self.assertEqual(data["source_provenances"], ["official-curated"])
        self.assertEqual(data["upstream_source_signature"], "NOT PROVIDED / NOT VERIFIED")

    def test_signer_public_key_requires_first_export_then_available_separately(self):
        self.assertEqual(self.client.get("/api/signer/public-key").status_code, 404)
        self.assertEqual(self.client.get("/api/capsule/curated").status_code, 200)
        key = self.client.get("/api/signer/public-key")
        self.assertEqual(key.status_code, 200)
        self.assertIn(b"BEGIN PUBLIC KEY", key.content)

    def test_demo_capsule_is_downloadable_and_verifiable(self):
        issued = self.client.get("/api/capsule/demo")
        self.assertEqual(issued.status_code, 200)
        self.assertEqual(issued.headers["content-type"], "application/zip")
        verified = self.client.post("/api/verify", content=issued.content,
                                    headers={"Content-Type": "application/octet-stream"})
        self.assertEqual(verified.status_code, 200)
        self.assertTrue(verified.json()["signer_trusted_by_local_anchor"])
        self.assertEqual(verified.json()["integrity"], "PASS")

    def test_synthetic_tamper_challenge_actually_rejects_changed_source_byte(self):
        result = self.client.get("/api/verification-challenge")
        self.assertEqual(result.status_code, 200)
        data = result.json()
        self.assertIn("synthetic", data["fixture"])
        self.assertEqual(data["original_integrity"], "PASS")
        self.assertIn("Snapshot integrity check failed", data["tampered_integrity"])
        self.assertIn("not source authenticity", data["meaning"])

    def test_corrupted_upload_receives_proper_422(self):
        result = self.client.post("/api/verify", content=b"not a valid package")
        self.assertEqual(result.status_code, 422)

    def test_corrupted_compressed_data_receives_422_not_server_crash(self):
        import io
        import zipfile
        issued = bytearray(self.client.get("/api/capsule/demo").content)
        with zipfile.ZipFile(io.BytesIO(issued)) as archive:
            item = archive.getinfo("snapshots/01.geojson")
            offset = item.header_offset + 30 + len(item.filename.encode()) + len(item.extra) + 3
        issued[offset] ^= 0x20
        result = self.client.post("/api/verify", content=bytes(issued))
        self.assertEqual(result.status_code, 422)

    def test_consistent_10mb_capsule_transport_and_bounded_import(self):
        import secrets
        from rivraq.capsule import build_capsule, verify_capsule
        from rivraq.science import Snapshot
        model = json.loads(make_fixture()[0].raw)
        snapshots = []
        for index in range(5):
            item = json.loads(json.dumps(model))
            item["properties"]["updated"] += index * 1000
            item["properties"]["non_scientific_note"] = secrets.token_hex(440_000)
            snapshots.append(Snapshot(json.dumps(item, separators=(",", ":")).encode(),
                                      "synthetic://size-contract", f"2026-11-29T10:00:0{index}Z", "synthetic"))
        capsule = build_capsule(snapshots)
        self.assertGreater(len(capsule), 2_000_000)
        self.assertEqual(verify_capsule(capsule)["integrity"], "PASS")
        self.assertEqual(self.client.post("/api/verify", content=capsule).status_code, 200)
        too_large = self.client.post("/api/source/import", content=b"x" * 1_000_001)
        self.assertEqual(too_large.status_code, 413)

    def test_missing_live_event_is_not_fabricated(self):
        result = self.client.get("/api/capsule/live/usabcdef")
        self.assertEqual(result.status_code, 404)

    def test_bad_usgs_event_id_rejected_pre_fetch(self):
        result = self.client.post("/api/usgs/fetch", json={"event_id": "https://evil.com/?file=x"})
        self.assertEqual(result.status_code, 422)

    @patch("rivraq.app._open_official", side_effect=URLError("offline"))
    def test_live_source_failure_never_uses_fixture(self, urlopen):
        result = self.client.post("/api/usgs/fetch", json={"event_id": "us12345678"})
        self.assertEqual(result.status_code, 503)
        self.assertIn("no substitute", result.json()["detail"])
        self.assertEqual(LIVE, {})

    @patch("rivraq.app._open_official")
    def test_untrusted_official_http_response_is_never_stored(self, mock_open):
        reply = mock_open.return_value.__enter__.return_value
        document = json.loads(make_fixture()[0].raw)
        document["id"] = "us12345678"
        reply.read.return_value = json.dumps(document).encode()
        expected = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us12345678"
        for status, actual in ((200, "https://redirected.invalid/record"),
                               (302, expected), (201, expected), (None, expected)):
            with self.subTest(status=status, actual=actual):
                reply.status = status
                reply.geturl.return_value = actual
                reply.read.reset_mock()
                result = self.client.post("/api/usgs/fetch", json={"event_id": "us12345678"})
                self.assertEqual(result.status_code, 502)
                reply.read.assert_not_called()
                self.assertEqual(LIVE, {})
                self.assertEqual(self.client.get("/api/captures/us12345678").status_code, 404)

    def test_redirect_handler_fails_closed_before_following_location(self):
        from rivraq.app import _RefuseOfficialRedirects
        from rivraq.science import EvidenceError
        with self.assertRaisesRegex(EvidenceError, "redirected"):
            _RefuseOfficialRedirects().redirect_request(None, None, 302, "found", {},
                                                       "https://redirected.invalid/record")

    @patch("rivraq.app._open_official")
    def test_official_fetch_stores_real_response_bytes_not_manufactured_snapshot(self, urlopen):
        doc = json.loads(make_fixture()[0].raw)
        doc["id"] = "us12345678"
        raw = json.dumps(doc).encode()
        reply = urlopen.return_value.__enter__.return_value
        reply.read.return_value = raw
        reply.status = 200
        reply.geturl.return_value = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us12345678"
        result = self.client.post("/api/usgs/fetch", json={"event_id": "us12345678"})
        self.assertEqual(result.status_code, 200)
        info = result.json()
        self.assertEqual(info["report"]["snapshots"][0]["provenance"], "official-api")
        self.assertEqual(LIVE["us12345678"][0].raw, raw)
        self.assertTrue(info["new_snapshot"])

    @patch("rivraq.app._open_official")
    def test_repeated_identical_capture_does_not_fabricate_new_revision(self, urlopen):
        doc = json.loads(make_fixture()[0].raw)
        doc["id"] = "us87654321"
        reply = urlopen.return_value.__enter__.return_value
        reply.read.return_value = json.dumps(doc).encode()
        reply.status = 200
        reply.geturl.return_value = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us87654321"
        first = self.client.post("/api/usgs/fetch", json={"event_id": "us87654321"}).json()
        second = self.client.post("/api/usgs/fetch", json={"event_id": "us87654321"}).json()
        self.assertTrue(first["new_snapshot"])
        self.assertFalse(second["new_snapshot"])
        self.assertIsNone(second["report"]["comparison"])

    def test_manual_geojson_import_is_not_source_verified(self):
        result = self.client.post("/api/source/import", content=make_fixture()[0].raw,
                                  headers={"Content-Type": "application/json"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()["report"]["snapshots"][0]["provenance"], "user-provided")

    def test_import_invalid_coordinates_returns_422(self):
        doc = json.loads(make_fixture()[0].raw)
        doc["geometry"]["coordinates"][0] = -184
        result = self.client.post("/api/source/import", content=json.dumps(doc).encode())
        self.assertEqual(result.status_code, 422)

    @patch("rivraq.app._open_official")
    def test_saved_live_history_survives_in_process_cache_reset(self, urlopen):
        document = json.loads(make_fixture()[0].raw)
        document["id"] = "us76543210"
        raw = json.dumps(document).encode("utf-8")
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = raw
        response.status = 200
        response.geturl.return_value = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us76543210"
        response.headers.get.side_effect = lambda name: "Thu, 29 Nov 2026 12:00:00 GMT" if name == "Date" else None
        original = self.client.post("/api/usgs/fetch", json={"event_id":"us76543210"}).json()
        self.assertTrue(original["new_snapshot"])
        with LOCK:
            LIVE.clear()  # simulates process memory lost across restart
        recovered = self.client.get("/api/captures/us76543210")
        self.assertEqual(recovered.status_code, 200)
        self.assertEqual(recovered.json()["snapshots"][0]["raw_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertTrue(recovered.json()["durable_history"]["retained_after_restart"])
        index = self.client.get("/api/captures").json()
        self.assertEqual(index["events"][0]["event_id"], "us76543210")
        duplicated = self.client.post("/api/usgs/fetch", json={"event_id":"us76543210"}).json()
        self.assertFalse(duplicated["new_snapshot"])
        self.assertEqual(duplicated["report"]["durable_history"]["stored_unique_captures"], 1)
        self.assertIn("Date", duplicated["report"]["durable_history"]["last_http_headers"])

    @patch("rivraq.app._open_official")
    def test_distinct_ordered_official_captures_can_be_compared_without_inventing_history(self, urlopen):
        first = json.loads(make_fixture()[0].raw)
        first["id"] = "us55554444"
        second = json.loads(json.dumps(first))
        second["properties"]["updated"] += 50_000
        second["properties"]["mag"] = 5.7
        response = urlopen.return_value.__enter__.return_value
        response.read.side_effect = [json.dumps(first).encode(), json.dumps(second).encode()]
        response.status = 200
        response.geturl.return_value = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us55554444"
        first_capture = self.client.post("/api/usgs/fetch", json={"event_id":"us55554444"}).json()
        later_capture = self.client.post("/api/usgs/fetch", json={"event_id":"us55554444"}).json()
        self.assertIsNone(first_capture["report"]["comparison"])
        self.assertTrue(later_capture["report"]["claim_admissibility"]["real_source_revision_observed"]["admissible"])
        self.assertEqual(len(self.client.get("/api/captures/us55554444").json()["snapshots"]), 2)
        self.assertEqual(self.client.get("/api/capsule/live/us55554444").status_code, 200)

    def test_user_import_does_not_cross_contaminate_official_history(self):
        document = json.loads(make_fixture()[0].raw)
        document["id"] = "us44443333"
        imported = self.client.post("/api/source/import", content=json.dumps(document).encode())
        self.assertEqual(imported.status_code, 200)
        self.assertEqual(self.client.get("/api/captures/us44443333").status_code, 404)
        self.assertEqual(self.client.get("/api/captures/us44443333?provenance=user-provided").status_code, 200)
        exported = self.client.get("/api/capsule/imported/us44443333")
        self.assertEqual(exported.status_code, 200)
        self.assertEqual(self.client.post("/api/verify", content=exported.content).status_code, 200)

    def test_prov_o_receipt_retains_source_qualification(self):
        receipt = self.client.get("/api/receipt/curated/us6000ue97")
        self.assertEqual(receipt.status_code, 200)
        self.assertIn("application/ld+json", receipt.headers["content-type"])
        graph = receipt.json()
        self.assertEqual(graph["@context"]["prov"], "http://www.w3.org/ns/prov#")
        self.assertTrue(any(item.get("rivraq:sha256") == hashlib.sha256(CURATED[0].raw).hexdigest()
                            for item in graph["@graph"]))
        self.assertFalse(any(item.get("rivraq:realRevisionAllowed", False) for item in graph["@graph"]))
        self.assertEqual(self.client.get("/api/receipt/demo/us6000ue97").status_code, 404)

    def test_unsafe_event_id_cannot_be_imported_then_exported(self):
        document = json.loads(make_fixture()[0].raw)
        document["id"] = "untrusted/../event"
        result = self.client.post("/api/source/import", content=json.dumps(document).encode())
        self.assertEqual(result.status_code, 422)
        self.assertIn("Event ID", result.json()["detail"])

    def test_ui_has_unique_ids_and_explicit_map_states(self):
        class IdCollector(HTMLParser):
            def __init__(self):
                super().__init__()
                self.values = []

            def handle_starttag(self, tag, attrs):
                self.values.extend(value for key, value in attrs if key == "id")

        parser = IdCollector()
        parser.feed(self.client.get("/").text)
        self.assertEqual(len(parser.values), len(set(parser.values)))
        for element in ("loaded-source", "view-atlas", "view-streets", "view-relief", "view-offline",
                        "maplibre-map", "map-scale", "map-fullscreen", "capture-timeline", "claim-headline",
                        "explain-claims", "download-receipt"):
            self.assertIn(element, parser.values)
        atlas_script = self.client.get("/static/atlas.js").text
        self.assertIn("tiles.openfreemap.org", atlas_script)
        self.assertIn("tiles.mapterhorn.com", atlas_script)
        self.assertIn('currentMode = "offline"', atlas_script)


if __name__ == "__main__":
    unittest.main()
