"use strict";

/* RIVRAQ Evidence Planet / actual 3D WebGL sphere.
   Land silhouettes derive solely from the locally bundled Natural Earth 50m
   geometry, supplied by dashboard.js. Grid, light, orbit and vault are
   decorative. This is not terrain, seismic hazard or shaking information.
   No CDN, animation library, live map requests or GPU requirement for the app.
*/
(() => {
  const canvas = document.getElementById("hero-globe-canvas");
  if (!canvas) return;
  const stage = document.querySelector(".hero-stage");
  const scene = document.getElementById("hero-planet-scene");
  const marker = document.getElementById("hero-earth-marker");
  const motion = window.matchMedia?.("(prefers-reduced-motion: reduce)");
  function startOrthographicFallback() {
    /* Real orthographic Earth projection for machines without WebGL. The
       photographic sphere lighting is decorative; polygons are Natural Earth.
       This renderer intentionally draws on demand, not a wasteful 60fps loop. */
    let drawingCanvas=canvas;
    let pen=canvas.getContext("2d");
    if (!pen) {
      // A browser cannot switch an existing WebGL context to 2D after a
      // shader/link failure. Replace only the decorative canvas, not the DOM
      // record or source data.
      drawingCanvas=document.createElement("canvas");
      drawingCanvas.id="hero-globe-canvas";
      drawingCanvas.setAttribute("role","img");
      drawingCanvas.setAttribute("aria-label","Orthographic real-coastline globe fallback");
      canvas.removeAttribute("id");canvas.style.display="none";
      canvas.after(drawingCanvas);
      pen=drawingCanvas.getContext("2d");
    }
    if (!pen) {
      scene.classList.add("is-fallback");
      window.RivraqGlobe={setLand(){},setEvent(){},resize(){}};
      return;
    }
    scene.classList.add("is-orthographic");stage.classList.add("has-globe");
    const caption=document.querySelector(".hero-planet-caption small");
    if (caption) caption.textContent="ORTHOGRAPHIC FALLBACK · REAL NATURAL EARTH";
    let latitude=15,longitude=127,hasEvent=false,synthetic=false,texturePixels=null;
    const textureCanvas=document.createElement("canvas");
    textureCanvas.width=1024;textureCanvas.height=512;
    const texturePen=textureCanvas.getContext("2d",{willReadFrequently:true});
    const radians=Math.PI/180;
    function resizeFallback() {
      const rect=scene.getBoundingClientRect();
      if (rect.width<10 || rect.height<10) return;
      const dpr=Math.min(window.devicePixelRatio||1,2);
      drawingCanvas.width=Math.floor(rect.width*dpr);drawingCanvas.height=Math.floor(rect.height*dpr);
      pen.setTransform(dpr,0,0,dpr,0,0);
      drawFallback(rect.width,rect.height);
    }
    function project(lat,lon,midLat,midLon,r,cx,cy) {
      const phi=lat*radians,delta=(lon-midLon)*radians,phi0=midLat*radians;
      const z=Math.sin(phi0)*Math.sin(phi)+Math.cos(phi0)*Math.cos(phi)*Math.cos(delta);
      return {x:cx+r*Math.cos(phi)*Math.sin(delta),
        y:cy-r*(Math.cos(phi0)*Math.sin(phi)-Math.sin(phi0)*Math.cos(phi)*Math.cos(delta)),z};
    }
    function drawFallback(width,height) {
      pen.clearRect(0,0,width,height);
      const r=Math.min(height*.39,width*.38),cx=width*.51,cy=height*.50;
      if (r<20) return;
      const ocean=pen.createRadialGradient(cx-r*.36,cy-r*.43,r*.1,cx,cy,r*1.1);
      ocean.addColorStop(0,"#426887");ocean.addColorStop(.48,"#243b65");ocean.addColorStop(1,"#101a39");
      pen.save();pen.shadowColor="rgba(146,122,240,.66)";pen.shadowBlur=37;
      pen.beginPath();pen.arc(cx,cy,r,0,2*Math.PI);pen.fillStyle=ocean;pen.fill();
      pen.shadowBlur=0;pen.clip();
      if (texturePixels && texturePen) {
        // Inverse orthographic projection: every visible pixel samples the
        // correct latitude/longitude from a real Natural Earth world texture.
        // Unlike closing clipped vector rings, this cannot produce large
        // artificial wedge-shaped landmasses at the globe's horizon.
        const size=Math.max(80,Math.round(r*2));
        const projected=document.createElement("canvas");projected.width=size;projected.height=size;
        const surfacePen=projected.getContext("2d");
        const image=surfacePen.createImageData(size,size);
        const destination=image.data,source=texturePixels.data;
        const w=textureCanvas.width,h=textureCanvas.height;
        const phi0=15*radians,s0=Math.sin(phi0),c0=Math.cos(phi0);
        for(let py=0;py<size;py++)for(let px=0;px<size;px++){
          const x=2*(px+.5)/size-1,y=1-2*(py+.5)/size;
          const circle=x*x+y*y;if(circle>1)continue;
          const z=Math.sqrt(Math.max(0,1-circle));
          const lat=Math.asin(Math.max(-1,Math.min(1,y*c0+z*s0)));
          const lon=longitude*radians+Math.atan2(x,z*c0-y*s0);
          const texX=Math.min(w-1,Math.floor(((lon/Math.PI+1)/2%1+1)%1*w));
          const texY=Math.min(h-1,Math.max(0,Math.floor((.5-lat/Math.PI)*h)));
          const index=(texY*w+texX)*4,position=(py*size+px)*4;
          destination[position]=source[index];destination[position+1]=source[index+1];
          destination[position+2]=source[index+2];destination[position+3]=255;
        }
        surfacePen.putImageData(image,0,0);
        pen.drawImage(projected,cx-r,cy-r,r*2,r*2);
      }
      // Curved latitude/longitude graticule reveals the spherical projection.
      pen.lineWidth=.75;pen.strokeStyle="rgba(178,207,248,.22)";
      const line=(samples)=>{
        pen.beginPath();let active=false;
        for(const [lat,lon] of samples){const p=project(lat,lon,15,longitude,r,cx,cy);
          if(p.z>=0){if(!active)pen.moveTo(p.x,p.y);else pen.lineTo(p.x,p.y);active=true;}
          else active=false;
        }
        pen.stroke();
      };
      for(let lat=-60;lat<=60;lat+=30){const samples=[];for(let lon=-180;lon<=180;lon+=3)samples.push([lat,lon]);line(samples);}
      for(let lon=-180;lon<180;lon+=30){const samples=[];for(let lat=-90;lat<=90;lat+=3)samples.push([lat,lon]);line(samples);}
      const shade=pen.createRadialGradient(cx-r*.46,cy-r*.36,r*.13,cx,cy,r*1.08);
      shade.addColorStop(0,"rgba(210,228,255,.16)");shade.addColorStop(.64,"rgba(21,18,52,.1)");shade.addColorStop(1,"rgba(5,9,29,.79)");
      pen.fillStyle=shade;pen.fillRect(cx-r,cy-r,r*2,r*2);
      if (hasEvent) {
        const p=project(latitude,longitude,15,longitude,r,cx,cy);
        if (p.z>0){pen.beginPath();pen.arc(p.x,p.y,5.4,0,2*Math.PI);
          pen.fillStyle=synthetic?"#f4bc92":"#ffe0a5";pen.shadowColor=pen.fillStyle;pen.shadowBlur=16;pen.fill();pen.shadowBlur=0;}
      }
      pen.restore();
      pen.beginPath();pen.arc(cx,cy,r,0,2*Math.PI);pen.lineWidth=1.6;pen.strokeStyle="rgba(183,173,251,.75)";pen.stroke();
    }
    window.RivraqGlobe={
      setEvent(lat,lon,{synthetic:simulated=false}={}){
        hasEvent=Number.isFinite(lat)&&Number.isFinite(lon);
        if(hasEvent){latitude=lat;longitude=lon;}synthetic=simulated;resizeFallback();
      },
      setLand(data){
        if(!Array.isArray(data?.features) || !texturePen)return;
        const w=textureCanvas.width,h=textureCanvas.height;
        texturePen.fillStyle="#1c3557";texturePen.fillRect(0,0,w,h);
        texturePen.fillStyle="#6dabb0";texturePen.strokeStyle="#b0d9d3";texturePen.lineWidth=.9;
        for(const feature of data.features){const geometry=feature.geometry;
          const polygons=geometry?.type==="Polygon"?[geometry.coordinates]:
            geometry?.type==="MultiPolygon"?geometry.coordinates:[];
          for(const polygon of polygons){
            texturePen.beginPath();
            for(const ring of polygon){
              ring.forEach(([lon,lat],index)=>{
                const x=(lon+180)/360*w,y=(90-lat)/180*h;
                if(index===0)texturePen.moveTo(x,y);else texturePen.lineTo(x,y);
              });
              texturePen.closePath();
            }
            texturePen.fill("evenodd");texturePen.stroke();
          }
        }
        texturePixels=texturePen.getImageData(0,0,w,h);
        resizeFallback();
      },resize:resizeFallback
    };
    window.addEventListener("resize",resizeFallback,{passive:true});
    resizeFallback();
  }
  let gl;
  try { gl = canvas.getContext("webgl", {alpha:true,antialias:true,depth:true,premultipliedAlpha:false}); }
  catch { gl = null; }
  if (!gl) {
    startOrthographicFallback();
    return;
  }

  const vertexSource = `
    attribute vec3 a_position;
    attribute vec2 a_uv;
    uniform mat4 u_perspective;
    uniform float u_yaw;
    uniform float u_tilt;
    varying vec3 v_normal;
    varying vec2 v_uv;
    void main() {
      vec3 p = a_position;
      float cx=cos(u_tilt),sx=sin(u_tilt),cy=cos(u_yaw),sy=sin(u_yaw);
      p = vec3(p.x,p.y*cx-p.z*sx,p.y*sx+p.z*cx);
      p = vec3(p.x*cy+p.z*sy,p.y,-p.x*sy+p.z*cy);
      v_normal = p;
      v_uv = a_uv;
      gl_Position = u_perspective * vec4(p.x,p.y,p.z-3.55,1.0);
    }`;
  const fragmentSource = `
    precision mediump float;
    uniform sampler2D u_texture;
    varying vec3 v_normal;
    varying vec2 v_uv;
    void main() {
      vec3 normal = normalize(v_normal);
      vec3 sun = normalize(vec3(-0.35,0.48,0.90));
      float light = 0.37 + 0.69*max(dot(normal,sun),0.0);
      float rim = pow(1.0-max(normal.z,0.0),3.0);
      vec3 surface = texture2D(u_texture,v_uv).rgb;
      vec3 color = surface * light + vec3(0.16,0.13,0.28)*rim;
      gl_FragColor = vec4(color,1.0);
    }`;
  function shader(type,source) {
    const item = gl.createShader(type);gl.shaderSource(item,source);gl.compileShader(item);
    if (!gl.getShaderParameter(item,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(item));
    return item;
  }
  let program;
  try {
    program=gl.createProgram();
    gl.attachShader(program,shader(gl.VERTEX_SHADER,vertexSource));
    gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fragmentSource));
    gl.linkProgram(program);
    if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  } catch(error) {
    startOrthographicFallback();
    return;
  }
  gl.useProgram(program);
  const latitudes=64,longitudes=128,positions=[],uvs=[],indices=[];
  for(let row=0;row<=latitudes;row++) {
    const lat=-Math.PI/2 + Math.PI*row/latitudes;
    const cl=Math.cos(lat);
    for(let col=0;col<=longitudes;col++) {
      const lon=-Math.PI+2*Math.PI*col/longitudes;
      positions.push(cl*Math.cos(lon),Math.sin(lat),cl*Math.sin(lon));
      uvs.push(col/longitudes,row/latitudes);
      if(row<latitudes && col<longitudes) {
        const p=row*(longitudes+1)+col;
        indices.push(p,p+longitudes+1,p+1,p+1,p+longitudes+1,p+longitudes+2);
      }
    }
  }
  function attribute(name,data,size) {
    const buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(data),gl.STATIC_DRAW);
    const location=gl.getAttribLocation(program,name);
    gl.enableVertexAttribArray(location);gl.vertexAttribPointer(location,size,gl.FLOAT,false,0,0);
  }
  attribute("a_position",positions,3);attribute("a_uv",uvs,2);
  const indexBuffer=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indexBuffer);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(indices),gl.STATIC_DRAW);
  const locPerspective=gl.getUniformLocation(program,"u_perspective");
  const locYaw=gl.getUniformLocation(program,"u_yaw");
  const locTilt=gl.getUniformLocation(program,"u_tilt");
  const texture=gl.createTexture();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.uniform1i(gl.getUniformLocation(program,"u_texture"),0);
  gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);
  gl.clearColor(0,0,0,0);
  stage.classList.add("has-globe");

  const earthTexture=document.createElement("canvas");
  const gpuLimit=Number(gl.getParameter?.(gl.MAX_TEXTURE_SIZE))||2048;
  earthTexture.width=Math.min(2048,gpuLimit);
  earthTexture.height=Math.min(1024,Math.max(128,Math.floor(gpuLimit/2)));
  const pen=earthTexture.getContext("2d");
  if(!pen){
    stage.classList.remove("has-globe");scene.classList.add("is-fallback");
    window.RivraqGlobe={setLand(){},setEvent(){},resize(){}};
    return;
  }
  function paintBase() {
    const w=earthTexture.width,h=earthTexture.height;
    const sea=pen.createLinearGradient(0,0,w,h);
    sea.addColorStop(0,"#182844");sea.addColorStop(.53,"#1b2445");sea.addColorStop(1,"#0b2036");
    pen.fillStyle=sea;pen.fillRect(0,0,w,h);
    pen.lineWidth=1;pen.strokeStyle="rgba(187,181,246,.11)";
    for(let lon=0;lon<=360;lon+=15){pen.beginPath();pen.moveTo(lon*w/360,0);pen.lineTo(lon*w/360,h);pen.stroke();}
    for(let lat=0;lat<=180;lat+=15){pen.beginPath();pen.moveTo(0,lat*h/180);pen.lineTo(w,lat*h/180);pen.stroke();}
  }
  function uploadTexture() {
    gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,earthTexture);
  }
  try { paintBase();uploadTexture(); }
  catch {
    stage.classList.remove("has-globe");scene.classList.add("is-fallback");
    window.RivraqGlobe={setLand(){},setEvent(){},resize(){}};
    return;
  }

  let focalLat=26.3381,focalLon=127.3433;
  let targetYaw=(focalLon-90)*Math.PI/180;
  let eventAvailable=false;
  let playing=true,frame=0,now=0;
  const tilt=-0.24;
  let projection=null,cssWidth=0,cssHeight=0;

  function resize() {
    const rect=canvas.getBoundingClientRect();
    cssWidth=Math.max(1,rect.width);cssHeight=Math.max(1,rect.height);
    const dpr=Math.min(window.devicePixelRatio||1,1.5);
    const width=Math.round(cssWidth*dpr),height=Math.round(cssHeight*dpr);
    if(canvas.width!==width || canvas.height!==height){canvas.width=width;canvas.height=height;}
    gl.viewport(0,0,width,height);
    const aspect=cssWidth/cssHeight,near=.1,far=20,f=1/Math.tan((42*Math.PI/180)/2);
    projection=new Float32Array([f/aspect,0,0,0, 0,f,0,0, 0,0,(far+near)/(near-far),-1,
      0,0,2*far*near/(near-far),0]);
    draw();
  }
  function globePoint(lat,lon,yaw) {
    const la=lat*Math.PI/180,lo=lon*Math.PI/180;
    const c=Math.cos(la),x=c*Math.cos(lo),y=Math.sin(la),z=c*Math.sin(lo);
    const xt=x,yt=y*Math.cos(tilt)-z*Math.sin(tilt),zt=y*Math.sin(tilt)+z*Math.cos(tilt);
    return {x:xt*Math.cos(yaw)+zt*Math.sin(yaw),y:yt,z:-xt*Math.sin(yaw)+zt*Math.cos(yaw)};
  }
  function updateMarker(yaw) {
    if(!eventAvailable || !projection || !cssWidth || !cssHeight){marker.hidden=true;return;}
    const p=globePoint(focalLat,focalLon,yaw);
    if(p.z<.18){marker.hidden=true;return;}
    const ndcX=projection[0]*p.x/(3.55-p.z),ndcY=projection[5]*p.y/(3.55-p.z);
    marker.style.left=`${(ndcX+1)*50}%`;
    marker.style.top=`${(1-ndcY)*50}%`;
    marker.hidden=false;
  }
  function draw() {
    if(!projection || !cssWidth || !cssHeight)return;
    gl.useProgram(program);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);
    gl.uniformMatrix4fv(locPerspective,false,projection);
    const yaw=targetYaw+(motion?.matches?0:.055*Math.sin(now/5700));
    gl.uniform1f(locYaw,yaw);gl.uniform1f(locTilt,tilt);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,indexBuffer);
    gl.drawElements(gl.TRIANGLES,indices.length,gl.UNSIGNED_SHORT,0);
    updateMarker(yaw);
  }
  function renderLoop(time) {
    frame=0;now=time;
    if(!motion?.matches && playing && !document.hidden) {
      draw();frame=requestAnimationFrame(renderLoop);
    }
  }
  function schedule() {
    if(frame)cancelAnimationFrame(frame);
    frame=0;
    if(motion?.matches){draw();return;}
    if(playing&&!document.hidden)frame=requestAnimationFrame(renderLoop);
  }
  window.addEventListener("resize",resize,{passive:true});
  document.addEventListener("visibilitychange",schedule);
  motion?.addEventListener?.("change",schedule);
  const watcher=typeof IntersectionObserver!=="undefined" ? new IntersectionObserver(entries=>{
    playing=entries[0]?.isIntersecting??false;schedule();
  },{threshold:.02}):null;
  watcher?.observe(stage);
  canvas.addEventListener("webglcontextlost",event=>{
    event.preventDefault();if(frame)cancelAnimationFrame(frame);
    frame=0;stage.classList.remove("has-globe");scene.classList.add("is-fallback");
  });
  window.RivraqGlobe = {
    setEvent(lat,lon,{synthetic=false}={}) {
      eventAvailable=Number.isFinite(lat)&&Number.isFinite(lon);
      if(eventAvailable){focalLat=lat;focalLon=lon;targetYaw=(lon-90)*Math.PI/180;}
      marker.classList.toggle("synthetic",Boolean(synthetic));draw();
    },
    setLand(data) {
      if(data?.type!=="FeatureCollection" || !Array.isArray(data.features))return;
      paintBase();
      const w=earthTexture.width,h=earthTexture.height;
      pen.fillStyle="#665f88";pen.strokeStyle="rgba(221,203,255,.52)";pen.lineWidth=1.05;
      for(const feature of data.features){
        const geo=feature.geometry;if(!geo)continue;
        const polygons=geo.type==="Polygon"?[geo.coordinates]:geo.type==="MultiPolygon"?geo.coordinates:[];
        for(const polygon of polygons){
          pen.beginPath();
          for(const ring of polygon){
            let prior=null;
            for(const point of ring){
              if(!Array.isArray(point)||point.length<2)continue;
              const x=(point[0]+180)*w/360,y=(90-point[1])*h/180;
              if(prior===null || Math.abs(x-prior)>w/2)pen.moveTo(x,y);
              else pen.lineTo(x,y);
              prior=x;
            }
            pen.closePath();
          }
          pen.fill("evenodd");pen.stroke();
        }
      }
      uploadTexture();scene.classList.add("is-geographic");draw();
    },
    resize
  };
  resize();schedule();
})();
