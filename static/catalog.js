"use strict";

/* Archived summary-feed explorer. No invented events, map risk overlays,
   automatic remote fetches, or source-revision claims. */
(function () {
  const $ = (id) => document.getElementById(id);
  const explorer = {feed:null,selected:null,limit:16,loading:false};
  const filters = ["catalog-search","catalog-min-mag","catalog-method","catalog-depth"];
  const value = (id) => $(id).value;
  const numberText = (v,d=1) => v===null ? "Not reported" : Number(v).toLocaleString("en-US",{maximumFractionDigits:d});
  const dateText = (ms) => ms===null ? "Time not reported" : new Date(ms).toISOString().slice(0,16).replace("T"," · ")+" UTC";
  function element(tag,klass,text) {
    const node=document.createElement(tag);
    if (klass) node.className=klass;
    if (text!==undefined) node.textContent=text;
    return node;
  }
  function matchesDepth(row,group) {
    if (!group) return true;
    const depth=row.depth_km;
    if (group==="unknown") return depth===null;
    if (depth===null) return false;
    return group==="shallow"&&depth<70 || group==="intermediate"&&depth>=70&&depth<300 || group==="deep"&&depth>=300;
  }
  function filtered() {
    if (!explorer.feed) return [];
    const query=value("catalog-search").trim().toLocaleLowerCase();
    const min=value("catalog-min-mag"),method=value("catalog-method"),depth=value("catalog-depth");
    return explorer.feed.events.filter(event =>
      (!query || event.id.toLocaleLowerCase().includes(query) || event.place.toLocaleLowerCase().includes(query)) &&
      (!min || event.magnitude!==null && event.magnitude>=Number(min)) &&
      (!method || event.mag_type===method) && matchesDepth(event,depth));
  }
  function showInspector(row) {
    const root=$("catalog-inspector");root.replaceChildren();
    if (!row) {
      root.append(element("span","small-caption","ARCHIVED SUMMARY · SOURCE-SCOPED"),
        element("h5","","Select an event to inspect"),
        element("p","","The raw feed gives reported values and a source identity. It does not establish prior versions, event-level uncertainty, or shaking area."));
      return;
    }
    root.append(element("span","small-caption","ACTUAL USGS SUMMARY RECORD"),
      element("h5","",row.place),element("code","catalog-inspector-id",row.id));
    const table=element("dl","catalog-fact-list");
    for (const [key,fact] of [
      ["Magnitude",row.magnitude===null?"Not reported":`M ${numberText(row.magnitude,2)} · ${row.mag_type}`],
      ["Reported depth",row.depth_km===null?"Not reported":`${numberText(row.depth_km,2)} km`],
      ["Coordinates",`${Math.abs(row.latitude).toFixed(3)}° ${row.latitude>=0?"N":"S"} · ${Math.abs(row.longitude).toFixed(3)}° ${row.longitude>=0?"E":"W"}`],
      ["Event UTC",dateText(row.time_utc_ms)]
    ]) {
      const wrapper=element("div","catalog-fact");wrapper.append(element("dt","",key),element("dd","",fact));table.append(wrapper);
    }
    root.append(table);
    const actions=element("div","catalog-inspector-actions");
    const locate=element("button","catalog-primary","Locate on map ↗");locate.type="button";
    locate.addEventListener("click",()=>window.RivraqDashboard?.focusCatalogEvent(row));
    const source=element("a","catalog-link","USGS source record ↗");
    source.href=row.source_url;source.target="_blank";source.rel="noopener noreferrer";
    const prepare=element("button","catalog-secondary","Prepare detail capture →");prepare.type="button";
    prepare.addEventListener("click",()=>window.RivraqDashboard?.prepareLiveEvent(row.id));
    actions.append(locate,source,prepare);root.append(actions);
    const caveat=element("p","catalog-caveat","This is one summary row in a saved weekly feed. Previewing it will not overwrite the current evidence. A fresh detailed capture needs a separate deliberate action and live access to USGS.");
    root.append(caveat);
  }
  function render() {
    const root=$("catalog-list");root.replaceChildren();
    if (!explorer.feed) return;
    const rows=filtered();
    $("catalog-results-label").textContent=`${rows.length} match${rows.length===1?"":"es"} · ${explorer.feed.source_rows} source rows in archived capture`;
    if (!rows.some(row=>row.id===explorer.selected?.id)) {explorer.selected=null;showInspector(null);}
    if (!rows.length) {
      root.append(element("p","catalog-empty","No matching records in this saved feed. Try clearing one or more filters."));
      return;
    }
    for (const item of rows.slice(0,explorer.limit)) {
      const button=element("button","catalog-record"+(explorer.selected?.id===item.id?" selected":""));
      button.type="button";button.setAttribute("aria-pressed",String(explorer.selected?.id===item.id));
      button.append(element("span","catalog-record-mag",item.magnitude===null?"M ?":`M ${numberText(item.magnitude,1)}`));
      const body=element("span","catalog-record-body");
      body.append(element("strong","",item.place),element("small","",`${item.mag_type} · ${dateText(item.time_utc_ms)} · ${item.id}`));
      button.append(body,element("span","catalog-record-chevron","↗"));
      button.addEventListener("click",()=>{
        explorer.selected=item;showInspector(item);render();
        if (window.matchMedia("(max-width: 800px)").matches)
          $("catalog-inspector").scrollIntoView({behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth",block:"nearest"});
      });
      root.append(button);
    }
    if (rows.length>explorer.limit) {
      const more=element("button","catalog-show-more",`Show ${Math.min(16,rows.length-explorer.limit)} more of ${rows.length} →`);
      more.type="button";more.addEventListener("click",()=>{explorer.limit+=16;render();});
      root.append(more);
    }
  }
  async function load() {
    if (explorer.loading || explorer.feed) return;
    explorer.loading=true;$("catalog-list").textContent="Reading the saved USGS source catalog…";
    try {
      const res=await fetch("/api/research/catalog",{headers:{Accept:"application/json"}});
      if (!res.ok) throw Error(`Catalog endpoint returned HTTP ${res.status}`);
      const data=await res.json();
      if (!Array.isArray(data.events) || !/^[a-f0-9]{64}$/.test(data.raw_sha256)) throw Error("Unexpected catalog schema");
      explorer.feed=data;
      $("catalog-source-count").textContent=`${data.mapped_rows} geolocated / ${data.source_rows} rows`;
      $("catalog-hash").textContent=`SHA-256 ${data.raw_sha256}`;
      const methods=[...new Set(data.events.map(x=>x.mag_type))].sort();
      for (const method of methods) {
        const option=document.createElement("option");option.value=method;option.textContent=method;
        $("catalog-method").append(option);
      }
      render();
    } catch(error) {
      $("catalog-list").textContent=`This source view could not be loaded: ${error.message}. Close and reopen to retry.`;
      $("catalog-results-label").textContent="Catalog unavailable · no substitute values used";
    } finally {explorer.loading=false;}
  }
  $("catalog-toggle").addEventListener("click",async()=>{
    const expanding=$("catalog-workbench").hidden;
    $("catalog-workbench").hidden=!expanding;
    $("catalog-toggle").setAttribute("aria-expanded",String(expanding));
    $("catalog-toggle-arrow").textContent=expanding?"↑":"↓";
    if (expanding) await load();
  });
  for (const key of filters) {
    $(key).addEventListener(key==="catalog-search"?"input":"change",()=>{explorer.limit=16;render();});
  }
  $("catalog-clear").addEventListener("click",()=>{
    for (const key of filters) $(key).value="";
    explorer.limit=16;render();$("catalog-search").focus();
  });
})();
