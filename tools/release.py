"""Build a reproducible, privacy-safe one-click project ZIP.

Only the explicitly included project tree and small root launchers are
packaged. Never include Git objects, local records, credentials or test deps.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import zipfile

from rivraq.evidence_corpus import EVENTS, FROZEN_SHA256, _pinned_bytes


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
RELEASE_NAME = "RIVRAQ_GenHacks_v0.28.0_AUDITED_BROWSER_GATE_ONE_CLICK.zip"
ROOT_FILES = (
    "START_RIVRAQ.bat", "START_RIVRAQ.sh", "START_JUDGE_DEMO.bat",
    "START_JUDGE_DEMO.sh", "OPEN_IN_CODEX.bat", "OPEN_IN_CODEX.sh",
    "START_HERE_RIVRAQ_v0.28.md",
)
SKIP_DIRS = {
    ".git", ".rivraq-private", ".rivraq-venv", ".pytest_cache",
    ".ruff_cache", ".mypy_cache", "__pycache__", "node_modules",
}
SKIP_FILES = {".DS_Store"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".pem", ".key", ".sqlite", ".sqlite3", ".db", ".p12"}


def _entries() -> list[tuple[str, bytes]]:
    entries = []
    for name in ROOT_FILES:
        # All release material must exist in the *tracked* project repository;
        # building from a fresh clone cannot depend on scratch-parent files.
        path = PROJECT / "release_assets" / name
        if not path.is_file() or path.is_symlink():
            raise FileNotFoundError(f"Required launcher / release instructions absent: {path}")
        entries.append((name, path.read_bytes()))
    for path in sorted(PROJECT.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(PROJECT)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if path.name in SKIP_FILES or path.suffix.lower() in SKIP_SUFFIXES:
            continue
        if path.name.startswith(".env") or path.name.endswith(".secret"):
            continue
        entries.append(((Path("rivraq") / rel).as_posix(), path.read_bytes()))
    if not any(name == "rivraq/demo/data.json" for name, _ in entries):
        raise FileNotFoundError("The static demo must be built before packaging")
    if not any(name == "rivraq/RIGHTS_AND_ATTRIBUTION.md" for name, _ in entries):
        raise FileNotFoundError("License/provenance inventory is a release gate")
    return sorted(entries)


def build(output: Path | None = None) -> dict:
    for event_id in FROZEN_SHA256:
        if hashlib.sha256(_pinned_bytes(event_id)).hexdigest() != FROZEN_SHA256[event_id]:
            raise ValueError("Pinned research response differs from audit ledger")
    entries = _entries()
    manifest = {
        "schema": "rivraq-release-inventory-v1",
        "version": "0.28.0",
        "build_date": "2026-11-30",
        "note": "Local archive reproducibility only; not proof of developer identity or USGS authorship.",
        "files": [{"path": name, "bytes": len(blob),
                   "sha256": hashlib.sha256(blob).hexdigest()} for name, blob in entries],
    }
    manifest_bytes = (json.dumps(manifest, sort_keys=True, separators=(",", ":"),
                                 ensure_ascii=False) + "\n").encode("utf-8")
    entries.append(("RELEASE_MANIFEST.json", manifest_bytes))
    destination = output if output is not None else ROOT / RELEASE_NAME
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED,
                         compresslevel=8, strict_timestamps=True) as archive:
        for name, blob in sorted(entries):
            info = zipfile.ZipInfo(filename=name, date_time=(2026, 11, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, blob, compress_type=zipfile.ZIP_DEFLATED,
                             compresslevel=8)
    with zipfile.ZipFile(destination, "r") as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Release ZIP failed its own CRC read-back")
        for item in manifest["files"]:
            if hashlib.sha256(archive.read(item["path"])).hexdigest() != item["sha256"]:
                raise RuntimeError("Manifest hash mismatch after ZIP round trip")
    return {"file": str(destination), "files": len(entries),
            "bytes": destination.stat().st_size,
            "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
