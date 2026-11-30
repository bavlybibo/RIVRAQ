"""Synthetic fixtures only; never count these as independent USGS observations."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import zipfile

from rivraq.phase2_holdout import make_selection
from rivraq.science import EvidenceError
from rivraq.tools import phase2_web_scout as scout
from rivraq.tests.test_phase2_holdout import NEW_IDS, synthetic_event, synthetic_feed


def make_synthetic_web_root(directory: Path) -> tuple[Path, list[str]]:
    root = directory / "web"
    (root / "cases").mkdir(parents=True)
    feed = synthetic_feed(ids=NEW_IDS)
    (root / "official-frame.browser-extracted.geojson").write_bytes(feed)
    chosen = make_selection(feed, start="2026-12-05", end="2026-12-10",
                            seed=scout.SEED, max_events=4,
                            source_url=scout.frame_url("2026-12-05", "2026-12-10"))
    selected = [entry["event_id"] for entry in chosen["selected"]]
    for event_id in selected:
        (root / "cases" / f"{event_id}.browser-extracted.geojson").write_bytes(
            synthetic_event(event_id))
    return root, selected


class BrowserTranscriptPackageTests(unittest.TestCase):

    def test_synthetic_browser_corpus_is_packaged_with_honest_source_grade_and_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            root, selected = make_synthetic_web_root(directory)
            output = directory / "scout.zip"
            with mock.patch.multiple(scout, FRAME_START="2026-12-05",
                                     FRAME_END="2026-12-10", TARGET=4):
                report = scout.build(root, output)
            self.assertEqual(report["quality"]["captured_browser_text_cases"], 4)
            self.assertEqual(report["quality"]["verified_original_HTTP_byte_cases"], 0)
            self.assertEqual(report["quality"]["externally_adjudicated_human_labels"], 0)
            self.assertEqual(report["quality"]["development_event_overlap"], 0)
            with zipfile.ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                manifest = json.loads(archive.read("PACKAGE_MANIFEST.json"))
                audit = json.loads(archive.read("source-quality-and-scope.json"))
                self.assertIn("NOT_ORIGINAL_HTTP_BYTES", manifest["source_grade"])
                self.assertEqual({case["event_id"] for case in audit["cases"]}, set(selected))
                for file in manifest["files"]:
                    self.assertEqual(hashlib.sha256(archive.read(file["path"])).hexdigest(),
                                     file["sha256"])

    def test_missing_or_substituted_case_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            root, selected = make_synthetic_web_root(directory)
            (root / "cases" / f"{selected[0]}.browser-extracted.geojson").unlink()
            with mock.patch.multiple(scout, FRAME_START="2026-12-05",
                                     FRAME_END="2026-12-10", TARGET=4):
                with self.assertRaisesRegex(EvidenceError, "Missing, extra, or substituted"):
                    scout.build(root, directory / "bad.zip")

    def test_event_id_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            root, selected = make_synthetic_web_root(directory)
            (root / "cases" / f"{selected[0]}.browser-extracted.geojson").write_bytes(
                synthetic_event("us99999other"))
            with mock.patch.multiple(scout, FRAME_START="2026-12-05",
                                     FRAME_END="2026-12-10", TARGET=4):
                with self.assertRaises(EvidenceError):
                    scout.build(root, directory / "bad.zip")


if __name__ == "__main__":
    unittest.main()
