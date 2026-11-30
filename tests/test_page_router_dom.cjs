"use strict";
/* Routes can deep-link, travel with browser history and keep selected source
   objects and the scientific panels alive without reloading the app. */
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {JSDOM}=require('jsdom');
const root=path.resolve(__dirname,'../static');
const documentText=fs.readFileSync(path.join(root,'dashboard.html'),'utf8');

function start(url) {
  const dom=new JSDOM(documentText,{url,runScripts:'outside-only',pretendToBeVisual:true});
  const w=dom.window,d=w.document;
  let resizeCalls=0, beginCalls=0, landCalls=0;
  w.scrollTo=()=>{};
  w.RivraqAtlas={resize:()=>resizeCalls++,begin:()=>beginCalls++};
  w.RivraqGlobe={resize:()=>{}};
  w.RivraqDashboard={refreshFallback:()=>{},ensureLand:()=>landCalls++};
  w.eval(fs.readFileSync(path.join(root,'human_experience.js'),'utf8'));
  w.eval(fs.readFileSync(path.join(root,'page_router.js'),'utf8'));
  return {dom,w,d,getResize:()=>resizeCalls,getBegins:()=>beginCalls,getLand:()=>landCalls};
}

const {w,d}=start('http://127.0.0.1:8765/history');
assert.equal(w.RivraqPages.getCurrent(),'history');
assert.equal(d.querySelector('#product-history').classList.contains('is-active'),true);
assert.equal(d.querySelector('#answer').classList.contains('is-active'),false);
assert.equal(d.querySelector('#data-lab').closest('#lab-page')!==null,true,'move real source explorer, not a clone');
assert.equal(d.querySelector('#passport-stage').closest('#passport-page')!==null,true,'move passport to independent route');
assert.equal(d.querySelectorAll('#passport-stage').length,1);
assert.equal(d.querySelector('[data-page-link="history"]').getAttribute('aria-current'),'page');
assert.equal(d.querySelector('#route-location').textContent,'Observed version history');

const controls=d.querySelector('#catalog-search');
controls.value='Japan';
const chosen=d.querySelector('#mode-demo');
chosen.classList.add('selected');
w.RivraqPages.go('lab');
assert.equal(w.location.pathname,'/lab');
assert.equal(d.querySelector('#lab-page').classList.contains('is-active'),true);
assert.equal(d.activeElement.id,'route-title','focus moves to visible route heading');
assert.equal(controls.value,'Japan','catalog filters retained across navigation');
w.RivraqPages.go('explore');
assert.equal(chosen.classList.contains('selected'),true,'selected evidence workflow remains intact');

const link=d.querySelector('.paths-grid a[data-page-link="passport"]');
link.dispatchEvent(new w.MouseEvent('click',{bubbles:true,cancelable:true,button:0}));
assert.equal(w.location.pathname,'/passport');
assert.equal(w.RivraqPages.getCurrent(),'passport');
assert.equal(d.querySelector('#passport-page').classList.contains('is-active'),true);
assert.equal(d.querySelector('#product-history').classList.contains('is-active'),false);

w.history.replaceState({},'', '/verify');
w.dispatchEvent(new w.PopStateEvent('popstate'));
assert.equal(w.RivraqPages.getCurrent(),'verify','browser history restores a dedicated page');
d.querySelector('#language-toggle').click();
assert.equal(d.querySelector('#route-title').textContent,'اتأكد من الدليل بنفسك.');
assert.equal(d.querySelector('[data-page-link="verify"]').textContent.trim(),'التحقق');

const deep=start('http://127.0.0.1:8765/lab');
assert.equal(deep.w.RivraqPages.getCurrent(),'lab','direct browser route opens correct workspace');
assert.equal(deep.d.querySelector('#lab-page').classList.contains('is-active'),true);
assert.equal(deep.d.querySelector('.opening').classList.contains('is-active'),false);
assert.equal(deep.getBegins(),0,'deep-link Lab never starts external map');
assert.equal(deep.getLand(),0,'deep-link Lab does not load the heavy globe coastline geometry');
const home=start('http://127.0.0.1:8765/');
assert.equal(home.getBegins(),0,'Overview never starts external map');
assert.equal(home.getLand(),1,'Overview starts the local globe coastline only');
home.w.RivraqPages.go('explore');
assert.equal(home.d.activeElement.id,'route-title');
home.w.RivraqPages.go('overview');
assert.equal(home.d.querySelector('.hero-planet-caption')!==null,true,'the real 3D globe has visible context');
home.w.RivraqPages.go('overview',{anchor:'answer'});
assert.equal(home.d.activeElement.id,'answer-title','anchor navigation focuses the destination heading');
console.log('PASS · Eight routable pages, focus handoff, deferred online map, preserved 3D globe');
