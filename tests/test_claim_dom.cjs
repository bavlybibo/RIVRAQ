"use strict";
/* Browser-free DOM contract: distinguish metadata-only updates from scientific
   measurement changes; no fake official revision is ever inferred. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {JSDOM} = require("jsdom");

const source = path.resolve(__dirname, "../static");
const dom = new JSDOM(fs.readFileSync(path.join(source, "dashboard.html"), "utf8"), {
  url:"http://127.0.0.1:5000/", runScripts:"outside-only", pretendToBeVisual:true
});
const {window} = dom;
window.fetch = async () => {throw Error("offline test fixture");};
window.RivraqAtlas = {begin(){},isDetailed(){return false;}};
window.eval(fs.readFileSync(path.join(source,"dashboard.js"),"utf8") + "\nwindow.__testRender = renderPlainClaim; window.__endpoints = renderEndpointMagnitudes;");

const snap = (number) => ({magnitude:5, captured_at:`2026-11-29T0${number}:00:00Z`,
  provenance:"official-api",raw_sha256:"0".repeat(64)});
const base = {synthetic:false,snapshots:[snap(1),snap(2)],
  claim_admissibility:{real_source_revision_observed:{admissible:true}},
  comparison:{changed_fields:1, changes:[{field:"source_updated"}]}};

window.__testRender(base);
assert.match(window.document.querySelector("#claim-headline").textContent,/No tracked measurement changed/);
assert.match(window.document.querySelector("#claim-summary").textContent,/metadata update is not a measured seismic change/);

window.__testRender({...base,comparison:{changed_fields:1,changes:[{field:"magnitude"}]}});
assert.match(window.document.querySelector("#claim-headline").textContent,/source-updated revision/);
assert.match(window.document.querySelector("#claim-summary").textContent,/revised estimate is not a physical change/);

window.__testRender({...base,synthetic:true});
assert.match(window.document.querySelector("#claim-headline").textContent,/exercise/);

const difference={magnitude_delta:.4,approx_energy_ratio:3.981};
const gates={energy_estimate_ratio_informative:{admissible:true}};
const first={magnitude:5.1,mag_type:'mb'},latest={magnitude:5.5,mag_type:'mww'};
window.__endpoints(first,latest,difference,gates);
assert.equal(window.document.querySelector('#magnitude-delta').textContent,'Withheld',
  'a raw endpoint difference must not compare mb to mww');
assert.equal(window.document.querySelector('#energy-ratio').textContent,'Withheld');
window.__endpoints({...first,mag_type:null},latest,difference,gates);
assert.equal(window.document.querySelector('#magnitude-delta').textContent,'Withheld');
window.__endpoints({...first,mag_type:'MWW'},latest,difference,gates);
assert.match(window.document.querySelector('#magnitude-delta').textContent,/\+0.4/);
assert.match(window.document.querySelector('#energy-ratio').textContent,/3.981/);
window.__endpoints({...first,magnitude:null},latest,difference,gates);
assert.equal(window.document.querySelector('#magnitude-delta').textContent,'Withheld');

assert.ok(window.document.querySelector(".mobile-section-nav a[href='/verify']"));
assert.ok(window.document.querySelector("#run-tamper-check"));
console.log("PASS · Scientific Change Passport DOM: metadata ≠ measurement; synthetic separation; mobile navigation; tamper action");
