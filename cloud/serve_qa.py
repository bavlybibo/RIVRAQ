"""Serve generated browser assets with explicit extensionless page routes in CI.

This is a loopback-only QA server, not a production hosting substitute.
Unknown paths retain the ordinary HTTP 404 behavior.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import argparse

ROUTES = frozenset(("explore", "compare", "history", "passport", "lab", "verify", "research"))

class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = urlsplit(path).path.strip("/")
        if clean in ROUTES:
            return super().translate_path("/" + clean + ".html")
        return super().translate_path(path)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True)
    parser.add_argument("--port", type=int, default=8788)
    args = parser.parse_args()
    root = Path(args.directory).resolve(strict=True)
    if not (root / "index.html").is_file():
        parser.error("missing generated index.html")
    from functools import partial
    with ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(root))) as server:
        server.serve_forever()

if __name__ == "__main__":
    main()
