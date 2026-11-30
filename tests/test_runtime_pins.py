import unittest
from importlib.metadata import PackageNotFoundError
from unittest.mock import patch

from rivraq.tools.check_runtime import runtime_mismatches


class RuntimePinTests(unittest.TestCase):
    @patch('rivraq.tools.check_runtime.version')
    def test_installed_but_wrong_version_is_not_reused(self, installed):
        installed.return_value = '0.0.0-SYNTHETIC-TEST'
        problems = runtime_mismatches()
        self.assertTrue(any(row.startswith('fastapi: expected 0.141.1, found 0.0.0') for row in problems))

    @patch('rivraq.tools.check_runtime.version', side_effect=PackageNotFoundError)
    def test_missing_dependency_is_reported(self, installed):
        self.assertTrue(all(row.endswith('found missing') for row in runtime_mismatches()))
