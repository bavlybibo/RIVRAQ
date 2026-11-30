"""Only synthetic local HTML/API-style JSON; no real direct USGS captures here."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

from rivraq.research_capture import capture_event
from rivraq.science import EvidenceError
from rivraq.tests.test_phase2_holdout import FakeReply, synthetic_event
from rivraq.tests.test_phase2_web_scout import make_synthetic_web_root
from rivraq.tools import phase2_evidence_archive
from rivraq.tools import phase2_reconcile as reconcile
from rivraq.tools import phase2_source_quality
from rivraq.tools import phase2_web_scout as scout


class WebToDirectReconciliationTests(unittest.TestCase):
    def make_archive(self, folder: Path) -> tuple[Path, list[str]]:
        root, selected = make_synthetic_web_root(folder)
        output = folder / "web.zip"
        with mock.patch.multiple(scout, FRAME_START="2026-12-05",
                                 FRAME_END="2026-12-10", TARGET=4):
            scout.build(root, output)
        return output, selected

    def capture_synthetic(self, folder: Path, eid: str, body: bytes) -> Path:
        captures = folder / "captures"
        capture_event(eid, captures,
                      opener=lambda req, timeout: FakeReply(body, req.full_url),
                      acquired_at="2026-12-10T12:00:00Z")
        return captures

    def with_four(self):
        return mock.patch.multiple(scout, FRAME_START="2026-12-05",
                                   FRAME_END="2026-12-10", TARGET=4)

    def test_no_direct_recapture_does_not_pretend_to_be_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, _ = self.make_archive(folder)
            with self.with_four():
                verified, _ = reconcile.verify_web_package(package)
                outcome = reconcile.reconcile(package, folder / "absent")
            self.assertEqual(verified["quality"]["captured_browser_text_cases"], 4)
            self.assertEqual(outcome["counts"], {"NOT_RECAPTURED": 4})
            self.assertEqual(outcome["direct_event_bodies_with_valid_local_receipts"], 0)

    def test_frozen_legacy_web_manifest_replays_without_provenance_upgrade(self):
        """v0.19 archives lacked the later grade field; neither originals nor
        their claims may be rewritten just to pass a newer package verifier.
        """
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, _ = self.make_archive(folder)
            legacy = folder / "legacy-v0.19.zip"
            with zipfile.ZipFile(package) as archive:
                files = {name: archive.read(name) for name in archive.namelist()}
            manifest = json.loads(files["PACKAGE_MANIFEST.json"])
            selection_path = "selection-frame/selection.json"
            saved = json.loads(files[selection_path])
            self.assertEqual(saved["frame"].pop("source_acquisition_grade"),
                             "USER_SUPPLIED_UNVERIFIED_FRAME")
            files[selection_path] = scout.canonical(saved)
            entry = next(item for item in manifest["files"] if item["path"] == selection_path)
            entry["bytes"] = len(files[selection_path])
            entry["sha256"] = hashlib.sha256(files[selection_path]).hexdigest()
            files["PACKAGE_MANIFEST.json"] = scout.canonical(manifest)
            with zipfile.ZipFile(legacy, "w") as archive:
                for name, content in files.items():
                    archive.writestr(name, content)
            with self.with_four():
                verified, source = reconcile.verify_web_package(legacy)
            self.assertNotIn("source_acquisition_grade", verified["selection"]["frame"])
            self.assertIn("selection-frame/USGS_BROWSER_TRANSCRIPT.geojson", source)
            self.assertEqual(verified["quality"]["verified_original_HTTP_byte_cases"], 0)

    def test_semantic_equivalence_is_not_exact_byte_equivalence(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            # Same JSON values, different exact bytes and HTTP receipt.
            captures = self.capture_synthetic(folder, selected[0],
                                              synthetic_event(selected[0]) + b"\n  ")
            with self.with_four():
                result = reconcile.reconcile(package, captures)
            self.assertEqual(result["counts"]["JSON_CONTENT_MATCH_ONLY"], 1)
            self.assertEqual(result["counts"]["NOT_RECAPTURED"], 3)
            item = next(row for row in result["events"] if row["event_id"] == selected[0])
            self.assertEqual(item["comparison"]["same_version_payload_differences"], 0)
            self.assertFalse(item["comparison"]["event_summary_or_geometry_differs"])
            self.assertEqual(result["independent_human_adjudications"], 0)

    def test_actual_json_field_drift_is_reported_not_falsely_matched(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            object_ = json.loads(synthetic_event(selected[0]))
            object_["properties"]["mag"] = 8.7
            captures = self.capture_synthetic(folder, selected[0], json.dumps(object_).encode())
            with self.with_four():
                result = reconcile.reconcile(package, captures)
            self.assertEqual(result["counts"]["SOURCE_CONTENT_DIFFERENCE"], 1)
            self.assertTrue(result["events"][0]["comparison"]["event_summary_or_geometry_differs"])

    def test_modified_original_http_body_receipt_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            captures = self.capture_synthetic(folder, selected[0], synthetic_event(selected[0]))
            saved = next(captures.glob("*.geojson"))
            saved.write_bytes(saved.read_bytes() + b" ")
            with self.with_four():
                with self.assertRaisesRegex(EvidenceError, "integrity disagree"):
                    reconcile.reconcile(package, captures)

    def test_http_receipt_cannot_be_promoted_without_exact_transport_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            captures = self.capture_synthetic(folder, selected[0], synthetic_event(selected[0]))
            receipt_path = next(captures.glob("*.receipt.json"))
            original = receipt_path.read_bytes()
            for field, invalid in (("http_method", "POST"),
                                   ("redirect_followed", True),
                                   ("effective_url_observed", "https://unrelated.invalid"),
                                   ("publisher_signature_verified", True),
                                   ("http_response_headers_recorded", None)):
                mutated = json.loads(original)
                mutated[field] = invalid
                receipt_path.write_text(json.dumps(mutated), encoding="utf-8")
                with self.with_four():
                    with self.assertRaisesRegex(EvidenceError, "strict HTTP 200"):
                        reconcile.reconcile(package, captures)
            receipt_path.write_bytes(original)
            with self.with_four():
                self.assertEqual(reconcile.reconcile(package, captures)["counts"]["EXACT_STORED_BYTES_MATCH"], 1)

    def test_tampered_web_archive_member_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            altered = folder / "altered.zip"
            target = f"cases/{selected[0]}.browser-extracted.geojson"
            with zipfile.ZipFile(package) as original, zipfile.ZipFile(altered, "w") as dest:
                for name in original.namelist():
                    data = original.read(name)
                    dest.writestr(name, data + b" " if name == target else data)
            with self.with_four():
                with self.assertRaisesRegex(EvidenceError, "digest/size"):
                    reconcile.verify_web_package(altered)

    def test_duplicate_receipts_rejected_even_if_both_locally_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            captures = self.capture_synthetic(folder, selected[0], synthetic_event(selected[0]))
            one = next(captures.glob("*.receipt.json"))
            (captures / "duplicate.receipt.json").write_bytes(one.read_bytes())
            with self.with_four():
                with self.assertRaisesRegex(EvidenceError, "Multiple direct receipts"):
                    reconcile.reconcile(package, captures)

    def test_fixed_live_capture_attempts_never_substitute_failed_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            attempted = []

            def synthetic_attempt(eid: str, _root: Path):
                attempted.append(eid)
                if eid == selected[0]:
                    raise EvidenceError("Synthetic-only unreachable response")
                return {"receipt": {"exact_raw_body_sha256": "synthetic-unchanged"}}

            with self.with_four():
                result = reconcile.capture_fixed_sample(
                    package, folder / "direct", limit=2, delay_seconds=0,
                    capture_fn=synthetic_attempt, pause_fn=lambda _: None)
            self.assertEqual(attempted, selected[:2])
            self.assertEqual(result["selected_events_attempted"], 2)
            self.assertEqual(result["statuses"]["ACQUISITION_FAILED_NO_SUBSTITUTION"], 1)
            self.assertEqual(result["statuses"]["DIRECT_HTTP_CAPTURE_SAVED"], 1)
            self.assertEqual(len((folder / "direct" / "direct-attempts.jsonl").read_text().splitlines()), 1)

    def test_source_only_export_is_complete_hash_locked_and_never_contains_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            captures = folder / "captures"
            output = folder / "source-evidence.zip"
            self.capture_synthetic(folder, selected[0], synthetic_event(selected[0]))
            with self.with_four():
                with self.assertRaisesRegex(EvidenceError, "missing direct responses"):
                    phase2_evidence_archive.build(package, captures, output)
            for eid in selected[1:]:
                self.capture_synthetic(folder, eid, synthetic_event(eid))
            with self.with_four():
                exported = phase2_evidence_archive.build(package, captures, output)
            self.assertEqual(exported["event_clusters"], 4)
            self.assertEqual(exported["independent_human_labels"], 0)
            with zipfile.ZipFile(output) as archive:
                names = archive.namelist()
                self.assertEqual(len(names), 12)  # 8 direct files, web ZIP, report, README, manifest
                manifest = json.loads(archive.read("MANIFEST.json"))
                self.assertEqual(manifest["externally_adjudicated_human_labels"], 0)
                self.assertIs(manifest["publisher_signature_verified"], False)
                self.assertFalse(any("reviewer" in name or "secret" in name for name in names))
                for entry in manifest["files"]:
                    self.assertEqual(hashlib.sha256(archive.read(entry["path"])).hexdigest(),
                                     entry["sha256"])
            with self.with_four():
                with self.assertRaisesRegex(EvidenceError, "already exists"):
                    phase2_evidence_archive.build(package, captures, output)

    def test_exported_source_quality_replays_without_model_predictions_and_rejects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            package, selected = self.make_archive(folder)
            for eid in selected:
                self.capture_synthetic(folder, eid, synthetic_event(eid))
            output = folder / "source-evidence.zip"
            with self.with_four():
                phase2_evidence_archive.build(package, folder / "captures", output)
            quality = phase2_source_quality.profile_archive(output)
            self.assertEqual(quality["sampling_units"]["independent_event_cluster_candidates"], 4)
            self.assertEqual(quality["independently_adjudicated_human_events"], 0)
            self.assertGreater(quality["nested_correlated_units"]["product_versions"], 4)
            self.assertEqual(quality["nested_correlated_units"]["parser_omitted_chains"], 0)
            self.assertNotIn("accuracy", quality)
            corrupted = folder / "corrupted-export.zip"
            with zipfile.ZipFile(output) as source, zipfile.ZipFile(corrupted, "w") as target:
                for name in source.namelist():
                    data = source.read(name)
                    if name.endswith(".geojson"):
                        data += b"\n"  # one altered original byte is unacceptable
                    target.writestr(name, data)
            with self.assertRaisesRegex(EvidenceError, "SHA-256 inventory"):
                phase2_source_quality.profile_archive(corrupted)

            # Even a newly re-hashed outer manifest cannot invent an equality
            # finding: replay compares the nested original source JSON itself.
            forged = folder / "forged-comparison.zip"
            with zipfile.ZipFile(output) as source:
                rebuilt = {name: source.read(name) for name in source.namelist()}
            report = json.loads(rebuilt["reconciliation.json"])
            old_status = report["events"][0]["status"]
            forged_status = "SOURCE_CONTENT_DIFFERENCE" if old_status != "SOURCE_CONTENT_DIFFERENCE" else "EXACT_STORED_BYTES_MATCH"
            report["events"][0]["status"] = forged_status
            report["counts"][old_status] -= 1
            report["counts"][forged_status] = report["counts"].get(forged_status, 0) + 1
            rebuilt["reconciliation.json"] = (json.dumps(report, sort_keys=True) + "\n").encode()
            manifest = json.loads(rebuilt["MANIFEST.json"])
            item = next(x for x in manifest["files"] if x["path"] == "reconciliation.json")
            item["bytes"] = len(rebuilt["reconciliation.json"])
            item["sha256"] = hashlib.sha256(rebuilt["reconciliation.json"]).hexdigest()
            rebuilt["MANIFEST.json"] = (json.dumps(manifest, sort_keys=True) + "\n").encode()
            with zipfile.ZipFile(forged, "w") as target:
                for name, data in rebuilt.items():
                    target.writestr(name, data)
            with self.assertRaisesRegex(EvidenceError, "incorrect raw/JSON equality"):
                phase2_source_quality.profile_archive(forged)


if __name__ == "__main__":
    unittest.main()
