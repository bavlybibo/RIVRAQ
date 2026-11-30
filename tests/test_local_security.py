"""Regression tests for the loopback-only HTTP trust boundary."""

import unittest

from fastapi.testclient import TestClient

from rivraq.app import app


class LocalOriginTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_local_pages_and_same_origin_api_work(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/explore").status_code, 200)
        self.assertEqual(self.client.get("/api/official-curated",headers={
            "Origin":"http://testserver", "Sec-Fetch-Site":"same-origin"
        }).status_code, 200)

    def test_local_workbench_cannot_be_embedded_for_clickjacking(self):
        result = self.client.get('/')
        self.assertEqual(result.headers['X-Frame-Options'], 'DENY')
        self.assertEqual(result.headers['Content-Security-Policy'], "frame-ancestors 'none'")

    def test_dns_rebinding_host_header_is_rejected(self):
        for hostname in ("evil.example", "localhost.evil.example", "127.0.0.1.evil.example"):
            with self.subTest(hostname=hostname):
                result=self.client.get("/api/official-curated",headers={"Host":hostname})
                self.assertEqual(result.status_code,403)

    def test_foreign_origin_rejected_on_import_and_read_api(self):
        for method,url in (("post","/api/source/import"),("get","/api/official-curated")):
            with self.subTest(url=url):
                result=getattr(self.client,method)(url,headers={"Origin":"https://attacker.invalid"})
                self.assertEqual(result.status_code,403)

    def test_malformed_origin_is_rejected_without_server_error(self):
        self.assertEqual(self.client.get('/api/official-curated', headers={'Origin':'http://['}).status_code, 403)

    def test_cross_site_browser_metadata_is_rejected(self):
        for status in ("cross-site","same-site"):
            with self.subTest(status=status):
                result=self.client.get("/api/verification-challenge",headers={"Sec-Fetch-Site":status})
                self.assertEqual(result.status_code,403)

    def test_typical_local_browser_headers_do_not_break_post(self):
        result=self.client.post("/api/source/import",headers={
            "Origin":"http://testserver", "Sec-Fetch-Site":"same-origin",
            "Content-Type":"application/json"
        },content="invalid JSON is still rejected by validation")
        self.assertNotEqual(result.status_code,403)


if __name__ == "__main__":
    unittest.main()
