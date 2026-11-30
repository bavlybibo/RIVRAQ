"use strict";

/* Isolated DOM regression using the preserved, actual ComCat origin objects.
   This fixture projection is test-only; the API's Python parser is the
   authoritative source-to-lineage implementation. */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const crypto=require("node:crypto");
const {JSDOM}=require("jsdom");
const base=path.resolve(__dirname,"..");
const raw=fs.readFileSync(path.join(base,"data","comcat_us6000ue3p_superseded_2026-11-29.geojson"));
const source=JSON.parse(raw);
const origin=source.properties.products.origin.filter(p=>p.source==="us"&&p.code==="us6000ue3p")
  .sort((a,b)=>a.updateTime-b.updateTime);
assert.equal(origin.length,2,"real origin has two available source product versions");
const fields=["magnitude","magnitude-type","latitude","longitude","depth","evaluation-status"];
const values=p=>Object.fromEntries(fields.map(key=>[key,p.properties[key]]).filter(([,v])=>v!==undefined));
const versions=origin.map(p=>({
  source:p.source,type:p.type,code:p.code,status:p.status,
  update_time:new Date(p.updateTime).toISOString(),update_millis:p.updateTime,
  reported_properties:values(p),
}));
const transition={reported_property_changes:fields.filter(key=>values(origin[0])[key]!==values(origin[1])[key])
  .map(field=>({field,before:values(origin[0])[field],after:values(origin[1])[field]})),
  content_bytes_compared:false};
const report={
  event_id:source.id,place:source.properties.place,provenance:"official-curated",
  source_url:`https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=${source.id}&includesuperseded=true`,
  raw_sha256:crypto.createHash("sha256").update(raw).digest("hex"),raw_byte_count:raw.length,
  captured_at:"2026-11-29T20:00:00Z",distinct_product_chains:1,distinct_product_versions:2,
  genuine_version_chains:1,superseded_product_versions:1,chains_omitted:0,
  chains:[{source:"us",type:"origin",code:"us6000ue3p",genuine_product_version_chain:true,
    versions,adjacent_transitions:[transition]}]
};
const cases={curated_cases:[{
  event_id:report.event_id,place:report.place,provenance:report.provenance,
  genuine_version_chains:report.genuine_version_chains,
  superseded_product_versions:report.superseded_product_versions,
}],locally_captured_events:[{event_id:report.event_id,unique_raw_responses:1,last_captured_at:"2026-11-29T20:00:00Z"}]};
function passportFor(url){
  const parsed=new URL(url,"http://127.0.0.1:8000"),selected=Number(parsed.searchParams.get("update_millis"));
  const hasPrior=selected===versions[1].update_millis;
  const pointer=p=>`/properties/products/origin/${source.properties.products.origin.indexOf(p)}`;
  const selectedOrigin=hasPrior?origin[1]:origin[0];
  const evidence=hasPrior?[{json_pointer:pointer(origin[0]),update_time:versions[0].update_time,source_sha256:report.raw_sha256},
    {json_pointer:pointer(origin[1]),update_time:versions[1].update_time,source_sha256:report.raw_sha256}]:
    [{json_pointer:pointer(origin[0]),update_time:versions[0].update_time,source_sha256:report.raw_sha256}];
  const item=(id,title,verdict,checks,blocks=[])=>({id,title,verdict,explanation:`Test-derived ${id} source scope`,
    required_checks:checks,evidence,missing_prerequisites:blocks});
  const verdicts=[
    item("raw_body_integrity","Original response bytes can be fingerprinted","SUPPORTED",{raw_retained:true}),
    item("same_product_revision","Two included versions of the same product",hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE",{previous_source_version:hasPrior},hasPrior?[]:["Earlier product version"]),
    item("tracked_property_revision","Tracked source-product properties differ",hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE",{changed_fields:hasPrior}),
    item("origin_estimate_revision","Origin-product reported estimate changed",hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE",{origin_product:true,estimate_changed:hasPrior}),
    ...["reconstructed_whole_event_history","statistically_significant_relocation","upstream_publisher_authentication","linked_product_contents_analysed"]
      .map(id=>item(id,id.replaceAll("_"," "),"WITHHELD",{missing_validated_model:false},["More official source evidence"]))
  ];
  return{original_response:{sha256:report.raw_sha256},subject:{event_id:source.id,product_type:"origin",source:"us",code:"us6000ue3p",
    selected_update_time:new Date(selectedOrigin.updateTime).toISOString(),
    earlier_included_update_time:hasPrior?versions[0].update_time:null},
    verdict_counts:{SUPPORTED:hasPrior?4:1,INSUFFICIENT_EVIDENCE:hasPrior?0:3,WITHHELD:4,
      NOT_OBSERVED:0,NOT_APPLICABLE:0},claims:verdicts};
}
function replayFor(){
  const rows=versions.map((version,index)=>({
    update_time:version.update_time,update_millis:version.update_millis,status:"UPDATE",
    field_assertions:["magnitude","depth","latitude","longitude"].map(field=>({
      field,baseline_reported:values(origin[0])[field],current_reported:values(origin[index])[field],
      baseline_method:field==="magnitude"?"mww":null,current_method:field==="magnitude"?"mww":null,
      status:index===0?"BASELINE_OBSERVATION":
        values(origin[0])[field]===values(origin[index])[field]?"AGREES_WITH_BASELINE":"REPORTED_VALUE_DIFFERS"
    }))
  }));
  return{applicable:true,versions:rows};
}
async function flush(){await new Promise(r=>setImmediate(r));await new Promise(r=>setImmediate(r));}

async function main(){
  const dom=new JSDOM(fs.readFileSync(path.join(base,"static","dashboard.html"),"utf8"),
    {url:"http://127.0.0.1:8000/",runScripts:"outside-only"});
  const {window}=dom,document=window.document;
  let calls=[];
  let stressHashOverride=null;
  window.fetch=async(url,options={})=>{
    calls.push({url,options});
    if(url==="/api/comcat/cases")return{ok:true,json:async()=>cases};
    if(url==="/api/comcat/case/us6000ue3p?view=curated")return{ok:true,json:async()=>report};
    if(url==="/api/comcat/case/us6000ue3p")return{ok:true,json:async()=>({...report,provenance:"official-api"})};
    if(url.startsWith("/api/comcat/replay/us6000ue3p?"))return{ok:true,json:async()=>replayFor()};
    if(url.startsWith("/api/passport/criticality/us6000ue3p?")){
      const selected=Number(new URL(url,"http://127.0.0.1:8000").searchParams.get("update_millis"));
      const hasPrior=selected===versions[1].update_millis;
      return{ok:true,json:async()=>({schema:"rivraq-critical-evidence-inspector-v1",
        original_source_sha256:stressHashOverride||report.raw_sha256,
        scenarios_tested:hasPrior?2:0, supported_claims_sensitive:hasPrior?["origin_estimate_revision"]:[],
        original_verdicts:{same_product_revision:hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE",
          tracked_property_revision:hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE",
          origin_estimate_revision:hasPrior?"SUPPORTED":"INSUFFICIENT_EVIDENCE"},
        scenarios:hasPrior?[{id:"remove_prior_product",kind:"REMOVE_PRIOR_PRODUCT",
          label:"Remove earlier version",original_json_pointer:"/properties/products/origin/0",removed_field:null,
          supported_claims_lost:["origin_estimate_revision"],synthetic_input:true,status:"EVALUATED",
          simulated_verdicts:{same_product_revision:"INSUFFICIENT_EVIDENCE",
            tracked_property_revision:"INSUFFICIENT_EVIDENCE",origin_estimate_revision:"INSUFFICIENT_EVIDENCE"}},
          {id:"remove_selected_field_depth",kind:"REMOVE_SELECTED_FIELD",removed_field:"depth",
           original_json_pointer:"/properties/products/origin/1",supported_claims_lost:[],synthetic_input:true,
           status:"EVALUATED",simulated_verdicts:{same_product_revision:"SUPPORTED",
             tracked_property_revision:"SUPPORTED",origin_estimate_revision:"SUPPORTED"}}]:[]})};
    }
    if(url.startsWith("/api/passport/us6000ue3p?"))return{ok:true,json:async()=>passportFor(url)};
    if(url==="/api/passport/verify")return{ok:true,json:async()=>({
      integrity:"PASS",claims_checked:8,signer_trusted_by_local_anchor:true,
      upstream_source_signature:"NOT VERIFIED / NOT PROVIDED"
    })};
    if(url==="/api/comcat/fetch")return{ok:false,status:503,json:async()=>({detail:"Offline fixture"})};
    throw Error(`Unexpected HTTP route: ${url}`);
  };
  window.eval(fs.readFileSync(path.join(base,"static","product_history.js"),"utf8"));
  await flush();
  assert.equal(document.querySelectorAll(".version-case").length,2);
  assert.equal(document.getElementById("version-evidence").hidden,false);
  assert.equal(document.getElementById("version-count-chains").textContent,"1");
  assert.equal(document.getElementById("version-count-superseded").textContent,"1");
  assert.equal(document.getElementById("version-source-hash").textContent,report.raw_sha256);
  assert.equal(document.querySelectorAll(".version-version-step").length,2);
  assert.equal(document.getElementById("passport-stage").hidden,false);
  assert.equal(document.getElementById("passport-supported").textContent,"4");
  assert.equal(document.querySelectorAll(".passport-claim").length,8);
  assert.match(document.getElementById("passport-bundle-link").search,/view=curated/);
  assert.match(document.getElementById("passport-bundle-link").search,/update_millis=/);
  assert.match(document.getElementById("passport-bundle-link").search,/passport_version=4/);
  assert.match(document.getElementById("passport-claims").textContent,/WITHHELD/);
  assert.equal(document.querySelectorAll('.criticality-test').length,2,
    'a limited evidence-ablation sensitivity test is visible to ordinary users');
  assert.match(document.getElementById('criticality-results').textContent,/claim\(s\) affected/);
  assert.match(document.getElementById("version-inspector").textContent,/191/);
  assert.ok(document.getElementById("version-inspector").textContent.includes("188.422"));
  assert.match(document.getElementById("version-inspector").textContent,/not a statistically tested earthquake relocation/i);
  assert.match(document.querySelector(".assertion-replay").textContent,/188\.422/);
  assert.match(document.querySelector(".assertion-replay").textContent,/191/);
  assert.match(document.querySelector(".assertion-replay").textContent,/Reported value changed/);
  document.querySelectorAll(".assertion-replay-choice")[0].click();
  assert.match(document.querySelector(".assertion-replay").textContent,/Still agrees with first value/,
    "the identical real-source magnitude is not incorrectly marked revised");
  document.documentElement.lang="ar";
  window.RivraqClaimReplay.renderLanguage();
  assert.match(document.querySelector(".assertion-replay").textContent,/القيمة الأولى/,
    "claim replay re-renders when the user changes language");
  assert.match(document.querySelector('.criticality-panel').textContent,/استنتاج تأثر/,
    'the controlled knockout inspector also re-renders in Arabic');
  document.documentElement.lang="en";
  window.RivraqClaimReplay.renderLanguage();
  document.querySelectorAll(".version-version-step")[0].click();
  await flush();
  assert.equal(document.getElementById("passport-supported").textContent,"1");
  assert.equal(document.getElementById("passport-withheld").textContent,"7");
  assert.equal(document.querySelectorAll('.criticality-test').length,0,
    'the first included version has no preceding product to remove');
  assert.match(document.getElementById("passport-bundle-link").search,
    new RegExp(String(origin[0].updateTime)),"first listed version binds to its own passport");
  assert.match(document.getElementById("version-inspector").textContent,/first product version returned/i);
  assert.ok(document.getElementById("version-inspector").textContent.includes("not prove"));
  assert.equal(document.getElementById("version-raw-link").search,"?view=curated",
    "pinned curated raw download must not silently use a subsequently captured response");
  document.querySelectorAll(".version-case")[1].click();await flush();
  assert.equal(document.getElementById("version-raw-link").search,"",
    "locally retained response is separately recoverable after restart");
  assert.match(document.getElementById("passport-bundle-link").search,/view=latest/);
  document.querySelectorAll(".version-case")[0].click();await flush();
  assert.equal(document.getElementById("version-raw-link").search,"?view=curated");
  const before=calls.length;
  const input=document.getElementById("version-event-id");
  input.value="https://host.invalid/";
  document.getElementById("version-fetch").click();
  assert.equal(calls.length,before,"bad ID rejected without a request");
  assert.match(document.getElementById("version-feedback").textContent,/valid USGS event identifier/);
  input.value="us6000ue3p";
  document.getElementById("version-fetch").click();await flush();
  assert.equal(calls.at(-1).url,"/api/comcat/fetch");
  assert.equal(JSON.parse(calls.at(-1).options.body).event_id,"us6000ue3p");
  assert.match(document.getElementById("version-feedback").textContent,/Official capture unavailable.*Offline fixture/);
  assert.equal(document.getElementById("version-source-hash").textContent,report.raw_sha256,
    "offline fetch must not replace saved genuine case with fabricated history");
  assert.equal(document.getElementById("version-raw-link").pathname,"/api/comcat/raw/us6000ue3p");
  const fileInput=document.getElementById("passport-file");
  Object.defineProperty(fileInput,"files",{configurable:true,value:[{size:5,arrayBuffer:async()=>new Uint8Array([80,75,3,4]).buffer}]});
  fileInput.dispatchEvent(new window.Event("change",{bubbles:true}));await flush();
  assert.equal(calls.at(-1).url,"/api/passport/verify");
  assert.match(document.getElementById("passport-verification-result").textContent,/VERIFIED.*8 claims/);
  assert.match(document.getElementById("passport-verification-result").textContent,/USGS signature NOT verified/);
  assert.match(document.getElementById("product-history").textContent,/not reconstructed previous whole-event snapshots/);
  stressHashOverride="0".repeat(64);
  document.querySelectorAll(".version-version-step")[1].click();await flush();
  assert.match(document.getElementById("criticality-results").textContent,/Source changed between inspections/,
    'counterfactual data from a different response body must not be displayed alongside a signed passport');
  assert.equal(document.querySelectorAll(".criticality-test").length,0);
  console.log("PASS · genuine ComCat origin DOM: source hash, chronology, selected field diffs, first-known caveat, offline fallback, validated IDs");
  dom.window.close();
}
main().catch(error=>{console.error(error);process.exitCode=1;});
