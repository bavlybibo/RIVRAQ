"""An entirely local, offline-ready, read-only explorer for the web-text tier.

It exposes only verified *package metadata*. Raw transcripts remain separate
clickable files and are NEVER described as certified official HTTP bytes.
"""

from __future__ import annotations

import json


HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark"><title>RIVRAQ — Revision Corpus Observatory</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,Arial,sans-serif;background:#090f1e;color:#eff4ff;line-height:1.55}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse 68% 32% at 80% 0%,#1a3260 0%,transparent 72%),radial-gradient(ellipse 55% 25% at 0% 35%,#1b243b 0%,transparent 75%),#090f1e;min-height:100vh}
a{color:#91e7e0}a:hover{color:white}button,select,input{font:inherit}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #72e5de;outline-offset:3px}
.skip{position:absolute;left:-1000px;top:8px;z-index:20;padding:10px;background:#fff;color:#10152a}.skip:focus{left:8px}
.wrap{width:min(1360px,calc(100% - 48px));margin:auto}.eyebrow{font-size:12px;text-transform:uppercase;letter-spacing:.19em;font-weight:800;color:#a9c4e8}
.top{border-bottom:1px solid #29384e;background:#080e1bbb}.top .wrap{min-height:76px;display:flex;align-items:center;justify-content:space-between;gap:16px}
.top-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.switch{color:#e5fcf9;border:1px solid #609f9c;border-radius:99px;background:#183b42;padding:8px 14px;cursor:pointer;font-weight:800}.switch:hover{background:#25505a}
.brand{font-weight:900;letter-spacing:.21em;font-size:20px}.chip{font-size:12px;font-weight:700;letter-spacing:.04em;border:1px solid #4f6f8b;color:#c4e8ee;background:#173046;border-radius:99px;padding:8px 13px}
.hero{padding:54px 0 35px;display:grid;grid-template-columns:1.5fr 1fr;gap:35px;align-items:center}.hero h1{font-size:clamp(35px,5.4vw,70px);max-width:730px;line-height:1.09;letter-spacing:-.052em;margin:12px 0 18px}
.hero h1 span{color:#99e5e4}.hero p{color:#bbc9da;max-width:650px;font-size:16px}
.signal{padding:24px;border:1px solid #405575;border-radius:22px;background:linear-gradient(140deg,#1c304c,#0d182a 74%);box-shadow:0 24px 80px #05071130}
.signal svg{width:100%;height:auto}.signal small{color:#b7c6d7;display:block;margin-top:12px}
.caveat{border:1px solid #877344;background:#28271e;color:#f9e9be;border-radius:14px;padding:14px 18px;font-size:14px;margin:0 0 30px}
.metrics{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}.metric{border:1px solid #293b53;background:#121f32b8;border-radius:17px;padding:20px 21px}.metric strong{display:block;font-size:clamp(28px,3.1vw,43px);line-height:1.15;font-variant-numeric:tabular-nums}.metric span{display:block;color:#b3c5dc;font-size:13px;margin-top:7px}
.main{padding:35px 0 68px}.heading{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:20px 0}.heading h2{font-size:clamp(24px,3vw,34px);margin:0;letter-spacing:-.03em}.heading p{margin:6px 0 0;color:#aabed4;font-size:14px}
.tools{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin:22px 0 16px}.tools input,.tools select{color:#eff6ff;background:#14243a;border:1px solid #49607b;border-radius:12px;min-height:46px;padding:10px 13px}.tools input{width:min(350px,100%)}.tools select{max-width:100%}
.bodygrid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(300px,.85fr);gap:18px;align-items:start}.panel{border:1px solid #34465e;border-radius:19px;background:#101c2ecc;overflow:hidden;box-shadow:0 12px 35px #0000001b}
.panelheader{padding:17px 20px;border-bottom:1px solid #273850;display:flex;justify-content:space-between;gap:10px}.panelheader h3{font-size:16px;margin:0}.muted{color:#aebfd4}
.tablewrap{overflow-x:auto}table{width:100%;border-collapse:collapse;text-align:left;font-size:14px}th{font-size:11px;text-transform:uppercase;letter-spacing:.085em;color:#b8cbe4;font-weight:750;background:#17283d}th,td{padding:12px 15px;border-bottom:1px solid #27364a;white-space:nowrap}td{color:#e7eef8}tr:last-child td{border:0}
tbody tr:hover{background:#21344a}tbody tr.active{background:#203b4b;box-shadow:inset 3px 0 #80e7e2}.open{background:transparent;border:0;color:#b1f3eb;text-align:left;text-decoration:underline;text-underline-offset:3px;cursor:pointer;padding:4px 0;font-weight:750}
.bar{height:5px;border-radius:4px;background:#243e55;overflow:hidden;width:95px;margin-top:5px}.bar i{display:block;height:100%;background:#80dcd3;border-radius:4px}
.details{padding:24px}.details h3{font-size:25px;margin:3px 0 6px;overflow-wrap:anywhere}.details p{font-size:14px;color:#b5c6dc;margin:0 0 20px}.dl{display:grid;grid-template-columns:1fr auto;gap:13px 15px;font-size:14px}.dl dt{color:#b4c6dc}.dl dd{margin:0;font-variant-numeric:tabular-nums;font-weight:750}.hash{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;direction:ltr;text-align:left;overflow-wrap:anywhere;font-size:11px;line-height:1.65;display:block;background:#0b1523;border:1px solid #35455b;padding:11px;border-radius:10px;margin:13px 0 18px;color:#c5e5e9}
.actions{display:grid;grid-template-columns:1fr;gap:10px}.button{display:block;text-align:center;text-decoration:none;border:1px solid #76bfbc;background:#18434a;color:#e6fffc;padding:12px;border-radius:12px;font-weight:750;transition:background .12s}.button.secondary{border-color:#4b6581;background:#172941}.button:hover{background:#225866}
.foot{border-top:1px solid #283a51;padding:28px 0 42px;color:#aebfd4;font-size:13px}.foot p{max-width:850px}.off{color:#f2d38c;font-weight:750}.empty{padding:35px;color:#bfcfe2}
[dir=rtl] table{text-align:right}[dir=rtl] .open{text-align:right}[dir=rtl] .hero h1{letter-spacing:0}[dir=rtl] .eyebrow{letter-spacing:.02em}[dir=rtl] .bar i{margin-right:0}
@media(max-width:980px){.hero,.bodygrid{grid-template-columns:1fr}.signal{max-width:620px}.metrics{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:580px){.wrap{width:min(100% - 28px,1360px)}.top .wrap{min-height:64px}.brand{font-size:16px}.chip{font-size:10px}.hero{padding:32px 0 24px;gap:18px}.hero h1{font-size:38px}.metrics{gap:8px}.metric{padding:13px}.metric strong{font-size:30px}.heading{align-items:start;flex-direction:column}.tools input{width:100%}.tools select{flex:1;min-width:150px}.details{padding:17px}th,td{padding:10px 12px}td .bar{width:60px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
</style></head><body><a class="skip" href="#cases">Skip to cases</a>
<header class="top"><div class="wrap"><div class="brand" aria-label="RIVRAQ">RIVRAQ <span style="color:#80e7e2">/ LAB</span></div><div class="top-actions"><button class="switch" id="language-toggle" type="button" aria-label="Switch language" aria-pressed="false">العربية</button><span class="chip">RESEARCH TRANSCRIPT · NOT CERTIFIED HTTP</span></div></div></header>
<main><div class="wrap"><section class="hero" aria-labelledby="hero-title"><div><div class="eyebrow">Phase 2 / Independent scientific evidence</div><h1 id="hero-title">Every claim needs <span>a history.</span></h1><p>An inspectable collection of earthquake-source revisions. Explore genuine source-derived ComCat records, trace their recorded version histories, and see exactly where the evidence stops.</p></div><div class="signal"><div class="eyebrow">OBSERVATION / EVENT → PRODUCT → REVISION</div><svg viewBox="0 0 430 180" role="img" aria-label="Abstract three-layer evidence provenance illustration, not a map of Earth"><defs><linearGradient id="g" x1="0" x2="1"><stop stop-color="#86e4df"/><stop offset="1" stop-color="#728ff4"/></linearGradient></defs><path d="M35 92H395" stroke="#57708e" stroke-dasharray="4 8"/><path d="M75 92L205 40L340 93L205 145Z" stroke="#86e4df" stroke-width="2" fill="none" opacity=".55"/><path d="M205 40L205 145" stroke="#728ff4" stroke-width="2" opacity=".6"/><circle cx="75" cy="92" r="14" fill="#0e2033" stroke="url(#g)" stroke-width="4"/><circle cx="205" cy="40" r="12" fill="#0e2033" stroke="url(#g)" stroke-width="4"/><circle cx="340" cy="93" r="16" fill="#0e2033" stroke="url(#g)" stroke-width="4"/><circle cx="205" cy="145" r="8" fill="#7ce0da"/><g fill="#c8e1f3" font-size="11" font-family="sans-serif"><text x="42" y="125">Event</text><text x="179" y="15">Product</text><text x="320" y="130">Revision</text></g></svg><small>One event body can contain many product versions. They are not independent earthquakes.</small></div></section>
<aside class="caveat"><strong>Scientific source boundary:</strong> These are JSON texts extracted through a third-party web tool from official-query URLs. They are <strong>not</strong> verified original HTTP response bytes, publisher signatures, independent expert labels or an accuracy benchmark.</aside>
<section class="metrics" aria-label="Observed corpus scope"><div class="metric"><strong id="n-frame">–</strong><span>Events in observed selection frame</span></div><div class="metric"><strong id="n-events">–</strong><span>Source-derived event transcripts</span></div><div class="metric"><strong id="n-versions">–</strong><span>Nested ComCat product versions</span></div><div class="metric"><strong id="n-chains">–</strong><span>Same-product revision chains</span></div></section>
<section class="main" id="cases"><div class="heading"><div><div class="eyebrow">01 / Inspect the sampled evidence</div><h2>The revision observatory</h2><p>Search the fixed event sample; compare historical product depth and open its saved transcript.</p></div><span id="counter" class="chip" aria-live="polite"></span></div>
<div class="tools"><label for="search" class="muted">Find event</label><input id="search" type="search" placeholder="Event ID or source stratum" aria-label="Search events"><label for="band" class="muted">Magnitude</label><select id="band" aria-label="Magnitude band"><option value="">All bands</option><option value="4.5-5.4">4.5–5.4</option><option value="5.5-6.4">5.5–6.4</option><option value="6.5+">6.5+</option></select><label for="order" class="muted">Order</label><select id="order"><option value="sample">Fixed sample</option><option value="versions">Most versions</option><option value="revisions">Most revision chains</option></select></div>
<div class="bodygrid"><div class="panel"><div class="panelheader"><h3>Observed event records</h3><span class="muted">UTC · M4.5+</span></div><div class="tablewrap"><table><thead><tr><th scope="col">Event</th><th scope="col">Magnitude</th><th scope="col">UTC</th><th scope="col">Product versions</th><th scope="col">Revision chains</th></tr></thead><tbody id="rows"></tbody></table></div><div class="empty" id="no-results" hidden>No cases match these filters.</div></div>
<aside class="panel" aria-label="Selected record inspection"><div class="details"><div class="eyebrow">02 / Evidence details</div><h3 id="detail-name" aria-live="polite">Choose an event</h3><p id="detail-scope">A product revision is not an independently re-captured complete event history.</p><dl class="dl"><dt>Magnitude / source band</dt><dd id="detail-mag">—</dd><dt>Versions within event</dt><dd id="detail-versions">—</dd><dt>Same-product revisions</dt><dd id="detail-revisions">—</dd><dt>Deleted product versions</dt><dd id="detail-deleted">—</dd><dt>Original HTTP byte verification</dt><dd class="off">Not established</dd><dt>Independent human labels</dt><dd class="off">Not collected</dd></dl><div class="eyebrow" style="margin-top:20px">Saved web-transcript SHA-256</div><code class="hash" id="detail-hash">No event selected</code><div class="actions"><a class="button" id="detail-local" href="#" download>Open saved JSON transcript</a><a class="button secondary" id="detail-online" href="#" target="_blank" rel="noopener noreferrer">Visit official USGS query ↗</a></div></div></aside></div>
</section></div></main>
<footer class="foot"><div class="wrap"><div class="eyebrow">RIVRAQ / WHAT THIS DOES NOT PROVE</div><p><span id="footer-copy">Saved text hashes only detect local changes. The historical snapshot may differ from a later direct-source query. There are no independent reviewer adjudications, error rates, physical relocation tests or USGS publisher signatures in this archive.</span> <a id="footer-method" href="README_AND_EVIDENCE_LIMITS.md">Read methods, units and provenance limits</a>.</p><p><span id="footer-identity">Original publisher product identity:</span> <em>source + type + code + updateTime</em>. <span id="footer-offline">This offline viewer makes no external network request unless you follow an official-source link.</span></p></div></footer>
<script id="corpus-data" type="application/json">__DATA_JSON__</script>
<script>
(() => { 'use strict';
const data=JSON.parse(document.getElementById('corpus-data').textContent);
const events=data.cases;let chosen=events[0]?.event_id||null;let language='en';
const byId=id=>document.getElementById(id);
byId('n-frame').textContent=data.frame_count.toLocaleString();byId('n-events').textContent=events.length.toLocaleString();
byId('n-versions').textContent=data.nested_versions.toLocaleString();byId('n-chains').textContent=data.revision_chains.toLocaleString();
const max=Math.max(1,...events.map(c=>c.product_versions_nested_in_event));
const put=(id,value)=>{byId(id).textContent=String(value)};
function show(e){chosen=e.event_id;put('detail-name',e.event_id);put('detail-scope',(language==='ar'?'مسجل: ':'Recorded ')+new Date(e.event_time_ms).toISOString().slice(0,16).replace('T',' ')+' UTC · '+e.stratum);
put('detail-mag',e.magnitude.toFixed(1)+' · '+e.stratum);put('detail-versions',e.product_versions_nested_in_event);put('detail-revisions',e.same_product_revision_chains);put('detail-deleted',e.deleted_product_versions);
put('detail-hash',e.browser_transcript_sha256);
byId('detail-local').href='cases/'+encodeURIComponent(e.event_id)+'.browser-extracted.geojson';
byId('detail-online').href=e.source_url;render()}
function render(){const query=byId('search').value.trim().toLowerCase(),band=byId('band').value,order=byId('order').value;
let rows=events.filter(e=>(e.event_id+' '+e.stratum).toLowerCase().includes(query)&&(!band||e.stratum.startsWith(band)));
if(order==='versions')rows.sort((a,b)=>b.product_versions_nested_in_event-a.product_versions_nested_in_event||a.rank-b.rank);
if(order==='revisions')rows.sort((a,b)=>b.same_product_revision_chains-a.same_product_revision_chains||a.rank-b.rank);
byId('counter').textContent=rows.length+' / '+events.length+(language==='ar'?' حدث':' events');byId('no-results').hidden=rows.length!==0;
const body=byId('rows');body.replaceChildren();for(const e of rows){const tr=document.createElement('tr');if(e.event_id===chosen)tr.className='active';
const td=document.createElement('td');const btn=document.createElement('button');btn.className='open';btn.textContent=e.event_id;btn.type='button';btn.setAttribute('aria-label','Inspect event '+e.event_id);btn.setAttribute('aria-pressed',String(e.event_id===chosen));btn.addEventListener('click',()=>show(e));td.append(btn);tr.append(td);
for(const value of [e.magnitude.toFixed(1),new Date(e.event_time_ms).toISOString().slice(0,10),e.product_versions_nested_in_event,e.same_product_revision_chains]){const cell=document.createElement('td');cell.textContent=String(value);if(typeof value==='number'&&value===e.product_versions_nested_in_event){const bar=document.createElement('div');bar.className='bar';bar.setAttribute('aria-hidden','true');const fill=document.createElement('i');fill.style.width=(100*value/max).toFixed(1)+'%';bar.append(fill);cell.append(bar)}tr.append(cell)}body.append(tr)}}
const labels={ar:{
hero:'كل ادعاء يحتاج ',history:'إلى سجل أدلة.',intro:'مجموعة قابلة للفحص من تحديثات سجلات الزلازل. استكشف بيانات ComCat المستمدة من المصدر، وشاهد إصداراتها التاريخية وحدود الدليل.',
signal:'نسخ المنتجات داخل حدث واحد ليست زلازل مستقلة.',
caveat:'حد الدليل العلمي: ملفات JSON مستخرجة من روابط المصدر بواسطة أداة ويب خارجية، وليست بايتات HTTP أصلية موثقة، أو توقيع الناشر، أو مراجعات خبراء مستقلة، أو اختبار دقة مكتمل.',
metrics:['أحداث في قائمة الاختيار','سجلات أحداث مستخرجة','نسخ منتجات ComCat الداخلية','سلاسل تعديل لنفس المنتج'],
heading:'مرصد الإصدارات',headingInfo:'ابحث في العينة الثابتة، وقارن عدد الإصدارات والتعديلات وافتح السجل المحفوظ.',
filters:['البحث عن حدث','المقدار','الترتيب'],options:['كل الفئات','العينة الثابتة','الأكثر إصدارات','الأكثر تعديلًا'],placeholder:'معرف الحدث أو فئته',
table:['الحدث','المقدار','التوقيت UTC','نسخ المنتجات','سلاسل التعديل'],panel:'سجلات الأحداث المرصودة',
details:'تفاصيل الأدلة',dt:['المقدار / الفئة','النسخ داخل الحدث','تعديلات نفس المنتج','نسخ المنتجات المحذوفة','توثيق بايتات HTTP الأصلية','مراجعات بشرية مستقلة'],
notEstablished:'غير مثبت',notCollected:'لم تُجمع',hash:'بصمة SHA-256 لنص الويب المحفوظ',
actions:['فتح ملف JSON المحفوظ','فتح استعلام USGS الرسمي ↗'],empty:'لا توجد أحداث تطابق المرشحات.',
footer:'ماذا لا تثبت هذه البيانات',footerInfo:'بصمات النصوص المحفوظة تكشف التغيير المحلي فقط. قد يختلف السجل التاريخي عن استعلام لاحق من المصدر المباشر. لا توجد هنا مراجعات مستقلة، أو معدلات أخطاء، أو اختبارات حركة أرضية، أو توقيعات من USGS.',method:'اقرأ المنهجية وحدود الأدلة',chip:'نص بحثي مستخرج · ليس HTTP أصليًا موثقًا',footerIdentity:'هوية نسخة المنتج عند الناشر:',footerOffline:'لا يجري العرض بدون إنترنت أي طلب خارجي إلا إذا فتحت رابط المصدر الرسمي.',
heroEyebrow:'المرحلة الثانية / أدلة علمية مستقلة',signalEyebrow:'الملاحظة ← الحدث ← المنتج ← التعديل',casesEyebrow:'01 / افحص العينة المحفوظة',metaEyebrow:'02 / تفاصيل الأدلة',
},en:{
hero:'Every claim needs ',history:'a history.',intro:'An inspectable collection of earthquake-source revisions. Explore genuine source-derived ComCat records, trace their recorded version histories, and see exactly where the evidence stops.',
signal:'One event body can contain many product versions. They are not independent earthquakes.',
caveat:'Scientific source boundary: These are JSON texts extracted through a third-party web tool from official-query URLs. They are not verified original HTTP response bytes, publisher signatures, independent expert labels or an accuracy benchmark.',
metrics:['Events in observed selection frame','Source-derived event transcripts','Nested ComCat product versions','Same-product revision chains'],
heading:'The revision observatory',headingInfo:'Search the fixed event sample; compare historical product depth and open its saved transcript.',
filters:['Find event','Magnitude','Order'],options:['All bands','Fixed sample','Most versions','Most revision chains'],placeholder:'Event ID or source stratum',
table:['Event','Magnitude','UTC','Product versions','Revision chains'],panel:'Observed event records',
details:'Evidence details',dt:['Magnitude / source band','Versions within event','Same-product revisions','Deleted product versions','Original HTTP byte verification','Independent human labels'],
notEstablished:'Not established',notCollected:'Not collected',hash:'Saved web-transcript SHA-256',
actions:['Open saved JSON transcript','Visit official USGS query ↗'],empty:'No cases match these filters.',
footer:'WHAT THIS DOES NOT PROVE',footerInfo:'Saved text hashes only detect local changes. The historical snapshot may differ from a later direct-source query. There are no independent reviewer adjudications, error rates, physical relocation tests or USGS publisher signatures in this archive.',method:'Read methods, units and provenance limits',chip:'RESEARCH TRANSCRIPT · NOT CERTIFIED HTTP',footerIdentity:'Original publisher product identity:',footerOffline:'This offline viewer makes no external network request unless you follow an official-source link.',
heroEyebrow:'Phase 2 / Independent scientific evidence',signalEyebrow:'OBSERVATION / EVENT → PRODUCT → REVISION',casesEyebrow:'01 / Inspect the sampled evidence',metaEyebrow:'02 / Evidence details',
}};
function translate(next){language=next;const v=labels[language];document.documentElement.lang=language;document.documentElement.dir=language==='ar'?'rtl':'ltr';
const toggle=byId('language-toggle');toggle.textContent=language==='ar'?'English':'العربية';toggle.setAttribute('aria-pressed',String(language==='ar'));
document.querySelector('.hero h1').firstChild.textContent=v.hero;document.querySelector('.hero h1 span').textContent=v.history;
document.querySelector('.hero p').textContent=v.intro;document.querySelector('.signal small').textContent=v.signal;
document.querySelector('.caveat').textContent=v.caveat;
document.querySelectorAll('.metric span').forEach((n,i)=>n.textContent=v.metrics[i]);
document.querySelector('.heading h2').textContent=v.heading;document.querySelector('.heading p').textContent=v.headingInfo;
document.querySelectorAll('.tools label').forEach((n,i)=>n.textContent=v.filters[i]);
byId('search').placeholder=v.placeholder;byId('band').options[0].text=v.options[0];
byId('order').options[0].text=v.options[1];byId('order').options[1].text=v.options[2];byId('order').options[2].text=v.options[3];
document.querySelectorAll('thead th').forEach((n,i)=>n.textContent=v.table[i]);document.querySelector('.panelheader h3').textContent=v.panel;
document.querySelectorAll('.details .eyebrow')[0].textContent=v.metaEyebrow;
document.querySelectorAll('.dl dt').forEach((n,i)=>n.textContent=v.dt[i]);
document.querySelectorAll('.dl dd.off')[0].textContent=v.notEstablished;document.querySelectorAll('.dl dd.off')[1].textContent=v.notCollected;
document.querySelectorAll('.details .eyebrow')[1].textContent=v.hash;
byId('detail-local').textContent=v.actions[0];byId('detail-online').textContent=v.actions[1];byId('no-results').textContent=v.empty;
document.querySelector('.foot .eyebrow').textContent=v.footer;byId('footer-copy').textContent=v.footerInfo;byId('footer-method').textContent=v.method;
document.querySelector('.top .chip').textContent=v.chip;
byId('footer-identity').textContent=v.footerIdentity;byId('footer-offline').textContent=v.footerOffline;
document.querySelector('.hero .eyebrow').textContent=v.heroEyebrow;
document.querySelector('.signal .eyebrow').textContent=v.signalEyebrow;
document.querySelector('.heading .eyebrow').textContent=v.casesEyebrow;
byId('search').setAttribute('aria-label',v.filters[0]);
if(chosen){const e=events.find(x=>x.event_id===chosen);if(e)put('detail-scope',(language==='ar'?'مسجل: ':'Recorded ')+new Date(e.event_time_ms).toISOString().slice(0,16).replace('T',' ')+' UTC · '+e.stratum)}
render();}
byId('language-toggle').addEventListener('click',()=>translate(language==='en'?'ar':'en'));
for(const id of ['search','band','order'])byId(id).addEventListener(id==='search'?'input':'change',render);
if(events.length)show(events[0]);else render();
})();
</script></body></html>'''


def render(selection: dict, quality: dict) -> bytes:
    by_id = {case["event_id"]: case for case in quality["cases"]}
    enriched = []
    for rank, entry in enumerate(selection["selected"]):
        eid = entry["event_id"]
        enriched.append({**by_id[eid], "rank": rank, "magnitude": entry["magnitude"],
                         "stratum": entry["stratum"], "event_time_ms": entry["event_time_ms"]})
    payload = {"frame_count": selection["frame"]["raw_feature_count"],
               "nested_versions": quality["profile"]["nested_product_versions"],
               "revision_chains": quality["profile"]["same_product_revision_chains"],
               "cases": enriched}
    safe_json = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    return HTML.replace("__DATA_JSON__", safe_json).encode("utf-8")
