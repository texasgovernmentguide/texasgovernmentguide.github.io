(() => {
  "use strict";
  const $ = i => document.getElementById(i), root = $("benefits"); if (!root) return;
  ["bf-hint", "bf-q", "bf-btns"].forEach(i => { $(i).hidden = false; });
  const boxes = [...root.querySelectorAll("input[type=checkbox]")], cards = [...root.querySelectorAll(".ben")];
  const run = () => {
    const on = new Set(boxes.filter(b => b.checked).map(b => b.value)); let n = 0;
    cards.forEach(c => { const ok = c.dataset.show === "*" || c.dataset.show.split(",").some(g => g.split("&").every(k => on.has(k))); c.hidden = !ok; if (ok) n++; });
    root.querySelectorAll(".bgroup").forEach(g => { g.hidden = ![...g.querySelectorAll(".ben")].some(c => !c.hidden); });
    $("bf-count").textContent = on.size ? n + " things to ask about" : "These two are for everyone. Check a box to see more.";
  };
  root.addEventListener("change", run); $("bf-clear").onclick = () => { boxes.forEach(b => { b.checked = false; }); run(); boxes[0].focus(); }; run();
})();
