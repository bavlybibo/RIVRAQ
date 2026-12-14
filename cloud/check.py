"""Run against the actual asset server. Never send user records to the server."""
from pathlib import Path
import base64, hashlib, io, json, math, os, sys, tempfile, time, zipfile
from urllib.parse import urlencode, urlsplit
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
from rivraq.evidence_corpus import EVENTS, CAPTURE_CLOCKS, _pinned_bytes
from rivraq.evidence_atlas import atlas_trace
from rivraq.comcat_revisions import official_query, parse_comcat_archive
from rivraq.claim_passport import make_passport, make_signed_bundle, verify_signed_bundle

url=sys.argv[1].rstrip('/')
out=Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
metrics={'url':url,'comparisons':0,'max_float_error':0.0,'status':'INCOMPLETE'}
def compare(a,b,path=''):
    if isinstance(a,dict):
        assert a.keys()==b.keys(),path
        for k in a: compare(a[k],b[k],path+'/'+k)
    elif isinstance(a,list):
        assert len(a)==len(b),path
        for x,y in zip(a,b):compare(x,y,path)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-8),(path,a,b)
        metrics['max_float_error']=max(metrics['max_float_error'],abs(a-b))
    else:
        assert a==b,(path,str(a)[:100],str(b)[:100])

def check(p):
    errors=[]
    req=[]
    p.on('pageerror',lambda e:errors.append(str(e)[:100]))
    p.on('request',lambda r:req.append((r.method,r.url)))
    def ready(i=EVENTS[0],n=1):
        p.wait_for_function('([i,n])=>{const c=window.RivraqEvidenceAtlas?.getContext();return c?.eventId===i && !c.loading && (n===null||c.selectedIndex===n)}',arg=[i,n],timeout=125000)
    def ask(path,body=None):
        payload=base64.b64encode(body).decode() if body is not None else ''
        return p.evaluate("""async ([path,b])=>{
          const r=await fetch(path,b?{method:'POST',body:Uint8Array.from(atob(b),v=>v.charCodeAt(0))}:{});
          return r.ok ? await r.json() : null;
        }""",[path,payload])
    def shot(name):
        p.screenshot(path=out/(name+'.png'))
    for phase in ['cold','warm']:
        t=time.monotonic()
        if phase=='cold':p.goto(url,wait_until='domcontentloaded',timeout=90000)
        else:p.reload(wait_until='domcontentloaded',timeout=90000)
        ready()
        metrics[phase+'_ms']=round((time.monotonic()-t)*1000)
        metrics[phase+'_page_transfer']=p.evaluate("performance.getEntriesByType('resource').reduce((s,r)=>s+r.transferSize,performance.getEntriesByType('navigation')[0].transferSize)")
        metrics[phase+'_worker']=p.workers[0].evaluate("""()=>({transfer:performance.getEntriesByType('resource').reduce((s,r)=>s+r.transferSize,0),decoded:performance.getEntriesByType('resource').reduce((s,r)=>s+r.decodedBodySize,0),resources:performance.getEntriesByType('resource').length})""")
    shot('desktop')
    assert all(v in p.locator('#atlas-findings').inner_text() for v in ['5.911','+2.578','+0.694'])
    assert p.locator('#atlas-local-svg .local-point').count()==2
    def memory():
        c=p.context.new_cdp_session(p)
        sizes=c.send('Runtime.getHeapUsage')
        c.detach()
        sizes['worker_heap_capacity']=p.workers[0].evaluate("()=>globalThis.engineBytes?.()??null")
        return sizes
    metrics['memory_after_load']=memory()
    metrics['linked_openssl']=p.workers[0].evaluate("()=>globalThis.cryptoVersion")
    print(metrics,flush=True)
    for i in EVENTS:
        src=(_pinned_bytes(i),official_query(i),CAPTURE_CLOCKS[i],'official-curated')
        history=parse_comcat_archive(*src)
        for chain in history['chains']:
            for v in chain['versions']:
                choice=(chain['source'],chain['type'],chain['code'],v['update_millis'])
                args=urlencode(dict(zip(('source','product_type','code','update_millis'),choice)))
                expected=atlas_trace(*src,*choice,{})
                got=ask('/api/atlas/'+i+'?'+args)
                assert got is not None,choice
                compare(expected,got)
                metrics['comparisons']+=1
                if i==EVENTS[0] and choice[0:3]==('us','origin',i):current=(src,choice)
    assert metrics['comparisons']==71
    print('All 71 traces',metrics['max_float_error'],flush=True)
    for i in (*EVENTS[1:],EVENTS[0]):
        t=time.monotonic()
        p.locator('#atlas-case').select_option('curated:'+i)
        ready(i,None)
        assert p.evaluate('window.RivraqEvidenceAtlas.getContext().sourceHash')==hashlib.sha256(_pinned_bytes(i)).hexdigest()
        metrics.setdefault('change_source_ms',[]).append(round((time.monotonic()-t)*1000))
    p.locator('.atlas-version').first.click()
    ready(n=0)
    assert p.locator('#atlas-local-svg').count()==0
    p.locator('.atlas-version').nth(1).click()
    ready()
    p.locator('.atlas-task-nav [data-page-link=passport]').click()
    p.locator('#atlas-claim').select_option('origin_estimate_revision')
    assert p.locator('#atlas-stability li').count()==2
    assert 'Supported' in p.locator('#atlas-stability').inner_text()
    p.locator('#atlas-claim').select_option('statistically_significant_relocation')
    assert p.locator('#atlas-frontier li[data-available=false]').count()==2
    p.locator('#atlas-evidence').scroll_into_view_if_needed()
    shot('frontier')
    with p.expect_download() as event:p.locator('#atlas-download').click()
    pkg=event.value.path().read_bytes()
    checked=verify_signed_bundle(pkg)
    assert checked['claims_checked']==8
    assert ask('/api/passport/verify',pkg)['signer_trusted_by_local_anchor']
    src,choice=current
    for version in (1,2,3,4):
        bundle=make_signed_bundle(src[0],make_passport(*src,*choice,version=version))
        verified=ask('/api/passport/verify',bundle)
        assert verified and not verified['signer_trusted_by_local_anchor'],version
    metrics['passport_versions']=[1,2,3,4]
    changed=io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(pkg)) as z,zipfile.ZipFile(changed,'w',zipfile.ZIP_DEFLATED) as target:
        for name in z.namelist():target.writestr(name,z.read(name)+(b' ' if name.endswith('.geojson') else b''))
    p.locator('#atlas-result [data-page-link=verify]').click()
    p.wait_for_timeout(350)
    start=len(req)
    def verify(content,state):
        p.locator('#atlas-verify-file').set_input_files(dict(name='control.zip',mimeType='application/zip',buffer=content))
        p.locator('#atlas-verify-result[data-state='+state+']').wait_for(timeout=12000)
        shot(state)
    verify(pkg,'pass')
    verify(changed.getvalue(),'fail')
    assert not ask('/api/passport/verify',changed.getvalue())
    for variant in ['missing','deleted','method']:
        doc=json.loads(src[0])
        v=doc['properties']['products']['origin'][0]
        if variant=='missing':v['properties'].pop('latitude')
        elif variant=='method':v['properties'].update({'magnitude-type':'mb','magnitude':'6.1'})
        else:v['status']='DELETE'
        # Marker can only occur on-device. These are synthetic edits of a public source.
        doc['probe']='RIVRAQ-PRIVATE-PROBE'
        raw=json.dumps(doc).encode()
        arg=urlencode(dict(zip(('source','product_type','code','update_millis'),choice)))
        res=ask('/api/atlas-file?'+arg,raw)
        assert res is not None,variant
        observed=res['trace']
        ref=atlas_trace(raw,src[1],res['history']['captured_at'],'user-provided',*choice)
        compare(ref,observed)
    assert not ask('/api/atlas-file',b'invalid')
    assert not req[start:],req[start:]
    # Upload through the genuine file control as well, with an explicit public test marker.
    p.locator('#atlas-source-file').set_input_files(dict(name='probe.geojson',mimeType='application/json',buffer=raw))
    p.wait_for_function("digest=>window.RivraqEvidenceAtlas.getContext().sourceHash===digest",arg=hashlib.sha256(raw).hexdigest())
    assert not req[start:],req[start:]
    p.reload(wait_until='domcontentloaded')
    ready()
    p.locator('#atlas-result [data-page-link=verify]').click()
    assert all(r[0]=='GET' and r[1].startswith(url+'/') and '/api/' not in r[1] and 'PROBE' not in r[1] for r in req),req
    metrics.update(browser_requests=len(req),application_data_requests=0,variants=['missing','deleted','method'],memory_after_tests=memory())
    p.context.set_offline(True)
    verify(pkg,'pass')
    verify(changed.getvalue(),'fail')
    p.locator('#atlas-case').select_option('curated:'+EVENTS[1])
    ready(EVENTS[1],None)
    p.context.set_offline(False)
    p.reload(wait_until='domcontentloaded')
    ready()
    assert not ask('/api/passport/verify',pkg)['signer_trusted_by_local_anchor']
    p.locator('#atlas-language').click()
    assert p.locator('html').get_attribute('dir')=='rtl'
    shot('arabic')
    assert not errors,errors
    p.context.set_offline(True)
    try:
        p.reload(wait_until='domcontentloaded',timeout=10000)
        metrics['offline_reload_observation']='cached navigation only, no guarantee'
    except Exception:
        metrics['offline_reload_observation']='network needed for reload'
    finally:
        p.context.set_offline(False)
    metrics.update(status='PASS',offline_tab=True,reload_signer_rotated=True)
    print(metrics,flush=True)

with tempfile.TemporaryDirectory() as directory,sync_playwright() as pw:
    os.environ['RIVRAQ_DATA_DIR']=directory
    browser=pw.chromium.launch()
    try:check(browser.new_page(viewport={'width':1440,'height':960},accept_downloads=True))
    finally:
        browser.close()
        (out/'RESULTS.json').write_text(json.dumps(metrics,indent=2))
