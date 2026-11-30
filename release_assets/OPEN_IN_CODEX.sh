#!/usr/bin/env sh
# Opens the extracted project with an already-installed Codex CLI.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if ! command -v codex >/dev/null 2>&1; then
  printf '%s\n' 'Codex CLI is not installed. Open the rivraq/ folder in the Codex app/extension, or install Codex CLI first.' >&2
  exit 127
fi
if [ ! -f "$script_dir/rivraq/AGENTS.md" ]; then
  printf '%s\n' 'RIVRAQ project missing: extract the complete ZIP before running this script.' >&2
  exit 2
fi
cd "$script_dir/rivraq"
exec codex
