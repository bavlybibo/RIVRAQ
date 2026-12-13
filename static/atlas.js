"use strict";

/* v0.6: OSM vector atlas + no-WebGL Leaflet raster fallback + Natural Earth offline.
   Only browser-visible tiles are requested; none are bulk cached/prefetched. */
(function () {
  const $ = (id) => document.getElementById(id);
  const styles = {
    atlas: "https://tiles.openfreemap.org/styles/fiord",
    streets: "https://tiles.openfreemap.org/styles/liberty",
    relief: "https://tiles.openfreemap.org/styles/fiord",
    alternate: "https://tiles.versatiles.org/assets/styles/colorful/style.json"
  };
  const terrain = "https://tiles.mapterhorn.com/tilejson.json";
  let map = null, currentMode = document.documentElement.hasAttribute('data-evidence-atlas') ? "offline" : "atlas", ready = false, starting = false;
  let last = null, previous = null, marker = null, previousMarker = null;
  let catalogCursor = null, catalogMarker = null;
  let rasterMap = null, rasterLayer = null;
  let rasterMarker = null, rasterPreviousMarker = null, rasterCatalogMarker = null;
  let timer = null, errorDetail = "", stage = "waiting", generation = 0, alternateAttempted = false;
  let runtimePromise = null, runtimeReady = Boolean(window.maplibregl?.Map && window.L?.map);
  let lastNote='', lastLabel='', lastDetail='';
  const arabic=()=>document.documentElement.lang==='ar';
  const VECTOR_TIMEOUT_MS = 7000, RASTER_TIMEOUT_MS = 9000;
  const provider = () => currentMode === "alternate" ? "VersaTiles" : "OpenFreeMap";
  const providerDomain = () => currentMode === "alternate" ? "tiles.versatiles.org" : "tiles.openfreemap.org";
  const visible = () => window.RivraqEvidenceAtlas ? window.RivraqEvidenceAtlas.mapVisible() : document.body?.dataset.page === "explore";

  function loadLocalScript(file) {
    return new Promise((resolve,reject)=>{
      const tag=document.createElement("script");
      tag.src=file;tag.async=true;
      tag.onload=resolve;
      tag.onerror=()=>reject(Error(`Local map engine unavailable: ${file}`));
      document.head.appendChild(tag);
    });
  }
  function ensureRuntime() {
    if (!runtimePromise) {
      runtimePromise=Promise.allSettled([
        window.maplibregl?.Map ? Promise.resolve() : loadLocalScript("/static/vendor/maplibre/maplibre-gl.js"),
        window.L?.map ? Promise.resolve() : loadLocalScript("/static/vendor/leaflet/leaflet.js")
      ]).then(()=>{runtimeReady=true;});
    }
    return runtimePromise;
  }
  function connectWhenVisible() {
    if (!visible() || currentMode==="offline") return;
    if (runtimeReady) {
      if (currentMode==="raster") beginRaster();else begin();
      return;
    }
    health("connecting","Preparing the local map engine…","No third-party map request is made until Explore is open. The browser is loading bundled renderers.");
    note("Preparing the locally bundled mapping engines before requesting the visible map area…");
    ensureRuntime().then(()=>{
      if (visible() && currentMode!=="offline") {
        if (currentMode==="raster") beginRaster();else begin();
      }
    });
  }

  function note(text) {lastNote=text;$("map-loading-note").textContent=text;translateMap();}
  function translateMap() {
    if(!arabic()){$('map-loading-note').textContent=lastNote;$('map-health-label').textContent=lastLabel;$('map-health-detail').textContent=lastDetail;$('map-retry').textContent=stage==='online'?'Reload detailed map ↻':'Retry detailed map ↻';return;}
    const names={connecting:'جارٍ تحميل الخريطة التفصيلية',online:'خريطة تفصيلية متصلة',offline:'خريطة سواحل دون اتصال',error:'الخريطة التفصيلية غير متاحة',waiting:'في انتظار اختيار الخريطة'};
    $('map-health-label').textContent=names[stage]||names.waiting;
    $('map-loading-note').textContent=stage==='online'?(currentMode==='relief'?'تضاريس فعلية من المزوّد، وليست عمق الزلزال أو مساحة اهتزاز أو عدم يقين.':'أسماء وطرق فعلية من المزوّد. تُطلب بلاطات المنطقة الظاهرة فقط.'):(stage==='connecting'?'جارٍ طلب نمط الخريطة وبلاطات المنطقة الظاهرة من المزوّد الخارجي.':'سواحل Natural Earth معمّمة فقط؛ لا توجد طرق أو ارتفاعات أو مناطق خطر.');
    $('map-health-detail').textContent=stage==='error'?'تعذّر الاتصال بالمزوّد. بقيت الأدلة محليًا؛ أعد المحاولة أو استخدم السواحل دون اتصال.':stage==='online'?'الخريطة متصلة بالمزوّد؛ لا تُرسل ملفات الدليل.':'الدليل محفوظ محليًا. الاتصال التفصيلي اختياري ويستخدم مزوّدًا خارجيًا.';
    $('map-retry').textContent=stage==='online'?'إعادة تحميل الخريطة':'إعادة محاولة الخريطة';
  }
  function health(kind, label, detail) {
    stage = kind;
    lastLabel=label;lastDetail=detail;
    $("map-health-dot").className = "map-health-dot " + kind;
    $("map-health-label").textContent = label;
    $("map-health-detail").textContent = detail;
    // A provider can stall forever; keep manual retry available even mid-load.
    $("map-retry").disabled = false;
    $("map-retry").textContent = kind === "online" ? "Reload detailed map ↻" : "Retry detailed map ↻";
    translateMap();
    document.dispatchEvent(new CustomEvent("rivraq:map-state",{detail:{stage:kind}}));
  }
  function activate(mode) {
    for (const item of ["atlas", "streets", "relief", "alternate", "raster", "offline"]) {
      const button = $("view-" + item);
      button.classList.toggle("selected", item === mode);
      button.setAttribute("aria-pressed", String(item === mode));
    }
  }
  function cleanup() {
    clearTimeout(timer); timer = null;
    if (map) { map.remove(); map = null; }
    if (rasterMap) { rasterMap.remove(); rasterMap = null; }
    rasterLayer = rasterMarker = rasterPreviousMarker = rasterCatalogMarker = null;
    marker = null; previousMarker = null; catalogMarker = null; ready = false; starting = false;
    $("maplibre-map").classList.remove("is-ready");
    $("maplibre-map").setAttribute("aria-hidden", "true");
    $("leaflet-map").classList.remove("is-ready");
    $("leaflet-map").setAttribute("aria-hidden", "true");
  }
  function fallback(reason, failed = false) {
    cleanup(); currentMode = "offline"; activate("offline");
    $("geo-svg").toggleAttribute("hidden", false); $("map-connecting").hidden = true;
    $("map-engine-label").textContent = "OFFLINE · NATURAL EARTH 1:50M";
    $("map-attribution").innerHTML = '<a href="https://www.naturalearthdata.com/" target="_blank" rel="noopener">Natural Earth · public domain</a><span>·</span><span>Generalized coastline · not a hazard map</span>';
    $("map-scale").hidden = false; note(reason);
    health(failed ? "error" : "offline", failed ? "Detailed map unavailable" : "Offline map selected",
      failed ? `Reason: ${errorDetail || "style/tiles unavailable"}. Local engine works independently; map tiles need an external provider. Check both service links or retry.` :
      "Real Natural Earth coastline only. Select Detailed atlas for roads and place names.");
    window.RivraqDashboard?.refreshFallback();
  }
  function showOnline() {
    if (!ready || !map || currentMode === "offline") return;
    $("maplibre-map").classList.add("is-ready");
    $("maplibre-map").setAttribute("aria-hidden", "false");
    $("geo-svg").toggleAttribute("hidden", true); $("map-connecting").hidden = true;
    $("map-engine-label").textContent = currentMode === "relief" ? "OSM + MAPTERHORN TERRAIN" : `MAPLIBRE · ${provider().toUpperCase()}`;
    $("map-attribution").innerHTML = (currentMode === "alternate" ?
      '<a href="https://versatiles.org/" target="_blank" rel="noopener">VersaTiles</a>' :
      '<a href="https://openfreemap.org/" target="_blank" rel="noopener">OpenFreeMap</a>') +
      '<span>·</span><a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a>' +
      (currentMode === "relief" ? '<span>·</span><a href="https://mapterhorn.com/attribution" target="_blank" rel="noopener">Mapterhorn terrain</a>' : "");
    $("map-scale").hidden = true; map.resize();
    const center=map.getCenter();
    window.RivraqDashboard?.showMapCenter(center.lat,center.lng,map.getZoom());
    health("online", `${provider()} · detailed map connected`, `MapLibre v5.24.1 runs locally. Place names and streets are OSM vector tiles from ${providerDomain()}. Evidence stays local.`);
    note(currentMode === "relief" ? "Real terrain elevation. This shading is not earthquake depth, shaking, risk or uncertainty." :
      `Real street and place labels from ${provider()}. Only the viewed tile area is requested from the map provider.`);
  }
  function createMarker(item, earlier) {
    const button = document.createElement("button"); button.type = "button";
    button.className = earlier ? "atlas-previous" : "atlas-epicenter";
    const role = item.atlas_role === "context" ? (arabic()?"سياق الحدث الحالي":"Current event context")
      : earlier ? (arabic()?"الإصدار الأقدم المُدرج":"Earlier included estimate") : (arabic()?"تقدير الإصدار المختار":"Selected version estimate");
    button.title = (item.atlas_index ? item.atlas_index + " · " : "") + role;
    if (item.atlas_role) button.textContent=item.atlas_index ?? "·";
    button.setAttribute("aria-label", button.title);
    const panel = document.createElement("div");panel.className="rivraq-popup-body";
    const title = document.createElement("strong");title.textContent=button.title;
    const detail = document.createElement("p");
    const lat = `${Math.abs(item.latitude).toFixed(4)}° ${item.latitude >= 0 ? "N" : "S"}`;
    const lon = `${Math.abs(item.longitude).toFixed(4)}° ${item.longitude >= 0 ? "E" : "W"}`;
    detail.dir="ltr";
    detail.textContent = `${lat} · ${lon}` + (item.depth_km == null ? "" : ` · ${Number(item.depth_km).toFixed(1)} km`);
    const caveat = document.createElement("small");caveat.textContent=arabic()?"تقدير نقطة مصدر فقط، دون استنتاج مساحة اهتزاز أو نطاق عدم يقين.":"Source point estimate only; no shaking footprint or uncertainty radius.";
    panel.append(title,detail,caveat);
    const pin = new window.maplibregl.Marker({element:button,anchor:"center"})
      .setLngLat([item.longitude,item.latitude])
      .setPopup(new window.maplibregl.Popup({offset:24,maxWidth:"300px"}).setDOMContent(panel)).addTo(map);
    // A native button and MapLibre's keypress handler would otherwise toggle
    // twice on Enter. Own keyboard activation once, leaving pointer behavior.
    button.addEventListener("keydown",event=>{
      if(event.key==="Enter" || event.key===" ") {
        event.preventDefault();event.stopImmediatePropagation();pin.togglePopup();
      }
    });
    return pin;
  }
  function moveMarkers() {
    if (!map || !last) return;
    if (!marker) marker=createMarker(last,false);
    else marker.setLngLat([last.longitude,last.latitude]);
    const moved = previous && (previous.latitude!==last.latitude || previous.longitude!==last.longitude);
    if (moved) {
      if (!previousMarker) previousMarker=createMarker(previous,true);
      else previousMarker.setLngLat([previous.longitude,previous.latitude]);
    } else if (previousMarker) {previousMarker.remove();previousMarker=null;}
  }
  function moveCatalogMarker() {
    if (!map || !catalogCursor) return;
    if (!catalogMarker) {
      const pin=document.createElement("button");pin.type="button";
      pin.className="atlas-catalog-cursor";
      pin.setAttribute("aria-label","Archived summary preview marker, not the primary evidence event");
      pin.title="Archived USGS summary sample, not the detailed evidence record";
      const panel=document.createElement("div");panel.className="rivraq-popup-body";
      const heading=document.createElement("strong");heading.textContent="Archived summary preview";
      const place=document.createElement("p");place.textContent=catalogCursor.place;
      const caution=document.createElement("small");
      caution.textContent="Summary feed location only. No authentic revision or hazard footprint has been inferred.";
      panel.append(heading,place,caution);
      catalogMarker=new window.maplibregl.Marker({element:pin,anchor:"center"})
        .setPopup(new window.maplibregl.Popup({offset:24,maxWidth:"300px"}).setDOMContent(panel)).addTo(map);
    }
    catalogMarker.setLngLat([catalogCursor.longitude,catalogCursor.latitude]);
  }
  function leafletMarker(item, kind) {
    const label = kind === "catalog" ? "Archived summary preview, not authenticated event detail" :
      (item.atlas_index ? item.atlas_index+" · " : "") + (item.atlas_role === "context" ? (arabic()?"سياق الحدث الحالي":"Current event context") :
      kind === "earlier" ? (arabic()?"الإصدار الأقدم المُدرج":"Earlier included estimate") : (arabic()?"تقدير الإصدار المختار":"Selected version estimate"));
    const icon = window.L.divIcon({className:"rivraq-leaflet-pin",html:
      `<span class="${kind === "catalog" ? "atlas-catalog-cursor" : kind === "earlier" ? "atlas-previous" : "atlas-epicenter"}" aria-hidden="true">${Number.isInteger(item.atlas_index) ? item.atlas_index : ""}</span>`,
      iconSize:[28,28],iconAnchor:[14,14]});
    const popup = document.createElement("div");popup.className="rivraq-popup-body";
    const headline = document.createElement("strong");headline.textContent=label;
    const details = document.createElement("p");
    details.dir="ltr";
    details.textContent = kind === "catalog" ? item.place :
      `${item.latitude.toFixed(4)}°, ${item.longitude.toFixed(4)}°` + (item.depth_km == null ? "" : ` · ${Number(item.depth_km).toFixed(1)} km`);
    const note = document.createElement("small");note.textContent=arabic()?"تقدير نقطة فقط، دون مساحة اهتزاز أو نطاق عدم يقين أو تغيّر مُفترض.":"Point estimate only · no shaking footprint, confidence radius, or inferred revision.";
    popup.append(headline,details,note);
    return window.L.marker([item.latitude,item.longitude],{icon,title:label,keyboard:true,alt:label})
      .bindPopup(popup).addTo(rasterMap);
  }
  function moveRasterMarkers() {
    if (!rasterMap) return;
    if (last) {
      if (!rasterMarker) rasterMarker=leafletMarker(last,"current");
      else rasterMarker.setLatLng([last.latitude,last.longitude]);
      const changed=previous && (previous.latitude !== last.latitude || previous.longitude !== last.longitude);
      if (changed) {
        if (!rasterPreviousMarker) rasterPreviousMarker=leafletMarker(previous,"earlier");
        else rasterPreviousMarker.setLatLng([previous.latitude,previous.longitude]);
      } else if (rasterPreviousMarker) {rasterPreviousMarker.remove();rasterPreviousMarker=null;}
    }
    if (catalogCursor) {
      if (!rasterCatalogMarker) rasterCatalogMarker=leafletMarker(catalogCursor,"catalog");
      else rasterCatalogMarker.setLatLng([catalogCursor.latitude,catalogCursor.longitude]);
    } else if (rasterCatalogMarker) {rasterCatalogMarker.remove();rasterCatalogMarker=null;}
  }
  function beginRaster(reason="") {
    if (!runtimeReady) {currentMode="raster";activate("raster");connectWhenVisible();return;}
    cleanup(); currentMode="raster";activate("raster");
    const attempt=++generation; starting=true;
    $("geo-svg").toggleAttribute("hidden", false);$("map-connecting").hidden=false;
    health("connecting","Connecting to OSM raster tiles…","No graphics acceleration needed. Loading only viewport tiles from tile.openstreetmap.org; provider terms and availability apply.");
    note(reason || "Loading a detailed, WebGL-free street map with place labels…");
    if (!window.L?.map) {
      errorDetail="Bundled Leaflet renderer missing";
      fallback("Neither detailed map engine could start; the real offline coastline remains available.",true);return;
    }
    try {
      const focus=catalogCursor || last;
      rasterMap=window.L.map("leaflet-map",{zoomControl:false,preferCanvas:true,worldCopyJump:true,zoomSnap:.5,
        attributionControl:true}).setView(focus?[focus.latitude,focus.longitude]:[26.3381,127.3433],previous && !catalogCursor ? 9 : 7);
      window.L.control.scale({metric:true,imperial:false,position:"bottomleft",maxWidth:100}).addTo(rasterMap);
      rasterMap.on("moveend",()=>{
        if (!rasterMap || !ready) return;
        const pos=rasterMap.getCenter();window.RivraqDashboard?.showMapCenter(pos.lat,pos.lng,rasterMap.getZoom());
      });
      rasterLayer=window.L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{
        maxZoom:19,maxNativeZoom:19,updateWhenIdle:true,keepBuffer:1,detectRetina:false,
        attribution:'<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a>'
      });
      let loadedTiles=0, failedTiles=0;
      const revealRaster=()=>{
        if (attempt!==generation || !rasterMap) return;
        if (failedTiles) {
          fallback("Some map tiles failed. Showing offline Natural Earth coastlines.",true);
          return;
        }
        if (loadedTiles===0) return;
        clearTimeout(timer);timer=null;starting=false;ready=true;
        moveRasterMarkers();
        $("leaflet-map").classList.add("is-ready");
        $("leaflet-map").setAttribute("aria-hidden","false");
        $("geo-svg").toggleAttribute("hidden", true);$("map-connecting").hidden=true;
        $("map-engine-label").textContent="RASTER · OPENSTREETMAP";
        $("map-attribution").innerHTML='<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap contributors</a><span>·</span><span>Raster map · online, no WebGL</span>';
        $("map-scale").hidden=true;
        rasterMap.invalidateSize();
        const center=rasterMap.getCenter();
        window.RivraqDashboard?.showMapCenter(center.lat,center.lng,rasterMap.getZoom());
        health(failedTiles ? "error" : "online",failedTiles ? "OSM raster tiles partially loaded" : "OSM raster map connected",
          `${loadedTiles} raster tiles loaded; ${failedTiles} failed. Browser GPU is not required. OSM service is best-effort, not a guaranteed production backend.`);
        note(failedTiles ? "Some street tiles failed to load. Try moving or zooming the map, or retry another provider. Source evidence remains unchanged." :
          "Real roads and place names. Only the visible viewport is requested from OpenStreetMap; source evidence stays local.");
      };
      rasterLayer.on("tileload",event=>{
        if (event.tile?.complete && event.tile.naturalWidth>0 && event.tile.naturalHeight>0) loadedTiles++;
      });
      rasterLayer.on("load",revealRaster);
      rasterLayer.on("tileerror",()=>{
        if (attempt!==generation) return;
        failedTiles++;
        errorDetail="OpenStreetMap raster tile request failed or was blocked";
        if (ready) fallback("Raster tiles became unavailable. Showing offline Natural Earth coastlines.",true);
      });
      timer=setTimeout(()=>{
        if (attempt!==generation || ready) return;
        errorDetail ||= "OSM raster tiles took more than 9 seconds";
        fallback("The raster provider also did not respond; showing truthful offline Natural Earth coastlines.",true);
      },RASTER_TIMEOUT_MS);
      rasterLayer.addTo(rasterMap);
    } catch (error) {
      errorDetail=String(error.message||error);
      fallback("The no-GPU map couldn't initialize; showing truthful offline coastlines.",true);
    }
  }
  function addRelief() {
    if (!map || currentMode!=="relief" || !map.isStyleLoaded()) return;
    try {
      if (!map.getSource("rivraq-dem")) map.addSource("rivraq-dem",{type:"raster-dem",url:terrain,encoding:"terrarium",tileSize:512,
        attribution:'<a href="https://mapterhorn.com/attribution">Mapterhorn</a>'});
      if (!map.getLayer("rivraq-hillshade")) {
        const firstLabel=(map.getStyle().layers || []).find(layer=>layer.type==="symbol");
        map.addLayer({id:"rivraq-hillshade",type:"hillshade",source:"rivraq-dem",paint:{
          "hillshade-shadow-color":"#112d38","hillshade-highlight-color":"#b7d8c8",
          "hillshade-accent-color":"#5c847d","hillshade-exaggeration":0.43}},firstLabel?.id);
      }
    } catch (error) {note(`Base map works, but terrain is unavailable: ${error.message}`);}
  }
  function vectorFrameReady() {
    if (!map || !map.loaded() || !map.areTilesLoaded()) return false;
    const canvas=map.getCanvas();
    if (!canvas.width || !canvas.height || !canvas.clientWidth || !canvas.clientHeight) return false;
    const vector=Object.values(map.getStyle().sources).some(source=>source.type==="vector");
    // A featureless vector viewport cannot confirm geography. Retain the
    // deadline and fall back, including over genuinely empty ocean tiles.
    return !vector || map.queryRenderedFeatures().length>0;
  }
  function begin() {
    if (starting || ready || currentMode === "offline") return;
    if (!runtimeReady) {connectWhenVisible();return;}
    cleanup(); const attempt=++generation; starting=true;errorDetail="";activate(currentMode);
    $("geo-svg").toggleAttribute("hidden", false);$("map-connecting").hidden=false;
    note("Opening local mapping engine, then fetching real street and geographic tiles…");
    health("connecting",`Connecting to ${provider()}…`,`Local MapLibre renderer is ready; requesting live map style and viewport tiles from ${providerDomain()}.`);
    if (!window.maplibregl?.Map) {
      errorDetail="MapLibre renderer script missing";beginRaster("Vector renderer unavailable. Trying the bundled no-GPU raster alternative…");return;
    }
    // Windows WebKit can return features and a drawn framebuffer while
    // presenting an empty layer. Do not disable WebGL on macOS/iOS Safari.
    if (/^Win/.test(navigator.platform) && /AppleWebKit.*Version\/.*Safari\//.test(navigator.userAgent)) {
      beginRaster("Using OpenStreetMap raster tiles for Windows WebKit display compatibility.");return;
    }
    if (window.maplibregl.supported && !window.maplibregl.supported()) {
      errorDetail="WebGL disabled or unsupported";
      beginRaster("WebGL is blocked or unsupported. Switching to real labeled OSM streets without graphics acceleration…");return;
    }
    try {
      const center=catalogCursor?[catalogCursor.longitude,catalogCursor.latitude]:last?[last.longitude,last.latitude]:[127.3433,26.3381];
      map=new window.maplibregl.Map({container:"maplibre-map",style:styles[currentMode],center,zoom:7.5,
        attributionControl:true,maxZoom:18,minZoom:1,dragRotate:false,pitchWithRotate:false,
        fadeDuration:window.matchMedia("(prefers-reduced-motion: reduce)").matches?0:150});
      map.addControl(new window.maplibregl.ScaleControl({unit:"metric",maxWidth:110}),"bottom-left");
      map.on("style.load",()=>{
        if (attempt!==generation || !map) return;
        health("connecting","Style received · loading geographic tiles","The provider style responded. Waiting for vector tiles and labels to draw.");
        addRelief();
      });
      map.on("moveend",()=>{
        if (!map || !ready) return;
        const c=map.getCenter();window.RivraqDashboard?.showMapCenter(c.lat,c.lng,map.getZoom());
      });
      map.on("error",(event)=>{
        if (attempt!==generation || !event?.error) return;
        errorDetail=String(event.error.message || "Tile request failed").slice(0,200);
        if (ready && currentMode==="relief") note("Terrain source may be unavailable. Map labels and reported coordinates are independent.");
      });
      timer=setTimeout(()=>{
        if (attempt!==generation || ready) return;
        errorDetail ||= `${provider()} style/tiles took more than 7 seconds`;
        if (!alternateAttempted && currentMode !== "alternate") {
          alternateAttempted = true;
          ++generation;cleanup();currentMode = "alternate";
          begin();
          note("OpenFreeMap did not finish. Automatically trying an independent OSM tile provider: VersaTiles…");
        } else beginRaster("Both vector providers timed out. Trying detailed OSM raster tiles before the offline fallback…");
      },VECTOR_TIMEOUT_MS);
      map.once("idle",()=>{
        if (attempt!==generation || !vectorFrameReady()) return;
        clearTimeout(timer);starting=false;ready=true;
        if (last && map.getZoom()<6)map.jumpTo({center:[last.longitude,last.latitude],zoom:7.5});
        moveMarkers();moveCatalogMarker();showOnline();addRelief();
      });
    } catch (error) {errorDetail=error.message;beginRaster("WebGL map failed to initialize. Trying the no-GPU street map…");}
  }
  function setView(mode) {
    if (!(mode in styles) && mode!=="offline" && mode!=="raster") return;
    if (mode==="offline") {++generation;fallback("Offline outline selected — generalized coastline, no street names or elevation data.");return;}
    if (mode==="raster") {beginRaster();return;}
    alternateAttempted = mode === "alternate";
    currentMode=mode;activate(mode);
    if (!ready || !map) {if (starting || rasterMap) {++generation;cleanup();}connectWhenVisible();return;}
    note(`Switching to ${mode==="relief"?"terrain":mode==="streets"?"street labels":mode==="alternate"?"alternative OSM map":"dark atlas"}…`);
    health("connecting","Switching map style…","Your online map is active; downloading the requested OSM map style.");
    try {
      const styleAttempt=++generation;
      clearTimeout(timer);
      timer=setTimeout(()=>{
        if(styleAttempt!==generation || !map)return;
        errorDetail="Map style switch did not become ready within 9 seconds";
        beginRaster("Selected vector style did not finish. Trying the independent raster street map…");
      },9000);
      map.setStyle(styles[mode]);
      map.once("style.load",()=>{if (styleAttempt===generation && map){addRelief();note("Style received. Waiting for visible map tiles and labels…");}});
      map.once("idle",()=>{if (styleAttempt===generation && vectorFrameReady()){clearTimeout(timer);timer=null;showOnline();}});
    } catch(error){errorDetail=error.message;beginRaster("Style switch could not complete. Trying raster streets…");}
  }
  function setReport(record, first) {
    // Rebuild source popups as well as coordinates; no stale source details.
    marker?.remove();previousMarker?.remove();rasterMarker?.remove();rasterPreviousMarker?.remove();marker=previousMarker=rasterMarker=rasterPreviousMarker=null;
    last=record;previous=first && first!==record?first:null;moveMarkers();moveRasterMarkers();
    if(map && ready && last)map.flyTo({center:[last.longitude,last.latitude],zoom:Math.max(map.getZoom(),7.5),
      duration:window.matchMedia("(prefers-reduced-motion: reduce)").matches?0:700});
    if (rasterMap && ready && last)rasterMap.flyTo([last.latitude,last.longitude],Math.max(rasterMap.getZoom(),7),{
      animate:!window.matchMedia("(prefers-reduced-motion: reduce)").matches,duration:.7});
  }
  function focusCatalog(event) {
    if (!event || !Number.isFinite(event.latitude) || !Number.isFinite(event.longitude)) return;
    catalogCursor=event;moveCatalogMarker();moveRasterMarkers();
    if(map&&ready)map.flyTo({center:[event.longitude,event.latitude],zoom:6.7,
      duration:window.matchMedia("(prefers-reduced-motion: reduce)").matches?0:680});
    if(rasterMap&&ready)rasterMap.flyTo([event.latitude,event.longitude],7,{
      animate:!window.matchMedia("(prefers-reduced-motion: reduce)").matches,duration:.7});
  }
  function reset(){catalogCursor=null;if(catalogMarker){catalogMarker.remove();catalogMarker=null;}
    moveRasterMarkers();
    if(map&&ready&&last)map.flyTo({center:[last.longitude,last.latitude],zoom:7.5,
      duration:window.matchMedia("(prefers-reduced-motion: reduce)").matches?0:650});
    if(rasterMap&&ready&&last)rasterMap.flyTo([last.latitude,last.longitude],previous ? 9 : 7,{
      animate:!window.matchMedia("(prefers-reduced-motion: reduce)").matches,duration:.65});}
  function zoom(factor){
    if(map&&ready)map.zoomTo(Math.max(1,Math.min(18,map.getZoom()+Math.log2(factor)*2)),{
      duration:window.matchMedia("(prefers-reduced-motion: reduce)").matches?0:220});
    if(rasterMap&&ready)rasterMap.setZoom(Math.max(1,Math.min(19,rasterMap.getZoom()+Math.log2(factor)*2)),{
      animate:!window.matchMedia("(prefers-reduced-motion: reduce)").matches});
  }
  function pause() {
    if (!map && !rasterMap && !starting) return;
    ++generation;
    cleanup();
    $("geo-svg").toggleAttribute("hidden", false);
    $("map-connecting").hidden=true;
    if (currentMode!=="offline") {
      note("Detailed map paused after leaving Explore. Reopening the page will reconnect the visible area.");
      health("offline","Map paused outside Explore","The local evidence remains available. Returning to Explore will restart the selected real map.");
    }
  }
  function retry(){++generation;cleanup();alternateAttempted=false;currentMode="atlas";connectWhenVisible();}
  window.RivraqAtlas={begin:connectWhenVisible,pause,setReport,setView,reset,focusCatalog,zoom,retry,resize:()=>{map?.resize();rasterMap?.invalidateSize();},
    isDetailed:()=>ready && currentMode!=="offline",getFailure:()=>errorDetail,getStage:()=>stage,renderLanguage:translateMap};
})();
