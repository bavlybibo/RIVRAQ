"""Safety and deterministic-byte tests for the public judge delivery archive."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from rivraq.tools.release import ROOT_FILES, build


class ReleaseGateTests(unittest.TestCase):
    def test_reproducible_zip_manifest_and_private_file_exclusions(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / "rivraq-demo.zip"
            first = build(target)
            original = target.read_bytes()
            second = build(target)
            self.assertEqual(original, target.read_bytes())
            self.assertEqual(first, second)
            self.assertEqual(first["sha256"], hashlib.sha256(original).hexdigest())
            with zipfile.ZipFile(target) as archive:
                names = archive.namelist()
                for name in ROOT_FILES:
                    self.assertIn(name, names)
                self.assertNotIn("START_JUDGE_DEMO.bat", names)
                self.assertNotIn("START_JUDGE_DEMO.sh", names)
                self.assertIn("rivraq/demo/data.json", names)
                self.assertIn("rivraq/data/ne_50m_land_source.zip", names)
                self.assertIn("rivraq/.github/workflows/ci.yml", names)
                self.assertIn("rivraq/static/vendor/maplibre/LICENSE.txt", names)
                self.assertIn("rivraq/static/vendor/leaflet/LICENSE.txt", names)
                for codex_asset in (
                    "rivraq/AGENTS.md",
                    "rivraq/.agents/skills/rivraq-scientific-audit/SKILL.md",
                    "rivraq/.agents/skills/rivraq-visual-qa/SKILL.md",
                    "rivraq/docs/CODEX_PROJECT_HANDOFF.md",
                    "rivraq/docs/CODEX_SKILLS.md",
                    "rivraq/docs/CODEX_TEST_PLAN.md",
                    "rivraq/docs/CODEX_QA_BASELINE_2026-11-30.md",
                    "rivraq/tools/codex_qa.py",
                ):
                    self.assertIn(codex_asset, names)
                self.assertNotIn("node_modules", " ".join(names))
                self.assertFalse(any(".git/" in name or ".rivraq-private" in name
                                     or "__pycache__" in name for name in names))
                self.assertFalse(any(name.endswith((".pem", ".key", ".sqlite3"))
                                     for name in names))
                self.assertEqual(archive.testzip(), None)
                manifest = json.loads(archive.read("RELEASE_MANIFEST.json"))
                self.assertEqual(len(manifest["files"]) + 1, len(names))
                for item in manifest["files"]:
                    self.assertEqual(hashlib.sha256(archive.read(item["path"])).hexdigest(),
                                     item["sha256"])


if __name__ == "__main__":
    unittest.main()
