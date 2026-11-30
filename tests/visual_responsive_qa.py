"""Routed Chromium layout QA, with real page visibility and language checks.

Usage: python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:PORT
Browser emulation is not a replacement for physical-device tests.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys

WIDTHS = (320, 360, 390, 430, 768, 1024, 1440, 1920)
ROUTES = ("/", "/explore", "/compare", "/history", "/passport", "/lab", "/verify", "/research")
PANELS = {
    "/": (".opening", "#answer", ".overview-paths"),
    "/explore": ("#explore", "#map-surface", ".event-card"),
    "/compare": ("#compare", ".comparison-card"),
    "/history": ("#product-history", ".version-control-bar"),
    "/passport": ("#passport-page", "#passport-stage"),
    "/lab": ("#lab-page", "#data-lab"),
    "/verify": ("#verify",),
    "/research": ("#research",),
}


def main() -> int:
    if len(sys.argv) != 2 or not sys.argv[1].startswith("http://127.0.0.1:"):
        print("Usage: python -m rivraq.tests.visual_responsive_qa http://127.0.0.1:<port>")
        return 2
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("BROWSER QA UNAVAILABLE: Playwright is not installed; no viewport tests executed.")
        return 2
    base = sys.argv[1]
    cases = {(route,width,lang) for route in ROUTES for width in WIDTHS for lang in ("en","ar")}
    selected_route=os.getenv("RIVRAQ_QA_ROUTE")
    if selected_route: cases={case for case in cases if case[0]==selected_route}
    selected_width=os.getenv("RIVRAQ_QA_WIDTH")
    if selected_width: cases={case for case in cases if case[1]==int(selected_width)}
    problems = []
    out = Path(os.getenv("RIVRAQ_QA_DIR", "RIVRAQ_QA_RESPONSIVE")).resolve()
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True,
                executable_path=os.getenv("RIVRAQ_BROWSER_EXECUTABLE") or None,
                args=["--no-sandbox", "--disable-dev-shm-usage"])
        except Exception as error:
            print("BROWSER QA UNAVAILABLE: Chromium could not start; no viewport tests executed.")
            print(str(error).split("Browser logs:")[0][:240])
            return 2
        out.mkdir(parents=True, exist_ok=True)
        for route,width,lang in sorted(cases):
            page = browser.new_page(viewport={"width":width,"height":900},device_scale_factor=1)
            page.route("https://**/*",lambda request:request.abort())
            try:
                page.goto(base+route,wait_until="domcontentloaded",timeout=15_000)
                page.wait_for_function("window.RivraqPages && window.RivraqPages.getCurrent() === location.pathname.replace(/^\\//,'').replace(/^$/,'overview')",timeout=10_000)
                if route == "/explore":
                    page.locator("#view-offline").click(timeout=10_000)
                if lang == "ar":
                    page.locator("#language-toggle").click(timeout=10_000)
                if route == "/passport":
                    page.wait_for_function("document.querySelectorAll('#impact-claim-select option').length === 8", timeout=10_000)
                    if page.locator("#impact-graph .impact-source").count() < 1:
                        problems.append(f"{route} {width}px/{lang}: no rendered evidence impact dependencies")
                    if page.locator("#capture-v2-fields .capture-v2-field").count() < 7:
                        problems.append(f"{route} {width}px/{lang}: V2 capture metadata absent")
                    if "Claim inspection unavailable" in page.locator("#passport-status").inner_text():
                        problems.append(f"{route} {width}px/{lang}: passport failed to render after language toggle")
                if route == "/research":
                    page.wait_for_function("document.querySelectorAll('.corpus-v2-stat').length === 6", timeout=10_000)
                    if "128" not in page.locator("#corpus-v2-content").inner_text():
                        problems.append(f"{route} {width}px/{lang}: frozen evaluation missing")
                page.evaluate("window.scrollTo(0,0)")
                page.wait_for_timeout(100)
                details = page.evaluate("""(selectors) => {
                    const vw=document.documentElement.clientWidth;
                    const entries=selectors.map(selector=>{
                        const el=document.querySelector(selector);
                        if (!el)return {selector,error:'missing'};
                        const r=el.getBoundingClientRect();
                        return {selector,left:Math.round(r.left),right:Math.round(r.right),
                            width:Math.round(r.width),height:Math.round(r.height)};
                    });
                    const overflow=[...document.querySelectorAll('body *')].filter(el=>{
                        if(el.closest('.page-scene:not(.is-active)'))return false;
                        const r=el.getBoundingClientRect(),s=getComputedStyle(el);
                        return r.width>0&&s.display!=='none'&&s.visibility!=='hidden'&&
                            s.position!=='fixed'&&s.position!=='absolute'&&r.right>vw+2&&r.left>=0;
                    }).slice(0,12).map(el=>({tag:el.tagName,className:String(el.className).slice(0,55)}));
                    return {width:vw,scrollWidth:document.documentElement.scrollWidth,
                        direction:document.documentElement.dir,entries,overflow,
                        mapCoordinates:document.querySelector('#map-coordinate').textContent,
                        planet:document.querySelector('#hero-planet-scene').getBoundingClientRect().width};
                }""", (".topbar",".site-main",".route-heading",*PANELS[route]))
                if details["scrollWidth"] > width+2:
                    problems.append(f"{route} {width}px/{lang}: horizontal scroll {details['scrollWidth']}")
                for rect in details["entries"]:
                    if "error" in rect or rect["width"] < 100 or rect["height"] < 1:
                        problems.append(f"{route} {width}px/{lang}: hidden/missing {rect}")
                    elif rect["left"] < -3 or rect["right"] > width+3:
                        problems.append(f"{route} {width}px/{lang}: overflow {rect}")
                if details["direction"] != ("rtl" if lang=="ar" else "ltr"):
                    problems.append(f"{route} {width}px/{lang}: incorrect reading direction")
                if "NaN" in details["mapCoordinates"]:
                    problems.append(f"{route} {width}px/{lang}: invalid coordinates")
                if route=="/" and details["planet"]<180:
                    problems.append(f"{route} {width}px/{lang}: 3D planet frame too small")
                if route == "/":
                    overlaps = page.evaluate("""() => {
                        return ['.hero-planet-caption','.hero-brief'].flatMap(obstacle=>{
                        const caption=document.querySelector(obstacle).getBoundingClientRect();
                        return ['.hero-actions','.hero-copy p'].filter(selector=>{
                            const r=document.querySelector(selector).getBoundingClientRect();
                            return Math.min(r.right,caption.right)-Math.max(r.left,caption.left)>3 &&
                                Math.min(r.bottom,caption.bottom)-Math.max(r.top,caption.top)>3;
                        }).map(selector=>`${obstacle} / ${selector}`);
                        });
                    }""")
                    if overlaps:
                        problems.append(f"{route} {width}px/{lang}: hero content overlaps {overlaps}")
                filename=f"rivraq_{route.strip('/') or 'overview'}_{width}_{lang}"
                page.screenshot(path=str(out / (filename+".png")),full_page=width in (390,1440))
                (out / (filename+".json")).write_text(json.dumps(details,indent=2),encoding="utf-8")
                if route=="/" and width==390 and lang=="en":
                    page.locator('a[data-page-link="history"]:visible').first.click()
                    if not page.locator('#route-title').evaluate('el=>document.activeElement===el'):
                        problems.append("Keyboard focus did not move to the new route heading")
                print(f"PASS {filename}: document width={details['scrollWidth']}")
            except Exception as error:
                problems.append(f"{route} {width}px/{lang}: browser exception {str(error)[:175]}")
            finally:
                page.close()
        browser.close()
    for error in problems: print("FAIL",error)
    print(f"QA {len(cases)} routed viewport cases; artifacts={out}; problems={len(problems)}")
    return bool(problems)


if __name__ == "__main__":
    raise SystemExit(main())
