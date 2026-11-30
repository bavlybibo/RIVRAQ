"""One-command local judge preview: zero third-party runtime dependencies."""

from __future__ import annotations

import http.server
import os
from pathlib import Path
import sys
import webbrowser


DEMO_DIR = Path(__file__).resolve().parent


def main() -> int:
    if not (DEMO_DIR / "data.json").is_file():
        print("RIVRAQ static evidence was not built. Run: python -m rivraq.demo.build", file=sys.stderr)
        return 2

    class DemoHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(DEMO_DIR), **kwargs)

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler) as server:
        server.daemon_threads = True
        host, port = server.server_address
        address = f"http://{host}:{port}/"
        print(f"RIVRAQ_STATIC_DEMO_URL={address}", flush=True)
        print("Archived, read-only research. Press Ctrl+C to stop.", flush=True)
        if os.environ.get("RIVRAQ_NO_BROWSER") != "1":
            webbrowser.open(address)
        try:
            server.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            print("RIVRAQ judge preview stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
