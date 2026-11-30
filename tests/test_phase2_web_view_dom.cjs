"use strict";
/* Synthetic dataset only. Tests read the actual self-contained HTML template
   and execute its browser-side interactions, never claim user/device testing. */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const {JSDOM}=require("jsdom");

const source=fs.readFileSync(path.resolve(__dirname,"../tools/phase2_web_view.py"),"utf8");
const match=source.match(/HTML = r'''([\s\S]*?)'''/);
assert.ok(match,"the offline explorer HTML must be maintained as one self-contained asset");
const sample={
  frame_count:13,nested_versions:10,revision_chains:4,
  cases:[
    {rank:0,event_id:"us99999z01",event_time_ms:1795000000000,magnitude:4.8,
      stratum:"4.5-5.4/eastern",source_url:"https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=us99999z01",
      product_versions_nested_in_event:2,same_product_revision_chains:0,deleted_product_versions:0,
      browser_transcript_sha256:"abc".repeat(21)+"a"},
    {rank:1,event_id:"us99999z02",event_time_ms:1795000010000,magnitude:6.6,
      stratum:"6.5+/western",source_url:"https://earthquake.usgs.gov/fdsnws/event/1/query?eventid=us99999z02",
      product_versions_nested_in_event:8,same_product_revision_chains:4,deleted_product_versions:1,
      browser_transcript_sha256:"def".repeat(21)+"d"}
  ]
};
const html=match[1].replace("__DATA_JSON__",JSON.stringify(sample));
const dom=new JSDOM(html,{url:"https://local.example.test/",runScripts:"dangerously"});
const d=dom.window.document;
assert.equal(d.querySelector("#n-frame").textContent,"13");
assert.equal(d.querySelector("#n-events").textContent,"2");
assert.equal(d.querySelector("#n-versions").textContent,"10");
assert.equal(d.querySelectorAll("tbody#rows tr").length,2);
assert.equal(d.querySelector("#detail-name").textContent,"us99999z01");

d.querySelector("#band").value="6.5+";
d.querySelector("#band").dispatchEvent(new dom.window.Event("change",{bubbles:true}));
assert.equal(d.querySelectorAll("tbody#rows tr").length,1);
d.querySelector("#rows .open").click();
assert.equal(d.querySelector("#detail-name").textContent,"us99999z02");
assert.equal(d.querySelector("#detail-revisions").textContent,"4");
assert.equal(d.querySelector("#detail-deleted").textContent,"1");
assert.match(d.querySelector("#detail-local").getAttribute("href"),/cases\/us99999z02\.browser-extracted\.geojson/);
assert.match(d.querySelector("#detail-online").href,/earthquake\.usgs\.gov/);
assert.equal(d.querySelector("#detail-online").rel,"noopener noreferrer");

d.querySelector("#language-toggle").click();
assert.equal(d.documentElement.lang,"ar");
assert.equal(d.documentElement.dir,"rtl");
assert.equal(d.querySelector("#language-toggle").getAttribute("aria-pressed"),"true");
assert.match(d.querySelector(".caveat").textContent,/ليست بايتات HTTP أصلية/);
assert.match(d.querySelector("#footer-method").textContent,/المنهجية/);
assert.equal(d.querySelector("#footer-method").getAttribute("href"),"README_AND_EVIDENCE_LIMITS.md");
assert.match(d.querySelector("#detail-scope").textContent,/مسجل/);
d.querySelector("#language-toggle").click();
assert.equal(d.documentElement.dir,"ltr");

d.querySelector("#band").value="";
d.querySelector("#band").dispatchEvent(new dom.window.Event("change"));
d.querySelector("#order").value="versions";
d.querySelector("#order").dispatchEvent(new dom.window.Event("change"));
assert.equal(d.querySelector("#rows .open").textContent,"us99999z02");
d.querySelector("#search").value="nonexistent";
d.querySelector("#search").dispatchEvent(new dom.window.Event("input"));
assert.equal(d.querySelectorAll("tbody#rows tr").length,0);
assert.equal(d.querySelector("#no-results").hidden,false);
assert.match(d.querySelector(".caveat").textContent,/not.*original HTTP response bytes/i);
assert.match(html,/prefers-reduced-motion/);
assert.match(html,/@media\(max-width:580px\)/);
assert.doesNotMatch(html,/https?:\/\/[^\s]*\.js/);
console.log("PASS · Phase 2 offline corpus: AR/EN/RTL, filtering, sorting, inspect, provenance, safe links, responsive contracts");
dom.window.close();
