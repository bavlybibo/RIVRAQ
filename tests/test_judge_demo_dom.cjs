"use strict";

/* Static-demo user-journey gate with real generated data; no dummy source
   values, no external network and no trusted-origin assumptions. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {JSDOM} = require("jsdom");

const root = path.resolve(__dirname, "..");
const page = fs.readFileSync(path.join(root, "demo/index.html"), "utf8");
const script = fs.readFileSync(path.join(root, "demo/app.js"), "utf8");
const source = JSON.parse(fs.readFileSync(path.join(root, "demo/data.json"), "utf8"));
const flush = () => new Promise(resolve => setImmediate(resolve));

async function main() {
  const dom = new JSDOM(page, {url:"http://127.0.0.1:41139/",runScripts:"outside-only"});
  const {window} = dom;
  const doc = window.document;
  const calls=[];
  window.fetch = async (url, options) => {
    calls.push({url,options});
    assert.equal(url, "data.json", "the preview must not fetch any external data");
    return {ok:true,json:async()=>source};
  };
  window.eval(script);
  await flush();await flush();
  assert.equal(doc.getElementById("fact-responses").textContent, "3");
  assert.equal(doc.getElementById("fact-versions").textContent, "71");
  assert.equal(doc.getElementById("fact-chains").textContent, "15");
  assert.equal(doc.querySelectorAll("#event-select option").length, 3);
  assert.equal(doc.querySelectorAll("#product-select option").length, 3);
  assert.equal(doc.getElementById("source-hash").textContent, source.cases[0].raw_sha256);
  assert.equal(doc.getElementById("download-source").getAttribute("href"), source.cases[0].raw_download);
  assert.equal(doc.getElementById("official-source").href, source.cases[0].source_url);
  assert.equal(doc.getElementById("claim-select").options.length, 8);
  assert.match(doc.getElementById("science-caution").textContent, /not movement of the physical earthquake/);
  const firstCase = source.cases[0].examples[0];
  assert.match(doc.getElementById("difference-count").textContent,
    new RegExp(`${firstCase.transition.reported_qualified_estimate_value_changes.length} qualified estimate changes`));
  assert.equal(firstCase.contract.qualified_origin_value_revision_observed, true);
  assert.equal(doc.querySelectorAll(".replay-result").length, 4,
    "judge can see source-reported assertion continuity before opening the full app");
  assert.match(doc.getElementById("replay-grid").textContent,/188\.422/);
  assert.match(doc.getElementById("replay-grid").textContent,/191/);
  assert.match(doc.getElementById("replay-grid").textContent,/Reported value changed/);
  assert.equal(firstCase.criticality.schema,"rivraq-critical-evidence-inspector-v1");
  assert.equal(firstCase.criticality.synthetic_only,true);
  assert.ok(doc.querySelectorAll(".demo-criticality-card").length>=2,
    "read-only judge preview includes reproducible synthetic stress checks alongside real source");
  assert.match(doc.getElementById("demo-criticality-grid").textContent,/SIMULATED REMOVAL/);

  const event=doc.getElementById("event-select");
  event.value="2";
  event.dispatchEvent(new window.Event("change",{bubbles:true}));
  assert.equal(doc.getElementById("source-hash").textContent, source.cases[2].raw_sha256);
  assert.equal(doc.getElementById("download-source").getAttribute("href"), source.cases[2].raw_download);
  assert.equal(doc.getElementById("product-select").value, "0");
  const originOption=source.cases[2].examples.findIndex(item=>item.product_type==="origin");
  if(originOption>=0){
    doc.getElementById("product-select").value=String(originOption);
    doc.getElementById("product-select").dispatchEvent(new window.Event("change",{bubbles:true}));
    assert.equal(doc.querySelectorAll(".replay-result").length,4);
  }

  const claim=doc.getElementById("claim-select");
  claim.value="upstream_publisher_authentication";
  claim.dispatchEvent(new window.Event("change",{bubbles:true}));
  assert.equal(doc.getElementById("claim-verdict").textContent, "WITHHELD");
  assert.equal(doc.getElementById("missing-proof").hidden, false);

  doc.getElementById("language").click();
  assert.equal(doc.documentElement.lang, "ar");
  assert.equal(doc.documentElement.dir, "rtl");
  assert.match(doc.getElementById("hero-title").textContent, /الحقيقة/);
  assert.equal(doc.getElementById("claim-verdict").textContent, "استنتاج محجوب");
  assert.match(doc.getElementById("demo-criticality-grid").textContent,/حذف افتراضي/);
  if(originOption>=0)assert.match(doc.getElementById("replay-grid").textContent,/المقدار/);
  else assert.match(doc.getElementById("replay-scope").textContent,/مش تقديرًا لأصل الزلزال/,
    "a non-origin product must not be misrepresented as an origin-history claim");
  assert.equal(doc.getElementById("source-hash").textContent, source.cases[2].raw_sha256);
  doc.getElementById("language").click();
  assert.equal(doc.documentElement.dir, "ltr");
  assert.equal(calls.length, 1, "switches must not silently refetch or replace archived evidence");

  console.log("PASS · judge preview: real bytes, 3/71/15 units, nine cases, 8 verdicts, original links, AR/EN, no refetch");
  dom.window.close();
}

main().catch(error => {console.error(error);process.exitCode=1;});
