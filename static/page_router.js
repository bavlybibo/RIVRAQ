"use strict";

/* A lightweight, server-deep-linkable workspace: real routes, no reloads,
   and no extra source requests while moving between scientific pages. */
(() => {
  const pages = ["overview", "explore", "compare", "history", "passport", "lab", "verify", "research"];
  const descriptions = {
    overview: ["Overview", "The evidence, without the noise.", "Start with what the record can prove. Go deeper only where you need to."],
    explore: ["Geographic context", "Explore the actual source location.", "One location at a time, with the measurement method and mapping limitations visible."],
    compare: ["Scientific comparison", "Did the evidence really change?", "Raw-byte differences and scientific changes are different questions."],
    history: ["Observed version history", "Follow the source product timeline.", "Inspect genuine preserved ComCat product versions, not fabricated event snapshots."],
    passport: ["Claim-to-Evidence", "Every conclusion has a test.", "Inspect eight evidence gates, then export an independently verifiable passport."],
    lab: ["Source data lab", "Audit what the sample can support.", "An archived 86-row summary, with field coverage and quality limitations shown explicitly."],
    verify: ["Offline integrity", "Check the evidence yourself.", "Recompute what your saved proof contains, without a network connection."],
    research: ["Scientific method", "Trace every assumption.", "Source documentation, methods, limitations and research questions in one place."]
  };
  const arabic = {
    overview: ["الخلاصة", "الدليل من غير زحمة.", "ابدأ بالنتيجة اللي البيانات تثبتها، وادخل للتفاصيل وقت ما تحتاجها."],
    explore: ["الخريطة", "اكتشف الموقع من المصدر الحقيقي.", "الموقع وطريقة القياس وحدود دقة الخريطة قدامك."],
    compare: ["المقارنة", "هل الدليل اتغيّر فعلًا؟", "تغيّر الملف الأصلي مش معناه تلقائيًا تغيّر القياس العلمي."],
    history: ["سجل النسخ", "اتبع التغييرات في المصدر نفسه.", "نسخ منتجات ComCat المحفوظة فعلًا، من غير اختراع لقطات قديمة."],
    passport: ["جواز الدليل", "كل استنتاج لازم ينجح في اختباره.", "افحص شروط الادعاءات الثمانية، ونزّل ملف دليل قابل للتحقق."],
    lab: ["معمل البيانات", "اعرف العينة تقدر تقول إيه.", "ملخص ٨٦ سجلًا محفوظًا مع جودة الحقول وحدود الاستنتاج."],
    verify: ["التحقق", "اتأكد من الدليل بنفسك.", "راجع الملف المحفوظ حتى بدون اتصال بالإنترنت."],
    research: ["الأبحاث", "راجع كل فرضية ومصدر.", "المصادر والمنهج العلمي والقيود والأسئلة المفتوحة في مكان واحد."]
  };
  const $ = id => document.getElementById(id);
  const aliases = {"answer":"overview", "top":"overview", "product-history":"history", "passport-stage":"passport", "data-lab":"lab", "map-surface":"explore", "live-workflow":"explore", "claim-gates":"research"};
  const matchingPage = pathname => {
    const path = pathname.replace(/\/+$/, "") || "/";
    return path === "/" ? "overview" : pages.includes(path.slice(1)) ? path.slice(1) : null;
  };

  function moveHostedPanels() {
    /* Move the existing live DOM, don't clone it: IDs, listeners and state stay intact. */
    $("passport-host").appendChild($("passport-stage"));
    $("lab-host").appendChild($("data-lab"));
    $("passport-stage").hidden = false;
  }

  let current = "overview";
  function focusRouteHeading(anchor) {
    if(window.RivraqEvidenceAtlas){window.RivraqEvidenceAtlas.focusRoute();return;}
    const heading=(anchor?.matches?.("h1,h2,h3")?anchor:anchor?.querySelector?.("h1,h2,h3")) || $("route-title");
    if (!heading) return;
    heading.setAttribute("tabindex","-1");
    heading.focus({preventScroll:true});
  }
  function refresh() {
    const lang = window.RivraqHuman?.getLanguage() === "ar" ? "ar" : "en";
    const [where, heading, summary] = (lang === "ar" ? arabic : descriptions)[current];
    $("route-location").textContent = where;
    $("route-title").textContent = heading;
    $("route-description").textContent = summary;
    $("route-context").textContent = `${String(pages.indexOf(current) + 1).padStart(2, "0")} / 08`;
  }
  function render() {
    document.body.dataset.page = current;
    for (const section of document.querySelectorAll(".site-main > .page-scene")) {
      section.classList.toggle("is-active", section.dataset.pageSection === current);
    }
    for (const link of document.querySelectorAll("[data-page-link]")) {
      if (link.dataset.pageLink === current) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    refresh();
    if(window.RivraqEvidenceAtlas){window.RivraqEvidenceAtlas.routeChanged();return;}
    if (current === "research") window.RivraqEvidenceV2?.ensureCorpus?.();
    if (current === "overview" || current === "explore") {
      /* The 1.6 MB Natural Earth geometry has no purpose on other routes. */
      window.RivraqDashboard?.ensureLand?.();
    }
    if (current === "explore") {
      /* A map hidden on first render may have a zero-sized canvas. */
      requestAnimationFrame(() => {
        window.RivraqAtlas?.begin?.();
        window.RivraqAtlas?.resize?.();
        window.RivraqDashboard?.refreshFallback?.();
      });
    } else if (current === "overview") {
      window.RivraqAtlas?.pause?.();
      /* The 3D canvas may have been laid out at zero width on a deep link. */
      requestAnimationFrame(() => window.RivraqGlobe?.resize?.());
    } else {
      window.RivraqAtlas?.pause?.();
    }
  }
  function go(page, options = {}) {
    if (!pages.includes(page)) return false;
    const oldPage = current;
    current = page;
    const targetPath = page === "overview" ? "/" : "/" + page;
    if (options.history !== false && (location.pathname !== targetPath || location.hash)) {
      history.pushState({rivraqPage:page}, "", targetPath);
    }
    render();
    const anchor = options.anchor ? $(options.anchor) : null;
    const anchorVisible=anchor && !anchor.closest(".page-scene:not(.is-active)");
    if (options.focus !== false && (oldPage !== current || anchorVisible)) focusRouteHeading(anchorVisible?anchor:null);
    if (anchorVisible) {
      requestAnimationFrame(() => anchor.scrollIntoView?.({behavior:"auto", block:"start"}));
    } else if (oldPage !== current || options.forceTop) {
      window.scrollTo?.({top:0, behavior:"instant"});
    }
    return true;
  }
  function pageFromHash(hash) {
    const id = (hash || "").replace(/^#/, "");
    const node = $(id);
    return aliases[id] || node?.closest(".page-scene")?.dataset.pageSection || null;
  }

  document.addEventListener("click", event => {
    const link = event.target.closest?.("a[href]");
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || link.hasAttribute("download") || link.getAttribute("target")) return;
    const href = link.getAttribute("href") || "";
    if (href.startsWith("#")) {
      const page = pageFromHash(href);
      if (page) {event.preventDefault(); go(page,{anchor:href.slice(1)});}
      return;
    }
    const page = link.dataset.pageLink;
    if (page && pages.includes(page)) {event.preventDefault(); go(page);}
  });
  window.addEventListener("popstate", () => {
    const page = matchingPage(location.pathname) || "overview";
    go(page, {history:false, anchor:location.hash.slice(1), forceTop:true});
  });
  window.addEventListener("hashchange", () => {
    const page = pageFromHash(location.hash);
    if (page) go(page, {history:false, anchor:location.hash.slice(1)});
  });

  moveHostedPanels();
  current = matchingPage(location.pathname) || pageFromHash(location.hash) || "overview";
  render();
  window.RivraqPages = {go, refresh, getCurrent:() => current, pages:[...pages]};
})();
