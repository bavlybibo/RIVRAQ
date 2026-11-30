"use strict";
/* Renderer integration test with a mocked GPU/2D surface. This proves wiring,
   fallback and event projection; it is NOT a pixel-perfect 3D browser test. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const {JSDOM} = require("jsdom");
const root = path.resolve(__dirname,"../static");

function run(mockGPU) {
  const dom = new JSDOM(fs.readFileSync(path.join(root,"dashboard.html"),"utf8"),
    {url:"http://127.0.0.1:5010/",runScripts:"outside-only",pretendToBeVisual:true});
  const {window} = dom;
  window.matchMedia=()=>({matches:true,addEventListener(){}});
  window.IntersectionObserver=class {observe(){} disconnect(){}};
  const pen={fillRect(){},clearRect(){},setTransform(){},arc(){},save(){},restore(){},clip(){},
    beginPath(){},moveTo(){},lineTo(){},stroke(){},closePath(){},fill(){},
    getImageData(){return {data:new Uint8ClampedArray(1024*512*4)};},
    createLinearGradient(){return {addColorStop(){}}},
    createRadialGradient(){return {addColorStop(){}}}};
  let drawCalls=0,textureUploads=0;
  const gl={
    VERTEX_SHADER:1,FRAGMENT_SHADER:2,COMPILE_STATUS:3,LINK_STATUS:4,ARRAY_BUFFER:5,
    ELEMENT_ARRAY_BUFFER:6,STATIC_DRAW:7,FLOAT:8,UNSIGNED_SHORT:9,TEXTURE_2D:10,
    TEXTURE_WRAP_S:11,TEXTURE_WRAP_T:12,TEXTURE_MIN_FILTER:13,TEXTURE_MAG_FILTER:14,
    CLAMP_TO_EDGE:15,LINEAR:16,DEPTH_TEST:17,LEQUAL:18,COLOR_BUFFER_BIT:19,
    DEPTH_BUFFER_BIT:20,TRIANGLES:21,RGBA:22,UNSIGNED_BYTE:23,UNPACK_FLIP_Y_WEBGL:24,
    TEXTURE0:25,MAX_TEXTURE_SIZE:26,getParameter(){return 2048;},
    createShader(){return {};},shaderSource(){},compileShader(){},getShaderParameter(){return true;},
    createProgram(){return {};},attachShader(){},linkProgram(){},getProgramParameter(){return true;},
    getAttribLocation(_p,n){return n==="a_position"?0:1;},getUniformLocation(){return {};},
    createBuffer(){return {};},bindBuffer(){},bufferData(){},enableVertexAttribArray(){},
    vertexAttribPointer(){},useProgram(){},createTexture(){return {};},activeTexture(){},
    bindTexture(){},texParameteri(){},uniform1i(){},enable(){},depthFunc(){},clearColor(){},
    texImage2D(){textureUploads++;},pixelStorei(){},viewport(){},uniformMatrix4fv(){},
    uniform1f(){},clear(){},drawElements(){drawCalls++;}
  };
  window.HTMLCanvasElement.prototype.getContext=function(type){
    return type==="2d"?pen:type==="webgl"?(mockGPU?gl:null):null;
  };
  window.eval(fs.readFileSync(path.join(root,"hero_globe.js"),"utf8"));
  return {window,draw:()=>drawCalls,uploads:()=>textureUploads};
}

const fallback=run(false);
assert.ok(fallback.window.document.getElementById("hero-planet-scene").classList.contains("is-orthographic"));
assert.ok(fallback.window.document.querySelector(".hero-stage").classList.contains("has-globe"));
fallback.window.RivraqGlobe.setLand({type:"FeatureCollection",features:[]});

const active=run(true);
assert.ok(active.window.document.querySelector(".hero-stage").classList.contains("has-globe"));
assert.ok(active.draw()>0);
active.window.RivraqGlobe.setEvent(26.3,127.3,{synthetic:false});
assert.equal(active.window.document.getElementById("hero-earth-marker").hidden,false);
active.window.RivraqGlobe.setEvent(null,null);
assert.equal(active.window.document.getElementById("hero-earth-marker").hidden,true);
active.window.RivraqGlobe.setLand({type:"FeatureCollection",features:[{geometry:{type:"Polygon",coordinates:[[[0,0],[1,0],[1,1],[0,1],[0,0]]]}}]});
assert.ok(active.uploads()>=2);
console.log("PASS · WebGL 3D hero and no-GPU fallback, source point and Natural Earth texture path (mocked GPU)");
