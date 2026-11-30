"use strict";

const $ = (id) => document.getElementById(id);
const model = { report: null, capsuleEndpoint: "/api/capsule/demo", loading: false };
const number = (value, digits = 3) => value === null || value === undefined ? "—" : Number(value).toLocaleString("en-US", { maximumFractionDigits: digits });
const cleanText = (value) => String(value ?? "—");
const headline = (id, value) => { $(id).textContent = cleanText(value); };

function status(message, error = false) {
  const node = $("source-message");
  node.textContent = message;
  node.classList.toggle("error", error);
}

async function json(url, options = {}) {
  const response = await fetch(url, options);
  let data;
  try { data = await response.json(); } catch { throw new Error(`Unexpected response at ${url}`); }
  if (!response.ok) throw new Error(data.detail || `HTTP ${response.status}`);
  return data;
}

function labelMagnitude(snapshot) {
  return snapshot.magnitude === null ? "WITHHELD" : `${number(snapshot.magnitude, 2)} ${snapshot.mag_type || "(type unknown)"}`;
}
function labelDepth(snapshot) {
  return snapshot.depth_km === null ? "Unknown" : `${number(snapshot.depth_km, 2)} km`;
}
function labelCoords(snapshot) {
  return `${number(snapshot.latitude, 4)}°, ${number(snapshot.longitude, 4)}°`;
}

function drawCoordinateComparison(first, last) {
  // This schematic has only latitude/longitude plotting, not a factual terrain
  // layer. It avoids inventing seismic waveforms or cartographic detail.
  const lonSpan = Math.max(Math.abs(last.longitude - first.longitude), 0.015);
  const latSpan = Math.max(Math.abs(last.latitude - first.latitude), 0.012);
  const midLon = (first.longitude + last.longitude) / 2;
  const midLat = (first.latitude + last.latitude) / 2;
  const x = (value) => 375 + (value - midLon) / lonSpan * 210;
  const y = (value) => 165 - (value - midLat) / latSpan * 98;
  const oldX = x(first.longitude), oldY = y(first.latitude);
  const newX = x(last.longitude), newY = y(last.latitude);
  for (const [id, cx, cy] of [
    ["old-locus", oldX, oldY], ["new-locus", newX, newY],
    ["new-ring", newX, newY], ["new-glow", newX, newY]
  ]) {
    $(id).setAttribute("cx", String(cx));
    $(id).setAttribute("cy", String(cy));
  }
  const line = $("shift-line");
  line.setAttribute("x1", String(oldX)); line.setAttribute("y1", String(oldY));
  line.setAttribute("x2", String(newX)); line.setAttribute("y2", String(newY));
}

function renderNotes(notes) {
  const container = $("scientific-flags");
  container.replaceChildren();
  for (const note of [...new Set(notes)]) {
    const div = document.createElement("div");
    div.className = "flag";
    div.textContent = note;
    container.append(div);
  }
}

function renderReport(report, detail = "") {
  model.report = report;
  const first = report.snapshots[0];
  const last = report.snapshots.at(-1);
  const diff = report.comparison;
  const synthetic = report.synthetic;
  const label = synthetic ? "SYNTHETIC FIXTURE" : last.provenance === "official-api" ? "OFFICIAL API CAPTURE" : last.provenance === "official-curated" ? "REAL USGS SOURCE · SAVED" : "USER-IMPORTED";
  const provenance = $("map-provenance");
  provenance.className = `chip ${synthetic ? "demo" : "live"}`;
  provenance.textContent = label;
  headline("event-place", last.place);
  headline("latitude", `${number(last.latitude, 4)}°`);
  headline("longitude", `${number(last.longitude, 4)}°`);
  headline("distance", diff ? `${number(diff.spherical_surface_displacement_km, 3)} km` : "ONE SNAPSHOT");
  headline("map-summary", synthetic ? "Controlled revision example — not a recorded earthquake." : "Captured event coordinates; no fabricated terrain or waveform.");
  drawCoordinateComparison(first, last);

  headline("passport-id", last.id);
  headline("passport-origin", label);
  const sourceAnchor = $("passport-source");
  const officialLink = last.source_url.startsWith("https://earthquake.usgs.gov/");
  sourceAnchor.textContent = officialLink ? "View source ↗" : "Not independently linked";
  if (officialLink) sourceAnchor.href = last.source_url;
  else sourceAnchor.removeAttribute("href");
  headline("passport-captured", last.captured_at);
  headline("passport-hash", last.raw_sha256);
  headline("passport-updated", last.source_updated);
  headline("passport-uncertainty", last.horizontal_error_km === null ? "UNKNOWN" : `${number(last.horizontal_error_km, 2)} km (source reported)`);

  headline("revision-count", `${report.snapshots.length} CAPTURED SNAPSHOT${report.snapshots.length === 1 ? "" : "S"}`);
  headline("earlier-label", diff ? "EARLIER SNAPSHOT" : "ONLY AVAILABLE SNAPSHOT");
  for (const [prefix, item] of [["earlier", first], ["latest", last]]) {
    headline(`${prefix}-time`, item.source_updated);
    headline(`${prefix}-mag`, labelMagnitude(item));
    headline(`${prefix}-depth`, labelDepth(item));
    headline(`${prefix}-coords`, labelCoords(item));
    headline(`${prefix}-status`, item.review_status);
  }
  headline("changed-count", diff ? String(diff.changed_fields) : "AWAITING REVISION");
  headline("magnitude-delta", diff && diff.magnitude_delta !== null ? `${diff.magnitude_delta > 0 ? "+" : ""}${number(diff.magnitude_delta, 3)}` : "—");
  headline("energy-ratio", diff && diff.approx_energy_ratio !== null ? `${number(diff.approx_energy_ratio, 3)}× (same Mw family)` : "WITHHELD");
  headline("depth-delta", diff && diff.depth_delta_km !== null ? `${diff.depth_delta_km > 0 ? "+" : ""}${number(diff.depth_delta_km, 3)} km` : "—");
  const notes = [
    ...(diff?.flags || ["Only one captured snapshot exists; no source revision is assumed or fabricated."]),
    ...first.warnings, ...last.warnings,
    ...report.limitations,
  ];
  renderNotes(notes);
  model.capsuleEndpoint = synthetic ? "/api/capsule/demo" : last.provenance === "official-curated" ? "/api/capsule/curated" : `/api/capsule/live/${encodeURIComponent(report.event_id)}`;
  headline("capsule-status", synthetic ? "The exported research package is explicitly SYNTHETIC." : "The package contains captured source bytes and a RIVRAQ signature, NOT a publisher signature.");
  status(detail || (synthetic
    ? "SYNTHETIC DEMO LOADED — examine the two labelled revisions and export a capsule."
    : `${report.snapshots.length} captured source snapshot(s). RIVRAQ cannot infer missing historical revisions.`));
}

async function runBusy(button, action) {
  if (model.loading) return;
  model.loading = true;
  button.disabled = true;
  try { await action(); }
  catch (err) { status(err.message || "The action failed", true); }
  finally { button.disabled = false; model.loading = false; }
}

$("load-demo").addEventListener("click", () => runBusy($("load-demo"), async () => {
  renderReport(await json("/api/demo"));
}));

$("load-curated").addEventListener("click", () => runBusy($("load-curated"), async () => {
  renderReport(await json("/api/official-curated"), "Real USGS source bytes captured November 29, 2026. ONE version only: no change is claimed. Stored source hash is verifiable; upstream origin is not signed.");
}));

$("fetch-usgs").addEventListener("click", () => runBusy($("fetch-usgs"), async () => {
  const id = $("event-id").value.trim();
  if (!/^[A-Za-z0-9_-]{3,48}$/.test(id)) throw new Error("Enter a valid USGS event ID, e.g. one shown on earthquake.usgs.gov.");
  status("Contacting official USGS API. No sample substitution will occur…");
  const data = await json("/api/usgs/fetch", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ event_id: id }) });
  renderReport(data.report, `${data.new_snapshot ? "New official-source capture recorded." : "Identical source response already captured."} ${data.report.snapshots.length} stored in this session.`);
}));

$("import-geojson").addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  await runBusy($("import-geojson"), async () => {
    if (file.size > 1_000_000) throw new Error("Choose GeoJSON smaller than 1 MB");
    const result = await json("/api/source/import", { method: "POST", headers: { "Content-Type": "application/json" }, body: await file.arrayBuffer() });
    renderReport(result.report, "Imported local GeoJSON. The source identity was not independently established.");
  });
  event.target.value = "";
});

$("download-capsule").addEventListener("click", () => runBusy($("download-capsule"), async () => {
  if (!model.report) throw new Error("Load evidence before issuing a capsule");
  const response = await fetch(model.capsuleEndpoint);
  if (!response.ok) {
    let message = "Cannot create capsule";
    try { message = (await response.json()).detail || message; } catch { /* keep clear generic error */ }
    throw new Error(message);
  }
  const data = await response.blob();
  const url = URL.createObjectURL(data);
  const link = document.createElement("a");
  link.href = url; link.download = model.report.synthetic ? "rivraq-synthetic-evidence.zip" : model.capsuleEndpoint === "/api/capsule/curated" ? "rivraq-real-usgs-capture.zip" : "rivraq-captured-evidence.zip";
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 300);
  headline("capsule-status", "Capsule downloaded. The signer is a local RIVRAQ research key, NOT an official USGS signature.");
}));

$("download-key").addEventListener("click", () => runBusy($("download-key"), async () => {
  const response = await fetch("/api/signer/public-key");
  if (!response.ok) throw new Error("Export a capsule first to create the signer key");
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url; link.download = "rivraq-signer-public.pem";
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 300);
  status("Public key exported. Verify its fingerprint using a trustworthy separate channel; a key from the same ZIP cannot establish independent trust.");
}));

$("capsule-file").addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  const output = $("verification-result");
  output.className = "";
  output.textContent = "Checking raw file hashes and Ed25519 signature offline…";
  try {
    if (file.size > 2_000_000) throw new Error("Current browser verifier accepts capsules up to 2 MB");
    const result = await json("/api/verify", { method: "POST", headers: { "Content-Type": "application/octet-stream" }, body: await file.arrayBuffer() });
    output.className = "verification-pass";
    output.textContent = `INTEGRITY ${result.integrity} · Ed25519 VALID · ${result.snapshots} snapshot(s) · Local signer ${result.signer_trusted_by_local_anchor ? "PINNED" : "NOT TRUSTED"}. UPSTREAM USGS SIGNATURE NOT VERIFIED. ${result.warning}`;
  } catch (error) {
    output.className = "verification-fail";
    output.textContent = `VERIFICATION FAILED — ${error.message}`;
  }
  event.target.value = "";
});

async function renderDataAudit() {
  const data = await json("/api/research/quality");
  headline("audit-total", `${data.events} ARCHIVED EVENT RECORDS`);
  headline("audit-unique", data.unique_event_ids);
  headline("audit-horizontal", `${data.missing_count_by_property.horizontalError} / ${data.events}`);
  headline("audit-depth", `${data.missing_count_by_property.depthError} / ${data.events}`);
  headline("audit-warning", data.warning);
  headline("audit-hash", `SOURCE SHA-256 · ${data.raw_sha256}`);
  const chart = $("audit-methods");
  chart.replaceChildren();
  const values = Object.entries(data.magnitude_type_count).sort((a, b) => b[1] - a[1]);
  for (const [method, count] of values) {
    const row = document.createElement("div"); row.className = "method-row";
    const name = document.createElement("span"); name.textContent = method;
    const meter = document.createElement("div"); meter.className = "method-meter";
    const fill = document.createElement("div"); fill.className = "method-fill";
    fill.style.width = `${100 * count / data.events}%`; meter.append(fill);
    const total = document.createElement("strong"); total.textContent = `${count} / ${data.events}`;
    row.append(name, meter, total); chart.append(row);
  }
}

document.querySelectorAll(".side-nav a").forEach((link) => link.addEventListener("click", () => {
  document.querySelectorAll(".side-nav a").forEach((n) => n.classList.remove("selected"));
  link.classList.add("selected");
}));

json("/api/demo").then((data) => renderReport(data)).catch((err) => status(`Cannot load demo: ${err.message}`, true));
renderDataAudit().catch((error) => { headline("audit-warning", `Research audit unavailable: ${error.message}`); });
