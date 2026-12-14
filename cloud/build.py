"""Prepare a fresh, public-only Workers asset tree outside the Python package."""
import base64
import hashlib
import io
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tarfile
from urllib.request import urlopen
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT.parent
sys.path.insert(0,str(WORK))
# Cloud build checkout names are not guaranteed to be 'rivraq'.
_spec=importlib.util.spec_from_file_location('rivraq', ROOT/'__init__.py', submodule_search_locations=[str(ROOT)])
_pkg=importlib.util.module_from_spec(_spec)
sys.modules['rivraq']=_pkg
_spec.loader.exec_module(_pkg)
from rivraq.evidence_corpus import FROZEN_SHA256, _source_path, _pinned_bytes

DEST=Path(os.environ.get('RIVRAQ_WEB_OUTPUT',str(WORK/'rivraq-site'))).resolve()
CACHE=WORK/'runtime-cache'
CACHE.mkdir(exist_ok=True)
version='314.0.8'

def download(url, digest, algo='sha256'):
    name=url.split('/')[-1]
    p=CACHE/name
    if not p.is_file():
        with urlopen(url,timeout=90) as f:
            b=f.read(30000000)
    else:
        b=p.read_bytes()
    if hashlib.new(algo,b).hexdigest()!=digest:
        raise ValueError('Runtime integrity failure for '+name)
    if not p.exists():
        p.write_bytes(b)
    return b

def runtime():
    out=DEST/'runtime'
    out.mkdir()
    digest=base64.b64decode('74Wq1kXOC+CCEzAfxuRAO701nAcCMLjf8NrwvWpu8S41dVMXwXmLQ05dYB+F4e46AdnGo0oq7YHSVUpHsoarLQ==')
    src=download(f'https://registry.npmjs.org/pyodide/-/pyodide-{version}.tgz',digest.hex(),'sha512')
    with tarfile.open(fileobj=io.BytesIO(src),mode='r:gz') as package:
        for name in ('pyodide.mjs','pyodide.asm.mjs','pyodide.asm.wasm','python_stdlib.zip','pyodide-lock.json'):
            (out/name).write_bytes(package.extractfile('package/'+name).read())
    pk=json.loads((out/'pyodide-lock.json').read_bytes())['packages']
    for k in ('six','cffi','cryptography','pycparser'):
        n=pk[k]['file_name']
        (out/n).write_bytes(download('https://cdn.jsdelivr.net/pyodide/v'+version+'/full/'+n,pk[k]['sha256']))

def bundle():
    import geographiclib
    if geographiclib.__version__!='2.1':
        raise ValueError('Install pinned geographiclib 2.1')
    modules='__init__ science claim_passport capsule comcat_revisions evidence_atlas evidence_corpus claim_survival evidence_criticality scientific_core_v2 scientific_core_v3 data_quality'
    with ZipFile(DEST/'engine.zip','w',ZIP_DEFLATED) as z:
        for name in modules.split():
            z.write(ROOT/(name+'.py'),'rivraq/'+name+'.py')
        for k in FROZEN_SHA256:
            z.writestr('rivraq/data/'+_source_path(k).name,_pinned_bytes(k))
        for p in Path(geographiclib.__file__).parent.glob('*.py'):
            z.write(p,'geographiclib/'+p.name)
        z.write(ROOT/'cloud/engine.py','engine.py')
        from importlib.metadata import distribution
        dist=distribution('geographiclib')
        for p in dist.files:
            if 'license' in p.name.lower(): z.write(p.locate(),'geographiclib/LICENSE')

def website():
    # Only reviewed web assets. No local app, build cache, dotfiles or credentials.
    static=DEST/'static'
    static.mkdir()
    js='atlas scientific_evidence_v2 product_history dashboard catalog human_experience page_router evidence_atlas'
    for name in js.split()+['evidence_atlas.css','data/land.geojson']:
        name=name if '.' in name else name+'.js'
        f=static/name
        f.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/'static'/name,f)
    jsfile=static/'evidence_atlas.js'
    jsfile.write_text(jsfile.read_text(encoding='utf8').replace('Local research workbench','Browser workbench').replace('مساحة بحث محلية','مساحة بحث في المتصفح'),encoding='utf8')
    for name in ['maplibre','leaflet']:
        for p in (ROOT/'static/vendor'/name).rglob('*'):
            if p.suffix.lower() in ('.js','.css','.png','.txt','.json') and p.is_file() and not p.is_symlink():
                f=static/p.relative_to(ROOT/'static')
                f.parent.mkdir(exist_ok=True,parents=True)
                shutil.copyfile(p,f)
    for name in ['_headers','compute.mjs','bridge.js','NOTICE.txt']:
        shutil.copyfile(ROOT/'cloud'/name,DEST/name)
    page=(ROOT/'static/dashboard.html').read_text(encoding='utf8')
    page=page.replace('<script defer src="/static/atlas.js">','<script defer src="/bridge.js"></script><script defer src="/static/atlas.js">')
    page=page.replace('<div id="atlas-application">','<div role="status" id="browser-status">Loading the scientific engine…</div><div id="atlas-application">')
    page=page.replace('<details id="atlas-technical"','<details hidden id="atlas-technical"')
    for name in 'index explore compare history passport verify lab research'.split():
        (DEST/(name+'.html')).write_text(page,encoding='utf8')
    with (static/'evidence_atlas.css').open('a',encoding='utf8') as css:
        css.write('\n#atlas-technical {display:none!important} #browser-status{padding:9px 5%;text-align:center;background:#182c31;color:#fffdf5;font:15px/1.55 "Segoe UI",sans-serif}\n')
    (DEST/'404.html').write_text('Unknown route. No server API is available.')

if __name__=='__main__':
    if DEST.exists(): raise SystemExit('Build requires a fresh output directory.')
    DEST.mkdir()
    runtime()
    expected=json.loads((ROOT/'cloud/runtime-audit.json').read_bytes())['runtime']
    assert {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (DEST/'runtime').iterdir()}==expected
    bundle()
    website()
    print(sum(x.stat().st_size for x in DEST.rglob('*') if x.is_file()),'asset bytes')
