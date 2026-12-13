"use strict";

// Source-scoped UI: genuine archived USGS record loads first. The explicit
// synthetic two-revision exercise is opt-in; no source revision is invented.
const $ = (id) => document.getElementById(id);
const SVG_NS = "http://www.w3.org/2000/svg";
const WIDTH = 800, HEIGHT = 450;
const state = {
  report: null, endpoint: "/api/capsule/curated", mode: "saved", busy: false,
  atlasRecords: document.documentElement.hasAttribute('data-evidence-atlas') ? [] : null,
  land: null,
  centerLat: document.documentElement.hasAttribute('data-evidence-atlas') ? 0 : 26.3381,
  centerLon: document.documentElement.hasAttribute('data-evidence-atlas') ? 0 : 127.3433,
  zoom: document.documentElement.hasAttribute('data-evidence-atlas') ? .65 : 1.6, drag: null,
  selectionEpoch: 0, catalogPreview: null
};

function el(tag, attrs = {}) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, String(value));
  return node;
}

function setText(id, value) { $(id).textContent = value === null || value === undefined ? "—" : String(value); }
function fmt(value, digits = 2) {
  return value === null || value === undefined ? "—" : Number(value).toLocaleString("en-US", {maximumFractionDigits: digits});
}
function utc(sourceTime) {
  if (!sourceTime) return "UNKNOWN";
  const date = new Date(sourceTime);
  return Number.isNaN(date.getTime()) ? String(sourceTime) : date.toISOString().slice(0, 19).replace("T", " · ") + " UTC";
}
function sourceAge(eventTime, updatedTime) {
  const start = Date.parse(eventTime), end = Date.parse(updatedTime);
  if (!Number.isFinite(start) || !Number.isFinite(end)) return "Not established";
  const minutes = Math.round((end - start) / 60000);
  if (minutes < 0) return "Source timestamps out of order";
  if (minutes < 60) return `${minutes} minute${minutes === 1 ? "" : "s"}`;
  if (minutes < 1440) return `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
  return `${Math.floor(minutes / 1440)} d ${Math.floor(minutes % 1440 / 60)} h`;
}
function notice(message, isError = false) {
  setText("source-message", message);
  $("source-message").classList.toggle("error", isError);
}
async function json(url, options = {}) {
  const response = await fetch(url, options);
  let value;
  try { value = await response.json(); } catch { throw Error(`Invalid server response from ${url}`); }
  if (!response.ok) throw Error(value.detail || `HTTP ${response.status}`);
  return value;
}
async function guarded(button, work) {
  if (state.busy) return;
  state.busy = true;
  if (button) button.disabled = true;
  try { await work(); }
  catch (error) { notice(error.message || "Unable to complete action", true); }
  finally { state.busy = false; if (button) button.disabled = false; }
}

// Real Natural Earth coastline polygons are rendered locally; no proprietary
// tiles or fake terrain. This is equirectangular local context, not navigation.
function prepareLand(data) {
  if (data?.type !== "FeatureCollection" || !Array.isArray(data.features)) throw Error("Unexpected geographic source format");
  const polygons = [];
  for (const feature of data.features) {
    const geometry = feature.geometry;
    if (!geometry) continue;
    const parts = geometry.type === "Polygon" ? [geometry.coordinates] : geometry.type === "MultiPolygon" ? geometry.coordinates : [];
    for (const rings of parts) {
      if (!Array.isArray(rings) || !rings.length) continue;
      let west=Infinity,east=-Infinity,south=Infinity,north=-Infinity,seen=0;
      for (const ring of rings) for (const point of ring) {
        if (!Array.isArray(point) || point.length < 2) continue;
        west=Math.min(west,point[0]);east=Math.max(east,point[0]);
        south=Math.min(south,point[1]);north=Math.max(north,point[1]);seen++;
      }
      if (!seen) continue;
      polygons.push({rings,west,east,south,north});
    }
  }
  return polygons;
}
const deg = (lat) => Math.max(.2, Math.cos(lat * Math.PI / 180));
const pixelsPerDegree = () => 10.5 * state.zoom;
function project(lon, lat) {
  const wrap = ((lon - state.centerLon + 540) % 360) - 180;
  const scale = pixelsPerDegree();
  return [WIDTH / 2 + wrap * deg(state.centerLat) * scale, HEIGHT / 2 - (lat - state.centerLat) * scale];
}
function mapBounds() {
  const p = pixelsPerDegree();
  const latSpan = HEIGHT / p / 2 + 1;
  const lonSpan = WIDTH / (p * deg(state.centerLat)) / 2 + 1;
  return {west: state.centerLon - lonSpan, east: state.centerLon + lonSpan,
    south: state.centerLat - latSpan, north: state.centerLat + latSpan};
}
function drawGrid() {
  const grid = $("map-grid");
  grid.replaceChildren();
  const bounds = mapBounds();
  const step = state.zoom >= 3 ? 2 : state.zoom >= 1.4 ? 5 : 10;
  for (let lat = Math.ceil(bounds.south / step) * step; lat <= bounds.north; lat += step) {
    if (lat < -90 || lat > 90) continue;
    const y = project(state.centerLon, lat)[1];
    grid.append(el("line", {x1: 0, y1: y, x2: WIDTH, y2: y, class: "map-grid-line"}));
    if (y > 13 && y < HEIGHT - 8) {
      const label = el("text", {x: 12, y: y - 5, class: "map-grid-label"});
      label.textContent = `${Math.abs(lat)}°${lat < 0 ? "S" : "N"}`;
      grid.append(label);
    }
  }
  for (let lon = Math.ceil(bounds.west / step) * step; lon <= bounds.east; lon += step) {
    const x = project(lon, state.centerLat)[0];
    if (x < 0 || x > WIDTH) continue;
    grid.append(el("line", {x1: x, y1: 0, x2: x, y2: HEIGHT, class: "map-grid-line"}));
    const label = el("text", {x: x + 5, y: HEIGHT - 13, class: "map-grid-label"});
    const normalized = ((lon + 540) % 360) - 180;
    label.textContent = `${Math.abs(normalized)}°${normalized < 0 ? "W" : "E"}`;
    grid.append(label);
  }
}
function drawLand() {
  const group = $("map-land");
  group.replaceChildren();
  if (!state.land) return;
  const bbox = mapBounds();
  const regionCrossesDateline = bbox.west < -180 || bbox.east > 180;
  const fragments = [];
  for (const polygon of state.land) {
    if (polygon.north < bbox.south || polygon.south > bbox.north) continue;
    if (!regionCrossesDateline && (polygon.east < bbox.west || polygon.west > bbox.east)) continue;
    const commands = [];
    for (const ring of polygon.rings) {
      let previousX = null;
      for (let i = 0; i < ring.length; i++) {
        const [x, y] = project(ring[i][0], ring[i][1]);
        if (!Number.isFinite(x) || !Number.isFinite(y)) continue;
        // Antimeridian-wrap breaks avoid a false transoceanic coast segment.
        const start = i === 0 || (previousX !== null && Math.abs(x - previousX) > WIDTH * .8);
        commands.push(`${start ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`);
        previousX = x;
      }
      commands.push("Z");
    }
    if (commands.length) fragments.push(el("path", {d: commands.join(" "), class: "land"}));
  }
  group.append(...fragments);
}
function drawPoint(record, earlier = false) {
  const [x, y] = project(record.longitude, record.latitude);
  const group = $("map-points");
  if (x < -40 || x > WIDTH + 40 || y < -40 || y > HEIGHT + 40) return;
  const outer = el("circle", {cx: x, cy: y, r: earlier ? 15 : 22, fill: "none",
    stroke: earlier ? "#efca9e" : "#b9aafa", "stroke-width": earlier ? 1.7 : 1.5,
    "stroke-opacity": earlier ? .95 : .5});
  const dot = el("circle", {cx: x, cy: y, r: earlier ? 5 : 7,
    fill: earlier ? "none" : "#baaaf4", stroke: earlier ? "#efca9e" : "#ffffff", "stroke-width": 2});
  if(document.documentElement.hasAttribute('data-evidence-atlas')) {
    dot.setAttribute('fill',earlier?'#246356':'#a5401d');dot.setAttribute('stroke','#fffdf8');
    group.append(dot);
  } else group.append(outer, dot);
  if (document.documentElement.hasAttribute('data-evidence-atlas')) {
    const tx=Math.min(WIDTH-180,Math.max(20,x+18)),ty=Math.min(HEIGHT-20,Math.max(24,y+(earlier?45:-35)));
    group.append(el('line',{x1:x,y1:y,x2:tx,y2:ty-5,stroke:earlier?'#246356':'#a5401d','stroke-width':1.5}));
    const label=el('text',{x:tx,y:ty,fill:'#182c31','font-size':24,'font-weight':700,stroke:'#fffdf8','stroke-width':4,'paint-order':'stroke'});
    const arabic=document.documentElement.lang==='ar';
    label.textContent=(record.atlas_index?record.atlas_index+' · ':'')+(record.atlas_role==='context'?(arabic?'سياق الحدث':'Event context'):earlier?(arabic?'الأقدم':'Earlier'):(arabic?'المختار':'Selected'));
    group.append(label);
  } else if (!earlier) {
    const label = el("text", {x: x + 13, y: y - 20, fill: "#f5f2ee", "font-size": 12, "font-weight": 790});
    label.textContent = document.documentElement.hasAttribute('data-evidence-atlas') ? (document.documentElement.lang==='ar'?'نقطة المصدر':'SOURCE POINT') : "EPICENTER";
    if(document.documentElement.hasAttribute('data-evidence-atlas'))label.setAttribute('fill','#182c31');
    group.append(label);
  }
}
function drawCatalogPoint(record) {
  const [x,y] = project(record.longitude,record.latitude);
  const group = $("map-catalog-points");
  if (x < -30 || x > WIDTH + 30 || y < -30 || y > HEIGHT + 30) return;
  group.append(el("circle",{cx:x,cy:y,r:16,class:"catalog-map-ring"}));
  group.append(el("circle",{cx:x,cy:y,r:5,class:"catalog-map-dot"}));
  const label=el("text",{x:x+14,y:y-15,class:"catalog-map-text"});
  label.textContent="ARCHIVED SUMMARY";
  group.append(label);
}
function renderMap() {
  drawGrid(); drawLand();
  $("map-points").replaceChildren();
  $("map-catalog-points").replaceChildren();
  const snaps = state.atlasRecords || state.report?.snapshots;
  if (snaps?.length) {
    const first = snaps[0], latest = snaps[snaps.length - 1];
    if (snaps.length > 1 && (first.latitude !== latest.latitude || first.longitude !== latest.longitude)) drawPoint(first, true);
    drawPoint(latest);
  }
  if (state.catalogPreview) drawCatalogPoint(state.catalogPreview);
  if (!window.RivraqAtlas?.isDetailed?.()) setText("map-coordinate", `${fmt(Math.abs(state.centerLat), 3)}° ${state.centerLat >= 0 ? "N" : "S"} · ${fmt(Math.abs(state.centerLon), 3)}° ${state.centerLon >= 0 ? "E" : "W"} · Zoom ${fmt(state.zoom, 1)}×`);
  const rect = $("geo-svg").getBoundingClientRect();
  const cssScale = Math.max(.001, Math.min(rect.width/WIDTH, rect.height/HEIGHT));
  setText("map-scale", `≈ ${fmt(111.32 * 100 / (pixelsPerDegree() * cssScale), 1)} km per 100 screen px (spherical guide)`);
  // This atmospheric view is constructed from the very same verified-source
  // Natural Earth polygons as the interactive map, never from fake terrain.
  const heroLand = $("hero-land"), heroPoints = $("hero-points");
  heroLand.replaceChildren(...Array.from($("map-land").children, (part) => part.cloneNode(true)));
  heroPoints.replaceChildren(...Array.from($("map-points").children, (part) => part.tagName.toLowerCase() === "circle" ? part.cloneNode(true) : null).filter(Boolean));
}
window.RivraqDashboard = {
  setAtlasRecords(records) {
    state.atlasRecords=records;
    if(records?.length){const latest=records[records.length-1];state.centerLat=latest.latitude;state.centerLon=latest.longitude;state.zoom=1.8;}
    state.catalogPreview=null;
    renderMap();
    window.RivraqAtlas?.setReport(records?.at(-1)||null,records?.length>1?records[0]:null);
  },
  refreshFallback: renderMap,
  focusCatalogEvent(event) {
    if (!event || !Number.isFinite(event.latitude) || !Number.isFinite(event.longitude)) return;
    state.catalogPreview=event;
    state.centerLat=event.latitude;state.centerLon=event.longitude;state.zoom=1.65;
    renderMap();
    $("catalog-map-alert").hidden=false;
    setText("catalog-map-note",`Archived feed preview: ${event.id} · ${event.place}. This summary is NOT the selected detailed evidence or a new revision.`);
    window.RivraqAtlas?.focusCatalog(event);
    if (!window.RivraqPages?.go("explore",{anchor:"map-surface"})) $("map-surface").scrollIntoView({behavior:"smooth",block:"center"});
  },
  prepareLiveEvent(eventId) {
    if (!/^[A-Za-z0-9_-]{3,48}$/.test(eventId)) return;
    loadMode("live");
    $("event-id").value=eventId;
    notice(`Prepared USGS event ${eventId}. Press Capture event to fetch its detailed official response. No network call has happened yet.`);
    if (!window.RivraqPages?.go("explore",{anchor:"live-workflow"})) $("live-workflow").scrollIntoView({behavior:"smooth",block:"center"});
  },
  showMapCenter(lat, lon, zoom) {
    setText("map-coordinate", `${fmt(Math.abs(lat), 3)}° ${lat >= 0 ? "N" : "S"} · ${fmt(Math.abs(lon), 3)}° ${lon >= 0 ? "E" : "W"} · Zoom ${fmt(zoom, 1)}`);
  }
};
function recenterMap() {
  const records = state.atlasRecords || state.report?.snapshots;
  if (!records?.length) return;
  const last = records[records.length - 1];
  state.catalogPreview=null;$("catalog-map-alert").hidden=true;
  state.centerLat = last.latitude; state.centerLon = last.longitude; state.zoom = 1.6;
  renderMap();
  window.RivraqAtlas?.reset();
}
function shiftZoom(factor) {
  if (window.RivraqAtlas?.isDetailed()) { window.RivraqAtlas.zoom(factor); return; }
  state.zoom = Math.min(7, Math.max(.65, state.zoom * factor));
  renderMap();
}

function renderTimeline(report) {
  const root = $("capture-timeline"); root.replaceChildren();
  const total = report.durable_history?.stored_unique_captures ?? report.snapshots.length;
  setText("capture-total", `${total} distinct retained view${total === 1 ? "" : "s"}`);
  if (report.durable_history && total > report.snapshots.length) {
    const p = document.createElement("p"); p.className = "timeline-summary";
    p.textContent = `Showing the latest ${report.snapshots.length} unique captures from this source. Older bytes remain in the local SQLite archive.`;
    root.append(p);
  }
  report.snapshots.forEach((item, i) => {
    const chip = document.createElement("div");
    chip.className = `timeline-chip ${i === report.snapshots.length - 1 ? "latest" : ""}`;
    const body = document.createElement("div");
    const title = document.createElement("strong");
    title.textContent = `${String(i + 1).padStart(2,"0")} / ${item.magnitude === null ? "M unknown" : `M ${fmt(item.magnitude, 1)}`}`;
    const captured = document.createElement("small"); captured.textContent = `${utc(item.captured_at)} · ${item.provenance}`;
    const hash = document.createElement("small"); hash.textContent = `SHA-256 ${item.raw_sha256.slice(0, 12)}…`;
    body.append(title,captured,hash);
    const dot = document.createElement("span"); dot.className = "timeline-dot";
    chip.append(body,dot);root.append(chip);
  });
}

function renderPlainClaim(report) {
  const diff = report.comparison, realChange = report.claim_admissibility?.real_source_revision_observed?.admissible;
  const core = report.scientific_core_v2;
  const newerGates = (report.scientific_core_v3 || core)?.claim_gates;
  const publisherUpdate = newerGates?.publisher_record_update_observed?.admissible;
  const revisedEstimate = newerGates?.measured_estimate_change_observed?.admissible;
  const adjacent = core?.adjacent_transitions || [];
  const observedCategories = [...new Set(adjacent.filter(step => step.publisher_update_prerequisites_met).flatMap(step => step.changed_categories))];
  const measured = (diff?.changes || []).filter(change => ["magnitude","mag_type","latitude","longitude","depth_km"].includes(change.field));
  let title, detail;
  if (report.synthetic) {
    title = "This comparison is an exercise — not an observed earthquake revision.";
    detail = "Both example snapshots were created for testing the math and user experience. No real source change is claimed.";
  } else if (!diff) {
    title = "One retained view. No earlier source revision has been established.";
    detail = "You can inspect and verify this capture. Re-fetch the same event later to compare only genuinely different response bytes.";
  } else if (core && publisherUpdate && revisedEstimate) {
    title = "A real, source-updated revision was captured.";
    detail = `A captured source-to-source transition changed a qualified numerical estimate. That is not physical movement of a completed earthquake. All adjacent transitions were checked, including any later return to earlier values.`;
  } else if (core && publisherUpdate) {
    title = "The publisher record was updated. No qualified numeric revision was established.";
    detail = "A real source update was observed, but no method-compatible numeric primary-estimate change passed the scientific gate. Measurement methods, uncertainty, attribution or raw formatting may still differ.";
  } else if (core && (core.overall?.raw_bytes_changed || adjacent.length)) {
    title = "Different captures do not establish a publisher revision.";
    detail = "Raw-byte differences and parsed-field differences are shown separately. Without compatible source identity and a later publisher update clock, this is not an authenticated upstream revision.";
  } else if (realChange && measured.length === 0) {
    title = "The publisher record was updated. No tracked measurement changed.";
    detail = "The source update clock or review status differs, but magnitude, method, location and depth match the earlier capture. A metadata update is not a measured seismic change.";
  } else if (realChange) {
    title = "A real, source-updated revision was captured.";
    detail = `${measured.length} scientific field${measured.length === 1 ? "" : "s"} differ in actual source captures. A revised estimate is not a physical change to the past earthquake.`;
  } else if (diff.changed_fields) {
    title = "Differences exist, but an official revision is not established.";
    detail = `There are ${diff.changed_fields} changed fields. Source identity, chronology, or provenance must support a real-revision claim before it is allowed.`;
  } else {
    title = "New captured bytes do not show a tracked scientific change.";
    detail = "A different payload or capture does not by itself mean the publisher revised the location or magnitude.";
  }
  setText("claim-headline", title);setText("claim-summary", detail);
  renderTimeline(report);
}

function renderScientificCore(report) {
  const core = report.scientific_core_v2;
  if (!core) { $("semantic-panel").hidden = true; return; }
  $("semantic-panel").hidden = false;
  const overall = core.overall;
  const changes = core.adjacent_transitions || [];
  const changeCount = changes.filter(step => step.semantic_fields_changed).length;
  const rawCount = changes.filter(step => step.raw_bytes_changed).length;
  const classification = overall?.classification || "SINGLE_CAPTURE";
  const labels = {
    SINGLE_CAPTURE: "ONE CAPTURE / BASELINE",
    ESTIMATE_AND_METHOD_CHANGE: "ESTIMATE + METHOD CHANGED",
    ESTIMATE_CHANGE: "ESTIMATE CHANGED",
    METHOD_CHANGE: "METHOD CHANGED",
    SUPPORTING_SCIENCE_CHANGE: "UNCERTAINTY / OBSERVATIONS CHANGED",
    SOURCE_ATTRIBUTION_CHANGE: "SOURCE ATTRIBUTION CHANGED",
    METADATA_ONLY: "METADATA ONLY",
    RAW_FORMAT_OR_UNTRACKED_FIELD_ONLY: "RAW BYTES ONLY",
    IDENTICAL_BYTES: "ENDPOINTS MATCH"
  };
  setText("semantic-headline", overall ? (labels[classification] || "TRACKED FIELDS COMPARED") : "One exact capture. Nothing earlier to compare.");
  const returned = changes.some(step => step.semantic_fields_changed) && overall && !overall.semantic_fields_changed;
  setText("semantic-note", overall
    ? `${rawCount} adjacent raw-byte transition(s); ${changeCount} tracked semantic transition(s). ${returned ? "Important: the endpoints match, but intermediate recorded changes exist. " : ""}A byte change alone cannot establish a changed scientific estimate.`
    : "Raw, tracked-field and estimate fingerprints are retained independently for the next capture.");
  setText("semantic-status", overall ? `${rawCount} RAW / ${changeCount} SEMANTIC` : "BASELINE SAVED");
  const last = core.raw_sha256.length - 1;
  setText("semantic-raw-hash", core.raw_sha256[last]);
  setText("semantic-field-hash", core.semantic_sha256[last]);
  setText("semantic-measurement-hash", core.measurement_sha256[last]);
}

function renderEndpointMagnitudes(first, latest, diff, gates) {
  const method = value => typeof value === "string" ? value.trim().toLowerCase() : "";
  const sameMethod = method(first.mag_type) && method(first.mag_type) === method(latest.mag_type);
  const comparable = sameMethod && Number.isFinite(first.magnitude) && Number.isFinite(latest.magnitude);
  setText("previous-mag", first.magnitude === null ? "Unknown" : `${fmt(first.magnitude, 2)} ${first.mag_type || ""}`);
  setText("current-mag", latest.magnitude === null ? "Unknown" : `${fmt(latest.magnitude, 2)} ${latest.mag_type || ""}`);
  setText("magnitude-delta", !comparable || !Number.isFinite(diff.magnitude_delta) ? "Withheld" : `${diff.magnitude_delta > 0 ? "+" : ""}${fmt(diff.magnitude_delta, 3)}`);
  setText("energy-ratio", !comparable || !Number.isFinite(diff.approx_energy_ratio) || !gates.energy_estimate_ratio_informative?.admissible ? "Withheld" : `${fmt(diff.approx_energy_ratio, 3)}× moment estimate`);
}

function renderReport(report, sourceMessage = "") {
  state.report = report;
  const first = report.snapshots[0], latest = report.snapshots[report.snapshots.length - 1];
  const diff = report.comparison;
  const synthetic = report.synthetic;
  const localArchive = latest.provenance === "official-curated";
  const live = latest.provenance === "official-api";
  const measuredChanges = (diff?.changes || []).filter(change => ["magnitude","mag_type","latitude","longitude","depth_km"].includes(change.field));
  const qualifiedScienceTransitions = report.scientific_core_v3 ?
    (report.scientific_core_v3.adjacent_qualified_transitions||[]).filter(step=>step.qualified_numeric_estimate_changes.length) :
    (report.scientific_core_v2?.adjacent_transitions || [])
      .filter(step => step.publisher_update_prerequisites_met && step.estimate_field_count);
  const liveGates = (report.scientific_core_v3 || report.scientific_core_v2)?.claim_gates || {};
  const label = synthetic ? "SIMULATED / NOT A REAL EVENT" : localArchive ? "REAL USGS SOURCE · SAVED" : live ? "LIVE USGS HTTPS CAPTURE" : "USER-IMPORTED / UNVERIFIED";
  $("evidence-stage").hidden = false;
  $("science-ribbon").hidden = false;
  $("method-ledger").hidden = false;
  $("compare").hidden = false;
  setText("loaded-source-text", `DISPLAYING ${label} · ${latest.id}`);
  renderPlainClaim(report);
  renderScientificCore(report);
  setText("hero-source-kind", synthetic ? "FICTIONAL RESEARCH EXERCISE" : localArchive ? "SAVED USGS-SOURCE RECORD" : live ? "USGS API · LIVE SOURCE" : "USER IMPORT · ORIGIN UNVERIFIED");
  setText("hero-record-name", latest.place);
  setText("hero-reported-mag", latest.magnitude === null ? "?" : `M ${fmt(latest.magnitude, 1)}`);
  setText("hero-reported-type", latest.mag_type || "TYPE UNKNOWN");
  setText("hero-version-count", `${report.snapshots.length} captured ${report.snapshots.length === 1 ? "view" : "views"}`);
  setText("hero-revision-status", synthetic ? "Simulated versions — NOT USGS history" :
    liveGates.publisher_record_update_observed?.admissible ?
      liveGates.measured_estimate_change_observed?.admissible ? "Observed source-estimate update" : "Source updated · no qualified numeric revision" : "Earlier real revision not established");
  window.RivraqGlobe?.setEvent(latest.latitude,latest.longitude,{synthetic});
  const badge = $("provenance-pill");
  badge.className = `evidence-pill ${synthetic ? "simulated" : (!localArchive && !live) ? "imported" : "real"}`;
  badge.textContent = label;
  setText("event-id-label", latest.id);
  setText("event-title", latest.place);
  setText("event-subtitle", synthetic ? "A controlled, entirely fictional example" : "Reported event information from captured GeoJSON");
  setText("event-mag", latest.magnitude === null ? "?" : fmt(latest.magnitude, 2));
  setText("event-magtype", latest.mag_type || "TYPE UNKNOWN");
  setText("event-depth", latest.depth_km === null ? "Unknown" : `${fmt(latest.depth_km, 2)} km`);
  setText("event-review", latest.review_status);
  setText("map-title", synthetic ? "Real land · fictional event position" : "Real world coordinates");
  if (state.atlasRecords === null) setText("map-legend-text", synthetic ? "Fictional marker · NOT USGS data" : latest.provenance === "user-provided" ? "User-imported event position" : "USGS-reported epicenter");
  setText("event-time", utc(latest.event_time));
  setText("event-updated", utc(latest.source_updated));
  setText("event-update-lag", sourceAge(latest.event_time,latest.source_updated));

  const message = synthetic
    ? "This is a synthetic revision exercise, not a USGS earthquake. Two fake versions are intentionally provided to test our analysis."
    : !diff
      ? "One captured source version. Historical changes and statistical significance are unknown — RIVRAQ won't invent them."
      : "Only the observed captured values are compared. A changed scientific estimate does not mean the past event changed physically.";
  const context = $("context-note"); context.querySelector("p").textContent = message;
  context.style.borderColor = synthetic ? "#98704c" : "#625445";
  const sourceLink = $("source-link");
  if (latest.source_url.startsWith("https://earthquake.usgs.gov/")) {
    sourceLink.hidden = false; sourceLink.href = latest.source_url;
  } else { sourceLink.hidden = true; sourceLink.removeAttribute("href"); }
  state.endpoint = synthetic ? "/api/capsule/demo" : localArchive ? "/api/capsule/curated" : live ? `/api/capsule/live/${encodeURIComponent(report.event_id)}` : `/api/capsule/imported/${encodeURIComponent(report.event_id)}`;
  state.receiptEndpoint = `/api/receipt/${synthetic ? "demo" : localArchive ? "curated" : live ? "live" : "import"}/${encodeURIComponent(report.event_id)}`;

  setText("snapshot-counter", `${report.snapshots.length} CAPTURED SOURCE VERSION${report.snapshots.length === 1 ? "" : "S"}`);
  $("single-snapshot").hidden = !!diff;
  $("revision-comparison").hidden = !diff;
  if (diff) {
    renderEndpointMagnitudes(first, latest, diff, liveGates);
    setText("depth-delta", diff.depth_delta_km === null ? "Withheld" : `${diff.depth_delta_km > 0 ? "+" : ""}${fmt(diff.depth_delta_km, 3)} km`);
    setText("distance-delta", `${fmt(diff.surface_displacement_km ?? diff.spherical_surface_displacement_km, 3)} km`);
    setText("comparison-footnote", `${diff.distance_model || "spherical approximation"}. ${synthetic ? "Synthetic event: not real source history." : qualifiedScienceTransitions.length ? "Scientific estimates changed in captured adjacent transitions; endpoint values may have returned. The physical earthquake did not change." : measuredChanges.length ? "Endpoint estimates differ but publisher revision still requires source qualification." : "No qualified adjacent primary-estimate change observed."} Geometric separation is not evidence of significant relocation.`);
    const sourceClockChanged = (diff.changes || []).some(change => change.field === "source_updated");
    const reviewChanged = (diff.changes || []).some(change => change.field === "review_status");
    const methodChanged = measuredChanges.some(change => change.field === "mag_type");
    const sourceQualified = liveGates.publisher_record_update_observed?.admissible;
    const changeKind = synthetic ? "SIMULATED · NO ACTUAL PUBLISHER CHANGE" : liveGates.measured_estimate_change_observed?.admissible ?
      "SCIENTIFIC ESTIMATE UPDATED IN CAPTURED SOURCE" : sourceQualified ?
      "SOURCE UPDATED · NO QUALIFIED NUMERIC REVISION" : "DIFFERENCES OBSERVED · PUBLISHER REVISION NOT ESTABLISHED";
    setText("diff-passport-head",changeKind);
    setText("diff-passport-note",qualifiedScienceTransitions.length ?
      `${qualifiedScienceTransitions.length} qualified adjacent scientific transition(s) detected. The first-to-last delta is only the endpoint comparison; interim changes are still preserved. None proves physical movement or statistical significance.` : measuredChanges.length ?
      `${measuredChanges.length} first-to-last scientific field(s) differ, but their provenance must separately meet official-revision prerequisites. No statistical significance is inferred.` :
      "No qualified captured change to primary magnitude, method, coordinates or depth. Metadata, raw bytes and supporting observations are classified separately.");
    const tags=$("diff-passport-tags");tags.replaceChildren();
    for (const tag of [
      `${measuredChanges.length} endpoint measured field(s)`,`${qualifiedScienceTransitions.length} qualified science transition(s)`,sourceClockChanged ? "Source clock changed" : "No endpoint source clock change",
      methodChanged ? "Magnitude method switched" : "Method unchanged",
      reviewChanged ? "Review status changed" : "Review status unchanged",
      report.claim_admissibility?.statistically_significant_relocation?.admissible ? "Relocation evaluated" : "Location significance WITHHELD"
    ]) {const chip=document.createElement("span");chip.textContent=tag;tags.append(chip);}
  }

  setText("detail-id", latest.id);
  setText("detail-captured", latest.captured_at);
  setText("detail-hash", latest.raw_sha256);
  setText("detail-error", latest.horizontal_error_km === null ? "NOT SUPPLIED — cannot infer positional significance" : `${fmt(latest.horizontal_error_km)} km (source reported)`);
  setText("detail-url", latest.source_url);
  const observations = latest.observation_context || {};
  setText("obs-stations", observations.station_count === null || observations.station_count === undefined ? "Not supplied" : String(observations.station_count));
  setText("obs-gap", observations.azimuthal_gap_deg === null || observations.azimuthal_gap_deg === undefined ? "Not supplied" : `${fmt(observations.azimuthal_gap_deg, 1)}°`);
  setText("obs-rms", observations.travel_time_residual_rms_s === null || observations.travel_time_residual_rms_s === undefined ? "Not supplied" : `${fmt(observations.travel_time_residual_rms_s, 2)} s`);
  const reported = (value,suffix="") => value === null || value === undefined ? "Not supplied" : `${fmt(value,3)}${suffix}`;
  setText("method-mag-type",latest.mag_type || "Not supplied");
  setText("method-mag-error",reported(latest.magnitude_error));
  setText("method-mag-stations",reported(observations.magnitude_station_count));
  setText("method-horizontal-error",reported(latest.horizontal_error_km," km"));
  setText("method-depth-error",reported(latest.depth_error_km," km"));
  setText("method-network",latest.network || "Not supplied");
  setText("method-location-source",latest.location_source || "Not supplied");
  setText("method-magnitude-source",latest.magnitude_source || "Not supplied");
  const productContainer = $("product-records");
  productContainer.replaceChildren();
  const records = latest.product_provenance || [];
  if (!records.length) {
    const note = document.createElement("p");
    note.textContent = "No ComCat product lineage objects supplied in this captured response. Nothing is inferred from their absence.";
    productContainer.append(note);
  } else {
    for (const record of records) {
      const row = document.createElement("div"); row.className = "product-row";
      const left = document.createElement("div"), right = document.createElement("div");
      const heading = document.createElement("strong"); heading.textContent = record.type;
      const source = document.createElement("small"); source.textContent = `Contributor: ${record.source}`;
      const code = document.createElement("code"); code.textContent = record.code;
      const time = document.createElement("small"); time.textContent = `Product update: ${utc(record.updated)}`;
      left.append(heading, source); right.append(code, time); row.append(left, right); productContainer.append(row);
    }
  }
  setText("byte-proof", `Raw SHA-256: ${latest.raw_sha256.slice(0, 20)}… ; contents can be checked against the signed capsule.`);
  const warnings = [...new Set([...(latest.warnings || []), ...(diff?.flags || []), ...report.limitations])];
  setText("scientific-warnings", warnings.join(" "));
  const gateNames = {
    real_source_revision_observed: "Publisher record update observed (not necessarily a changed measurement)",
    approximate_energy_ratio: "Seismic moment estimate ratio can be calculated (legacy field name)",
    statistically_significant_relocation: "Position shift is statistically significant",
    cryptographically_authenticated_upstream: "Publisher origin is cryptographically attested",
    publisher_record_update_observed: "Same-source official publisher update observed",
    measured_estimate_change_observed: "Primary scientific estimate changed within a qualified update",
    energy_estimate_ratio_informative: "Compatible moment-magnitude estimates imply a moment ratio, not observed radiated energy"
  };
  const gates = $("claim-gates");
  gates.replaceChildren();
  const activeGates = (report.scientific_core_v3 || report.scientific_core_v2)?.claim_gates || report.claim_admissibility || {};
  for (const [key, value] of Object.entries(activeGates)) {
    const row = document.createElement("div"); row.className = "claim-row";
    const badge = document.createElement("span");
    badge.className = `gate-badge ${value.admissible ? "gate-yes" : "gate-no"}`;
    badge.textContent = value.admissible ? "ALLOWED" : "WITHHELD";
    const body = document.createElement("div");
    const title = document.createElement("strong"); title.textContent = gateNames[key] || key;
    const explanation = document.createElement("p"); explanation.textContent = value.meaning || value.reason;
    body.append(title, explanation); row.append(badge, body); gates.append(row);
  }
  recenterMap();
  if(!state.atlasRecords)window.RivraqAtlas?.setReport(latest, report.snapshots.length > 1 ? first : null);
  notice(sourceMessage || (localArchive ? "REAL RECORD READY · Captured official-source bytes, one view; source authenticity not cryptographically attested." : synthetic ? "SIMULATION READY · Two fictional versions, explicitly labelled." : "Source record loaded; inspect the provenance below."));
  // Human Experience shows the *same* evaluated report in plain language.
  // Translation is display-only; no scientific gate is recalculated here.
  window.RivraqHuman?.renderReport(report);
}

function clearActiveEvidence(mode) {
  document.documentElement.dataset.sourceState = mode;
  for (const id of ["evidence-stage", "science-ribbon", "method-ledger", "compare"]) $(id).hidden = true;
  state.report = null;
  state.endpoint = null;
  state.receiptEndpoint = null;
  window.RivraqHuman?.clearReport?.(mode);
  window.RivraqGlobe?.setEvent(null,null);
  setText("loaded-source-text", "NO SOURCE RECORD DISPLAYED");
  setText("hero-source-kind", "AWAITING SOURCE RECORD");
  setText("hero-record-name", "Choose a record to continue");
  setText("hero-reported-mag", "—");
  setText("hero-reported-type", "NO EVENT CURRENTLY DISPLAYED");
  setText("hero-version-count", "No view active");
  setText("hero-revision-status", "Nothing will be assumed about the next source");
}

async function loadMode(mode) {
  state.mode = mode;
  const selection = ++state.selectionEpoch;
  for (const name of ["saved", "demo", "live", "import"]) {
    const tab = $(`mode-${name}`);
    tab.classList.toggle("selected", name === mode);
    tab.setAttribute("aria-pressed", String(name === mode));
  }
  $("live-workflow").hidden = mode !== "live";
  $("import-workflow").hidden = mode !== "import";
  clearActiveEvidence(mode === "saved" || mode === "demo" ? "loading" : mode);
  if (mode === "saved" || mode === "demo") {
    const button = $("mode-" + mode);
    button.disabled = true;
    try {
      const report = await json(mode === "saved" ? "/api/official-curated" : "/api/demo");
      if (selection === state.selectionEpoch) renderReport(report);
    } catch (error) { if (selection === state.selectionEpoch) {
      clearActiveEvidence("unavailable");
      notice(error.message, true);
    } }
    finally {button.disabled = false;}
  }
  if (mode === "live" || mode === "import") {
    // Choosing an acquisition workflow is NOT evidence that the old displayed
    // event was acquired by that method. Hide it until a new record is loaded.
    setText("loaded-source-text", mode === "live" ? "NO LIVE RECORD DISPLAYED · Fetch an event to begin" : "NO IMPORTED RECORD DISPLAYED · Choose a file to begin");
    setText("hero-source-kind", mode === "live" ? "AWAITING OFFICIAL API CAPTURE" : "AWAITING USER-PROVIDED FILE");
    setText("hero-record-name", "Choose a record to continue");
    setText("hero-reported-mag", "—");
    setText("hero-reported-type", "NO EVENT CURRENTLY DISPLAYED");
    setText("hero-version-count", "No view active");
    setText("hero-revision-status", "Nothing will be assumed about the next source");
    if(mode === "live") {notice("Fetch a genuine USGS response by event ID. Captured versions persist after restart; no fake fallback.");$("event-id").focus();loadCaptureIndex();}
    else notice("Select a GeoJSON file. Its origin is asserted by you and not independently verified.");
  }
}
for (const mode of ["saved", "demo", "live", "import"]) $("mode-" + mode).addEventListener("click", () => loadMode(mode));

async function loadCaptureIndex() {
  const root = $("saved-captures");
  root.replaceChildren();
  try {
    const index = await json("/api/captures");
    const events = index.events.filter((item) => item.provenance === "official-api");
    if (!events.length) {root.textContent = "No local live captures yet. Capture a real event to create one.";return;}
    for (const item of events.slice(0, 8)) {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = `${item.event_id} · ${item.captured_unique_views} view${item.captured_unique_views === 1 ? "" : "s"}`;
      button.title = `Last local capture: ${utc(item.latest_capture_utc)}`;
      button.addEventListener("click", () => guarded(button, async () => {
        const report = await json("/api/captures/" + encodeURIComponent(item.event_id));
        renderReport(report, `Restored locally saved source history for ${item.event_id}; no network request was necessary.`);
      }));
      root.append(button);
    }
  } catch (error) {root.textContent = `Saved history unavailable: ${error.message}`;}
}

$("fetch-usgs").addEventListener("click", () => guarded($("fetch-usgs"), async () => {
  const selectedWorkflow = state.selectionEpoch;
  const eventId = $("event-id").value.trim();
  if (!/^[A-Za-z0-9_-]{3,48}$/.test(eventId)) throw Error("Enter a valid event ID, for example us6000ue97.");
  notice("Contacting the official USGS endpoint…");
  const result = await json("/api/usgs/fetch", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({event_id:eventId})});
  if (selectedWorkflow === state.selectionEpoch) {
    renderReport(result.report, result.new_snapshot ? "New exact source bytes permanently archived in the local capture history." : "Identical source bytes already retained (including across restarts). No false revision added.");
    loadCaptureIndex();
  }
}));

$("import-geojson").addEventListener("change", async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  const selectedWorkflow = state.selectionEpoch;
  await guarded($("import-geojson"), async () => {
    if (file.size > 1_000_000) throw Error("GeoJSON limit is 1 MB.");
    const result = await json("/api/source/import", {method:"POST",headers:{"Content-Type":"application/json"},body:await file.arrayBuffer()});
    if (selectedWorkflow === state.selectionEpoch) renderReport(result.report, "Imported local GeoJSON. RIVRAQ cannot verify its publisher origin.");
  });
  event.target.value = "";
});

async function downloadFrom(endpoint, name) {
  const response = await fetch(endpoint);
  if (!response.ok) {
    let error = `Download failed (HTTP ${response.status})`;
    try { error = (await response.json()).detail || error; } catch { /* preserve status */ }
    throw Error(error);
  }
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a"); link.href = url; link.download = name;
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
$("download-capsule").addEventListener("click", () => guarded($("download-capsule"), async () => {
  if (!state.report) throw Error("Load an event first.");
  const filename = state.report.synthetic ? "rivraq-SYNTHETIC.zip" : state.endpoint === "/api/capsule/curated" ? "rivraq-REAL-USGS-SAVED.zip" : "rivraq-captured-source.zip";
  await downloadFrom(state.endpoint, filename);
  notice("Capsule exported. It contains the exact source bytes, scientific comparison and LOCAL signer signature — not an upstream USGS signature.");
}));
$("download-receipt").addEventListener("click", () => guarded($("download-receipt"), async () => {
  if (!state.report || !state.receiptEndpoint) throw Error("Load a source record first.");
  await downloadFrom(state.receiptEndpoint, `rivraq-${state.report.event_id}-lineage.jsonld`);
  notice("Source-to-claim lineage downloaded (PROV-O JSON-LD). Receipt is not a source signature; use the signed capsule for offline verification.");
}));
$("download-key").addEventListener("click", () => guarded($("download-key"), async () => {
  await downloadFrom("/api/signer/public-key", "rivraq-local-signer.pem");
  notice("Public signer key exported. Verify its fingerprint through a trusted independent channel before relying on it as identity evidence.");
}));

// Portable source reference: it documents what *this local capture* contains,
// not a USGS-issued certificate or a historical publisher revision archive.
function captureReference(report) {
  const view = report.snapshots[report.snapshots.length - 1];
  return [
    "RIVRAQ CAPTURE REFERENCE (local evidence, not publisher-certified)",
    `Event ID: ${view.id}`,
    `Source record: ${view.source_url}`,
    `Source-updated (UTC): ${view.source_updated}`,
    `Captured-at (local, not authenticated): ${view.captured_at}`,
    `Acquisition provenance: ${view.provenance}`,
    `Original bytes SHA-256: ${view.raw_sha256}`,
    `Captured views included: ${report.snapshots.length}`,
    `Retained after restart: ${report.durable_history?.retained_after_restart ? "YES (local SQLite)" : "Not established"}`,
    `HTTP response metadata (when available): ${JSON.stringify(report.durable_history?.last_http_headers || {})}`,
    `Official source record update observed: ${report.claim_admissibility?.real_source_revision_observed?.admissible ? "YES" : "NO"}`,
    `Qualified source-estimate revision observed: ${report.scientific_core_v3?.claim_gates.measured_estimate_change_observed?.admissible ? "YES (source-reported estimate; statistical significance not implied)" : "NO (not established by the method-aware source gate)"}`,
    "This SHA-256 identifies archived bytes, not a verified USGS signature or scientific accuracy claim.",
  ].join("\n");
}
$("copy-reference").addEventListener("click", async () => {
  if (!state.report) return;
  try {
    if (!navigator.clipboard || !window.isSecureContext) throw Error("Clipboard not available in this context");
    await navigator.clipboard.writeText(captureReference(state.report));
    setText("reference-feedback", "Capture reference copied with original-byte SHA-256 and explicit provenance limitations.");
  } catch {
    setText("reference-feedback", "Clipboard permission unavailable. Expand ‘Raw provenance’ below to copy the exact record details.");
  }
});
$("explain-claims").addEventListener("click", () => {
  const evidence = document.querySelectorAll(".research-accordions details")[3];
  if (evidence) evidence.open = true;
  if (!window.RivraqPages?.go("research",{anchor:"claim-gates"})) $("research").scrollIntoView({behavior:"smooth",block:"start"});
});

$("capsule-file").addEventListener("change", async (event) => {
  const file = event.target.files?.[0]; if (!file) return;
  const resultNode = $("verification-result");
  resultNode.className = "verification-result";
  resultNode.textContent = "Checking local capsule…";
  try {
    if (file.size > 10_000_000) throw Error("Local upload verifier limit is 10 MB.");
    const report = await json("/api/verify", {method:"POST",headers:{"Content-Type":"application/octet-stream"},body:await file.arrayBuffer()});
    resultNode.classList.add("verification-pass");
    resultNode.textContent = `INTEGRITY ${report.integrity} · Signature valid · ${report.snapshots} snapshot(s) · Locally pinned signer: ${report.signer_trusted_by_local_anchor ? "YES" : "NO"}. Upstream publisher signature: NOT VERIFIED.`;
  } catch (error) {
    resultNode.classList.add("verification-fail");
    resultNode.textContent = `NOT VERIFIED · ${error.message}`;
  }
  event.target.value = "";
});

$("run-tamper-check").addEventListener("click",()=>guarded($("run-tamper-check"),async()=>{
  const target=$("tamper-result");target.hidden=false;
  target.textContent="Running controlled synthetic source-byte tamper check…";
  const report=await json("/api/verification-challenge");
  target.textContent=`SYNTHETIC TEST · Untouched: ${report.original_integrity} · Altered: ${report.tampered_integrity}. ${report.meaning}`;
}));

$("zoom-in").addEventListener("click", () => shiftZoom(1.35));
$("zoom-out").addEventListener("click", () => shiftZoom(1/1.35));
$("map-reset").addEventListener("click", recenterMap);
$("catalog-map-return").addEventListener("click", recenterMap);
$("map-retry").addEventListener("click", () => window.RivraqAtlas?.retry());
$("map-fullscreen").addEventListener("click", async () => {
  try {
    if (document.fullscreenElement === surface) await document.exitFullscreen();
    else if (surface.requestFullscreen) await surface.requestFullscreen();
    else throw Error("Fullscreen is not supported by this browser");
  } catch (error) { notice(`Unable to expand map: ${error.message}`,true); }
});
document.addEventListener("fullscreenchange", () => {
  window.RivraqAtlas?.resize();
  renderMap();
});
const surface = $("map-surface");
surface.addEventListener("wheel", (event) => {
  if (window.RivraqAtlas?.isDetailed()) return;
  event.preventDefault(); shiftZoom(event.deltaY < 0 ? 1.13 : 1/1.13);
}, {passive:false});
surface.addEventListener("pointerdown", (event) => {
  if (event.target.closest("button") || window.RivraqAtlas?.isDetailed()) return;
  state.drag = {x:event.clientX,y:event.clientY,lat:state.centerLat,lon:state.centerLon};
  surface.setPointerCapture(event.pointerId); surface.classList.add("dragging");
});
surface.addEventListener("pointermove", (event) => {
  if (!state.drag || window.RivraqAtlas?.isDetailed()) return;
  const rect = $("geo-svg").getBoundingClientRect();
  const cssScale = Math.max(.001, Math.min(rect.width / WIDTH, rect.height / HEIGHT));
  const x = (event.clientX - state.drag.x) / cssScale;
  const y = (event.clientY - state.drag.y) / cssScale;
  const pixels = pixelsPerDegree();
  state.centerLat = Math.min(85, Math.max(-85, state.drag.lat + y / pixels));
  state.centerLon = ((state.drag.lon - x / (pixels * deg(state.centerLat)) + 540) % 360) - 180;
  renderMap();
});
function stopDrag(){state.drag=null;surface.classList.remove("dragging");}
surface.addEventListener("pointerup", stopDrag);
surface.addEventListener("pointercancel", stopDrag);
surface.addEventListener("lostpointercapture", stopDrag);
for (const view of ["atlas", "streets", "relief", "alternate", "raster", "offline"]) {
  $("view-" + view).addEventListener("click", () => window.RivraqAtlas?.setView(view));
}

async function loadResearchAudit() {
  const quality = await json("/api/research/quality");
  setText("quality-events", quality.unique_event_ids);
  setText("quality-horizontal", `${quality.missing_count_by_property.horizontalError}/${quality.events}`);
  setText("quality-depth", `${quality.missing_count_by_property.depthError}/${quality.events}`);
  setText("quality-methods", "Magnitude methods: " + Object.entries(quality.magnitude_type_count).map(([name,count]) => `${name}: ${count}`).join(" · "));
  setText("quality-summary", "All figures are recomputed from archived original source bytes. Source fingerprint: " + quality.raw_sha256);
  setText("lab-total",quality.unique_event_ids);
  setText("lab-id-coverage",`${quality.unique_event_ids} / ${quality.events}`);
  setText("lab-geo-coverage",`${quality.valid_geo_point_rows} / ${quality.events}`);
  setText("lab-time-coverage",`${quality.valid_event_and_update_time_pairs - quality.updated_before_event_time_rows} / ${quality.events}`);
  setText("lab-uncertainty-coverage",`${quality.events - quality.missing_count_by_property.horizontalError} / ${quality.events}`);
  setText("lab-audit-boundary",`${quality.duplicate_event_id_occurrences} duplicate ID occurrences · ${quality.invalid_geo_point_rows} invalid or missing point geometries · ${quality.updated_before_event_time_rows} time-order inversions among ${quality.valid_event_and_update_time_pairs} records with both times. This is a single saved summary feed, not an independent instrumentation-quality audit.`);
  setText("lab-range",`${fmt(quality.min_magnitude,1)}–${fmt(quality.max_magnitude,1)} M`);
  setText("lab-hash",`SHA-256 · ${quality.raw_sha256}`);
  const missing=quality.missing_count_by_property.horizontalError;
  setText("lab-missing",`${fmt(100*missing/quality.events,0)}%`);
  setText("lab-coverage-desc",`${missing} of ${quality.events} archived feed summaries omit the horizontalError property value. This does not mean their location error is zero or that the full ComCat event details lack it.`);
  function bars(rootId, counts, denominator, label) {
    const root=$(rootId);root.replaceChildren();
    const maximum=Math.max(1,...Object.values(counts));
    for (const [name,value] of Object.entries(counts)) {
      const row=document.createElement("div");row.className="lab-bar-row";
      const labelNode=document.createElement("span");labelNode.className="lab-bar-label";labelNode.textContent=name;
      const track=document.createElement("div");track.className="lab-bar-track";
      const bar=document.createElement("div");bar.className="lab-bar-value";
      bar.style.width=`${100*value/maximum}%`;
      bar.setAttribute("role","img");bar.setAttribute("aria-label",`${name}: ${value} of ${denominator} ${label}`);
      const number=document.createElement("strong");number.textContent=String(value);
      track.append(bar);row.append(labelNode,track,number);root.append(row);
    }
  }
  bars("lab-magnitudes",quality.magnitude_band_count,quality.magnitude_band_observed,"observed magnitudes");
  bars("lab-methods",quality.magnitude_type_count,quality.events,"archived events");
  const depths=quality.depth_band_count;
  setText("lab-depth",`${depths["Shallow <70 km"]} shallow · ${depths["Intermediate 70–300 km"]} intermediate · ${depths["Deep ≥300 km"]} deep — ${quality.depth_observed}/${quality.events} event geometries report numeric depth.`);
}

// Render the correct event marker immediately; add the actual coastlines as
// soon as the bundled Natural Earth polygons are loaded. Never fake a basemap.
loadMode("saved");
// A detailed map is a deliberate Explore-page action. Never fetch third-party
// tiles from an invisible map on Overview, History, Lab, or any other route.
let landRequest=null;
function ensureLand() {
  if (!landRequest) {
    landRequest=fetch("/static/data/land.geojson")
      .then((response) => {if(!response.ok) throw Error(`Natural Earth fetch failed (${response.status})`);return response.json();})
      .then((data) => {
        state.land=prepareLand(data);
        try { window.RivraqGlobe?.setLand(data); }
        catch { /* Decorative 3D must never take the scientific map offline. */ }
        renderMap();
      })
      .catch((error) => {
        landRequest=null;
        notice(`Real geographic layer unavailable: ${error.message}. Point coordinates are still source-derived.`,true);
      });
  }
  return landRequest;
}
window.RivraqDashboard.ensureLand=ensureLand;
loadResearchAudit().catch((error) => setText("quality-summary", `Data-quality audit unavailable: ${error.message}`));
