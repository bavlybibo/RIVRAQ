"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const {JSDOM}=require("jsdom");
const staticDir=path.resolve(__dirname,"../static");
const dom=new JSDOM(fs.readFileSync(path.join(staticDir,"dashboard.html"),"utf8"),{
  url:"http://127.0.0.1:6000/history",runScripts:"outside-only",pretendToBeVisual:true
});
const {window}=dom;
const source={pinned_source_responses:5,units:{product_versions:71,revision_chains:15,summary_features:86},
  sources:[{source_key:"us6000ue3p",grain:"Product versions",raw_sha256:"a".repeat(64),
    source_url:"https://earthquake.usgs.gov/fdsnws/event/1/"}]};
const score={cases:16,claim_judgments:128,mismatched_verdicts:0,
  case_results:[{case_id:"first",error_count:0}]};
window.fetch=async url=>({ok:true,json:async()=>url.includes("claim-reference")?score:source});
window.eval(fs.readFileSync(path.join(staticDir,"scientific_evidence_v2.js"),"utf8"));
const claims=[
  {id:"same_product_revision",title:"Two included versions",verdict:"SUPPORTED",evidence_gap:{
    is_unverified_or_missing:false,why_it_matters:"No change claimed",next_action:"Not needed"}},
  {id:"statistically_significant_relocation",title:"Relocation is significant",verdict:"WITHHELD",evidence_gap:{
    is_unverified_or_missing:true,next_action:"Validated covariance needed",why_it_matters:"Two points are insufficient"}}
];
const passport={claims,subject:{product_type:"origin",source:"us",code:"us6000ue3p",
  selected_update_time:"2026-11-28T17:14:26Z",earlier_included_update_time:"2026-11-28T13:24:53Z"},
  capture_metadata:{source_response_bytes:123,source_response_sha256:"f".repeat(64),
  local_capture_clock:"2026-11-29T19:28:42Z",acquisition_class:"official-curated",
  local_capture_clock_basis:"Local file write time",headers_preserved_at_acquisition:false,
  http_response_headers_recorded:{},http_status_recorded:null},
  evidence_impact_graph:{nodes:[{id:"prior",label:"Prior version",available:true},
    {id:"covariance",label:"Validated covariance",available:false}],
  edges:[{from:"prior",to:"claim:same_product_revision"},
    {from:"covariance",to:"claim:statistically_significant_relocation"}]}};
window.eval(fs.readFileSync(path.join(staticDir,"human_experience.js"),"utf8"));
window.RivraqEvidenceV2.renderPassport(passport);
assert.equal(window.document.querySelectorAll("#impact-claim-select option").length,2);
const select=window.document.querySelector("#impact-claim-select");
select.value="same_product_revision";
select.dispatchEvent(new window.Event("change",{bubbles:true}));
assert.match(window.document.querySelector("#impact-graph").textContent,/Prior version/);
select.value="statistically_significant_relocation";
select.dispatchEvent(new window.Event("change",{bubbles:true}));
assert.match(window.document.querySelector("#impact-graph").textContent,/Validated covariance needed/);
assert.match(window.document.querySelector("#capture-v2-fields").textContent,/Not preserved/);
window.RivraqHuman.setLanguage("ar");
assert.ok(window.document.querySelector("#impact-claim-select"),"Language change must preserve the interactive select");
assert.match(window.document.querySelector("#impact-graph").textContent,/تغاير/);
assert.match(window.document.querySelector("#capture-v2-fields").textContent,/لم تُحفظ/);
assert.match(window.document.querySelector("#impact-title").textContent,/الأدلة/);
window.RivraqEvidenceV2.ensureCorpus();
setImmediate(()=>{
  assert.match(window.document.querySelector("#corpus-v2-content").textContent,/128/);
  assert.equal(window.document.querySelectorAll(".corpus-v2-source").length,1);
  console.log("PASS · V2 source corpus, localized dependency inspector, missing evidence, unrecorded capture metadata");
});
