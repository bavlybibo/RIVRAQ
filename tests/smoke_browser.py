"""Manual live-process smoke/Chromium screenshot QA, not a unit test.

From ZIP root: python -m rivraq.tests.smoke_browser
This checks a real HTTP process with loopback port; renders a screenshot only
if Chromium is installed in the environment. Does not require USGS network.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from rivraq import __version__


def main() -> int:
    with tempfile.TemporaryDirectory() as private_data:
        env = {**os.environ, "RIVRAQ_DATA_DIR": private_data}
        server = subprocess.Popen(
            [sys.executable, "-m", "rivraq.launcher", "--no-browser"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, bufsize=1, env=env,
        )
        try:
            line = server.stdout.readline()
            found = re.search(r"RIVRAQ_READY_URL=(http://127\.0\.0\.1:\d+)", line)
            if not found:
                raise RuntimeError(f"Server didn't provide expected ready URL: {line}")
            base = found.group(1)
            for _ in range(50):
                try:
                    with urlopen(base + "/health", timeout=.5) as reply:
                        if reply.status == 200:
                            break
                except OSError:
                    time.sleep(.1)
            else:
                raise RuntimeError("Server health check timed out")

            def get_json(route: str):
                return json.loads(urlopen(base + route, timeout=3).read())

            homepage = urlopen(base, timeout=3).read().decode("utf-8")
            assert "Natural Earth" in homepage and 'id="mode-saved"' in homepage
            assert "Truth needs" in homepage and 'id="copy-reference"' in homepage
            assert 'id="leaflet-map"' in homepage and 'id="view-raster"' in homepage
            assert 'id="catalog-workbench"' in homepage
            assert 'aria-label="Project pages"' in homepage
            assert 'id="route-heading"' in homepage and 'id="passport-page"' in homepage and 'id="lab-page"' in homepage
            assert 'id="run-tamper-check"' in homepage
            assert 'id="hero-globe-canvas"' in homepage and 'id="semantic-panel"' in homepage
            assert 'id="method-ledger"' in homepage
            assert 'id="product-history"' in homepage and 'id="version-chain-list"' in homepage
            assert 'id="version-original-link"' in homepage and 'id="version-raw-link"' in homepage
            assert 'id="passport-stage"' in homepage and 'id="passport-file"' in homepage
            assert 'id="answer"' in homepage and 'id="language-toggle"' in homepage
            assert 'href="/static/evidence_atlas.css"' in homepage
            assert 'src="/static/evidence_atlas.js"' in homepage
            assert get_json("/health")["version"] == __version__
            for route in ("/explore","/compare","/history","/passport","/lab","/verify","/research"):
                assert 'id="route-heading"' in urlopen(base + route,timeout=3).read().decode("utf-8")
            assert 'function go(page' in urlopen(base + "/static/page_router.js",timeout=3).read().decode("utf-8")
            assert '.experience-rail' in urlopen(base + "/static/experience_pages.css",timeout=3).read().decode("utf-8")
            assert len(urlopen(base + "/static/hero_globe.js", timeout=3).read()) > 5_000
            assert len(urlopen(base + "/static/product_history.js", timeout=3).read()) > 7_000
            assert len(urlopen(base + "/static/revision_phase.css", timeout=3).read()) > 10_000
            assert len(urlopen(base + "/static/passport_phase.css", timeout=3).read()) > 10_000
            assert len(urlopen(base + "/static/human_experience.css", timeout=3).read()) > 10_000
            assert len(urlopen(base + "/static/human_experience.js", timeout=3).read()) > 10_000
            art=urlopen(base + "/static/evidence_world.svg", timeout=3).read()
            assert art.startswith(b'<svg') and len(art)>5_000 and b'right-stream' in art
            assert len(urlopen(base + "/static/vendor/leaflet/leaflet.js", timeout=3).read()) > 100_000
            basemap = get_json("/static/data/land.geojson")
            assert basemap["type"] == "FeatureCollection" and len(basemap["features"]) > 1_000
            assert get_json("/api/demo")["synthetic"]
            real = get_json("/api/official-curated")
            assert real["event_id"] == "us6000ue97" and real["comparison"] is None
            assert real["snapshots"][0]["observation_context"]["station_count"] == 52
            assert real["scientific_core_v2"]["schema"] == "rivraq-scientific-core-v2"
            assert {p["type"] for p in real["snapshots"][0]["product_provenance"]} == {"origin", "phase-data"}
            assert not real["claim_admissibility"]["real_source_revision_observed"]["admissible"]
            quality=get_json("/api/research/quality")
            assert quality["events"]==86 and quality["valid_geo_point_rows"]==86
            assert quality["valid_event_and_update_time_pairs"]==86 and quality["updated_before_event_time_rows"]==0
            catalog = get_json("/api/research/catalog")
            assert catalog["mapped_rows"] == 86 and len(catalog["events"]) == 86
            assert catalog["raw_sha256"] == get_json("/api/research/quality")["raw_sha256"]
            corpus = get_json("/api/research/corpus")
            audit = get_json("/api/research/claim-reference")
            assert corpus["pinned_source_responses"] == 5 and corpus["units"]["product_versions"] == 71
            assert audit["cases"] == 16 and audit["claim_judgments"] == 128 and audit["mismatched_verdicts"] == 0
            cases = get_json("/api/comcat/cases")["curated_cases"]
            assert len(cases) == 3 and sum(c["superseded_product_versions"] for c in cases) == 38
            assert sum(c["genuine_version_chains"] for c in cases) == 15
            history = get_json("/api/comcat/case/us6000ue3p")
            assert history["raw_sha256"] == "766eee06965a9280067ab64029037ad94747f16a106ed40712b1196cdfe402e5"
            assert history["genuine_version_chains"] == 8
            origin = next(c for c in history["chains"] if c["source"] == "us" and c["type"] == "origin")
            assert [v["reported_properties"]["depth"] for v in origin["versions"]] == ["188.422", "191"]
            assert 5.8 < origin["adjacent_transitions"][0]["reported_origin_separation"]["reported_surface_separation_km"] < 6.0
            selected = urlencode({"view":"curated","source":"us","product_type":"origin",
                                  "code":origin["code"],"update_millis":origin["versions"][-1]["update_millis"]})
            claims = get_json("/api/passport/us6000ue3p?" + selected)
            assert claims["schema"] == "rivraq-claim-evidence-passport-v2"
            assert claims["capture_metadata"]["http_status_recorded"] is None
            assert len(claims["evidence_impact_graph"]["nodes"]) == 17
            assert claims["verdict_counts"]["SUPPORTED"] == 4
            assert claims["verdict_counts"]["WITHHELD"] == 4
            assert any(c["id"] == "statistically_significant_relocation" and c["verdict"] == "WITHHELD"
                       for c in claims["claims"])
            passport_zip = urlopen(base + "/api/passport/bundle/us6000ue3p?" + selected,timeout=3).read()
            verified_passport = json.loads(urlopen(Request(base + "/api/passport/verify",
                data=passport_zip,headers={"Content-Type":"application/zip"},method="POST"),timeout=3).read())
            assert verified_passport["integrity"] == "PASS" and verified_passport["claim_recomputation"] == "PASS"
            assert verified_passport["claims_checked"] == 8 and verified_passport["signer_trusted_by_local_anchor"]
            assert not history["claim_gates"]["old_whole_event_snapshots_reconstructed"]
            original = urlopen(base + "/api/comcat/raw/us6000ue3p", timeout=3).read()
            import hashlib
            assert hashlib.sha256(original).hexdigest() == history["raw_sha256"]
            bundle = urlopen(base + "/api/capsule/curated", timeout=3).read()
            verify_req = Request(base + "/api/verify", data=bundle, method="POST")
            verified = json.loads(urlopen(verify_req, timeout=3).read())
            assert verified["integrity"] == "PASS" and verified["signer_trusted_by_local_anchor"]
            assert verified["scientific_core_v2_verified"]
            challenge = get_json("/api/verification-challenge")
            assert challenge["original_integrity"] == "PASS" and challenge["tampered_integrity"].startswith("REJECTED")
            print(f"REAL HTTP SMOKE PASS: v{__version__} 8 deep-link routes, local API, corpus/reference, V2 signed passport, globe and offline verifier")

            browser = os.getenv("RIVRAQ_BROWSER_EXECUTABLE") or shutil.which("chromium") or shutil.which("google-chrome")
            if browser and os.getenv("RIVRAQ_SMOKE_SCREENSHOT") == "1":
                screenshot = Path("RIVRAQ_UI_QA_1440.png").resolve()
                command = [browser, "--headless=new", "--no-sandbox", "--disable-gpu",
                           "--disable-dev-shm-usage", "--hide-scrollbars", "--window-size=1440,1300",
                           f"--screenshot={screenshot}", "--virtual-time-budget=4500", base]
                try:
                    done = subprocess.run(command, timeout=35, capture_output=True, text=True)
                    if done.returncode != 0 or not screenshot.exists():
                        print(f"OPTIONAL CHROMIUM SCREENSHOT UNAVAILABLE: {done.stderr[-250:]}")
                    else:
                        print(f"OPTIONAL CHROMIUM SCREENSHOT: {screenshot} ({screenshot.stat().st_size:,} bytes)")
                except (subprocess.TimeoutExpired, OSError) as error:
                    print(f"OPTIONAL CHROMIUM SCREENSHOT UNAVAILABLE: {type(error).__name__}; HTTP smoke remains valid")
            else:
                print("OPTIONAL SCREENSHOT NOT REQUESTED: use visual_responsive_qa for routed browser QA")
            return 0
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    raise SystemExit(main())
