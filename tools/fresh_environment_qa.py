"""Execute release verification after unpacking into an unrelated directory.

This is *not* a physical-device or independently installed network-pip test.
Python application tests use the current interpreter's installed dependencies.
An additional isolated venv (no system packages) verifies that the source
parser can process archived real data with a labelled spherical fallback.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from urllib.request import urlopen
import venv
import zipfile

from rivraq.tools.release import build
from rivraq.tools.release import PROJECT


def _run(cmd: list[str], cwd: Path, env: dict | None = None) -> str:
    result = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True,
                            text=True, timeout=180, check=False)
    if result.returncode != 0:
        print(result.stdout[-2200:], file=sys.stderr)
        print(result.stderr[-2200:], file=sys.stderr)
        raise RuntimeError(f"Fresh-source gate failed ({result.returncode}): {cmd[0:4]}")
    return result.stdout + result.stderr


def _smoke_local_launcher(module: str, root: Path, env: dict,
                          expected_prefix: str, endpoint: str, verify) -> str:
    """Start the *relocated* entrypoint, GET real loopback HTTP, then stop it."""
    args = [sys.executable, "-m", module]
    if module == "rivraq.launcher":
        args.append("--no-browser")
    process = subprocess.Popen(args, cwd=root, env={**env, "BROWSER": "true", "RIVRAQ_NO_BROWSER": "1"},
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, bufsize=1)
    lines: queue.Queue[str] = queue.Queue()

    def _collect() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            lines.put(line)

    threading.Thread(target=_collect, daemon=True).start()
    observed = []
    try:
        deadline = time.monotonic() + 15
        address = None
        while time.monotonic() < deadline and process.poll() is None:
            try:
                line = lines.get(timeout=0.2)
                observed.append(line)
                if line.startswith(expected_prefix):
                    address = line.partition("=")[2].strip()
            except queue.Empty:
                pass
            if address:
                try:
                    with urlopen(address.rstrip("/") + endpoint, timeout=1) as result:
                        data = result.read(1_000_000)
                        verify(result.status, data)
                        return address
                except (OSError, TimeoutError):
                    continue
        raise RuntimeError(f"Relocated launcher smoke failed: {module}: {''.join(observed)[-600:]}")
    finally:
        process.terminate() if process.poll() is None else None
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reuse-local-js-test-deps", action="store_true",
                        help="QA fallback when the npm offline cache is incomplete; "
                             "does NOT test lockfile-only dependency reinstall")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="rivraq-fresh-environment-") as tmp:
        root = Path(tmp)
        zip_path = root / "release.zip"
        release = build(zip_path)
        location = root / "unpacked"
        location.mkdir()
        with zipfile.ZipFile(zip_path) as archive:
            names = archive.namelist()
            if any(name.startswith("/") or ".." in Path(name).parts for name in names):
                raise RuntimeError("Unsafe release archive names")
            archive.extractall(location)
            manifest = json.loads((location / "RELEASE_MANIFEST.json").read_bytes())
            for item in manifest["files"]:
                if hashlib.sha256((location / item["path"]).read_bytes()).hexdigest() != item["sha256"]:
                    raise RuntimeError("The fresh extraction failed source checksum validation")

        external = dict(os.environ)
        external.pop("PYTHONPATH", None)
        python_tests = _run([sys.executable, "-m", "unittest", "discover",
                             "-s", "rivraq/tests", "-q"], location, external)
        match = re.search(r"Ran (\d+) tests", python_tests)
        if not match:
            raise RuntimeError("Fresh Python suite did not report an executed test count")

        def health(status: int, data: bytes) -> None:
            if status != 200 or json.loads(data).get("version") != manifest["version"]:
                raise RuntimeError("Relocated full-app health/version mismatch")

        def demo(status: int, data: bytes) -> None:
            payload = json.loads(data)
            if status != 200 or len(payload.get("cases", [])) != 3:
                raise RuntimeError("Relocated read-only demo did not serve saved corpus")

        _smoke_local_launcher("rivraq.launcher", location, external,
                              "RIVRAQ_READY_URL=", "/health", health)
        _smoke_local_launcher("rivraq.demo.launcher", location, external,
                              "RIVRAQ_STATIC_DEMO_URL=", "/data.json", demo)

        # Installed test helpers are not copied: package-lock.json must be
        # sufficient to reconstruct a new node_modules from cached tarballs.
        npm = shutil.which("npm")
        if not npm:
            raise RuntimeError("Node/npm is absent: JS fresh install cannot be verified")
        if args.reuse_local_js_test_deps:
            local_modules = PROJECT / "node_modules"
            if not local_modules.is_dir():
                raise RuntimeError("Reuse fallback requested but no installed JS test dependencies exist")
            (location / "rivraq" / "node_modules").symlink_to(
                local_modules, target_is_directory=True)
        else:
            _run([npm, "ci", "--offline", "--ignore-scripts"], location / "rivraq", external)
        # TAP avoids locale-dependent decoding of the Unicode spec reporter on
        # Windows redirected pipes. Assert Node's explicit executed-test count.
        node = shutil.which("node")
        if not node:
            raise RuntimeError("Node is absent after npm installation")
        js_tests = _run([node, "--test", "--test-reporter=tap", "tests/*.cjs"],
                        location / "rivraq", external)
        count_match = re.search(r"^# tests (\d+)\s*$", js_tests, flags=re.MULTILINE)
        node_count = int(count_match.group(1)) if count_match else 0
        if node_count < 9:
            raise RuntimeError("Fewer than nine isolated frontend DOM suites executed")

        isolated = root / "isolated-stdlib-venv"
        venv.EnvBuilder(with_pip=False, system_site_packages=False).create(isolated)
        interpreter = isolated / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        script = """from pathlib import Path
from rivraq.comcat_revisions import official_query,parse_comcat_archive
raw=Path('rivraq/data/comcat_us6000ue3p_superseded_2026-11-29.geojson').read_bytes()
parsed=parse_comcat_archive(raw,official_query('us6000ue3p'),'2026-11-29T22:00:00Z')
assert parsed['distinct_product_versions']==32
from rivraq.science import Geodesic
assert Geodesic is None, 'Fresh stdlib venv unexpectedly inherited GeographicLib'
print('PARSER_ISOLATION_OK')
"""
        standardlib = _run([str(interpreter), "-c", script], location, external)
        if "PARSER_ISOLATION_OK" not in standardlib:
            raise RuntimeError("Fresh isolated parser did not complete")
        print(json.dumps({
            "schema": "rivraq-clean-source-qa-v1",
            "release_sha256": release["sha256"],
            "source_manifest_files_verified": len(manifest["files"]),
            "relocated_python_tests_passed": int(match.group(1)),
            "relocated_js_suites_passed": node_count,
            "node_modules_reinstalled_from_lockfile_offline": not args.reuse_local_js_test_deps,
            "js_test_dependencies_reused_from_current_machine": args.reuse_local_js_test_deps,
            "relocated_full_app_loopback_http_smoke": True,
            "relocated_readonly_demo_loopback_http_smoke": True,
            "python_scientific_parser_isolated_without_third_party_packages": True,
            "fully_fresh_pip_resolution_from_internet": "NOT TESTED",
            "real_chromium_or_physical_device_layout": "NOT TESTED",
        }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
