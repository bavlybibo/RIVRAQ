"""QA reporting distinguishes browser unavailability from a test pass."""

import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch

from rivraq.tools.codex_qa import status_for_returncode
from rivraq.tools import codex_qa


class CodexReportingContract(unittest.TestCase):
    def test_npm_uses_resolved_platform_executable(self):
        # On Windows CreateProcess cannot resolve bare `npm` to npm.cmd.
        with tempfile.TemporaryDirectory() as folder, \
                patch.object(codex_qa.shutil, "which", return_value="C:/Node/npm.cmd"), \
                patch.object(codex_qa, "_execute") as execute:
            execute.side_effect = lambda name, *args, **kwargs: {"name": name, "status": "PASS"}
            self.assertEqual(codex_qa.main(["--out", folder]), 0)
            commands = {call.args[0]: call.args[1] for call in execute.call_args_list}
            self.assertEqual(commands["node_dom"], ["C:/Node/npm.cmd", "test"])
            self.assertTrue((Path(folder) / "LATEST_REPORT.json").is_file())

    def test_nonzero_engineering_result_is_not_browser_blocker(self):
        self.assertEqual(status_for_returncode("python_science_security", 2), "FAIL")
        self.assertEqual(status_for_returncode("node_dom", 1), "FAIL")

    def test_browser_unavailable_is_explicitly_blocked(self):
        for name in ("chromium_route_layout", "chromium_map_lifecycle", "chromium_interactions"):
            self.assertEqual(status_for_returncode(name, 2), "BLOCKED")
            self.assertEqual(status_for_returncode(name, 1), "FAIL")
            self.assertEqual(status_for_returncode(name, 0), "PASS")


if __name__ == "__main__":
    unittest.main()
