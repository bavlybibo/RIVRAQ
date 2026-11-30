"use strict";

/* Motion communicates workflow hierarchy; it does not encode magnitude, risk,
   accuracy or any other scientific variable. Respect reduced-motion settings. */
(function () {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches || !window.IntersectionObserver) return;
  const candidates = document.querySelectorAll(
    ".eyebrow-row, .source-picker, .loaded-source, .explore-grid, .science-ribbon, .data-lab, .plain-claim, .capture-timeline, .insight-grid, .verify-section, .research-accordions"
  );
  const observer = new IntersectionObserver((entries, instance) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-visible");
      instance.unobserve(entry.target);
    }
  }, {rootMargin:"0px 0px 45px 0px",threshold:0.06});
  for (const item of candidates) {item.classList.add("will-reveal");observer.observe(item);}
})();
