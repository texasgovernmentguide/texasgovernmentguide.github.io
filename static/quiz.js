(() => {
  "use strict";
  const qs = [...document.querySelectorAll(".quiz li.q")], out = document.getElementById("quiz-score"), first = new Map();
  qs.forEach((q, i) => { q.querySelector("details").hidden = true; const say = q.querySelector(".say"); say.setAttribute("role", "status");
    q.addEventListener("change", e => { const ok = e.target.value === "1"; if (!first.has(i)) first.set(i, ok); say.hidden = false; say.classList.toggle("no", !ok); say.textContent = (ok ? "That is right. " : "Not quite. ") + say.dataset.why; if (first.size === qs.length) out.textContent = "You got " + [...first.values()].filter(Boolean).length + " of " + qs.length + " right on the first try."; }); });
})();
