"""Real Chromium journeys, reduced motion and fallbacks; no USGS acquisition.

Synthetic uploads and simulated HTTP failures are explicitly test scenarios.
Optional --online-map permits only one normal visible provider viewport.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import time
import traceback
from urllib.parse import urlsplit
import zipfile


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('--online-map', action='store_true')
    args = parser.parse_args(argv)
    if not args.base.startswith('http://127.0.0.1:'):
        parser.error('Use a loopback-only test instance with isolated RIVRAQ_DATA_DIR')
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('BLOCKED: Playwright is unavailable')
        return 2
    out = Path(os.environ.get('RIVRAQ_QA_DIR', 'RIVRAQ_INTERACTION_QA')).resolve()
    out.mkdir(parents=True, exist_ok=True)
    results = []

    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True,
                executable_path=os.environ.get('RIVRAQ_BROWSER_EXECUTABLE') or None)
        except Exception as error:
            print('BLOCKED: real Chromium could not start:', str(error)[:200])
            return 2

        def nav(page, route):
            target = route.strip('/') or 'overview'
            page.locator(f'a[data-page-link="{target}"]:visible').first.click()
            page.wait_for_function('(target)=>window.RivraqPages.getCurrent()===target', arg=target)

        for width in (390, 1440):
            for language in ('en', 'ar'):
                name = f'journey-{width}-{language}'
                context = browser.new_context(viewport={'width': width, 'height': 900}, reduced_motion='reduce')
                context.add_init_script(f"localStorage.setItem('rivraq-ui-language','{language}')")
                context.add_init_script("""window.__glDraws=0;
                    const getContext=HTMLCanvasElement.prototype.getContext;
                    HTMLCanvasElement.prototype.getContext=function(...args){
                        const context=getContext.apply(this,args);
                        if(context && args[0]==='webgl' && !context.__counted){
                            const draw=context.drawElements.bind(context);context.__counted=true;
                            context.drawElements=(...values)=>{window.__glDraws++;return draw(...values);};
                        }return context;
                    };""")
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.route('https://**/*', lambda route: route.abort())
                try:
                    page.goto(args.base, wait_until='networkidle')
                    page.wait_for_function("document.querySelector('#hero-reported-mag').textContent.includes('5')")
                    page.wait_for_timeout(250)
                    before = page.evaluate('window.__glDraws')
                    page.wait_for_timeout(300)
                    assert page.evaluate('window.__glDraws') == before, 'reduced-motion globe keeps drawing'
                    assert page.evaluate("document.getAnimations().filter(a=>a.playState==='running' && a.effect.getTiming().iterations===Infinity).length") == 0
                    metrics = page.evaluate("""({resourceBytes:performance.getEntriesByType('resource').reduce((n,r)=>n+r.transferSize,0),
                        jsHeapBytes:performance.memory?.usedJSHeapSize ?? null,glDraws:window.__glDraws})""")
                    page.screenshot(path=str(out / f'{name}-home.png'), full_page=True)

                    # Enter activates a real route link; navigation transfers focus.
                    link = page.locator('a[data-page-link="history"]:visible').first
                    link.focus()
                    page.keyboard.press('Enter')
                    page.wait_for_function("window.RivraqPages.getCurrent()==='history'")
                    assert page.locator('#route-title').evaluate('el=>el===document.activeElement')
                    page.locator('.version-version-step').first.click()
                    nav(page, '/passport')
                    page.wait_for_function("document.querySelectorAll('.passport-claim').length===8")
                    # Restore the later version, then export and replay exact bytes.
                    nav(page, '/history')
                    page.locator('.version-version-step').last.click()
                    nav(page, '/passport')
                    page.wait_for_function("document.querySelector('#passport-bundle-link').getAttribute('href')?.includes('passport_version=4')")
                    with page.expect_download() as download_info:
                        page.locator('#passport-bundle-link').click()
                    bundle = Path(download_info.value.path()).read_bytes()
                    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
                        passport = json.loads(archive.read('passport.json'))
                        assert hashlib.sha256(archive.read('source/comcat-original.geojson')).hexdigest() == passport['original_response']['sha256']
                    page.locator('#passport-file').set_input_files({'name':'saved-passport.zip','mimeType':'application/zip','buffer':bundle})
                    page.wait_for_function("document.querySelector('#passport-verification-result').textContent.startsWith('VERIFIED')")
                    page.screenshot(path=str(out / f'{name}-passport.png'), full_page=True)

                    nav(page, '/explore')
                    page.locator('#view-offline').click()
                    page.wait_for_function("document.querySelectorAll('#map-land path').length>0")
                    initial_scale = page.locator('#map-scale').inner_text()
                    page.locator('#zoom-in').click()
                    assert page.locator('#map-scale').inner_text() != initial_scale
                    page.locator('#map-reset').click()
                    assert '26.338' in page.locator('#map-coordinate').inner_text(), 'source latitude missing'
                    assert '127.343' in page.locator('#map-coordinate').inner_text(), 'source longitude missing'
                    assert page.locator('#map-coordinate').evaluate("el=>getComputedStyle(el).direction") == 'ltr'

                    # No real USGS request: deliberately simulated unavailable source.
                    page.route('**/api/usgs/fetch', lambda route: route.fulfill(status=503,
                        content_type='application/json', body=json.dumps({'detail':'SYNTHETIC QA: source unavailable; no substitute data used'})))
                    page.locator('#mode-live').click()
                    page.locator('#event-id').fill('usQAOFFLINE')
                    page.locator('#fetch-usgs').click()
                    page.wait_for_function("document.querySelector('#source-message').classList.contains('error')")
                    nav(page, '/')
                    assert page.locator('#human-event').inner_text() == '—', 'stale conclusion survived workflow switch'
                    page.screenshot(path=str(out / f'{name}-empty.png'), full_page=True)
                    nav(page, '/explore')
                    page.locator('#mode-import').click()
                    page.locator('#import-geojson').set_input_files({'name':'invalid.geojson','mimeType':'application/json','buffer':b'not-json'})
                    page.wait_for_function("document.querySelector('#source-message').classList.contains('error')")
                    # Explicitly fictional imports test method incompatibility in the rendered UI.
                    event = {'type':'Feature','id':f'RIVRAQ-QA-{os.getpid()}-{width}-{language}',
                             'geometry':{'type':'Point','coordinates':[127.3433,26.3381,None]},
                             'properties':{'mag':5.1,'magType':'mb','place':'SYNTHETIC QA INPUT',
                                           'time':1741594440000,'updated':1741594440000}}
                    for magnitude, method in ((5.1,'mb'),(5.5,'mww')):
                        event['properties'].update(mag=magnitude,magType=method,updated=event['properties']['updated']+1000)
                        page.locator('#import-geojson').set_input_files({'name':'SYNTHETIC-QA.geojson','mimeType':'application/json','buffer':json.dumps(event).encode()})
                        page.wait_for_function('(mag)=>Number(document.querySelector("#event-mag").textContent)===mag', arg=magnitude)
                    nav(page, '/compare')
                    assert page.locator('#magnitude-delta').inner_text() == 'Withheld'
                    assert page.locator('#depth-delta').inner_text() == 'Withheld'
                    page.screenshot(path=str(out / f'{name}-method-mismatch-SYNTHETIC.png'), full_page=True)
                    nav(page, '/explore')
                    with page.expect_download() as download_info:
                        page.locator('#download-capsule').click()
                    capsule = Path(download_info.value.path()).read_bytes()
                    nav(page, '/verify')
                    # Hidden native input must give its visible label a focus ring.
                    page.locator('#download-key').focus()
                    page.keyboard.press('Tab')
                    assert page.locator('#capsule-file').evaluate('el=>el===document.activeElement')
                    assert page.locator('.file-target').evaluate("el=>parseFloat(getComputedStyle(el).outlineWidth)") >= 2
                    page.screenshot(path=str(out / f'{name}-keyboard-focus.png'))
                    page.locator('#capsule-file').set_input_files({'name':'saved-capsule.zip','mimeType':'application/zip','buffer':capsule})
                    page.wait_for_function("document.querySelector('#verification-result').classList.contains('verification-pass')")
                    page.locator('#capsule-file').set_input_files({'name':'corrupted.zip','mimeType':'application/zip','buffer':b'not-a-zip'})
                    page.wait_for_function("document.querySelector('#verification-result').classList.contains('verification-fail')")
                    page.locator('#run-tamper-check').click()
                    page.wait_for_function("document.querySelector('#tamper-result').textContent.includes('REJECTED')")
                    page.screenshot(path=str(out / f'{name}-rejected.png'), full_page=True)
                    # Hold the initial source request to inspect actual loading,
                    # then fail it explicitly: neither state may retain a claim.
                    pending = []
                    page.route('**/api/official-curated', lambda route: pending.append(route))
                    page.goto(args.base, wait_until='domcontentloaded')
                    page.wait_for_function("document.querySelector('#human-source-state').textContent.match(/LOADING SOURCE|جارٍ التحميل/)")
                    assert page.locator('#human-event').inner_text() == '—'
                    page.screenshot(path=str(out / f'{name}-loading.png'), full_page=True)
                    assert len(pending) == 1
                    pending[0].fulfill(status=503, content_type='application/json',
                        body=json.dumps({'detail':'SYNTHETIC QA: initial source unavailable'}))
                    page.wait_for_function("document.querySelector('#human-source-state').textContent.match(/SOURCE UNAVAILABLE|المصدر غير متاح/)")
                    assert page.locator('#hero-reported-mag').inner_text() == '—'
                    page.screenshot(path=str(out / f'{name}-source-unavailable.png'), full_page=True)
                    assert not errors, errors
                    results.append({'name':name,'status':'PASS','measurements':metrics,'fixture_scope':'SYNTHETIC uploads/failure; archived passport source untouched'})
                except Exception as error:
                    page.screenshot(path=str(out / f'{name}-FAIL.png'), full_page=True)
                    results.append({'name':name,'status':'FAIL','error':str(error),'traceback':traceback.format_exc(),'page_errors':errors})
                finally:
                    context.close()

        fallback = playwright.chromium.launch(headless=True, args=['--disable-webgl'],
            executable_path=os.environ.get('RIVRAQ_BROWSER_EXECUTABLE') or None)
        try:
            for language in ('en','ar'):
                page = fallback.new_page(viewport={'width':390,'height':900})
                page.route('https://**/*', lambda route: route.abort())
                page.goto(args.base, wait_until='networkidle')
                if language == 'ar': page.locator('#language-toggle').click()
                assert page.locator('#hero-planet-scene').evaluate("el=>el.classList.contains('is-orthographic')")
                page.screenshot(path=str(out / f'no-webgl-{language}.png'), full_page=True)
                results.append({'name':f'no-webgl-{language}','status':'PASS'})
                page.close()
        except Exception as error:
            results.append({'name':'no-webgl','status':'FAIL','error':str(error)})
        finally:
            fallback.close()

        if args.online_map:
            page = browser.new_page(viewport={'width':1440,'height':900})
            observed = []
            page.on('response', lambda reply: observed.append({'url':reply.url,'status':reply.status}) if reply.url.startswith('https://') else None)
            def providers_only(route):
                host = urlsplit(route.request.url).hostname or ''
                allowed = host in {'tiles.openfreemap.org','tiles.versatiles.org','tiles.mapterhorn.com'} or host.endswith('.tile.openstreetmap.org')
                route.continue_() if allowed else route.abort()
            page.route('https://**/*', providers_only)
            try:
                page.goto(args.base+'/explore', wait_until='domcontentloaded')
                page.wait_for_function("window.RivraqAtlas && ['online','offline','error'].includes(window.RivraqAtlas.getStage())", timeout=35000)
                page.wait_for_timeout(650)  # Wait for the map layer's opacity transition.
                page.locator('#map-surface').scroll_into_view_if_needed()
                page.screenshot(path=str(out/'online-map.png'))
                stage = page.evaluate('window.RivraqAtlas.getStage()')
                if stage == 'online':
                    assert page.locator('#geo-svg').evaluate("el=>getComputedStyle(el).display") == 'none', 'offline geography overlays the online projection'
                results.append({'name':'actual-provider-viewport','status':'PASS' if stage=='online' else 'BLOCKED',
                                'stage':stage,'label':page.locator('#map-health-label').inner_text(),'responses':observed,
                                'scope':'one normal visible viewport; no bulk fetching or scientific source capture'})
                page.locator('#view-offline').click()
            except Exception as error:
                results.append({'name':'actual-provider-viewport','status':'BLOCKED','error':str(error),'responses':observed})
            finally:
                page.close()
        browser.close()
    report = {'schema':'rivraq-interactive-browser-qa-v1','results':results,
              'physical_devices':'NOT TESTED','screen_reader_human_review':'NOT TESTED'}
    (out/'INTERACTIONS.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for row in results: print(row['status'], row['name'], row.get('error',''))
    return 1 if any(row['status']=='FAIL' for row in results) else 0


if __name__ == '__main__':
    raise SystemExit(main())
