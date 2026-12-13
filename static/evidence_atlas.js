"use strict";

/* Production Atlas: one source/type/code/version selection, real backend
   verdicts, no interpolated history or client-created scientific outcomes. */
(() => {
  const $ = (id) => document.getElementById(id);
  if (!$("atlas-application")) return;
  const labels = {
    edition: ["THE EVIDENCE ATLAS", "أطلس الدليل"],
    local: ["Local research workbench · v0.29", "مساحة بحث محلية · v0.29"],
    case: ["Choose a source", "اختر المصدر"],
    product: ["Source product", "منتج المصدر"],
    answer: ["What changed in the record?", "ما الذي تغيّر في السجل؟"],
    download: ["Download evidence ZIP", "تنزيل حزمة الدليل"],
    verify: ["Verify a saved file", "التحقق من ملف محفوظ"],
    map: ["Map", "الخريطة"],
    revisions: ["Revisions", "الإصدارات"],
    evidence: ["Evidence", "الأدلة"],
    methods: ["Methods & limits", "المنهج والحدود"],
    sample: ["Source catalog", "فهرس المصادر"],
    source: ["Source", "المصدر"],
    version: ["Included version", "الإصدار المُدرج"],
    conclusion: ["Conclusion", "الاستنتاج"],
    archive: [
      "Archived source · not a live alert",
      "مصدر محفوظ · ليس تنبيهًا مباشرًا",
    ],
    boundary: [
      "A revision to a published estimate is not physical earthquake movement. Statistical significance and publisher signing remain unverified.",
      "تعديل التقدير المنشور لا يعني حركة فعلية للزلزال. لم تثبت الدلالة الإحصائية أو هوية الناشر بتوقيع رقمي.",
    ],
    map_title: ["Compare the reported locations", "قارن المواقع المُبلَّغ عنها"],
    map_consent: [
      "Detailed map: connect to external providers",
      "خريطة تفصيلية: الاتصال بمزوّدي الخرائط",
    ],
    map_privacy: [
      "Only visible-area tiles are requested. Providers receive your IP and requested area; source evidence stays local.",
      "تُطلب بلاطات المنطقة الظاهرة فقط. يرى المزوّد عنوان IP والمنطقة المطلوبة؛ وتبقى أدلة المصدر محليًا.",
    ],
    map_offline: [
      "Offline: generalized Natural Earth coastlines. No roads, terrain, shaking or hazard area.",
      "دون اتصال: سواحل Natural Earth معمّمة. لا تعرض طرقًا أو تضاريس أو مناطق اهتزاز أو خطر.",
    ],
    sequence: [
      "Only versions actually included in this source",
      "الإصدارات المُدرجة فعلًا في هذا المصدر فقط",
    ],
    fields: ["The observed field changes", "التغيّرات المرصودة في الحقول"],
    field: ["Field", "الحقل"],
    before: ["Earlier", "الأقدم"],
    after: ["Selected", "المختار"],
    frontier: ["Evidence Frontier", "حدود الدليل المطلوب"],
    frontier_sub: [
      "What is missing to test this claim?",
      "ما الدليل الناقص لاختبار هذا الاستنتاج؟",
    ],
    claim: ["Inspect a conclusion", "اختر استنتاجًا لفحصه"],
    stability: ["Claim Stability Timeline", "الخط الزمني لحالة الاستنتاج"],
    stability_sub: [
      "Replay one claim at every observed version",
      "إعادة فحص استنتاج عبر كل إصدار مرصود",
    ],
    missing_warning: [
      "Collecting missing evidence permits a test. It does not guarantee support.",
      "توفير الدليل الناقص يتيح إجراء الاختبار، ولا يضمن إثبات الاستنتاج.",
    ],
    trace: [
      "Export version trace · JSON (unsigned)",
      "تنزيل سجل الإصدارات · JSON غير موقّع",
    ],
    technical: [
      "Exact source, formulas & machine-readable provenance",
      "المصدر الدقيق والصيغ وسجل الاشتقاق المقروء آليًا",
    ],
    raw: ["Open retained original bytes", "فتح بايتات المصدر المحفوظة"],
    key: ["Local signer public key", "مفتاح التوقيع المحلي العام"],
    verification: ["Verify the saved evidence", "تحقّق من الدليل المحفوظ"],
    verify_hint: [
      "Choose a Passport or capsule ZIP. Verification runs locally; its signature belongs to a RIVRAQ signer, not USGS.",
      "اختر حزمة جواز دليل أو كبسولة ZIP. يُفحص الملف محليًا؛ التوقيع لهوية RIVRAQ وليس لـ USGS.",
    ],
    no_file: ["No file checked yet.", "لم يُفحص ملف بعد."],
    file: ["Open local GeoJSON", "فتح GeoJSON محلي"],
    file_hint: [
      "Local files are unverified inputs; files with products can be investigated here. No automatic external capture.",
      "الملفات المحلية مدخلات غير موثّقة الأصل؛ يمكن فحص الملفات التي تتضمن منتجات هنا. لا يُجلب مصدر خارجي تلقائيًا.",
    ],
    empty: [
      "No earlier included version. We will not invent one.",
      "لا يوجد إصدار أقدم مُدرج، ولن نفترض وجوده.",
    ],
    research: ["Scope of this workbench", "نطاق مساحة البحث"],
    research_detail: [
      "Five frozen source bodies; three demonstration event histories. The separate November 24-response archive is unavailable for fresh replay. Independent human validation is not completed; the December prospective protocol remains frozen.",
      "خمسة ملفات مصدر مثبّتة وثلاثة سجلات أحداث للعرض. أرشيف نوفمبر المنفصل المؤلف من ٢٤ استجابة غير متاح لإعادة الفحص. لم يكتمل التحقق البشري المستقل، وما زال بروتوكول ديسمبر المستقبلي مثبّتًا.",
    ],
    footer: [
      "Inspect the source. Keep the limits. Carry the evidence.",
      "افحص المصدر. احفظ الحدود. احتفظ بالدليل.",
    ],
  };
  const titles = {
    raw_body_integrity: [
      "Retained bytes can be fingerprinted",
      "يمكن حساب بصمة البايتات المحفوظة",
    ],
    same_product_revision: [
      "An earlier product version is included",
      "يوجد إصدار أقدم للمنتج نفسه",
    ],
    tracked_property_revision: [
      "Tracked product fields changed",
      "تغيّرت حقول المنتج المتتبّعة",
    ],
    origin_estimate_revision: [
      "The source revised its origin estimate",
      "عدّل المصدر تقدير أصل الزلزال",
    ],
    reconstructed_whole_event_history: [
      "A complete earlier event state is known",
      "نعرف حالة كاملة أقدم للحدث",
    ],
    statistically_significant_relocation: [
      "The location difference is statistically significant",
      "اختلاف الموقع ذو دلالة إحصائية",
    ],
    upstream_publisher_authentication: [
      "The publisher digitally signed this source",
      "وقّع الناشر هذا المصدر رقميًا",
    ],
    linked_product_contents_analysed: [
      "Linked files were actually analysed",
      "حُلّلت الملفات المرتبطة فعلًا",
    ],
  };
  const verdicts = {
    SUPPORTED: ["Supported within scope", "مثبت ضمن النطاق"],
    WITHHELD: ["Withheld", "محجوب"],
    INSUFFICIENT_EVIDENCE: ["Withheld · evidence missing", "محجوب · دليل ناقص"],
    NOT_OBSERVED: ["Not observed", "لم يُرصد"],
    NOT_APPLICABLE: ["Not applicable", "لا ينطبق"],
  };
  const fieldNames = {
    depth: ["Depth (km)", "العمق (كم)"],
    latitude: ["Latitude (°)", "خط العرض (°)"],
    longitude: ["Longitude (°)", "خط الطول (°)"],
    magnitude: ["Magnitude", "المقدار"],
    "magnitude-type": ["Magnitude method", "طريقة قياس المقدار"],
    eventtime: ["Event time (UTC)", "وقت الحدث (UTC)"],
    "evaluation-status": ["Evaluation status", "حالة التقييم"],
  };
  const ar = () => document.documentElement.lang === "ar";
  const tr = (pair) => pair?.[ar() ? 1 : 0] || "";
  const text = (id, value) => {
    $(id).textContent = value ?? "—";
  };
  const el = (tag, cls, value) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (value !== undefined) n.textContent = String(value);
    return n;
  };
  const date = (value) =>
    new Date(value)
      .toISOString()
      .replace("T", " ")
      .replace(/\.\d+Z$/, " UTC");
  let trace = null,
    context = null,
    claimId = "origin_estimate_revision",
    epoch = 0,
    localFile = null;
  let pane = "map",
    mapCard = null,
    loadedKey = "",
    loading = true,
    pendingFocus = null,
    labData = null,
    labPromise = null,
    rawUrl = "",
    rawUrlFile = null,
    mapLanguage = "";
  const host = $("atlas-application");
  host.innerHTML = `
    <a class="atlas-skip" href="#atlas-result">Skip to result / انتقل إلى النتيجة</a>
    <header class="atlas-masthead"><a href="/" data-page-link="overview" class="atlas-brand"><span class="atlas-monogram" aria-hidden="true">R/</span><span>RIVRAQ<small data-atlas-label="edition"></small></span></a><span class="atlas-edition" data-atlas-label="local"></span><button id="atlas-language" type="button" lang="ar">العربية</button></header>
    <main class="atlas-main" id="atlas-main">
      <div class="atlas-context"><label><span data-atlas-label="case"></span><select id="atlas-case"></select></label><label><span data-atlas-label="product"></span><select id="atlas-product"></select></label><label class="atlas-file"><span data-atlas-label="file"></span><input id="atlas-source-file" type="file" accept=".json,.geojson,application/json"></label></div>
      <p class="atlas-file-hint" data-atlas-label="file_hint"></p>
      <section class="atlas-result" id="atlas-result" aria-labelledby="atlas-title"><div class="atlas-result-main"><p class="atlas-eyebrow" id="atlas-source-state" role="status"></p><h1 id="atlas-title" tabindex="-1">Loading retained source…</h1><p id="atlas-explanation"></p><div class="atlas-feedback" id="atlas-feedback" role="status" aria-live="polite"></div><p class="atlas-breadcrumb" id="atlas-breadcrumb"></p></div><aside class="atlas-result-actions"><button type="button" class="atlas-primary" id="atlas-download" disabled data-atlas-label="download"></button><a href="/verify" data-page-link="verify" data-atlas-label="verify"></a><span id="atlas-clock" class="atlas-clock" dir="ltr"></span></aside></section>
      <p class="atlas-boundary" data-atlas-label="boundary"></p>
      <nav class="atlas-task-nav" aria-label="Investigation views"><span id="atlas-context-summary" class="atlas-context-summary" dir="ltr"></span><a href="/explore" data-page-link="explore" data-atlas-label="map"></a><a href="/history" data-page-link="history" data-atlas-label="revisions"></a><a href="/passport" data-page-link="passport" data-atlas-label="evidence"></a><a href="/lab" data-page-link="lab" data-atlas-label="sample"></a><a href="/research" data-page-link="research" data-atlas-label="methods"></a></nav>
      <h2 id="atlas-view-heading" class="atlas-view-heading" tabindex="-1" data-atlas-label="answer"></h2>
      <div class="atlas-investigation" id="atlas-investigation">
        <section class="atlas-map-panel" aria-labelledby="atlas-map-title"><div class="atlas-section-heading"><span class="atlas-index">01</span><h2 id="atlas-map-title" data-atlas-label="map_title"></h2></div><div class="atlas-map-consent"><button id="atlas-connect" type="button" data-atlas-label="map_consent"></button><p data-atlas-label="map_privacy"></p></div><div id="atlas-map-host"></div><p class="atlas-map-caption" id="atlas-map-scope"></p></section>
        <section class="atlas-ledger" aria-labelledby="atlas-revision-title"><div class="atlas-section-heading"><span class="atlas-index">02</span><h2 id="atlas-revision-title" data-atlas-label="revisions"></h2></div><p class="atlas-caption" data-atlas-label="sequence"></p><div id="atlas-versions" class="atlas-versions" role="group" aria-label="Included source versions"></div><h3 data-atlas-label="fields"></h3><div id="atlas-field-ledger"></div><p class="atlas-geodesic" id="atlas-geodesic"></p></section>
      </div>
      <section class="atlas-evidence-section" id="atlas-evidence"><div class="atlas-section-heading"><span class="atlas-index">03</span><h2 data-atlas-label="evidence"></h2></div><label class="atlas-claim-picker"><span data-atlas-label="claim"></span><select id="atlas-claim"></select></label><div class="atlas-evidence-grid"><section aria-labelledby="atlas-frontier-title"><h3 id="atlas-frontier-title" data-atlas-label="frontier"></h3><p data-atlas-label="frontier_sub"></p><div id="atlas-frontier"></div><p class="atlas-caption" data-atlas-label="missing_warning"></p></section><section aria-labelledby="atlas-stability-title"><h3 id="atlas-stability-title" data-atlas-label="stability"></h3><p data-atlas-label="stability_sub"></p><ol id="atlas-stability" class="atlas-stability"></ol><button type="button" id="atlas-trace" data-atlas-label="trace"></button></section></div></section>
      <section id="atlas-verify-panel" class="atlas-verify-panel" hidden><h2 data-atlas-label="verification"></h2><p data-atlas-label="verify_hint"></p><label class="atlas-upload"><span data-atlas-label="verify"></span><input id="atlas-verify-file" type="file" accept=".zip,application/zip"></label><p id="atlas-verify-result" role="status" data-atlas-label="no_file"></p><a href="/api/signer/public-key" id="atlas-key" data-atlas-label="key"></a></section>
      <section id="atlas-research-panel" class="atlas-research-panel" hidden><h2 data-atlas-label="research"></h2><p data-atlas-label="research_detail"></p><div id="atlas-research-host"></div></section>
      <details class="atlas-source-appendix" id="atlas-source-appendix"><summary data-atlas-label="technical"></summary><p id="atlas-input-scope"></p><dl id="atlas-source-metadata"></dl><p id="atlas-moment"></p><p><a id="atlas-raw" target="_blank" rel="noopener" data-atlas-label="raw"></a></p><pre id="atlas-prov"></pre></details>
      
    </main><footer class="atlas-footer"><strong>RIVRAQ / 0.29</strong><span data-atlas-label="footer"></span><a href="https://earthquake.usgs.gov/data/catalog/products.php" target="_blank" rel="noopener">USGS ComCat</a></footer>`;
  // Move live map nodes, never clone IDs or event listeners.
  mapCard = $("map-surface").closest(".map-card");
  $("atlas-map-host").append(mapCard);
  const findings = el("dl", "atlas-findings");
  findings.id = "atlas-findings";
  $("atlas-explanation").after(findings);
  const mapKey = el("div", "atlas-map-key");
  mapKey.id = "atlas-map-key";
  $("atlas-map-scope").before(mapKey);
  const localHost = el("figure", "atlas-local-comparison");
  localHost.id = "atlas-local-comparison";
  document.querySelector(".atlas-map-consent").before(localHost);
  const layers = mapCard.querySelector(".map-view-options");
  const layerDetails = el("details", "atlas-map-layers");
  layerDetails.id = "atlas-map-layers";
  const layerSummary = el("summary");
  layers.replaceWith(layerDetails);
  layerDetails.append(layerSummary, layers);
  const regionalNote=el("p","atlas-regional-note");
  mapCard.after(regionalNote);
  const routeHeading = el("p", "atlas-view-heading atlas-sr-only");
  routeHeading.id = "atlas-view-heading";
  routeHeading.tabIndex = -1;
  $("atlas-view-heading").replaceWith(routeHeading);
  $("atlas-language").addEventListener("click", () => {
    $("language-toggle").click();
  });
  const feedback = (message, error = false) => {
    text("atlas-feedback", message);
    $("atlas-feedback").classList.toggle("is-error", error);
  };
  async function json(url, options) {
    const response = await fetch(url, options);
    let data;
    try {
      data = await response.json();
    } catch {
      throw Error(
        ar()
          ? "استجابة الخدمة غير قابلة للقراءة."
          : "The service response could not be read.",
      );
    }
    if (!response.ok)
      throw Error(
        typeof data.detail === "string" ? data.detail : "Source unavailable",
      );
    return data;
  }
  function query(ctx = context) {
    const c = ctx.report.chains[ctx.chosenChain],
      v = c.versions[ctx.selectedVersion ?? c.versions.length - 1];
    return new URLSearchParams({
      source: c.source,
      product_type: c.type,
      code: c.code,
      update_millis: v.update_millis,
      view: ctx.selectedCaseKey?.startsWith("curated:") ? "curated" : "latest",
      passport_version: 4,
    });
  }
  function title(id) {
    return tr(titles[id]) || id;
  }
  function badge(value) {
    const n = el("span", "atlas-verdict", tr(verdicts[value]));
    n.dataset.verdict = value;
    return n;
  }
  function setLoading() {
    loading = true;
    trace = null;
    $("atlas-download").disabled = true;
    $("atlas-trace").disabled = true;
    loadedKey = "";
    text(
      "atlas-title",
      ar() ? "جارٍ فحص المصدر المحفوظ…" : "Inspecting the retained source…",
    );
    text(
      "atlas-explanation",
      ar()
        ? "لا يُعرض استنتاج قبل اكتمال الفحص."
        : "No conclusion is shown until the source check completes.",
    );
    text(
      "atlas-source-state",
      ar() ? "جارٍ فحص المصدر" : "SOURCE CHECK IN PROGRESS",
    );
    for (const id of [
      "atlas-clock",
      "atlas-breadcrumb",
      "atlas-geodesic",
      "atlas-map-scope",
      "atlas-moment",
      "atlas-prov",
    ])
      text(id, "");
    for (const id of [
      "atlas-versions",
      "atlas-field-ledger",
      "atlas-frontier",
      "atlas-stability",
      "atlas-source-metadata",
      "atlas-findings",
      "atlas-map-key",
      "atlas-local-comparison",
    ])
      $(id).replaceChildren();
    $("atlas-raw").removeAttribute("href");
    window.RivraqDashboard?.setAtlasRecords([]);
    text("map-legend-text", ar() ? "لا توجد نقطة مصدر مختارة" : "No selected source point");
  }
  async function refreshSelection() {
    if (localFile) return;
    const next = window.RivraqProductHistory?.context();
    if (!next?.report) return;
    context = next;
    selectors();
    const key =
      next.selectedCaseKey +
      "/" +
      next.chosenChain +
      "/" +
      next.selectedVersion;
    if (key === loadedKey) return;
    const selectedEpoch = ++epoch;
    setLoading();
    try {
      const value = await json(
        "/api/atlas/" +
          encodeURIComponent(next.report.event_id) +
          "?" +
          query(next),
      );
      if (selectedEpoch !== epoch) return;
      trace = value;
      loading = false;
      loadedKey = key;
      render();
    } catch (error) {
      if (selectedEpoch !== epoch) return;
      loading = false;
      text(
        "atlas-title",
        ar() ? "تعذّر فحص المصدر." : "Source inspection unavailable.",
      );
      text(
        "atlas-explanation",
        ar()
          ? "لم يُستخدم مصدر بديل. اختر المصدر مجددًا لإعادة المحاولة."
          : "No substitute source was used. Choose a source again to retry.",
      );
      feedback(error.message, true);
      const retry = el(
        "button",
        "",
        ar() ? "إعادة المحاولة" : "Retry this source",
      );
      retry.type = "button";
      retry.addEventListener("click", refreshSelection);
      $("atlas-feedback").append(retry);
    }
  }
  function selectors() {
    if (!context?.report) return;
    const cases = $("atlas-case");
    cases.replaceChildren();
    for (const item of context.cases || []) {
      const option = el("option", "", item.place || item.event_id);
      option.value = (item.is_local ? "local:" : "curated:") + item.event_id;
      cases.append(option);
    }
    if (localFile) {
      const opt = el(
        "option",
        "",
        (ar() ? "ملف محلي: " : "Local file: ") + context.report.place,
      );
      opt.value = "file";
      cases.append(opt);
    }
    cases.value = localFile ? "file" : context.selectedCaseKey;
    const products = $("atlas-product");
    products.replaceChildren();
    context.report.chains.forEach((c, i) => {
      const o = el(
        "option",
        "",
        `${c.type} · ${c.source}/${c.code} · ${c.versions.length}`,
      );
      o.value = i;
      products.append(o);
    });
    products.value = context.chosenChain;
    $("atlas-case").dir = $("atlas-product").dir = "ltr";
  }
  function renderMapPoint() {
    mapLanguage = document.documentElement.lang;
    const p = trace.selected_point || trace.context_point;
    const points = [trace.earlier_point, p].filter(Boolean).map((value) => ({
      ...value,
      id: trace.event_id,
      place: trace.place,
      depth_km: null,
      atlas_role: value === trace.earlier_point ? "earlier" : trace.selected_point ? "selected" : "context",
      atlas_index: value === trace.earlier_point ? trace.selected_index : trace.selected_point ? trace.selected_index + 1 : null,
    }));
    window.RivraqDashboard?.setAtlasRecords(points);
    mapKey.replaceChildren();
    for (const record of points) {
      const row = el("p");
      const mark = el("span", "atlas-key-point " + record.atlas_role, record.atlas_index ?? "·");
      const role = record.atlas_role === "earlier" ? (ar() ? "الإصدار الأقدم" : "Earlier included")
        : record.atlas_role === "selected" ? (ar() ? "الإصدار المختار" : "Selected version") : (ar() ? "سياق الحدث" : "Event context");
      const identity = el("strong", "", role);
      const coords = el("bdi", "", `${record.reported_inputs?.latitude ?? record.latitude}°, ${record.reported_inputs?.longitude ?? record.longitude}°`);
      coords.dir = "ltr";
      row.append(mark, identity, coords);
      mapKey.append(row);
    }
    text(
      "atlas-map-scope",
      trace.selected_point
        ? ar()
          ? "النقاط هي إحداثيات منتجات origin المختارة. ليست مساحة اهتزاز أو نطاق عدم يقين."
          : "Points are the selected origin-product coordinates. They are not a shaking footprint or uncertainty area."
        : ar()
          ? "سياق جغرافي من إحداثيات ملخص الحدث الحالي؛ ليس موقعًا من إصدار المنتج المختار."
          : "Context from the current event-summary geometry; not a location from the selected product version.",
    );
  }
  function renderLocalComparison() {
    localHost.replaceChildren();
    if (!trace) return;
    const title=el("h3","",ar()?"مقارنة محلية · مقياس مستقل":"Local comparison · separate scale");
    title.id="atlas-local-title";
    localHost.append(title);
    const view=trace.local_comparison;
    if (view?.status!=="AVAILABLE") {
      localHost.append(el("p","atlas-caption",ar()?"المقارنة المحلية غير متاحة: يلزم زوج إحداثيات origin صالح ودعم WGS84؛ لا نفترض نقاطًا مفقودة.":"Local comparison unavailable: two valid origin points and WGS84 support are required; missing points are not invented."));
      return;
    }
    const w=Math.max(280,Math.round(localHost.getBoundingClientRect().width)||420),h=250;
    const a=view.earlier,b=view.selected;
    const spanX=Math.max(Math.abs(b.east_km),view.coincident?1:0.001),spanY=Math.max(Math.abs(b.north_km),view.coincident?1:0.001);
    const scale=Math.min((w-100)/spanX,(h-90)/spanY)*0.78;
    const centerX=b.east_km/2,centerY=b.north_km/2;
    const xy=p=>[w/2+(p.east_km-centerX)*scale,h/2-(p.north_km-centerY)*scale];
    const svg=document.createElementNS("http://www.w3.org/2000/svg","svg");
    svg.id="atlas-local-svg";svg.setAttribute("viewBox",`0 0 ${w} ${h}`);svg.setAttribute("role","img");
    svg.setAttribute("aria-labelledby","atlas-local-title atlas-local-description");
    svg.dataset.pixelsPerKm=scale;svg.dataset.coincident=String(view.coincident);
    const shape=(name,attributes={},content)=>{const n=document.createElementNS(svg.namespaceURI,name);for(const [k,v] of Object.entries(attributes))n.setAttribute(k,String(v));if(content!==undefined)n.textContent=content;svg.append(n);return n;};
    const range=Math.max(spanX,spanY),rawStep=range/3,power=10**Math.floor(Math.log10(rawStep)),step=[1,2,5,10].find(v=>v*power>=rawStep)*power;
    const xMin=centerX-(w/2-30)/scale,xMax=centerX+(w/2-30)/scale;
    const yMin=centerY-(h/2-30)/scale,yMax=centerY+(h/2-30)/scale;
    const fmt=n=>Number(n.toPrecision(5)).toString();
    for(let x=Math.ceil(xMin/step)*step;x<=xMax+step*1e-6;x+=step){const px=xy({east_km:x,north_km:0})[0];shape("line",{x1:px,y1:22,x2:px,y2:h-28,class:"local-grid"});shape("text",{x:px,y:h-9,"text-anchor":"middle",class:"local-axis-label"},fmt(x));}
    for(let y=Math.ceil(yMin/step)*step;y<=yMax+step*1e-6;y+=step){const py=xy({east_km:0,north_km:y})[1];shape("line",{x1:34,y1:py,x2:w-20,y2:py,class:"local-grid"});shape("text",{x:28,y:py+4,"text-anchor":"end",class:"local-axis-label"},fmt(y));}
    shape("text",{x:w-12,y:h-9,"text-anchor":"end",class:"local-axis-label"},ar()?"شرق · كم":"E · km");
    shape("text",{x:12,y:15,class:"local-axis-label"},ar()?"شمال · كم":"N · km");
    const first=xy(a),last=xy(b);
    if(!view.coincident)shape("line",{x1:first[0],y1:first[1],x2:last[0],y2:last[1],class:"local-pair-line"});
    const points=view.coincident?[[a,first,`${trace.selected_index}=${trace.selected_index+1}`,"coincident"]]:[[a,first,String(trace.selected_index),"earlier"],[b,last,String(trace.selected_index+1),"selected"]];
    for(const [point,pos,index,kind] of points){
      const circle=shape("circle",{cx:pos[0],cy:pos[1],r:kind==="coincident"?18:12,class:"local-point "+kind});
      circle.dataset.eastKm=point.east_km;circle.dataset.northKm=point.north_km;circle.dataset.version=index;
      shape("text",{x:pos[0],y:pos[1]+4,"text-anchor":"middle",class:"local-point-label "+kind},index);
    }
    localHost.append(svg);
    const caption=el("figcaption");caption.id="atlas-local-description";
    caption.append(el("strong","",view.coincident?(ar()?"إحداثيات متطابقة · نقطة واحدة":"Coincident coordinates · one point"):`${view.distance_km.toFixed(3)} ${ar()?"كم بين التقديرين":"km between estimates"}`));
    caption.append(el("span","",ar()?"WGS84، إسقاط سمتي متساوي المسافات مركزه النقطة الأقدم. مقياس واحد للمحورين؛ لا تفاصيل جغرافية مفترضة.":"WGS84 azimuthal equidistant, centered on the earlier point. Equal axis scale; no invented basemap detail."));
    caption.append(el("span","",ar()?"الخط يصل تقديرين، لا مسار حركة. الدلالة الإحصائية محجوبة؛ دقة الأرقام ليست دقة الموقع.":"The line joins estimates, not a movement path. Significance is withheld; decimal precision is not location accuracy."));
    localHost.append(caption);
  }
  function renderResult() {
    const claim = trace.passport.claims.find(
      (c) => c.id === "origin_estimate_revision",
    );
    const count =
      trace.passport.observations.reported_qualified_estimate_value_changes
        ?.length || 0;
    text(
      "atlas-source-state",
      localFile
        ? ar()
          ? "ملف محلي · أصل الناشر غير موثّق"
          : "LOCAL FILE · PUBLISHER ORIGIN UNVERIFIED"
        : tr(labels.archive),
    );
    let headline, detail;
    if (claim.verdict === "SUPPORTED") {
      headline = ar()
        ? "تغيّر تقدير المصدر. وهذه حدوده."
        : "The estimate changed. Here is the evidence.";
      detail = ar()
        ? `${count} حقول تقدير مستوفية لشروط المقارنة تغيّرت بين إصدارين مُدرجين للمنتج نفسه.`
        : `${count} qualified estimate fields changed between two included versions of the same source product.`;
    } else if (claim.verdict === "NOT_OBSERVED") {
      headline = ar()
        ? "لم يُرصد تغيّر مؤهل في التقدير."
        : "No qualified estimate change observed.";
      detail = ar()
        ? "توجد نسخة أقدم؛ الحقول المتتبّعة لا تثبت تغيّرًا عدديًا مؤهلًا."
        : "An earlier version is included; the tracked fields do not establish a qualified numeric revision.";
    } else if (claim.verdict === "NOT_APPLICABLE") {
      headline = ar()
        ? "هذا المنتج ليس تقديرًا لأصل الزلزال."
        : "This product is not an origin estimate.";
      detail = ar()
        ? "افحص خصائص المنتج وسجل إصداراته؛ لا تُعاملها كتغيّر في موقع الزلزال."
        : "Inspect its own properties and version history; do not relabel them as a change to earthquake location.";
    } else if (trace.selected_index === 0) {
      headline = ar()
        ? "أول إصدار مُدرج. لا نفترض ما قبله."
        : "The first included version. Nothing invented before it.";
      detail = tr(labels.empty);
    } else {
      headline = ar()
        ? "تختلف الحقول، لكن المقارنة محجوبة."
        : "The fields differ. The comparison is withheld.";
      detail = ar()
        ? "طريقة القياس أو حالة الحقول لا تسمح باستنتاج تغيّر عددي. افحص الدليل الناقص."
        : "The measurement method or field state does not permit a numeric change claim. Inspect the missing evidence.";
    }
    text("atlas-title", headline);
    text("atlas-explanation", detail);
    findings.replaceChildren();
    const quantities = [];
    if (trace.geometry) quantities.push({key:"separation",label:ar()?"بين النقطتين المنشورتين":"Published-point separation",value:trace.geometry.kilometers.toFixed(3),unit:ar()?"كم":"km"});
    for (const delta of trace.estimate_deltas || []) {
      const depth = delta.unit === "km";
      const value = Number(delta.delta_decimal);
      quantities.push({key:depth?"depth":"origin-time",label:depth?(ar()?"فرق تقدير العمق":"Depth estimate Δ"):(ar()?"فرق وقت الأصل":"Origin-time estimate Δ"),value:(value>0?"+":"")+value.toFixed(3),unit:depth?(ar()?"كم":"km"):(ar()?"ث":"s")});
    }
    for (const q of quantities) {
      const item = el("div");item.dataset.quantity=q.key;
      const dt=el("dt","",q.label),dd=el("dd");
      const number=el("bdi","",q.value);number.dir="ltr";
      dd.append(number,el("small","",q.unit));item.append(dt,dd);findings.append(item);
    }
    findings.hidden = !quantities.length;
    const crumb = $("atlas-breadcrumb");
    crumb.replaceChildren();
    [
      trace.place,
      `${trace.chain_identity.source} / ${trace.chain_identity.type} / ${trace.chain_identity.code}`,
    ].forEach((value, i) => {
      if (i) crumb.append(el("span", "", " → "));
      const b = el("bdi", "", value);
      b.dir = "ltr";
      crumb.append(b);
    });
    text("atlas-clock", date(trace.selected_version.update_time));
    text(
      "atlas-context-summary",
      `${trace.event_id} / ${trace.chain_identity.type} / ${trace.selected_index + 1} : ${trace.stability.length}`,
    );
    $("atlas-download").disabled = false;
    $("atlas-trace").disabled = false;
  }
  function chooseVersion(i) {
    const focused = document.activeElement;
    if (focused?.matches(".atlas-version,.atlas-stability-version"))
      pendingFocus = {
        index: i,
        stability: focused.classList.contains("atlas-stability-version"),
      };
    if (localFile) {
      context.selectedVersion = i;
      void loadFile(localFile, query());
    } else window.RivraqProductHistory.selectVersion(i);
  }
  function renderVersions() {
    const root = $("atlas-versions");
    root.replaceChildren();
    trace.stability.forEach((row, i) => {
      const b = el("button", "atlas-version");
      b.type = "button";
      b.setAttribute("aria-pressed", String(i === trace.selected_index));
      b.append(
        el(
          "span",
          "atlas-version-index",
          `${String(i + 1).padStart(2, "0")} / ${trace.stability.length}`,
        ),
        el("time", "", date(row.update_time)),
        el("small", "", (i === trace.selected_index ? (ar()?"مختار":"SELECTED") : (ar()?"إصدار مُدرج":"INCLUDED")) + " · " + row.status),
      );
      b.addEventListener("click", () => chooseVersion(i));
      root.append(b);
    });
    const rootFields = $("atlas-field-ledger");
    rootFields.replaceChildren();
    const changes = trace.transition?.reported_property_changes || [];
    if (!trace.transition) {
      rootFields.append(el("p", "atlas-caption", tr(labels.empty)));
    } else if (!changes.length)
      rootFields.append(
        el(
          "p",
          "atlas-caption",
          ar()
            ? "لم تختلف الحقول المتتبّعة. قد توجد تغيّرات في بيانات غير مفحوصة."
            : "No tracked fields differ. Unexamined metadata may still differ.",
        ),
      );
    else {
      const table = el("table", "atlas-table");
      const caption = el("caption", "", tr(labels.fields));
      caption.className = "atlas-sr-only";
      table.append(caption);
      const head = el("tr");
      for (const key of ["field", "before", "after"]) {
        const th = el("th", "", tr(labels[key]));
        th.scope = "col";
        head.append(th);
      }
      const thead = el("thead");
      thead.append(head);
      table.append(thead);
      const estimateFields = new Set(["magnitude","latitude","longitude","depth","depth-km","eventtime","origin-time"]);
      for (const kind of ["estimate", "administrative"]) {
      const subset = changes.filter(c => estimateFields.has(c.field) === (kind === "estimate"));
      if (!subset.length) continue;
      const tbody = el("tbody");tbody.dataset.kind=kind;
      const group=el("tr","atlas-ledger-group"),groupTitle=el("th","",kind==="estimate"?(ar()?"حقول التقدير العلمي":"Scientific estimate fields"):(ar()?"الطرق والبيانات الإدارية":"Methods & administrative metadata"));
      groupTitle.colSpan=3;groupTitle.scope="colgroup";group.append(groupTitle);tbody.append(group);
      for (const change of subset) {
        const row = el("tr");
        row.dataset.field=change.field;
        const th = el("th", "", tr(fieldNames[change.field]) || change.field);
        th.scope = "row";
        row.append(th);
        for (const value of [change.before, change.after]) {
          const td = el("td");
          td.append(
            el("bdi", "", value ?? (ar() ? "غير متاح" : "Unavailable")),
          );
          row.append(td);
        }
        tbody.append(row);
      }
      table.append(tbody);
      }
      rootFields.append(table);
      if (changes.some(c => !estimateFields.has(c.field))) rootFields.append(el("p","atlas-caption",ar()?"البيانات الإدارية مستبعدة من عدد حقول التقدير المؤهلة.":"Administrative metadata is excluded from the qualified estimate-field count."));
    }
    text(
      "atlas-geodesic",
      trace.geometry
        ? ar()
          ? `${trace.geometry.kilometers.toFixed(3)} كم بين النقطتين المنشورتين · ${trace.geometry.model}. الدلالة الإحصائية محجوبة.`
          : `${trace.geometry.kilometers.toFixed(3)} km between the published points · ${trace.geometry.model}. Statistical significance withheld.`
        : ar()
          ? "المسافة محجوبة: يلزم زوج إحداثيات origin صالح غير محذوف."
          : "Separation withheld: two valid nondeleted origin coordinate pairs are required.",
    );
  }
  function renderEvidence() {
    const selector = $("atlas-claim");
    selector.replaceChildren();
    trace.passport.claims.forEach((c) => {
      const o = el("option", "", title(c.id));
      o.value = c.id;
      selector.append(o);
    });
    selector.value = claimId;
    const f = trace.frontier.find((c) => c.claim_id === claimId),
      claim = trace.passport.claims.find((c) => c.id === claimId);
    const root = $("atlas-frontier");
    root.replaceChildren(badge(f.verdict));
    const missing = new Set(f.paths[0].missing);
    const list = el("ul", "atlas-prerequisites");
    for (const p of f.prerequisites) {
      const item = el("li");
      item.dataset.available = String(p.available);
      item.append(
        el("span", "atlas-check", p.available ? "✓" : "○"),
        el("span", "", ar() ? p.label_ar : p.label_en),
      );
      if (missing.has(p.id))
        item.append(el("strong", "", ar() ? "ناقص" : "Missing"));
      list.append(item);
    }
    root.append(list);
    if (f.verdict === "NOT_APPLICABLE")
      root.append(
        el(
          "p",
          "atlas-caption",
          ar()
            ? "خارج نطاق هذا المنتج؛ لا يُوصى بجمع دليل لإثباته هنا."
            : "Outside this product’s scope; no acquisition recommendation is made.",
        ),
      );
    if (f.verdict === "NOT_OBSERVED")
      root.append(
        el(
          "p",
          "atlas-caption",
          ar()
            ? "لم يُرصد التغيّر؛ ليس غياب تغيّر الحقول دليلًا ناقصًا يجب اختلاقه."
            : "The change was not observed. An absent difference is not missing evidence to invent.",
        ),
      );
    const refs = el("details", "atlas-pointer-details");
    refs.append(
      el(
        "summary",
        "",
        ar() ? "المراجع الدقيقة في المصدر" : "Exact source references",
      ),
    );
    claim.evidence
      .filter((r) => r.json_pointer)
      .forEach((r) =>
        refs.append(el("code", "", r.json_pointer + " · " + r.update_time)),
      );
    root.append(refs);
    const stability = $("atlas-stability");
    stability.replaceChildren();
    trace.stability.forEach((row, i) => {
      const li = el("li");
      const button = el(
        "button",
        "atlas-stability-version",
        `${i + 1} · ${date(row.update_time)}`,
      );
      button.type = "button";
      button.setAttribute("aria-pressed", String(i === trace.selected_index));
      button.addEventListener("click", () => chooseVersion(i));
      li.append(button, badge(row.states[claimId]));
      const changed = row.changed_verdicts.find((c) => c.claim_id === claimId);
      const fields =
        row.observed_transition?.reported_property_changes.map(
          (c) => tr(fieldNames[c.field]) || c.field,
        ) || [];
      li.append(
        el(
          "small",
          "",
          i === 0
            ? ar()
              ? "بداية السجل المُدرج، لا بداية تاريخ الحدث."
              : "Start of the included record, not the event’s full history."
            : (changed
                ? ar()
                  ? "تغيّرت الحالة؛ الحقول المرصودة: "
                  : "State changed; observed fields: "
                : ar()
                  ? "الحالة مستمرة؛ الحقول المرصودة: "
                  : "State retained; observed fields: ") +
                (fields.join(" · ") ||
                  (ar() ? "لا تغيّر متتبّع" : "no tracked change")),
        ),
      );
      stability.append(li);
    });
  }
  function renderMetadata() {
    text(
      "atlas-input-scope",
      localFile
        ? ar()
          ? "وقت الحفظ هو وقت فحص الملف محليًا، وليس إيصال تنزيل من الناشر."
          : "The local clock records this file inspection, not a publisher download receipt."
        : ar()
          ? "وقت الحفظ محلي وغير معتمد بتوقيع من الناشر؛ الإصدارات تخص منتجًا واحدًا."
          : "The acquisition clock is local and not publisher-signed; versions belong to one product.",
    );
    const list = $("atlas-source-metadata");
    list.replaceChildren();
    for (const [label, value] of [
      ["SHA-256", trace.source_sha256],
      ["JSON Pointer", trace.selected_version.source_json_pointer],
      [
        ar() ? "وقت الحفظ المحلي" : "Local capture clock",
        trace.passport.capture_metadata.local_capture_clock,
      ],
      [
        ar() ? "ملفات مصدر / إصدارات" : "Source bodies / included versions",
        `1 / ${trace.stability.length}`,
      ],
    ]) {
      list.append(el("dt", "", label), el("dd", "", value));
    }
    const ratio = trace.moment_ratio;
    text(
      "atlas-moment",
      ratio.ratio === null
        ? (ar()
            ? "نسبة تقدير العزم الزلزالي محجوبة: "
            : "Seismic moment estimate ratio withheld: ") + ratio.reason
        : (ar()
            ? `نسبة تقدير العزم الزلزالي ${ratio.ratio.toFixed(3)}×. `
            : `Seismic moment estimate ratio ${ratio.ratio.toFixed(3)}×. `) +
            ratio.formula +
            (ar()
              ? " ليست قياسًا للطاقة المشعّة."
              : " Not observed radiated energy."),
    );
    text("atlas-prov", JSON.stringify(trace.provenance, null, 2));
    if (localFile) {
      if (rawUrlFile !== localFile) {
        if (rawUrl) URL.revokeObjectURL(rawUrl);
        rawUrl = URL.createObjectURL(localFile);
        rawUrlFile = localFile;
      }
      $("atlas-raw").href = rawUrl;
      $("atlas-raw").download = "LOCAL-" + trace.event_id + ".geojson";
    } else {
      if (rawUrl) URL.revokeObjectURL(rawUrl);
      rawUrl = "";
      rawUrlFile = null;
      $("atlas-raw").removeAttribute("download");
      $("atlas-raw").href =
        "/api/comcat/raw/" +
        encodeURIComponent(trace.event_id) +
        (context.selectedCaseKey.startsWith("curated:") ? "?view=curated" : "");
    }
  }
  function render() {
    if (!trace) return;
    selectors();
    renderResult();
    renderVersions();
    renderEvidence();
    renderMetadata();
    renderMapPoint();
    localize();
    feedback("");
    if (pendingFocus) {
      document
        .querySelectorAll(
          pendingFocus.stability
            ? ".atlas-stability-version"
            : ".atlas-version",
        )
        [pendingFocus.index]?.focus({ preventScroll: true });
      pendingFocus = null;
    }
  }
  function localize() {
    if (loading && !trace) {
      text(
        "atlas-title",
        ar() ? "جارٍ فحص المصدر المحفوظ…" : "Inspecting the retained source…",
      );
      text(
        "atlas-explanation",
        ar()
          ? "لا يُعرض استنتاج قبل اكتمال الفحص."
          : "No conclusion is shown until the source check completes.",
      );
    }
    host.querySelectorAll("[data-atlas-label]").forEach((n) => {
      const key = n.dataset.atlasLabel;
      if (labels[key]) n.textContent = tr(labels[key]);
    });
    $("atlas-language").textContent = ar() ? "English" : "العربية";
    $("atlas-language").lang = ar() ? "en" : "ar";
    $("atlas-language").setAttribute(
      "aria-label",
      ar() ? "Switch to English" : "التبديل إلى العربية",
    );
    document.title = ar()
      ? "RIVRAQ — أطلس الدليل"
      : "RIVRAQ — The Evidence Atlas";
    $("atlas-technical").querySelector("summary").textContent = ar()
      ? "أدوات المصدر المتقدمة · السجلات الكاملة وبيانات التشخيص"
      : "Advanced source tools · whole-event captures and full diagnostics";
    if (trace) {
      selectors();
      renderResult();
      renderVersions();
      renderEvidence();
      renderMetadata();
    }
    text(
      "atlas-view-heading",
      tr(
        labels[
          pane === "verify"
            ? "verification"
            : pane === "research"
              ? "research"
              : pane === "evidence"
                ? "evidence"
                : "answer"
        ],
      ),
    );
    for (const [id, en, arabic] of [
      ["zoom-in", "Zoom in", "تكبير"],
      ["zoom-out", "Zoom out", "تصغير"],
      ["map-reset", "Center on selected source", "توسيط المصدر المختار"],
      ["map-fullscreen", "Expand map", "توسيع الخريطة"],
    ])
      $(id).setAttribute("aria-label", ar() ? arabic : en);
    text(
      "map-context-tag",
      ar()
        ? "نقاط المصدر، لا منطقة تأثير"
        : "Source points, not an affected area",
    );
    const hasPoint = Boolean(trace?.selected_point || trace?.context_point);
    text("map-legend-text", trace?.selected_point
      ? (ar() ? "إحداثيات منتج المصدر المختار" : "Selected source-product coordinates")
      : trace?.context_point
        ? (ar() ? "ملخص الحدث الحالي · للسياق فقط" : "Current event summary · context only")
        : (ar() ? "لا توجد نقطة مصدر مختارة" : "No selected source point"));
    if (!hasPoint) text("atlas-map-scope", ar()
      ? "لم تُعرض إحداثيات قبل فحص المصدر. الخريطة للسياق الجغرافي فقط."
      : "No source coordinates are displayed before inspection. The map provides geographic context only.");
    window.RivraqAtlas?.renderLanguage?.();
    syncMapConnection();
    if (trace && mapLanguage !== document.documentElement.lang) renderMapPoint();
    renderLocalComparison();
    layerSummary.textContent=ar()?"طبقات الخريطة والخيارات المتقدمة":"Map layers & advanced options";
    regionalNote.textContent=ar()?"سياق إقليمي بمقياس مختلف؛ قد تتداخل النقاط. خطوط الإرشاد تُزيح التسميات فقط، لا الإحداثيات.":"Regional context uses a different scale; points may overlap. Leader lines offset labels only, never coordinates.";
    $("map-surface").setAttribute("aria-label",ar()?"سياق جغرافي إقليمي بمقياس مختلف عن المقارنة المحلية":"Regional geographic context at a different scale from the local comparison");
    if (pane === "research") renderResearch();
  }
  function routeChanged() {
    const page = window.RivraqPages?.getCurrent() || "overview";
    pane =
      page === "verify"
        ? "verify"
        : ["research", "lab"].includes(page)
          ? "research"
          : ["history", "compare"].includes(page)
            ? "revisions"
            : page === "passport"
              ? "evidence"
              : "map";
    host.dataset.view = pane;
    $("atlas-investigation").hidden = [
      "verify",
      "research",
      "evidence",
    ].includes(pane);
    $("atlas-evidence").hidden = pane !== "evidence";
    $("atlas-verify-panel").hidden = pane !== "verify";
    $("atlas-research-panel").hidden = pane !== "research";
    if (pane === "research") {
      void loadResearch();
    }
    if (mapVisible()) {
      window.RivraqDashboard?.ensureLand?.();
      window.RivraqAtlas?.begin?.();
      requestAnimationFrame(() => window.RivraqAtlas?.resize?.());
    } else window.RivraqAtlas?.pause?.();
    localize();
  }
  function mapVisible() {
    return (
      !["verify", "research", "evidence"].includes(pane) &&
      !(matchMedia("(max-width:760px)").matches && pane !== "map")
    );
  }
  async function loadResearch() {
    if (!labPromise)
      labPromise = Promise.all([
        json("/api/research/quality"),
        json("/api/research/catalog"),
      ])
        .then((value) => {
          labData = value;
          renderResearch();
        })
        .catch((error) => {
          labPromise = null;
          feedback(error.message, true);
        });
    return labPromise;
  }
  function renderResearch() {
    const root = $("atlas-research-host");
    root.replaceChildren();
    if (!labData) return;
    const [quality, catalog] = labData;
    const rows = [
      [
        ar()
          ? "سجلات أحداث في الخلاصة الأسبوعية المحفوظة"
          : "Event rows in the archived weekly summary",
        `${quality.unique_event_ids} / ${quality.events}`,
      ],
      [
        ar() ? "صفوف بإحداثيات صالحة" : "Rows with valid coordinates",
        `${quality.valid_geo_point_rows} / ${quality.events}`,
      ],
      [
        ar()
          ? "صفوف تفتقر إلى خطأ الموقع الأفقي"
          : "Rows missing horizontal location error",
        `${quality.missing_count_by_property.horizontalError} / ${quality.events}`,
      ],
      [
        ar() ? "طرق قياس المقدار المبلّغ عنها" : "Reported magnitude methods",
        Object.entries(quality.magnitude_type_count)
          .map(([k, v]) => `${k}: ${v}`)
          .join(" · "),
      ],
    ];
    const dl = el("dl", "atlas-quality");
    rows.forEach(([k, v]) => {
      dl.append(el("dt", "", k), el("dd", "", v));
    });
    root.append(dl);
    root.append(
      el(
        "p",
        "atlas-caption",
        ar()
          ? "هذه عينة خلاصة واحدة، وليست دليلًا على اكتمال الرصد عالميًا. غياب الخطأ لا يعني انعدام عدم اليقين."
          : "This is one archived summary sample, not evidence of global catalog completeness. Missing error is not zero uncertainty.",
      ),
    );
    const hash = el(
      "code",
      "atlas-source-digest",
      "SHA-256 " + quality.raw_sha256,
    );
    root.append(hash);
    if (window.RivraqPages?.getCurrent() !== "lab") return;
    const details = el("details", "atlas-catalog");
    details.append(
      el(
        "summary",
        "",
        ar()
          ? "تصفّح الصفوف الأصلية المحفوظة"
          : "Browse the original archived rows",
      ),
    );
    const label = el(
      "label",
      "",
      ar() ? "ابحث باسم الموقع أو المعرّف" : "Search source place or identifier",
    );
    const search = el("input");
    search.type = "search";
    label.append(search);
    details.append(label);
    const count = el("p", "atlas-caption"),
      body = el("div", "atlas-catalog-table"),
      more = el("button", "", ar() ? "عرض المزيد" : "Show more");
    more.type = "button";
    details.append(count, body, more);
    let limit = 10;
    function update() {
      const query = search.value.toLowerCase();
      const matches = catalog.events.filter((e) =>
        (e.place + " " + e.id).toLowerCase().includes(query),
      );
      count.textContent = ar()
        ? `${Math.min(limit, matches.length)} معروض من ${matches.length} مطابق؛ المجموع ${catalog.source_rows}.`
        : `${Math.min(limit, matches.length)} shown of ${matches.length} matching; ${catalog.source_rows} total.`;
      body.replaceChildren();
      const table = el("table", "atlas-table");
      const head = el("tr");
      for (const name of [
        ar() ? "المصدر" : "Source",
        ar() ? "المقدار وطريقته" : "Magnitude / method",
      ]) {
        const th = el("th", "", name);
        th.scope = "col";
        head.append(th);
      }
      const thead = el("thead");
      thead.append(head);
      table.append(thead);
      const tbody = el("tbody");
      matches.slice(0, limit).forEach((item) => {
        const row = el("tr");
        const td = el("td");
        const link = el("a", "", item.place + " · " + item.id);
        link.href = item.source_url;
        link.target = "_blank";
        link.rel = "noopener";
        link.dir = "ltr";
        td.append(link);
        const v = el("td");
        v.append(el("bdi", "", `${item.magnitude ?? "—"} ${item.mag_type}`));
        row.append(td, v);
        tbody.append(row);
      });
      table.append(tbody);
      body.append(table);
      more.hidden = limit >= matches.length;
    }
    search.addEventListener("input", () => {
      limit = 10;
      update();
    });
    more.addEventListener("click", () => {
      limit += 10;
      update();
    });
    update();
    root.append(details);
  }
  function downloadBlob(bytes, name, type) {
    const u = URL.createObjectURL(new Blob([bytes], { type }));
    const a = el("a");
    a.href = u;
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 2000);
  }
  $("atlas-download").addEventListener("click", async () => {
    if (!trace) return;
    const selected = epoch,
      eventId = trace.event_id,
      file = localFile,
      params = query();
    const b = $("atlas-download");
    b.disabled = true;
    try {
      const response = file
        ? await fetch("/api/atlas-file?" + params + "&bundle=true", {
            method: "POST",
            headers: { "Content-Type": "application/geo+json" },
            body: file,
          })
        : await fetch(
            "/api/passport/bundle/" +
              encodeURIComponent(eventId) +
              "?" +
              params,
          );
      if (!response.ok)
        throw Error(
          ar() ? "تعذّر تصدير الدليل." : "Evidence export unavailable.",
        );
      const bytes = await response.arrayBuffer();
      if (selected !== epoch) return;
      downloadBlob(
        bytes,
        "rivraq-" + eventId + "-passport.zip",
        "application/zip",
      );
    } catch (error) {
      feedback(error.message, true);
    } finally {
      b.disabled = !trace;
    }
  });
  $("atlas-trace").addEventListener("click", () => {
    if (trace)
      downloadBlob(
        JSON.stringify(trace, null, 2),
        "rivraq-" + trace.event_id + "-atlas-trace.json",
        "application/json",
      );
  });
  $("atlas-case").addEventListener("change", () => {
    const [kind, ...id] = $("atlas-case").value.split(":");
    if (kind === "file") return;
    localFile = null;
    loadedKey = "";
    void window.RivraqProductHistory?.selectCase(
      id.join(":"),
      kind === "local",
    );
  });
  $("atlas-product").addEventListener("change", () => {
    const i = Number($("atlas-product").value);
    if (localFile) {
      context.chosenChain = i;
      context.selectedVersion = context.report.chains[i].versions.length - 1;
      void loadFile(localFile, query());
    } else window.RivraqProductHistory.selectChain(i);
  });
  $("atlas-claim").addEventListener("change", () => {
    claimId = $("atlas-claim").value;
    renderEvidence();
  });
  function syncMapConnection() {
    const active = ["online","connecting"].includes(window.RivraqAtlas?.getStage());
    host.dataset.mapStage=window.RivraqAtlas?.getStage() || "offline";
    $("atlas-connect").setAttribute("aria-pressed",String(active));
    $("atlas-connect").textContent=active?(ar()?"قطع الاتصال · خريطة دون إنترنت":"Disconnect · use offline map"):tr(labels.map_consent);
  }
  document.addEventListener("rivraq:map-state",syncMapConnection);
  $("atlas-connect").addEventListener("click", () =>
    window.RivraqAtlas.setView(["online","connecting"].includes(window.RivraqAtlas.getStage())?"offline":"streets"),
  );
  async function loadFile(file, params = new URLSearchParams()) {
    const active = ++epoch;
    setLoading();
    try {
      if (file.size > 5_000_000)
        throw Error(
          ar() ? "الحد الأقصى ٥ ميجابايت." : "Source file limit is 5 MB.",
        );
      const result = await json("/api/atlas-file?" + params, {
        method: "POST",
        headers: { "Content-Type": "application/geo+json" },
        body: file,
      });
      if (active !== epoch) return;
      localFile = file;
      context = {
        ...context,
        report: result.history,
        chosenChain: result.history.chains.findIndex(
          (c) =>
            c.source === result.trace.chain_identity.source &&
            c.type === result.trace.chain_identity.type &&
            c.code === result.trace.chain_identity.code,
        ),
        selectedVersion: result.trace.selected_index,
        selectedCaseKey: "file",
      };
      trace = result.trace;
      loading = false;
      render();
    } catch (error) {
      if (active !== epoch) return;
      trace = null;
      loading = false;
      localFile = null;
      loadedKey = "";
      text(
        "atlas-title",
        ar() ? "تعذّر فتح الملف المحلي." : "Local source file unavailable.",
      );
      text(
        "atlas-explanation",
        ar()
          ? "لا توجد نتيجة نشطة. اختر مصدرًا محفوظًا أو ملفًا صالحًا."
          : "No result is active. Choose an archived source or a valid file.",
      );
      feedback(error.message, true);
    }
  }
  $("atlas-source-file").addEventListener("change", (event) => {
    const file = event.target.files?.[0];
    if (file) void loadFile(file);
    event.target.value = "";
  });
  $("atlas-verify-file").addEventListener("change", async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    const status = $("atlas-verify-result");
    status.textContent = ar()
      ? "جارٍ فحص البايتات والتوقيع والاستنتاجات…"
      : "Checking bytes, signature and re-derived claims…";
    status.dataset.state = "checking";
    try {
      if (file.size > 10_000_000)
        throw Error(ar() ? "حد الحزمة ١٠ ميجابايت" : "ZIP limit 10 MB");
      const bytes = await file.arrayBuffer();
      let result;
      try {
        result = await json("/api/passport/verify", {
          method: "POST",
          headers: { "Content-Type": "application/zip" },
          body: bytes,
        });
      } catch {
        result = await json("/api/verify", {
          method: "POST",
          headers: { "Content-Type": "application/zip" },
          body: bytes,
        });
      }
      status.dataset.state = "pass";
      status.textContent = ar()
        ? "سلامة الحزمة والتوقيع المحلي صالحة؛ لم يُتحقق من توقيع USGS."
        : "Package integrity and local signature valid; no USGS signature was verified.";
      status.append(
        el(
          "p",
          "",
          result.signer_trusted_by_local_anchor
            ? ar()
              ? "مفتاح الموقّع يطابق المفتاح المحلي المثبّت."
              : "Signer key matches the locally pinned key."
            : ar()
              ? "مفتاح الموقّع غير مثبّت محليًا؛ هوية الموقّع غير موثوقة بصورة مستقلة."
              : "Signer key is not pinned locally; signer identity is not independently trusted.",
        ),
      );
      const details = el("details");
      details.append(
        el(
          "summary",
          "",
          ar() ? "نتيجة الفحص التقنية" : "Technical verification result",
        ),
        el("pre", "", JSON.stringify(result, null, 2)),
      );
      status.append(details);
    } catch (error) {
      status.dataset.state = "fail";
      status.textContent =
        (ar() ? "رُفض التحقق: " : "Verification rejected: ") + error.message;
    } finally {
      event.target.value = "";
    }
  });
  $("atlas-technical").addEventListener("toggle", () => {
    if (!$("atlas-technical").open) return;
    if (!document.querySelector("[data-legacy-css]")) {
      const link = el("link");
      link.rel = "stylesheet";
      link.href = "/static/legacy_workspace.css";
      link.dataset.legacyCss = "true";
      document.head.append(link);
    }
    window.RivraqAtlas?.resize?.();
  });
  document.addEventListener("rivraq:product-selection", refreshSelection);
  document.addEventListener("rivraq:product-error", (event) => {
    if (localFile) return;
    ++epoch;
    setLoading();
    loading = false;
    text("atlas-title", ar() ? "المصدر غير متاح." : "Source unavailable.");
    text(
      "atlas-source-state",
      ar() ? "تعذّر فتح المصدر" : "SOURCE COULD NOT BE OPENED",
    );
    text(
      "atlas-explanation",
      ar()
        ? "لم يُستخدم مصدر بديل. أعد محاولة فتح المصادر المحفوظة."
        : "No substitute source was used. Retry opening the retained sources.",
    );
    feedback(
      typeof event.detail === "string" ? event.detail : "Source unavailable",
      true,
    );
    const retry = el(
      "button",
      "",
      ar() ? "إعادة المحاولة" : "Retry source loading",
    );
    retry.type = "button";
    retry.addEventListener("click", () => window.RivraqProductHistory.reload());
    $("atlas-feedback").append(retry);
  });
  new MutationObserver(() => {
    localize();
  }).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["lang"],
  });
  window.addEventListener("resize", () => {
    renderLocalComparison();
    if (mapVisible()) window.RivraqAtlas?.begin?.();
    else window.RivraqAtlas?.pause?.();
    window.RivraqAtlas?.resize?.();
  });
  window.RivraqEvidenceAtlas = {
    routeChanged,
    mapVisible,
    focusRoute() {
      $("atlas-view-heading").focus({ preventScroll: true });
    },
    getContext: () => ({
      eventId: trace?.event_id,
      identity: trace?.chain_identity,
      selectedIndex: trace?.selected_index,
      sourceHash: trace?.source_sha256,
      loading,
      claimId,
    }),
    refreshSelection,
  };
  window.RivraqAtlas?.setView("offline");
  setLoading();
  localize();
  routeChanged();
  void refreshSelection();
})();
