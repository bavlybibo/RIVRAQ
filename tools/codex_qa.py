"""Fail-closed, source-safe Codex QA runner with optional real browser gate.

From the parent of rivraq/: python -m rivraq.tools.codex_qa --visual --require-visual
From rivraq/: python -m tools.codex_qa --visual --require-visual

Results are written to a unique directory outside the tracked project.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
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


PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
BLOCKED_CODE = 2
VISUAL_NAMES = {"chromium_route_layout", "chromium_map_lifecycle", "chromium_interactions"}


def status_for_returncode(name: str, returncode: int) -> str:
    if returncode == 0:
        return "PASS"
    if name in VISUAL_NAMES and returncode == BLOCKED_CODE:
        return "BLOCKED"
    return "FAIL"


def _execute(name: str, command: list[str], *, cwd: Path, folder: Path,
             env: dict[str, str], timeout: int) -> dict:
    print(f"RUN  {name}", flush=True)
    started = time.monotonic()
    try:
        completed = subprocess.run(command, cwd=cwd, env=env, timeout=timeout,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                   text=True, errors="replace", check=False)
        exit_code = completed.returncode
        output = completed.stdout
    except subprocess.TimeoutExpired as error:
        exit_code = -1
        output = (error.stdout or b"")
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        output += f"\nTIMEOUT: exceeded {timeout} seconds\n"
    except OSError as error:
        exit_code = -1
        output = f"Unable to execute command: {error.__class__.__name__}: {error}\n"
    (folder / f"{name}.log").write_text(output, encoding="utf-8")
    result = {
        "name": name, "status": status_for_returncode(name, exit_code),
        "exit_code": exit_code, "duration_seconds": round(time.monotonic() - started, 2),
        "log": f"{name}.log", "command": command,
        "last_lines": output.splitlines()[-12:],
    }
    print(f"{result['status']:<7} {name} ({result['duration_seconds']}s)", flush=True)
    return result


def _start_local_server(env: dict[str, str]) -> tuple[subprocess.Popen, str]:
    process = subprocess.Popen(
        [sys.executable, "-m", "rivraq.launcher", "--no-browser"],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, errors="replace", bufsize=1,
    )
    messages: queue.Queue[str] = queue.Queue()

    def reader() -> None:
        assert process.stdout is not None
        for line in process.stdout:
            messages.put(line)

    threading.Thread(target=reader, daemon=True).start()
    deadline = time.monotonic() + 18
    lines: list[str] = []
    try:
        url = None
        while time.monotonic() < deadline and process.poll() is None:
            try:
                line = messages.get(timeout=0.2)
            except queue.Empty:
                continue
            lines.append(line.rstrip())
            match = re.search(r"RIVRAQ_READY_URL=(http://127\.0\.0\.1:\d+)", line)
            if match:
                url = match.group(1)
                break
        if not url:
            raise RuntimeError("Local app did not announce a reserved localhost port: "
                               + " | ".join(lines[-5:]))
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError("Local app terminated during health check")
            try:
                with urlopen(url + "/health", timeout=1) as reply:
                    if reply.status == 200:
                        return process, url
            except OSError:
                time.sleep(0.15)
        raise RuntimeError("Local app health check timed out")
    except Exception:
        _stop_server(process)
        raise


def _stop_server(process: subprocess.Popen) -> None:
    if process.poll() is None:
        process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--visual", action="store_true", help="Run actual Chromium screenshot and map tests")
    parser.add_argument("--require-visual", action="store_true", help="A missing browser is a failed release gate")
    parser.add_argument("--out", type=Path, default=ROOT / "RIVRAQ_CODEX_QA",
                        help="Parent folder for uniquely named QA runs (outside the source repository)")
    arguments = parser.parse_args(argv)
    if arguments.require_visual and not arguments.visual:
        parser.error("--require-visual also needs --visual")
    output_root = arguments.out.resolve()
    if output_root == PROJECT or PROJECT in output_root.parents:
        parser.error("QA output must be outside the tracked rivraq project (avoids shipping screenshots)")
    run_id = datetime.now(timezone.utc).strftime("run-%Y%m%dT%H%M%SZ") + f"-{os.getpid()}"
    folder = output_root / run_id
    folder.mkdir(parents=True, exist_ok=False)

    report = {
        "schema": "rivraq-codex-qa-v1", "run_id": run_id,
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "project": "RIVRAQ", "qa_mode": "visual_required" if arguments.require_visual
        else "visual_optional" if arguments.visual else "engineering_only",
        "scientific_external_validation": "NOT TESTED — human review and prospective holdout separate",
        "physical_mobile_device": "NOT TESTED",
        "visual_browser_is_real_only_when_chromium_checks_pass": True,
        "steps": [],
    }
    with tempfile.TemporaryDirectory(prefix="rivraq-codex-qa-") as private_dir:
        env = {**os.environ, "RIVRAQ_DATA_DIR": private_dir}
        checks = [
            ("python_science_security", [sys.executable, "-m", "unittest", "discover",
                                          "-s", "rivraq/tests", "-q"], ROOT, 240),
            ("node_dom", [shutil.which("npm") or "npm", "test"], PROJECT, 180),
            ("real_http_smoke", [sys.executable, "-m", "rivraq.tests.smoke_browser"], ROOT, 90),
        ]
        for name, command, cwd, timeout in checks:
            report["steps"].append(_execute(name, command, cwd=cwd,
                                            folder=folder, env=env, timeout=timeout))
        if arguments.visual:
            try:
                server, base = _start_local_server(env)
            except Exception as error:
                report["steps"].append({"name": "local_visual_server", "status": "FAIL",
                                        "reason": f"{type(error).__name__}: {error}"})
                for name in sorted(VISUAL_NAMES):
                    report["steps"].append({"name": name, "status": "BLOCKED",
                                            "reason": "Cannot start the local app for browser QA"})
            else:
                try:
                    visual_env = {**env, "RIVRAQ_QA_DIR": str(folder / "viewport_screenshots")}
                    for name, module, limit in (
                        ("chromium_route_layout", "rivraq.tests.visual_responsive_qa", 480),
                        ("chromium_map_lifecycle", "rivraq.tests.map_network_qa", 100),
                        ("chromium_interactions", "rivraq.tests.interaction_qa", 180),
                    ):
                        stage_env = ({**visual_env, "RIVRAQ_QA_DIR": str(folder / "interaction_screenshots")}
                                     if name == "chromium_interactions" else visual_env)
                        report["steps"].append(_execute(
                            name, [sys.executable, "-m", module, base],
                            cwd=ROOT, folder=folder, env=stage_env, timeout=limit))
                finally:
                    _stop_server(server)
        else:
            report["steps"].extend({"name": name, "status": "NOT_RUN",
                                    "reason": "Pass --visual to execute real Chromium QA"}
                                   for name in sorted(VISUAL_NAMES))

    failures = [step for step in report["steps"] if step["status"] == "FAIL"]
    blockers = [step for step in report["steps"] if step["status"] == "BLOCKED"]
    report["overall"] = ("FAIL" if failures else
                         "BLOCKED" if blockers and arguments.require_visual else
                         "PARTIAL_BROWSER_BLOCKED" if blockers else "PASS_ENGINEERING_ONLY"
                         if not arguments.visual else "PASS_VISUAL_AND_ENGINEERING")
    report["finished_utc"] = datetime.now(timezone.utc).isoformat()
    (folder / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False,
                                                    indent=2) + "\n", encoding="utf-8")
    latest = {"run_id": run_id, "report": str(folder / "REPORT.json"),
              "overall": report["overall"], "finished_utc": report["finished_utc"]}
    (output_root / "LATEST_REPORT.json").write_text(json.dumps(latest, indent=2) + "\n",
                                                     encoding="utf-8")
    print(f"CODEX_QA={report['overall']} REPORT={folder / 'REPORT.json'}", flush=True)
    if failures:
        return 1
    if blockers and arguments.require_visual:
        return BLOCKED_CODE
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
