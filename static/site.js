(() => {
  "use strict";
  const B = document.body, root = B.dataset.root || "./", idx = B.dataset.index || "";
  // Turns a site address such as /rights/ into one that works from this page.
  window.siteUrl = u => { const m = /^([^#?]*)(.*)$/.exec(u); return root + m[1].replace(/^\//, "") + (idx && m[1].endsWith("/") ? idx : "") + m[2]; };
  // Search text goes after "#", which browsers never send to a server.
  document.querySelectorAll("form[data-search]").forEach(f => f.addEventListener("submit", e => {
    e.preventDefault(); const q = "q=" + encodeURIComponent(f.querySelector("input").value.trim());
    if (B.dataset.page === "search") location.hash = q; else location.href = window.siteUrl("/search/") + "#" + q;
  }));
  const say = (el, text) => { const old = el.textContent; el.textContent = text; setTimeout(() => { el.textContent = old; }, 1800); };
  window.copyText = async (text, button, field) => {
    try { await navigator.clipboard.writeText(text); if (button) say(button, "Copied"); return true; }
    catch { if (field) { field.focus(); field.select(); } if (button) say(button, "Press Ctrl+C"); return false; }
  };
  window.saveFile = (name, text, type) => { const u = URL.createObjectURL(new Blob([text], { type: (type || "text/plain") + ";charset=utf-8" })), a = document.createElement("a"); a.href = u; a.download = name; a.click(); setTimeout(() => URL.revokeObjectURL(u), 1000); };
  /* County choice. Kept only in this browser. */
  const KEY = "tpb-county", mem = { v: "" };
  const get = () => { try { return localStorage.getItem(KEY) || mem.v; } catch { return mem.v; } };
  const set = v => { mem.v = v; try { v ? localStorage.setItem(KEY, v) : localStorage.removeItem(KEY); } catch { /* private window */ } paint(); document.dispatchEvent(new CustomEvent("county", { detail: v })); };
  window.county = { get, set };
  const picks = [...document.querySelectorAll("[data-county-select]")];
  const paint = () => {
    const v = get(); picks.forEach(s => { s.value = v; });
    document.querySelectorAll("[data-local]").forEach(e => { e.hidden = !!v && v !== e.dataset.local; });
    const bar = document.querySelector("[data-county-tools]");
    if (bar) { bar.hidden = !v; if (v) { const s = bar.querySelector("[data-county-name]"), n = v.split("-").map(w => w[0].toUpperCase() + w.slice(1)).join(" "); s.textContent = ""; const a = document.createElement("a"); a.href = window.siteUrl(window.TPB_LITE && !window.TPB_LITE.includes(v) ? "/texas/all-counties/#" + v : "/texas/" + v + "/"); a.textContent = n + " County page"; s.append(a); } }
  };
  picks.forEach(s => s.addEventListener("change", () => { set(s.value); if (s.value && ["mc", "hc", "tc"].includes(s.id)) location.href = document.querySelector("[data-county-name] a").href; }));
  paint();
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-copy]"); if (b) { window.copyText(b.previousElementSibling.textContent, b); return; }
    if (e.target.closest("[data-print]")) { e.preventDefault(); window.print(); return; }
    if (e.target.closest("[data-county-clear]")) { set(""); const c = document.getElementById("cleared"); if (c) c.textContent = "Cleared."; return; }
    const s = e.target.closest(".share a"); if (s) { e.preventDefault(); history.replaceState(null, "", s.getAttribute("href")); window.copyText(location.href, s); }
  });
  const menu = document.querySelector(".menu"), nav = document.getElementById("mainnav");
  if (menu) menu.onclick = () => { const o = nav.classList.toggle("open"); menu.setAttribute("aria-expanded", o); };
  const toc = document.querySelector("details.toc"); if (toc && matchMedia("(max-width:1080px)").matches) toc.open = false;
  // Dates already past drop off the front page.
  const today = new Date(); today.setHours(0, 0, 0, 0); let shown = 0;
  document.querySelectorAll("[data-until]").forEach(r => { const past = new Date(r.dataset.until + "T23:59:59") < today; r.hidden = past || shown >= 4; if (!r.hidden) shown++; });
})();
