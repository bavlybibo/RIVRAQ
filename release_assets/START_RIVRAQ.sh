#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if [ ! -d ".rivraq-venv" ]; then
  python3 -m venv .rivraq-venv
fi
if ! ".rivraq-venv/bin/python" -c 'import fastapi, uvicorn, cryptography, geographiclib' >/dev/null 2>&1; then
  ".rivraq-venv/bin/python" -m pip install -r rivraq/requirements.txt
fi
".rivraq-venv/bin/python" -m rivraq.launcher
