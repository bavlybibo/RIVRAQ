"use strict";

/* Optional jsdom runtime test for mapping transitions without external tiles/GPU.
   Run with NODE_PATH pointing at the isolated test-only jsdom installation. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {JSDOM} = require("jsdom");

async function main() {
  const staticDir = path.resolve(__dirname,"..","static");
  const dom = new JSDOM(fs.readFileSync(path.join(staticDir,"dashboard.html"),"utf8"),
    {url:"http://127.0.0.1:8123/",runScripts:"outside-only"});
  const {window}=dom,document=window.document;
  document.body.dataset.page="explore";
  window.matchMedia=()=>({matches:false});
  window.maplibregl={Map:function(){throw Error("WebGL must never start")},supported:()=>false};
  const observed={maps:0,tiles:0,removed:0,coordinates:[],tileTemplate:"",markers:0};
  let tileHandler=null,loadHandler=null;
  function makeMap(){
    observed.maps++;
    const instance={zoom:7,at:[26.3381,127.3433],setView(coords,z){this.at=coords;this.zoom=z;return this;},
      on(){return this;},remove(){observed.removed++;},invalidateSize(){},getCenter(){return {lat:this.at[0],lng:this.at[1]};},
      getZoom(){return this.zoom;},flyTo(coords,z){this.at=coords;this.zoom=z;observed.coordinates.push(coords);return this;},
      setZoom(z){this.zoom=z;return this;}};
    return instance;
  }
  window.L={map:makeMap,control:{scale:()=>({addTo(){}})},divIcon:(spec)=>spec,
    marker:()=>{observed.markers++;return {bindPopup(){return this;},addTo(){return this;},setLatLng(){},remove(){}};},
    tileLayer:(template)=>{
      observed.tileTemplate=template;
      return {on(name,handler){if(name==="tileload")tileHandler=handler;
          if(name==="load")loadHandler=handler;return this;},
        addTo(){observed.tiles++;return this;}};
    }};
  window.eval(fs.readFileSync(path.join(staticDir,"atlas.js"),"utf8"));
  window.RivraqAtlas.begin();
  assert.equal(observed.maps,0,'Atlas never starts external tiles without explicit activation');
  window.RivraqAtlas.setView('atlas');
  assert.equal(observed.maps,1,"no WebGL routes immediately to local Leaflet");
  assert.match(observed.tileTemplate,/tile\.openstreetmap\.org/);
  assert.equal(document.getElementById("view-raster").getAttribute("aria-pressed"),"true");
  assert.equal(window.RivraqAtlas.getStage(),"connecting");
  tileHandler({tile:{complete:true,naturalWidth:0,naturalHeight:0}});loadHandler();
  assert.equal(window.RivraqAtlas.getStage(),"connecting","Undecoded tiles must not claim a visible map");
  tileHandler({tile:{complete:true,naturalWidth:256,naturalHeight:256}});loadHandler();
  assert.equal(window.RivraqAtlas.getStage(),"online");
  assert.equal(document.getElementById("leaflet-map").classList.contains("is-ready"),true);
  assert.equal(document.getElementById("geo-svg").hasAttribute('hidden'),true);
  assert.equal(window.RivraqAtlas.isDetailed(),true);
  window.RivraqAtlas.setReport({latitude:26.3,longitude:127.3,depth_km:38.294},null);
  window.RivraqAtlas.focusCatalog({latitude:-2,longitude:178,place:"Sample event"});
  assert.deepEqual(Array.from(observed.coordinates[observed.coordinates.length-1]),[-2,178]);
  assert.equal(observed.markers,2,"main evidence and catalog sample remain visually distinct");
  window.RivraqAtlas.reset();
  assert.deepEqual(Array.from(observed.coordinates[observed.coordinates.length-1]),[26.3,127.3]);
  window.RivraqAtlas.zoom(1.3);
  assert.doesNotThrow(()=>window.RivraqAtlas.setReport(null,null),"clearing a source while raster is connected must not dereference stale coordinates");
  window.RivraqAtlas.setView("offline");
  assert.equal(observed.removed,1,"raster map and tile listeners removed on mode switch");
  assert.equal(window.RivraqAtlas.isDetailed(),false);
  assert.equal(document.getElementById("geo-svg").hasAttribute('hidden'),false);
  let rasterTimeout=null;
  window.setTimeout=callback=>{rasterTimeout=callback;return 999;};
  window.RivraqAtlas.retry();
  assert.equal(window.RivraqAtlas.getStage(),"connecting");
  assert.ok(rasterTimeout,"raster timeout is registered if an OSM tile never arrives");
  rasterTimeout();
  assert.equal(window.RivraqAtlas.getStage(),"error");
  assert.equal(window.RivraqAtlas.isDetailed(),false);
  assert.equal(document.getElementById("geo-svg").hasAttribute('hidden'),false);
  console.log("PASS · no-WebGL → OSM raster → tile readiness → separate markers → controls → offline teardown + raster timeout fallback");
  dom.window.close();
}
main().catch(error=>{console.error(error);process.exitCode=1;});
