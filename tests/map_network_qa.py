"""Optional real-Chromium proof that map tiles activate only in Explore.

Start local RIVRAQ, then run:
    RIVRAQ_BROWSER_EXECUTABLE=/path/to/chromium \
        python -m rivraq.tests.map_network_qa http://127.0.0.1:PORT

External HTTPS is intentionally aborted. We verify attempted requests and
local state transitions, not actual tile-provider availability.
"""
from __future__ import annotations

import os
import sys


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http://127.0.0.1:"):
        print("Usage: python -m rivraq.tests.map_network_qa http://127.0.0.1:PORT")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("UNAVAILABLE: Playwright Chromium is required")
        return 2
    with sync_playwright() as playwright:
        try:
            browser=playwright.chromium.launch(headless=True,
                executable_path=os.getenv("RIVRAQ_BROWSER_EXECUTABLE") or None,
                args=["--no-sandbox", "--disable-dev-shm-usage"])
        except Exception as error:
            print("UNAVAILABLE: Chromium cannot launch:",str(error)[:170])
            return 2
        page=browser.new_page(viewport={"width":1440,"height":900})
        history_page=browser.new_page(viewport={"width":390,"height":900})
        history_requests=[]
        history_page.on("request",lambda request: history_requests.append(request.url))
        requests=[]
        page.on("request",lambda request: requests.append(request.url) if request.url.startswith("https://") else None)
        page.route("https://**/*",lambda route:route.abort())
        # Explicitly SYNTHETIC empty style: tests actual rendered layer
        # visibility without pretending to have fetched geographic tiles.
        page.route("https://tiles.openfreemap.org/styles/fiord", lambda route: route.fulfill(
            status=200, content_type="application/json",
            body='{"version":8,"sources":{},"layers":[{"id":"synthetic-qa-background","type":"background","paint":{"background-color":"#192e43"}}]}'))
        try:
            history_page.goto(sys.argv[1]+"/history",wait_until="domcontentloaded")
            history_page.wait_for_function("window.RivraqPages && window.RivraqPages.getCurrent()==='history'")
            history_page.wait_for_timeout(250)
            if any("/static/data/land.geojson" in url for url in history_requests):
                raise AssertionError("History loaded 1.6MB of unrelated globe geography")
            page.goto(sys.argv[1],wait_until="domcontentloaded")
            page.wait_for_function("window.RivraqPages && window.RivraqPages.getCurrent()==='overview'")
            page.wait_for_timeout(650)
            if requests:
                raise AssertionError(f"Overview unexpectedly contacted external hosts: {requests[:3]}")
            page.locator('a[data-page-link="explore"]:visible').first.click()
            page.wait_for_function("window.RivraqPages.getCurrent()==='explore'")
            page.wait_for_timeout(1500)
            expected=("tiles.openfreemap.org", "tiles.versatiles.org", "tile.openstreetmap.org")
            if not any(any(host in url for host in expected) for url in requests):
                raise AssertionError(f"Explore did not request a real map provider: {requests[:3]}")
            page.wait_for_function("window.RivraqAtlas.getStage()==='online'", timeout=10000)
            if page.locator('#geo-svg').evaluate("el=>getComputedStyle(el).display") != 'none':
                raise AssertionError("Offline SVG is still rendered over the online projection")
            page.locator('a[data-page-link="overview"]:visible').first.click()
            if page.evaluate("window.RivraqAtlas.getStage()") != "offline":
                raise AssertionError("Leaving Explore did not suspend the online map")
            page.locator('a[data-page-link="explore"]:visible').first.click()
            page.locator("#view-offline").click()
            if page.evaluate("window.RivraqAtlas.getStage()") != "offline":
                raise AssertionError("Offline selection did not clear online map state")
            if not page.locator('#geo-svg').is_visible():
                raise AssertionError("Offline SVG did not return after disconnecting")
            page.locator('a[data-page-link="overview"]:visible').first.click()
            if page.locator("#hero-planet-scene").evaluate("node=>node.getBoundingClientRect().width") < 180:
                raise AssertionError("Returning home did not restore the globe frame")
            print("PASS · History skips heavy geography; Overview has no external tiles; online/offline projection visibility, suspension and globe return work. Online readiness uses an explicitly SYNTHETIC background style, not geographic provider availability.")
        except Exception as error:
            print("FAIL ·",error)
            return 1
        finally:
            browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
