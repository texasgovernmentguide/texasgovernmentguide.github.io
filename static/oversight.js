(() => {
  "use strict";
  const box = document.getElementById("ov-pick"), s = document.getElementById("ov-topic"); if (!box) return; box.hidden = false;
  const run = () => document.querySelectorAll("[data-topic]").forEach(e => { e.hidden = !!s.value && e.dataset.topic !== s.value; });
  s.addEventListener("change", run); run();
})();
