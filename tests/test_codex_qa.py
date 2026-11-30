"""QA reporting distinguishes browser unavailability from a test pass."""

import unittest

from rivraq.tools.codex_qa import status_for_returncode


class CodexReportingContract(unittest.TestCase):
    def test_nonzero_engineering_result_is_not_browser_blocker(self):
        self.assertEqual(status_for_returncode("python_science_security", 2), "FAIL")
        self.assertEqual(status_for_returncode("node_dom", 1), "FAIL")

    def test_browser_unavailable_is_explicitly_blocked(self):
        for name in ("chromium_route_layout", "chromium_map_lifecycle"):
            self.assertEqual(status_for_returncode(name, 2), "BLOCKED")
            self.assertEqual(status_for_returncode(name, 1), "FAIL")
            self.assertEqual(status_for_returncode(name, 0), "PASS")


if __name__ == "__main__":
    unittest.main()
