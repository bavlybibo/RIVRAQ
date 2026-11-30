"""Fail-closed research/holdout HTTP admission; all inputs here are mocked."""

from __future__ import annotations

import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from rivraq.official_http import NoRedirect, fetch_exact_json, validate_local_utc_clock
from rivraq.phase2_holdout import download_frame, frame_url
from rivraq.research_capture import capture_event
from rivraq.science import EvidenceError
from rivraq.tests.test_phase2_holdout import FakeReply, synthetic_feed
from rivraq.tests.test_research_workflow import EVENT, REAL, Response


class StrictOfficialTransportTests(unittest.TestCase):
    def test_sampling_frame_must_observe_http_200_and_exact_url(self):
        raw = synthetic_feed()
        source = frame_url("2026-12-05", "2026-12-10")
        for case, overridden in (
            ("missing status", {"status": None}),
            ("string status", {"status": "200"}),
            ("partial result", {"status": 206}),
            ("unexpected redirect status", {"status": 302}),
            ("html content type", {"headers": {"Content-Type": "text/html"}}),
        ):
            with self.subTest(case=case):
                def transport(req, timeout):
                    reply = FakeReply(raw, req.full_url)
                    for name, value in overridden.items():
                        setattr(reply, name, value)
                    return reply
                with self.assertRaises(EvidenceError):
                    download_frame("2026-12-05", "2026-12-10", opener=transport)
        body, receipt = download_frame("2026-12-05", "2026-12-10",
                                       opener=lambda req, timeout: FakeReply(raw, req.full_url))
        self.assertEqual(body, raw)
        self.assertEqual(receipt["status"], 200)
        self.assertEqual(receipt["url"], source)

    def test_declared_official_frame_without_acquisition_receipt_is_downgraded(self):
        from rivraq.phase2_holdout import make_selection

        source = frame_url("2026-12-05", "2026-12-10")
        data = synthetic_feed()
        unsigned = make_selection(data, start="2026-12-05", end="2026-12-10",
                                  seed="SYNTHETIC-ONLY", max_events=4, source_url=source)
        self.assertEqual(unsigned["frame"]["source_acquisition_grade"], "USER_SUPPLIED_UNVERIFIED_FRAME")
        fake_receipt = {"url": source, "status": None,
                        "sha256": unsigned["frame"]["raw_sha256"], "publisher_signature_verified": False}
        with self.assertRaisesRegex(EvidenceError, "HTTP 200 acquisition trail"):
            make_selection(data, start="2026-12-05", end="2026-12-10",
                           seed="SYNTHETIC-ONLY", max_events=4, source_url=source,
                           source_receipt=fake_receipt)

    def test_research_capture_rejects_ambiguous_network_without_writing(self):
        for status, headers in ((None, Response.headers), (206, Response.headers),
                                ("200", Response.headers), (200, {"Content-Type": "text/plain"})):
            with self.subTest(status=status, headers=headers), tempfile.TemporaryDirectory() as temp:
                target = Path(temp) / "captures"
                def transport(req, timeout):
                    result = Response(REAL)
                    result.status = status
                    result.headers = headers
                    return result
                with self.assertRaises(EvidenceError):
                    capture_event(EVENT, target, opener=transport)
                self.assertFalse(target.exists(), "Rejected response cannot create a source receipt")

    def test_default_transport_constructs_a_no_redirect_opener(self):
        raw = synthetic_feed()
        canonical = frame_url("2026-12-05", "2026-12-10")
        calls = []

        class CapturingOpener:
            def open(self, req, timeout):
                calls.append((req.full_url, timeout))
                return FakeReply(raw, req.full_url)

        def create(*handlers):
            self.assertTrue(any(isinstance(handler, NoRedirect) for handler in handlers))
            return CapturingOpener()

        with patch("rivraq.official_http.build_opener", side_effect=create):
            body, details = fetch_exact_json(canonical, timeout=8, max_bytes=5_000_000,
                                             user_agent="RIVRAQ-Test")
        self.assertEqual(body, raw)
        self.assertEqual(details["effective_url"], canonical)
        self.assertFalse(details["redirect_followed"])
        self.assertEqual(calls, [(canonical, 8)])

    def test_redirect_handler_does_not_issue_followup(self):
        request = Request("https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson")
        self.assertIsNone(NoRedirect().redirect_request(
            request, None, 302, "Found", {"Location": "https://evil.invalid"},
            "https://evil.invalid"))

    def test_real_loopback_redirect_does_not_request_target(self):
        # A local mock server verifies the no-follow behavior at socket level;
        # nothing here contacts USGS or creates a research source receipt.
        hits = []

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                hits.append(self.path)
                if self.path == "/source":
                    self.send_response(302)
                    self.send_header("Location", "/target")
                    self.end_headers()
                else:
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(b"not a source")

            def log_message(self, *_args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with self.assertRaises(HTTPError):
                build_opener(NoRedirect()).open(
                    f"http://127.0.0.1:{server.server_port}/source", timeout=2)
            self.assertEqual(hits, ["/source"], "redirect destination must never be fetched")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_http_admission_respects_hard_byte_bound(self):
        source = frame_url("2026-12-05", "2026-12-10")
        with self.assertRaisesRegex(EvidenceError, "byte limit"):
            fetch_exact_json(source, timeout=3, max_bytes=8, user_agent="RIVRAQ-Test",
                             opener=lambda req, timeout: FakeReply(synthetic_feed(), req.full_url))

    def test_local_capture_clock_has_explicit_valid_utc_not_just_text(self):
        self.assertEqual(validate_local_utc_clock("2026-11-30T13:42:00Z"), "2026-11-30T13:42:00Z")
        for invalid in ("2026-11-30T13:42:00", "2026-11-30T15:42:00+02:00",
                        "tomorrow", "2026-13-40T09:00:00Z", ""):
            with self.subTest(invalid=invalid), self.assertRaises(EvidenceError):
                validate_local_utc_clock(invalid)
        with tempfile.TemporaryDirectory() as temp:
            capture_folder = Path(temp) / "captures"
            with self.assertRaisesRegex(EvidenceError, "Local capture clock"):
                capture_event(EVENT, capture_folder,
                              opener=lambda req, timeout: Response(REAL),
                              acquired_at="Monday")
            self.assertFalse(capture_folder.exists())


if __name__ == "__main__":
    unittest.main()
