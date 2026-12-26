(() => {
  "use strict";
  const out = document.getElementById("lh-out"); if (!out) return;
  const show = () => {
    const c = (window.TPB_CO || {})[window.county.get()]; out.hidden = !c; document.querySelectorAll(".aid").forEach(s => s.classList.toggle("on", !!c && s.id === c.a)); if (!c) return;
    const s = document.getElementById(c.a); out.textContent = "";
    const b = document.createElement("strong"); b.textContent = s.querySelector("h3").textContent; out.append(b, " serves " + c.n + " County. Call " + s.querySelector("strong").textContent + ".");
  };
  document.addEventListener("county", show); show();
})();
