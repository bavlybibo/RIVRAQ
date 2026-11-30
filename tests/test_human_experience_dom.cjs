"use strict";
/* A browser-free contract for bilingual language/RTL, evidence-first findings,
   exact source provenance, signed-passport labels, and state preservation. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {JSDOM}=require('jsdom');
const staticDir=path.resolve(__dirname,'../static');
const dom=new JSDOM(fs.readFileSync(path.join(staticDir,'dashboard.html'),'utf8'),{
  url:'http://127.0.0.1:8765/',runScripts:'outside-only',pretendToBeVisual:true
});
const w=dom.window,d=w.document;
let resized=0;
w.RivraqAtlas={resize(){resized++;}};
d.documentElement.dataset.sourceState='loading'; // dashboard initializes first
w.eval(fs.readFileSync(path.join(staticDir,'human_experience.js'),'utf8'));
assert.equal(w.RivraqHuman.getLanguage(),'en');
assert.equal(d.documentElement.dir,'ltr');
assert.equal(d.querySelector('#human-verdict').textContent,'Loading source record…');
assert.equal(d.querySelectorAll('.validation-stage-stat').length,3,'one status card per source/review gate');
assert.deepEqual([...d.querySelectorAll('.validation-stage-stat strong')].map(el=>el.textContent),
  ['3','24 / 24','0'],'direct reconnaissance recapture must never be presented as independent human validation');
assert.match(d.querySelector('[data-i18n="validation_recapture_detail"]').textContent,/0 exact-byte matches/);

const real={synthetic:false,comparison:null,snapshots:[{id:'us-test-case',place:'Test Location',provenance:'official-curated'}]};
d.querySelector('#claim-headline').textContent='One retained view. No earlier source revision has been established.';
d.querySelector('#claim-summary').textContent='You can inspect and verify this capture.';
w.RivraqHuman.renderReport(real);
assert.match(d.querySelector('#human-verdict').textContent,/One retained view/);
assert.match(d.querySelector('#human-source-state').textContent,/SAVED USGS-SOURCE/);
assert.match(d.querySelector('#human-limit').textContent,/No publisher signature/);
assert.equal(d.querySelector('#human-views').textContent,'1 captured');
const target=d.querySelector('#verification-result');
target.textContent='INTEGRITY VALID · Signature valid';
d.querySelector('#language-toggle').click();
assert.equal(w.RivraqHuman.getLanguage(),'ar');
assert.equal(d.documentElement.lang,'ar');
assert.equal(d.documentElement.dir,'rtl');
assert.match(d.querySelector('#lab-audit-title').textContent,/فحوص المصدر/);
assert.match(d.querySelector('.version-cases-label').textContent,/لا يستبدل الحدث/);
assert.match(d.querySelector('#validation-stage-title').textContent,/اتأكدنا/);
assert.match(d.querySelector('[data-i18n="validation_method_detail"]').textContent,/اتفاق المراجعين/);
assert.match(d.querySelector('[data-i18n="validation_recapture_detail"]').textContent,/مش توقيع من USGS/);
assert.equal(d.querySelector('#language-toggle').getAttribute('aria-pressed'),'true');
assert.match(d.querySelector('#human-verdict').textContent,/لقطة مصدر واحدة/);
assert.match(d.querySelector('#human-source-state').textContent,/USGS/);
assert.match(d.querySelector('#claim-headline').textContent,/لقطة مصدر واحدة/);
assert.match(d.querySelector('#source-link').textContent,/المصدر الرسمي/);
assert.match(d.querySelector('#view-offline').textContent,/بدون إنترنت/);
assert.equal(target.textContent,'INTEGRITY VALID · Signature valid','never erase an existing verification result');
assert.equal(w.localStorage.getItem('rivraq-ui-language'),'ar');

const simulated={synthetic:true,comparison:{changed_fields:1},snapshots:[{id:'fixture',place:'Fictional',provenance:'synthetic'}]};
d.querySelector('#claim-headline').textContent='This comparison is an exercise — not an observed earthquake revision.';
d.querySelector('#claim-summary').textContent='Both example snapshots were created for testing.';
w.RivraqHuman.renderReport(simulated);
assert.match(d.querySelector('#human-verdict').textContent,/محاكاة/);
assert.match(d.querySelector('#human-source-state').textContent,/تجريبي/);
assert.equal(d.querySelector('.human-answer-status').classList.contains('synthetic'),true);
const claims=[{id:'raw_body_integrity',title:'Original response bytes can be fingerprinted',verdict:'SUPPORTED',
  explanation:'SHA-256 identifies these retained bytes; it does not authenticate USGS as the publisher.',
  required_checks:{original_raw_bytes_retained:true,sha256_matches_retained_bytes:true}}];
const root=d.querySelector('#passport-claims');
root.innerHTML='<details class="passport-claim"><summary><span class="passport-claim-name"><strong>English title</strong></span><span class="passport-verdict">SUPPORTED</span></summary><div class="passport-claim-body"><p>English explanation</p><div class="passport-rule-list"><div class="passport-rule"><span>✓</span><span>Original Raw Bytes Retained</span><strong>PRESENT</strong></div></div></div></details>';
w.RivraqHuman.renderPassport({claims});
assert.match(root.querySelector('.passport-claim-name strong').textContent,/بصمة/);
assert.equal(root.querySelector('.passport-verdict').textContent,'مثبت');
assert.match(root.querySelector('.passport-claim-body > p').textContent,/SHA-256/);
d.querySelector('#language-toggle').click();
assert.equal(d.documentElement.dir,'ltr');
assert.equal(d.querySelector('#validation-stage-title').textContent,'What have we actually verified?');
assert.match(d.querySelector('#human-verdict').textContent,/exercise/);
assert.match(root.querySelector('.passport-claim-name strong').textContent,/Original response/);
assert.equal(root.querySelector('.passport-verdict').textContent,'SUPPORTED');
assert.equal(d.querySelector('#source-link').textContent,'Inspect official source →');
assert.ok(resized>=2,'Atlas asked to resize after RTL switch');
assert.ok(fs.statSync(path.join(staticDir,'evidence_world.svg')).size>5000,'real bundled vector background');
assert.match(fs.readFileSync(path.join(staticDir,'human_experience.css'),'utf8'),/background:#081323 url\('\/static\/evidence_world\.svg'\)/);
// Source-bound v4 science must remain factually correct when translated: a
// method mismatch is NOT evidence that the previous product was absent, and
// an origin magnitude change must not be relabelled as an epicenter movement.
const v4Claim=(verdict)=>({id:'origin_estimate_revision',title:'Origin-product reported estimate changed',
  verdict,explanation:'One source-reported estimate field changed.',
  required_checks:{product_is_origin:true,prior_same_product_version:true}});
root.innerHTML='<details class="passport-claim"><summary><span class="passport-claim-name"><strong>Origin estimate</strong></span><span class="passport-verdict">INSUFFICIENT_EVIDENCE</span></summary><div class="passport-claim-body"><p>Source method mismatch</p></div></details>';
w.RivraqHuman.renderPassport({subject:{earlier_included_update_time:'2026-11-29T11:00:00Z'},
  observations:{reported_blocked_estimate_value_changes:[{field:'magnitude',why_not_comparable:'MAGNITUDE_METHOD_CHANGED_REPORTED_METHOD'}]},
  claims:[v4Claim('INSUFFICIENT_EVIDENCE')]});
d.querySelector('#language-toggle').click();
assert.match(root.querySelector('.passport-claim-body > p').textContent,/النسخة السابقة موجودة/);
assert.match(root.querySelector('.passport-claim-body > p').textContent,/طريقة القياس/);
assert.doesNotMatch(root.querySelector('.passport-claim-body > p').textContent,/لا تحتوي نسخة أقدم/);
w.RivraqHuman.renderPassport({subject:{earlier_included_update_time:'2026-11-29T11:00:00Z'},
  observations:{reported_qualified_estimate_value_changes:[{field:'magnitude'}]},
  claims:[v4Claim('SUPPORTED')]});
assert.match(root.querySelector('.passport-claim-body > p').textContent,/المقدار أو العمق/);
assert.doesNotMatch(root.querySelector('.passport-claim-name strong').textContent,/تغيّر موقع الزلزال/);
w.RivraqHuman.renderPassport({subject:{earlier_included_update_time:'2026-11-29T11:00:00Z'},
  observations:{reported_qualified_estimate_value_changes:[],reported_measurement_method_changes:[{field:'magnitude-type'}]},
  claims:[v4Claim('NOT_OBSERVED')]});
assert.match(root.querySelector('.passport-claim-body > p').textContent,/لم يُرصد اختلاف مؤهل/);
w.RivraqHuman.renderPassport({subject:{earlier_included_update_time:null},
  observations:{reported_blocked_estimate_value_changes:[]},claims:[v4Claim('INSUFFICIENT_EVIDENCE')]});
assert.match(root.querySelector('.passport-claim-body > p').textContent,/لا توجد نسخة أقدم/);
w.RivraqHuman.clearReport('import');
assert.equal(d.querySelector('#human-event').textContent,'—');
assert.match(d.querySelector('#human-verdict').textContent,/لا يوجد سجل/);
d.querySelector('#language-toggle').click();
assert.equal(d.querySelector('#human-verdict').textContent,'No source record is active.');
assert.equal(d.querySelector('#human-views').textContent,'0 active captures');
w.RivraqHuman.clearReport('unavailable');
assert.equal(d.querySelector('#human-verdict').textContent,'Source record unavailable.');
assert.equal(d.querySelector('#claim-headline').textContent,'Source record unavailable.');
w.RivraqHuman.setLanguage('ar');
assert.match(d.querySelector('#human-verdict').textContent,/غير متاح/);
console.log('PASS · Human Experience: EN ↔ AR, RTL, source honesty, passport labels, verification persistence, illustrated background');
