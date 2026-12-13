"""Explicit live-provider acceptance. Run as a module from the project parent."""
from pathlib import Path
from datetime import datetime,timezone
import base64,json,os,sys,tempfile,traceback
base=Path(__file__).resolve().parents[2];sys.path.insert(0,str(base))
from rivraq.tools.codex_qa import _start_local_server,_stop_server
from playwright.sync_api import sync_playwright
out=Path(os.environ.get('RIVRAQ_QA_DIR',base/'RIVRAQ_CODEX_QA'))/datetime.now(timezone.utc).strftime('final-cross-browser-%Y%m%dT%H%M%SZ');out.mkdir(parents=True)
results=[]
with tempfile.TemporaryDirectory(prefix='rivraq-three-browser-') as private:
    server,url=_start_local_server({**os.environ,'RIVRAQ_DATA_DIR':private})
    try:
        with sync_playwright() as p:
            for name in ('chromium','firefox','webkit'):
                browser=getattr(p,name).launch()
                for width in (390,1440):
                    for lang in ('en','ar'):
                        title=f'{name}-{width}-{lang}';page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce');errors=[]
                        page.on('pageerror',lambda e:errors.append(str(e)));page.route('https://**/*',lambda r:r.abort())
                        page.add_init_script(f"localStorage.setItem('rivraq-ui-language','{lang}')")
                        try:
                            page.goto(url,wait_until='networkidle');page.wait_for_function("window.RivraqEvidenceAtlas?.getContext().selectedIndex===1 && !window.RivraqEvidenceAtlas.getContext().loading")
                            initial=page.evaluate('window.RivraqEvidenceAtlas.getContext()')
                            for route in ('overview','explore','compare','history','passport','lab','verify','research'):
                                page.evaluate('(r)=>window.RivraqPages.go(r)',route);page.wait_for_timeout(100)
                                assert page.evaluate('document.documentElement.scrollWidth')<=width+2
                                assert page.evaluate('document.documentElement.dir')==('rtl' if lang=='ar' else 'ltr')
                                assert page.evaluate('window.RivraqEvidenceAtlas.getContext().sourceHash')==initial['sourceHash']
                                page.screenshot(path=str(out/f'{title}-{route}.png'),full_page=route in ('overview','history','passport'))
                            page.evaluate("window.RivraqPages.go('history')")
                            page.locator('.atlas-version').first.focus();page.keyboard.press('Enter')
                            page.wait_for_function('window.RivraqEvidenceAtlas.getContext().selectedIndex===0 && !window.RivraqEvidenceAtlas.getContext().loading')
                            assert page.locator('.atlas-version').first.evaluate('e=>e===document.activeElement')
                            assert page.locator('#atlas-findings').is_hidden()
                            page.locator('.atlas-version').nth(1).click();page.wait_for_function('window.RivraqEvidenceAtlas.getContext().selectedIndex===1 && !window.RivraqEvidenceAtlas.getContext().loading')
                            assert '+2.578' in page.locator('#atlas-findings').inner_text()
                            page.locator('#atlas-language').click();page.locator('#atlas-language').click()
                            pending=[];page.route('**/api/atlas/*',lambda r:pending.append(r))
                            other=page.locator('#atlas-case option').evaluate_all('(opts)=>opts.map(o=>o.value).find(v=>v.startsWith("curated:") && v!==document.querySelector("#atlas-case").value)')
                            page.locator('#atlas-case').select_option(other)
                            page.wait_for_function('window.RivraqEvidenceAtlas.getContext().loading')
                            assert page.locator('#map-points circle').count()==0 and page.locator('#atlas-download').is_disabled()
                            assert page.locator('#atlas-findings div').count()==0
                            page.wait_for_timeout(100);assert pending
                            pending[0].fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'SYNTHETIC QA: source switching unavailable'}))
                            page.wait_for_function('!window.RivraqEvidenceAtlas.getContext().loading')
                            assert page.locator('#atlas-download').is_disabled()
                            assert not errors,errors
                            row={'name':title,'status':'PASS','browser_version':browser.version,'routes':8,'scope':'Real desktop engine, viewport/reflow, keyboard version focus, locale roundtrip and held/503 stale-source checks; not physical devices'}
                        except Exception as exc:
                            page.screenshot(path=str(out/f'{title}-FAIL.png'),full_page=True)
                            row={'name':title,'status':'FAIL','error':str(exc),'traceback':traceback.format_exc(),'errors':errors}
                        finally:page.close()
                        results.append(row);print(row['status'],title,flush=True)
                for width in (390,1440):
                    title=f'{name}-{width}-provider'
                    page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
                    try:
                        page.goto(url,wait_until='networkidle')
                        page.wait_for_function('window.RivraqEvidenceAtlas?.getContext().selectedIndex===1')
                        page.locator('#atlas-connect').click()
                        page.wait_for_function("['online','error'].includes(window.RivraqAtlas.getStage())",timeout=35000)
                        assert page.evaluate('window.RivraqAtlas.getStage()')=='online','Provider unavailable'
                        runtime=page.evaluate('({maplibre:maplibregl.getVersion(),leaflet:L.version})')
                        assert runtime=={'maplibre':'5.24.1','leaflet':'1.9.4'},runtime
                        raster=page.locator('#leaflet-map.is-ready').count()==1
                        assert raster==(name=='webkit' and sys.platform=='win32')
                        layer='#leaflet-map' if raster else '#maplibre-map'
                        scale='.leaflet-control-scale-line' if raster else '.maplibregl-ctrl-scale'
                        counts={}
                        for lang in ('en','ar'):
                            if lang=='ar':page.locator('#atlas-language').click()
                            page.locator(layer).scroll_into_view_if_needed()
                            page.wait_for_load_state('networkidle',timeout=20000)
                            page.wait_for_timeout(500)
                            assert page.locator('#atlas-connect').get_attribute('aria-pressed')=='true'
                            assert ('قطع الاتصال' if lang=='ar' else 'Disconnect') in page.locator('#atlas-connect').inner_text()
                            assert page.locator('#geo-svg').is_hidden()
                            assert page.locator(scale).is_visible() and page.locator(scale).inner_text().strip()
                            assert page.locator(scale).bounding_box()['y']>=page.locator('#map-coordinate').bounding_box()['y']+page.locator('#map-coordinate').bounding_box()['height']
                            credit='.leaflet-control-attribution' if raster else '.maplibregl-ctrl-attrib'
                            assert page.locator(credit).is_visible()
                            assert page.evaluate("""([scale,credit])=>{
                                const rect=s=>document.querySelector(s).getBoundingClientRect();
                                const a=rect(credit);
                                return [scale,'#map-coordinate'].every(s=>{
                                    const b=rect(s);
                                    return b.bottom<=a.top||b.right<=a.left||b.left>=a.right||b.top>=a.bottom;
                                });
                            }""",[scale,credit]),'Map attribution collision'
                            png=page.locator(layer).screenshot(path=str(out/f'{title}-{lang}.png'))
                            # This specific retained Yelizovo view has land cover and a road.
                            # Check pixels away from controls, attribution and both DOM pins.
                            counts[lang]=page.evaluate("""async data=>{
                                const im=new Image();im.src='data:image/png;base64,'+data;await im.decode();
                                const c=document.createElement('canvas');c.width=im.width;c.height=im.height;
                                const ctx=c.getContext('2d');ctx.drawImage(im,0,0);
                                const pixels=ctx.getImageData(0,0,c.width,c.height).data,hist=new Map();
                                for(let y=50;y<c.height-75;y++)for(let x=12;x<c.width-65;x++){
                                  if(Math.abs(y-c.height/2)<35&&Math.abs(x-c.width/2)<55)continue;
                                  const i=(y*c.width+x)*4,key=pixels[i]*65536+pixels[i+1]*256+pixels[i+2];
                                  hist.set(key,(hist.get(key)||0)+1);
                                }
                                return [...hist.values()].sort((a,b)=>b-a).slice(0,5);
                            }""",base64.b64encode(png).decode())
                            assert len(counts[lang])>=2 and counts[lang][1]>100,'Uniform basemap outside overlays'
                            page.screenshot(path=str(out/f'{title}-{lang}-page.png'),full_page=True)
                        page.locator('#atlas-connect').click()
                        page.wait_for_function("window.RivraqAtlas.getStage()==='offline'")
                        assert page.locator('#geo-svg').is_visible() and not page.locator('.is-ready.maplibre-layer,.is-ready.leaflet-layer').count()
                        row={'name':title,'status':'PASS','runtime':runtime,'renderer':layer,'most_common_pixel_counts':counts}
                    except Exception as exc:
                        page.screenshot(path=str(out/f'{title}-FAIL.png'),full_page=True)
                        row={'name':title,'status':'FAIL','error':str(exc),'traceback':traceback.format_exc()}
                    finally:page.close()
                    results.append(row)
                    print(row['status'],title,row.get('error',''),flush=True)
                browser.close()
    finally:_stop_server(server)
report={'schema':'rivraq-final-three-browser-v1','results':results,'overall':'FAIL' if any(r['status']=='FAIL' for r in results) else 'PASS','physical_devices':'NOT TESTED','human_comprehension':'NOT TESTED'}
(out/'RESULTS.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

print('FINAL_CROSS_BROWSER',report['overall'],out,flush=True)
sys.exit(report['overall']!='PASS')
