"""Actual production Atlas browser acceptance; no source acquisition.

Synthetic failure styles/inputs are labelled. Optional provider check requests
one visible viewport only. Automated accessibility is not human AT review.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
from urllib.parse import urlsplit
import zipfile
import io

WIDTHS=(320,360,390,430,768,1024,1440,1920)
ROUTES=('/', '/explore','/compare','/history','/passport','/lab','/verify','/research')
PROJECT=Path(__file__).resolve().parents[1]


def output(default):
    path=Path(os.environ.get('RIVRAQ_QA_DIR',default)).resolve();path.mkdir(parents=True,exist_ok=True)
    return path


def ready(page,base,route='/',language='en'):
    page.add_init_script(f"localStorage.setItem('rivraq-ui-language','{language}')")
    page.goto(base+route,wait_until='networkidle')
    page.wait_for_function("window.RivraqEvidenceAtlas?.getContext().selectedIndex!==undefined && !window.RivraqEvidenceAtlas.getContext().loading")


def go(page,route):
    page.evaluate('(route)=>window.RivraqPages.go(route)',route)
    page.wait_for_timeout(80)


def matrix(base):
    from playwright.sync_api import sync_playwright
    out=output('RIVRAQ_ATLAS_LAYOUT_QA');results=[]
    axe=PROJECT/'node_modules/axe-core/axe.min.js'
    if not axe.is_file():print('BLOCKED: install locked test-only axe-core');return 2
    cases=[(route,width,lang) for route in ROUTES for width in WIDTHS for lang in ('en','ar')]
    if os.getenv('RIVRAQ_QA_ROUTE'):cases=[c for c in cases if c[0]==os.environ['RIVRAQ_QA_ROUTE']]
    if os.getenv('RIVRAQ_QA_WIDTH'):cases=[c for c in cases if c[1]==int(os.environ['RIVRAQ_QA_WIDTH'])]
    with sync_playwright() as p:
        try:browser=p.chromium.launch(executable_path=os.getenv('RIVRAQ_BROWSER_EXECUTABLE') or None)
        except Exception as e:print('BLOCKED: Chromium unavailable',str(e)[:160]);return 2
        for route,width,lang in cases:
            name=f"rivraq_{route.strip('/') or 'overview'}_{width}_{lang}"
            page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
            errors=[];requests=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.route('https://**/*',lambda r:(requests.append(r.request.url),r.abort())[-1])
            result={'name':name,'route':route,'width':width,'language':lang,'status':'PASS'}
            try:
                ready(page,base,route,lang)
                assert not requests,'External map request without consent'
                assert not errors,errors
                assert page.locator('#atlas-title').is_visible()
                metrics=page.evaluate("""() => {
                  const rect=s=>{const r=document.querySelector(s).getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right,width:r.width,height:r.height};};
                  return {viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,title:rect('#atlas-title'),primary:rect('#atlas-download'),
                    direction:document.documentElement.dir,resources:performance.getEntriesByType('resource').reduce((s,r)=>s+r.transferSize,0),
                    navigationMs:performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
                    mainHeight:document.querySelector('#atlas-main').getBoundingClientRect().height,
                    stylesheets:[...document.styleSheets].map(s=>s.href)};}""")
                result['measurements']=metrics
                assert metrics['scrollWidth']<=width+2,metrics
                assert metrics['direction']==('rtl' if lang=='ar' else 'ltr')
                assert metrics['title']['left']>=-2 and metrics['title']['right']<=width+2
                if route=='/':
                    assert metrics['title']['bottom']<900,'First answer is below opening viewport'
                    assert metrics['primary']['bottom']<900,'Primary evidence action below opening viewport'
                if width in (390,1440) and route in ('/passport','/verify'):
                    target='#atlas-claim' if route=='/passport' else '#atlas-verify-panel .atlas-upload'
                    assert page.locator(target).evaluate('e=>e.getBoundingClientRect().bottom')<900,'Repeated overview pushes the primary task below opening viewport'
                if width in (390,1440):
                    page.add_script_tag(path=str(axe))
                    scan=page.evaluate("async()=>await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})")
                    report={'violations':scan['violations'],'incomplete':scan['incomplete'],'passes':len(scan['passes'])}
                    (out/(name+'-accessibility.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
                    assert not scan['violations'],[(v['id'],[n['target'] for n in v['nodes']]) for v in scan['violations']]
                    (out/(name+'-aria.txt')).write_text(page.locator('#atlas-main').aria_snapshot(),encoding='utf-8')
                page.screenshot(path=str(out/(name+'.png')),full_page=width in (390,1440))
            except Exception as e:
                result.update(status='FAIL',error=str(e),traceback=traceback.format_exc(),page_errors=errors)
                page.screenshot(path=str(out/(name+'-FAIL.png')),full_page=True)
            (out/(name+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
            print(result['status'],name,result.get('error','')[:180],flush=True);page.close()
        browser.close()
    report={'schema':'rivraq-v029-browser-matrix-v1','results':results,'physical_devices':'NOT TESTED','human_screen_reader':'NOT TESTED'}
    (out/'MATRIX.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('QA',len(results),'actual route/width/language cases; failures=',sum(r['status']=='FAIL' for r in results))
    return int(any(r['status']=='FAIL' for r in results))


def map_lifecycle(base):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:browser=p.chromium.launch(executable_path=os.getenv('RIVRAQ_BROWSER_EXECUTABLE') or None)
        except Exception as e:print('BLOCKED: Chromium unavailable',str(e)[:160]);return 2
        page=browser.new_page(viewport={'width':1440,'height':900});requests=[]
        def synthetic_style(route):
            requests.append(route.request.url)
            attribution='<a href="#" onclick="window.__rivraqUnsafe=true" onmouseover="window.__rivraqUnsafe=true">SYNTHETIC ATTRIBUTION PROBE</a>'
            route.fulfill(content_type='application/json',body=json.dumps({'version':8,
                'sources':{'SYNTHETIC-empty':{'type':'geojson','data':{'type':'FeatureCollection','features':[]},'attribution':attribution}},
                'layers':[{'id':'SYNTHETIC-QA-background','type':'background','paint':{'background-color':'#eeeeee'}},
                          {'id':'SYNTHETIC-QA-source','type':'circle','source':'SYNTHETIC-empty'}]}))
        page.route('https://**/*',synthetic_style)
        try:
            ready(page,base);assert not requests
            go(page,'explore');assert not requests
            page.locator('#atlas-connect').click()
            page.wait_for_function("window.RivraqAtlas.getStage()==='online'",timeout=15000)
            probe=page.locator('.maplibregl-ctrl-attrib a').filter(has_text='SYNTHETIC ATTRIBUTION PROBE')
            assert probe.count()==1,'Sanitizer probe must actually render'
            assert page.evaluate('window.maplibregl.getVersion()')=='5.24.1'
            assert probe.get_attribute('onclick') is None
            assert probe.get_attribute('onmouseover') is None,'Adjacent unsafe attribute survived sanitizer'
            assert page.evaluate('window.__rivraqUnsafe !== true')
            assert page.locator('#atlas-connect').get_attribute('aria-pressed')=='true'
            assert 'Disconnect' in page.locator('#atlas-connect').inner_text()
            assert page.locator('button.atlas-epicenter').inner_text()=='2'
            assert page.locator('button.atlas-previous').inner_text()=='1'
            page.locator('button.atlas-epicenter').focus();page.keyboard.press('Enter')
            assert 'Selected version estimate' in page.locator('.rivraq-popup-body').inner_text()
            assert page.locator('#geo-svg').evaluate("e=>getComputedStyle(e).display")=='none'
            assert requests
            go(page,'verify');count=len(requests);page.wait_for_timeout(500);assert len(requests)==count
            go(page,'explore');page.wait_for_function("window.RivraqAtlas.getStage()==='online'")
            page.locator('#atlas-connect').click();count=len(requests);page.wait_for_timeout(400);assert len(requests)==count
            assert page.locator('#atlas-connect').get_attribute('aria-pressed')=='false'
            assert page.locator('#geo-svg').is_visible()
            before=page.locator('#map-coordinate').inner_text();page.locator('#zoom-in').click();assert page.locator('#map-coordinate').inner_text()!=before
            print('PASS adjacent unsafe attribution attributes removed, consent, projection exclusivity, marker keyboard, pause/reconnect, disconnect and offline zoom. SYNTHETIC empty style; no provider geography claimed.')
            return 0
        except Exception as e:print('FAIL map lifecycle',str(e));return 1
        finally:browser.close()


def journeys(base,online_map=False):
    from playwright.sync_api import sync_playwright
    from rivraq.tests.test_evidence_atlas import synthetic
    out=output('RIVRAQ_ATLAS_JOURNEY_QA');results=[]
    with sync_playwright() as p:
        try:browser=p.chromium.launch(executable_path=os.getenv('RIVRAQ_BROWSER_EXECUTABLE') or None)
        except Exception as e:print('BLOCKED: Chromium unavailable',str(e)[:160]);return 2
        for width in (390,1440):
            for lang in ('en','ar'):
                name=f'journey-{width}-{lang}';page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://**/*',lambda r:r.abort());tasks=[]
                try:
                    ready(page,base,language=lang)
                    assert page.evaluate("document.getAnimations().filter(a=>a.playState==='running' && a.effect.getTiming().iterations===Infinity).length")==0
                    tasks.append({'task':'find-result','observed':page.locator('#atlas-title').inner_text(),'pass':True})
                    for key,value in (('separation','5.911'),('depth','+2.578'),('origin-time','+0.694')):
                        assert value in page.locator(f'#atlas-findings [data-quantity="{key}"] dd').inner_text()
                    assert page.locator('#atlas-field-ledger tbody[data-kind="estimate"] tr[data-field]').count()==4
                    assert page.locator('#atlas-field-ledger tbody[data-kind="administrative"] tr[data-field="evaluation-status"]').count()==1
                    assert page.locator('#atlas-local-svg .local-point').count()==2
                    chart=page.locator('#atlas-local-svg').evaluate("e=>({scale:Number(e.dataset.pixelsPerKm),points:[...e.querySelectorAll('.local-point')].map(p=>({cx:Number(p.getAttribute('cx')),cy:Number(p.getAttribute('cy')),east:Number(p.dataset.eastKm),north:Number(p.dataset.northKm)}))})")
                    ca,cb=chart['points']
                    assert abs((cb['cx']-ca['cx'])/chart['scale']-(cb['east']-ca['east']))<1e-8
                    assert abs((ca['cy']-cb['cy'])/chart['scale']-(cb['north']-ca['north']))<1e-8
                    tasks.append({'task':'local-geographic-scale','observed':'uniform projected pixels/km, exact coordinate-derived point positions; regional context separately scaled','pass':True})
                    tasks.append({'task':'quantified-scientific-meaning','observed':'5.911 km WGS84 separation, +2.578 km depth, +0.694 s origin time; evaluation status separate','pass':True})
                    page.screenshot(path=str(out/(name+'-answer.png')),full_page=True)
                    initial=page.evaluate('window.RivraqEvidenceAtlas.getContext()')
                    go(page,'history');page.locator('.atlas-version').first.focus();page.keyboard.press('Enter')
                    page.wait_for_function('window.RivraqEvidenceAtlas.getContext().selectedIndex===0 && !window.RivraqEvidenceAtlas.getContext().loading')
                    assert page.locator('.atlas-version').first.evaluate('e=>e===document.activeElement')
                    assert page.locator('#atlas-findings').is_hidden()
                    assert page.locator('#atlas-local-svg').count()==0
                    assert 'Nothing invented' in page.locator('#atlas-title').inner_text() if lang=='en' else 'لا نفترض' in page.locator('#atlas-title').inner_text()
                    page.locator('.atlas-version').nth(1).click();page.wait_for_function('window.RivraqEvidenceAtlas.getContext().selectedIndex===1 && !window.RivraqEvidenceAtlas.getContext().loading')
                    tasks.append({'task':'switch-versions','observed':'first included withheld, later supported; keyboard focus restored','pass':True})
                    go(page,'explore');assert '53.705' in page.locator('#map-coordinate').inner_text()
                    tasks.append({'task':'inspect-coordinates','observed':page.locator('#map-coordinate').inner_text(),'pass':True})
                    page.locator('#atlas-language').click();page.locator('#atlas-language').click()
                    assert page.evaluate('window.RivraqEvidenceAtlas.getContext().sourceHash')==initial['sourceHash']
                    assert page.evaluate('document.documentElement.dir')==('rtl' if lang=='ar' else 'ltr')
                    tasks.append({'task':'language-roundtrip','observed':'same source/product/version/hash','pass':True})
                    # A non-origin product has no origin location of its own.
                    # Event-summary geometry must stay explicitly contextual.
                    other=page.evaluate("window.RivraqProductHistory.context().report.chains.findIndex(c=>c.type!=='origin')")
                    assert other>=0
                    page.locator('#atlas-product').select_option(str(other))
                    page.wait_for_function("window.RivraqEvidenceAtlas.getContext().identity?.type!=='origin' && !window.RivraqEvidenceAtlas.getContext().loading")
                    assert page.locator('#map-legend-text').inner_text() in ('Current event summary · context only','ملخص الحدث الحالي · للسياق فقط')
                    assert ('current event-summary' in page.locator('#atlas-map-scope').inner_text()) if lang=='en' else ('ملخص الحدث الحالي' in page.locator('#atlas-map-scope').inner_text())
                    page.screenshot(path=str(out/(name+'-non-origin-context.png')),full_page=True)
                    original=page.evaluate('(identity)=>window.RivraqProductHistory.context().report.chains.findIndex(c=>c.type===identity.type && c.source===identity.source && c.code===identity.code)',initial['identity'])
                    page.locator('#atlas-product').select_option(str(original))
                    page.wait_for_function("window.RivraqEvidenceAtlas.getContext().identity?.type==='origin' && !window.RivraqEvidenceAtlas.getContext().loading")
                    tasks.append({'task':'non-origin-geography-scope','observed':'current summary point labelled context only, never selected product location','pass':True})
                    go(page,'passport');page.locator('#atlas-claim').select_option('statistically_significant_relocation')
                    assert page.locator('#atlas-frontier li[data-available="false"]').count()==2
                    page.screenshot(path=str(out/(name+'-frontier.png')),full_page=True)
                    tasks.append({'task':'inspect-evidence-frontier','observed':'covariance and registered test absent; withheld','pass':True})
                    with page.expect_download() as download:page.locator('#atlas-download').click()
                    bundle=Path(download.value.path()).read_bytes()
                    with zipfile.ZipFile(io.BytesIO(bundle)) as z:
                        passport=json.loads(z.read('passport.json'));assert hashlib.sha256(z.read('source/comcat-original.geojson')).hexdigest()==initial['sourceHash']==passport['original_response']['sha256']
                    go(page,'verify');page.locator('#atlas-verify-file').set_input_files({'name':'real-passport.zip','mimeType':'application/zip','buffer':bundle})
                    page.wait_for_function("document.querySelector('#atlas-verify-result').dataset.state==='pass'")
                    page.screenshot(path=str(out/(name+'-verified.png')),full_page=True)
                    page.locator('#atlas-verify-file').set_input_files({'name':'corrupt.zip','mimeType':'application/zip','buffer':b'CORRUPTED QA'})
                    page.wait_for_function("document.querySelector('#atlas-verify-result').dataset.state==='fail'")
                    tasks.append({'task':'export-and-verify','observed':'exact original bytes / v4 signature recomputed; corrupt ZIP rejected','pass':True})
                    # Explicitly synthetic imported method incompatibility; no source recapture.
                    go(page,'history');raw=synthetic([{}, {'magnitude':'5.1','magnitude-type':'mb'}])
                    page.locator('#atlas-source-file').set_input_files({'name':'SYNTHETIC-QA.geojson','mimeType':'application/json','buffer':raw})
                    page.wait_for_function("window.RivraqEvidenceAtlas.getContext().eventId==='RIVRAQ-QA-ATLAS' && !window.RivraqEvidenceAtlas.getContext().loading")
                    assert 'withheld' in page.locator('#atlas-title').inner_text().lower() if lang=='en' else 'محجوبة' in page.locator('#atlas-title').inner_text()
                    go(page,'passport');page.locator('#atlas-claim').select_option('origin_estimate_revision')
                    assert page.locator('#atlas-frontier li strong').inner_text() in ('Missing','ناقص')
                    page.screenshot(path=str(out/(name+'-method-SYNTHETIC.png')),full_page=True)
                    tasks.append({'task':'method-change-withholding','observed':'SYNTHETIC mww→mb with numeric magnitude change withheld','pass':True})
                    if width==390:
                        for kind,coords in (('coincident',[(180,10),(-180,10)]),('antimeridian',[(179.99,0),(-179.99,0)])):
                            doc=json.loads(synthetic())
                            for product,(lon,lat) in zip(doc['properties']['products']['origin'],coords):product['properties'].update(latitude=str(lat),longitude=str(lon))
                            doc['geometry']['coordinates']=[*coords[-1],10]
                            raw=json.dumps(doc).encode();expected_hash=hashlib.sha256(raw).hexdigest()
                            go(page,'explore');page.locator('#atlas-source-file').set_input_files({'name':'SYNTHETIC-'+kind+'.geojson','mimeType':'application/json','buffer':raw})
                            page.wait_for_function('(h)=>window.RivraqEvidenceAtlas.getContext().sourceHash===h && !window.RivraqEvidenceAtlas.getContext().loading',arg=expected_hash)
                            assert page.locator('#atlas-local-svg .local-point').count()==(1 if kind=='coincident' else 2)
                            if kind=='coincident':assert page.locator('#atlas-local-svg').get_attribute('data-coincident')=='true'
                            else:assert abs(float(page.locator('#atlas-local-svg .local-point.selected').get_attribute('data-east-km'))-2.22638981586)<1e-8
                            page.screenshot(path=str(out/(name+'-'+kind+'-SYNTHETIC.png')),full_page=True)
                        tasks.append({'task':'geographic-edge-cases','observed':'SYNTHETIC coincident points remain one marker; antimeridian uses 2.226 km short WGS84 path','pass':True})
                    # Fail a new source read; never leave the last claim/export active.
                    page.route('**/api/atlas/*',lambda r:r.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'SYNTHETIC QA: unavailable source'})))
                    page.locator('#atlas-case').select_option('curated:us6000ue3p')
                    page.wait_for_function("!window.RivraqEvidenceAtlas.getContext().loading && document.querySelector('#atlas-download').disabled")
                    page.screenshot(path=str(out/(name+'-unavailable.png')),full_page=True)
                    pending=[]
                    page.route('**/api/comcat/cases',lambda route:pending.append(route))
                    page.goto(base,wait_until='domcontentloaded')
                    page.wait_for_timeout(200)
                    assert page.evaluate('window.RivraqEvidenceAtlas.getContext().loading')
                    assert page.locator('#atlas-download').is_disabled()
                    assert page.locator('#atlas-findings').locator('div').count()==0
                    assert page.locator('#map-points circle').count()==0,'Legacy source point leaked into initial loading state'
                    assert page.locator('#map-legend-text').inner_text() in ('No selected source point','لا توجد نقطة مصدر مختارة')
                    page.screenshot(path=str(out/(name+'-initial-loading.png')),full_page=True)
                    assert pending
                    pending[0].fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'SYNTHETIC QA: initial source listing unavailable'}))
                    page.wait_for_function('!window.RivraqEvidenceAtlas.getContext().loading')
                    assert page.locator('#atlas-download').is_disabled()
                    assert page.locator('#atlas-feedback button').count()==1
                    assert page.locator('#map-points circle').count()==0
                    page.screenshot(path=str(out/(name+'-initial-error.png')),full_page=True)
                    tasks.append({'task':'initial-loading-and-error','observed':'SYNTHETIC held initial source request -> 503; no claim/export; retry available','pass':True})
                    assert not errors,errors
                    results.append({'name':name,'status':'PASS','tasks':tasks})
                except Exception as e:
                    page.screenshot(path=str(out/(name+'-FAIL.png')),full_page=True)
                    results.append({'name':name,'status':'FAIL','error':str(e),'traceback':traceback.format_exc(),'tasks':tasks,'page_errors':errors})
                finally:page.close()
        # 200/400% desktop reflow equivalent: 1440 CSS layout / scale => 720/360.
        for zoom,width in ((200,720),(400,360)):
            for lang in ('en','ar'):
                page=browser.new_page(viewport={'width':width,'height':900})
                page.route('https://**/*',lambda r:r.abort())
                try:
                    ready(page,base,language=lang);assert page.evaluate('document.documentElement.scrollWidth')<=width+2
                    page.screenshot(path=str(out/f'reflow-{zoom}-{lang}.png'),full_page=True)
                    results.append({'name':f'reflow-{zoom}-{lang}','status':'PASS','scope':'CSS viewport equivalence, not browser UI zoom or physical device'})
                except Exception as e:results.append({'name':f'reflow-{zoom}-{lang}','status':'FAIL','error':str(e)})
                finally:page.close()
        fallback=p.chromium.launch(args=['--disable-webgl'])
        try:
            for lang in ('en','ar'):
                page=fallback.new_page(viewport={'width':390,'height':900});page.route('https://**/*',lambda r:r.abort())
                try:
                    ready(page,base,language=lang);assert page.locator('#geo-svg').is_visible()
                    page.locator('#atlas-map-layers').evaluate('e=>e.open=true')
                    page.locator('#view-raster').click()
                    page.wait_for_function("window.RivraqAtlas.getStage()==='error'",timeout=15000)
                    assert page.locator('#geo-svg').is_visible()
                    page.screenshot(path=str(out/f'no-webgl-failed-provider-{lang}.png'),full_page=True)
                    results.append({'name':f'no-webgl-provider-failure-{lang}','status':'PASS','scope':'Real disabled WebGL; external tile requests intentionally aborted; truthful coastline restored'})
                except Exception as e:results.append({'name':f'no-webgl-provider-failure-{lang}','status':'FAIL','error':str(e)})
                finally:page.close()
        finally:fallback.close()
        if online_map:
            page=browser.new_page(viewport={'width':1440,'height':900});responses=[]
            def allow(route):
                host=urlsplit(route.request.url).hostname or ''
                route.continue_() if host in {'tiles.openfreemap.org','tiles.versatiles.org','tiles.mapterhorn.com'} or host.endswith('.tile.openstreetmap.org') else route.abort()
            page.route('https://**/*',allow)
            page.on('response',lambda r:responses.append({'url':r.url,'status':r.status,'content_type':r.headers.get('content-type','')}) if r.url.startswith('https://') else None)
            phase='actual-online-vector-map'
            try:
                ready(page,base);assert not responses
                page.locator('#atlas-connect').click();page.wait_for_function("['online','error'].includes(window.RivraqAtlas.getStage())",timeout=35000)
                assert page.evaluate('window.RivraqAtlas.getStage()')=='online'
                assert page.locator('#geo-svg').evaluate("e=>getComputedStyle(e).display")=='none'
                page.locator('#map-surface').scroll_into_view_if_needed();page.wait_for_timeout(800)
                page.screenshot(path=str(out/'actual-provider.png'))
                tiles=[r for r in responses if r['status']==200 and ('protobuf' in r['content_type'] or 'mapbox-vector' in r['content_type'] or '.pbf' in r['url'] or '/tiles/' in r['url'])]
                assert tiles,'No successful vector tile response observed'
                results.append({'name':'actual-online-vector-map','status':'PASS','responses':responses,'vector_tiles_observed':len(tiles),'scope':'one normal viewport; no source acquisition'})
                phase='continue-offline'
                page.locator('#atlas-connect').click();assert page.locator('#geo-svg').is_visible()
                results.append({'name':'continue-offline','status':'PASS'})
            except Exception as e:
                provider_unavailable=phase=='actual-online-vector-map' and page.evaluate("window.RivraqAtlas?.getStage()")=='error'
                results.append({'name':phase,'status':'BLOCKED' if provider_unavailable else 'FAIL','error':str(e),'responses':responses})
            finally:page.close()
        browser.close()
    report={'schema':'rivraq-v029-product-journeys-v1','results':results,'independent_scientific_validation':'NOT TESTED','physical_devices':'NOT TESTED'}
    (out/'INTERACTIONS.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for r in results:print(r['status'],r['name'],r.get('error','')[:220],flush=True)
    return 1 if any(r['status']=='FAIL' for r in results) else 2 if any(r['status']=='BLOCKED' for r in results) else 0
