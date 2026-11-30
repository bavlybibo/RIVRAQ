"""Select and reserve a free localhost port, then open the verified local app."""

from __future__ import annotations

import argparse
import os
from contextlib import closing
import socket
import threading
import time
from urllib.request import urlopen
import webbrowser

import uvicorn

from rivraq.app import app


def reserve_port() -> socket.socket:
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        listener.bind(("127.0.0.1", 0))
        listener.listen(socket.SOMAXCONN)
    except OSError:
        listener.close()
        raise
    return listener


def open_after_health(url: str) -> None:
    until = time.monotonic() + 15
    while time.monotonic() < until:
        try:
            with urlopen(url + "/health", timeout=1) as reply:
                if reply.status == 200:
                    webbrowser.open(url)
                    return
        except OSError:
            time.sleep(0.15)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start RIVRAQ locally on an OS-selected free port")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args(argv)
    with closing(reserve_port()) as listener:
        url = f"http://127.0.0.1:{listener.getsockname()[1]}"
        print(f"RIVRAQ_READY_URL={url}", flush=True)
        print("RIVRAQ is local-only. Keep this window open; Ctrl+C stops it.", flush=True)
        if not args.no_browser and os.environ.get("RIVRAQ_NO_BROWSER") != "1":
            threading.Thread(target=open_after_health, args=(url,), daemon=True).start()
        uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", log_level="warning")).run(sockets=[listener])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
