"use strict";

/* Optional interaction smoke test. Needs jsdom (test-only), not a production
   dependency. Run with NODE_PATH set to an isolated installed jsdom directory. */
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const crypto=require("node:crypto");
const {JSDOM}=require("jsdom");
const project=path.resolve(__dirname,".."), staticDir=path.join(project,"static");
const original=fs.readFileSync(path.join(project,"data","usgs_4p5_week_capture_2026-11-29.json"));
const source=JSON.parse(original.toString());
const feed={
  raw_sha256:crypto.createHash("sha256").update(original).digest("hex"),
  source_rows:source.features.length,
  mapped_rows:source.features.length,
  events:source.features.map(feature=>({
    id:feature.id,place:feature.properties.place,latitude:feature.geometry.coordinates[1],
    longitude:feature.geometry.coordinates[0],depth_km:feature.geometry.coordinates[2],
    magnitude:feature.properties.mag,mag_type:feature.properties.magType,
    time_utc_ms:feature.properties.time,
    source_url:`https://earthquake.usgs.gov/earthquakes/eventpage/${feature.id}`
  }))
};
async function flush(){await new Promise(resolve=>setImmediate(resolve));await new Promise(resolve=>setImmediate(resolve));}
async function main(){
  const dom=new JSDOM(fs.readFileSync(path.join(staticDir,"dashboard.html"),"utf8"),
    {url:"http://127.0.0.1:8000/",runScripts:"outside-only",pretendToBeVisual:true});
  const {window}=dom,document=window.document;
  window.matchMedia=()=>({matches:false});
  let fetchCount=0,located=null,prepared=null;
  window.fetch=async(pathname)=>{
    assert.equal(pathname,"/api/research/catalog");fetchCount++;
    return {ok:true,json:async()=>feed};
  };
  window.RivraqDashboard={focusCatalogEvent:event=>{located=event;},prepareLiveEvent:id=>{prepared=id;}};
  window.eval(fs.readFileSync(path.join(staticDir,"catalog.js"),"utf8"));
  const click=id=>document.getElementById(id).click();
  click("catalog-toggle");await flush();
  assert.equal(document.getElementById("catalog-workbench").hidden,false);
  assert.equal(document.getElementById("catalog-toggle").getAttribute("aria-expanded"),"true");
  assert.equal(fetchCount,1);
  assert.match(document.getElementById("catalog-results-label").textContent,/86 matches/);
  assert.equal(document.querySelectorAll(".catalog-record").length,16,"pagination limits visual density");
  const mag=document.getElementById("catalog-min-mag");mag.value="6";
  mag.dispatchEvent(new window.Event("change",{bubbles:true}));
  assert.match(document.getElementById("catalog-results-label").textContent,/3 matches/);
  const depth=document.getElementById("catalog-depth");depth.value="deep";
  depth.dispatchEvent(new window.Event("change",{bubbles:true}));
  const selected=document.querySelector(".catalog-record");
  if (selected){selected.click();document.querySelector(".catalog-primary").click();assert.ok(located);}
  click("catalog-clear");
  assert.match(document.getElementById("catalog-results-label").textContent,/86 matches/);
  document.querySelector(".catalog-record").click();
  const first=feed.events[0];
  const sourceLink=document.querySelector(".catalog-inspector .catalog-link");
  assert.ok(sourceLink.href.startsWith("https://earthquake.usgs.gov/earthquakes/eventpage/"));
  document.querySelector(".catalog-primary").click();assert.equal(located.id,first.id);
  document.querySelector(".catalog-secondary").click();assert.equal(prepared,first.id);
  click("catalog-toggle");click("catalog-toggle");await flush();
  assert.equal(fetchCount,1,"catalog data is reused and not refetched on every expansion");
  console.log("PASS · real 86-record DOM explorer: filters, pagination, selection, source link, map focus, prepared capture, fetch scope");
  dom.window.close();
}
main().catch(error=>{console.error(error);process.exitCode=1;});
