"""CI-only Chromium evaluation of full app and static bilingual judge flow.

Requires Playwright and its matching Chromium installed separately; never
substitutes jsdom or a mocked browser for the actual layout gate.
"""

from __future__ import annotations

import http.server
import os
from pathlib import Path
import socket
import sys
import tempfile
from threading import Thread
import time
from urllib.request import urlopen
from unittest.mock import patch

import uvicorn

from rivraq.app import app
from rivraq.demo.launcher import DEMO_DIR
from rivraq.tests.visual_responsive_qa import main as routed_qa
from rivraq.tests.interaction_qa import main as interaction_qa


def _port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _ready(url: str) -> None:
    for _ in range(60):
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except (OSError, TimeoutError):
            pass
        time.sleep(0.1)
    raise RuntimeError(f"Local QA server health failed: {url}")


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("Real browser QA requires requirements-qa.txt") from exc

    with tempfile.TemporaryDirectory(prefix="rivraq-real-browser-gate-") as tmp, \
            patch.dict(os.environ, {"RIVRAQ_DATA_DIR": tmp}):
        out = Path(os.getenv("RIVRAQ_QA_DIR") or tmp)
        out.mkdir(parents=True, exist_ok=True)
        full_port = _port()
        api = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=full_port,
                                            log_level="warning"))
        thread = Thread(target=api.run, daemon=True)
        thread.start()

        class Static(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(DEMO_DIR), **kwargs)

            def log_message(self, *_args):
                pass

        try:
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Static) as static:
                static.daemon_threads = True
                demo_port = static.server_port
                static_thread = Thread(target=static.serve_forever, daemon=True)
                static_thread.start()
                try:
                    _ready(f"http://127.0.0.1:{full_port}/health")
                    _ready(f"http://127.0.0.1:{demo_port}/data.json")
                    old = sys.argv
                    sys.argv = [old[0], f"http://127.0.0.1:{full_port}"]
                    os.environ["RIVRAQ_QA_DIR"] = str(out / "full")
                    try:
                        failures = int(routed_qa())
                    finally:
                        sys.argv = old
                    os.environ["RIVRAQ_QA_DIR"] = str(out / "interactions")
                    failures += int(interaction_qa([f"http://127.0.0.1:{full_port}"]))
                    with sync_playwright() as playwright:
                        browser = playwright.chromium.launch(headless=True,
                            args=["--no-sandbox", "--disable-dev-shm-usage"])
                        try:
                            for width in (320, 390, 768, 1024, 1440, 1920):
                                page = browser.new_page(viewport={"width": width, "height": 900})
                                try:
                                    page.goto(f"http://127.0.0.1:{demo_port}/", wait_until="networkidle")
                                    page.wait_for_function("document.querySelector('#fact-versions').textContent==='71'")
                                    assert page.locator("#claim-select option").count() == 8
                                    assert page.locator("#event-select option").count() == 3
                                    page.locator("#event-select").select_option("1")
                                    assert page.locator("#source-hash").inner_text() != "—"
                                    page.screenshot(path=str(out / f"judge-{width}-en.png"))
                                    page.locator("#language").click()
                                    assert page.locator("html").get_attribute("dir") == "rtl"
                                    page.locator("#claim-select").select_option("upstream_publisher_authentication")
                                    assert "محجوب" in page.locator("#claim-verdict").inner_text()
                                    doc = page.evaluate("({width:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
                                    if doc["scroll"] > width + 2:
                                        raise AssertionError(f"Judge preview {width}px overflow: {doc}")
                                    page.screenshot(path=str(out / f"judge-{width}-ar.png"))
                                except Exception as exc:
                                    failures += 1
                                    print(f"FAIL judge {width}px: {str(exc)[:220]}")
                                finally:
                                    page.close()
                        finally:
                            browser.close()
                    print(f"FULL+JUDGE REAL BROWSER GATE failures={failures}; physical device review still separate")
                    return 1 if failures else 0
                finally:
                    static.shutdown()
                    static_thread.join(timeout=3)
        finally:
            api.should_exit = True
            thread.join(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
