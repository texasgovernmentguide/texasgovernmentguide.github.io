(() => {
  "use strict";
  const D = window.TPB_PROBLEMS, box = document.getElementById("engine"); if (!D || !box) return;
  const el = (t, x, c) => { const e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e; };
  const link = (u, t) => { const a = el("a", t); a.href = u.startsWith("http") ? u : window.siteUrl(u); return a; };
  let path = []; // each item: {step, pick}
  const start = { q: "What do you need help with?", o: D.problems.map(p => ({ l: p.l, to: p.to, id: p.id })) };
  const contact = r => {
    const c = (window.TPB_CO || {})[window.county.get()]; if (!r.office) return null;
    if (!c) return ["Choose your county above to see a local contact."];
    if (r.office === "city") { const dd = el("div"); if (c.c && c.c.length) { const u = el("ul"); c.c.forEach(x => u.append(el("li", x[0] + " city hall: " + (x[1] || "phone not confirmed")))); dd.append(u); } else dd.append(el("p", "We do not list city halls in " + c.n + " County yet. Look on your water bill or call the county clerk.")); return [dd]; }
    const o = c.o[r.office] || c.o.judge, dd = el("div"); if (!c.o[r.office]) dd.append(el("p", "We have not confirmed this office in " + c.n + " County. Start with the county judge's office."));
    dd.append(el("p", o[0] + ", " + c.n + " County")); if (o[4]) dd.append(el("p", o[4] + ", from January 1, 2027")); [o[1], o[2]].filter(Boolean).forEach(t => dd.append(el("p", t))); return [dd];
  };
  const draw = focus => {
    box.textContent = ""; box.hidden = false;
    if (path.length) { const t = el("ol", null, "trail"); path.forEach((p, i) => { const li = el("li"), b = el("button", "Change"); li.append(el("span", p.pick), b); b.type = "button"; b.setAttribute("aria-label", "Change: " + p.pick); b.onclick = () => { path = path.slice(0, i); draw(true); }; t.append(li); }); box.append(t); }
    const last = path.length ? path[path.length - 1].to : null, r = last && D.results[last], s = last ? D.steps[last] : start;
    const h = el("h2", r ? r.t + "." : s.q); h.tabIndex = -1; box.append(h);
    if (!r) { const u = el("ul", null, "opts"); s.o.forEach(o => { const li = el("li"), b = el("button", o.l); b.type = "button"; b.onclick = () => { path.push({ pick: o.l, to: o.to, id: o.id }); draw(true); }; li.append(b); u.append(li); }); box.append(u); }
    else {
      box.append(el("p", r.x)); const dl = el("dl", null, "result"), add = (t, v) => { if (!v || !v.length) return; dl.append(el("dt", t)); const d = el("dd"); (Array.isArray(v) ? v : [v]).forEach(x => d.append(x)); dl.append(d); };
      add("Do this first", r.first); add("Who handles it", r.who + " (" + r.level + ")"); add("Local contact", contact(r)); add("Your rights", r.rights);
      const u = el("ul"); r.bring.forEach(b => u.append(el("li", b))); add("What to have ready", [u]); add("Deadline", r.due); add("Something else to try", r.alt); add("If it does not work", r.up);
      const wl = el("ul"); (r.watch || []).forEach(k => { const a = D.watch[k], li = el("li"); li.append(link("/get-help/oversight/#" + k, a.n), ". Can it force a fix? " + a.y + "."); wl.append(li); }); if (r.watch) add("Who can step in", [wl]);
      const l = el("ul"); r.links.forEach(([t, v]) => { const li = el("li"); li.append(link(v, t)); l.append(li); }); if (r.letter) { const li = el("li"); li.append(link("/letters/" + r.letter + "/", "Letter: " + D.letters[r.letter])); l.append(li); } add("Read more and send a letter", [l]);
      const w = el("ul"); (r.law || []).forEach(([t, u, g]) => { const li = el("li"); li.append(link(u, t)); if (g) li.append(": " + g); w.append(li); }); add("The law", [w]);
      box.append(dl); const p = el("p", null, "row"); p.style.marginTop = "22px"; const mk = link("/tools/action-packet/#" + last, "Make my action packet"); mk.className = "btn"; const again = el("button", "Start over", "btn line"), pr = el("button", "Print this", "btn line"); again.type = pr.type = "button"; again.onclick = () => { path = []; draw(true); }; pr.onclick = () => print(); p.append(mk, again, pr); box.append(p);
    }
    history.replaceState(null, "", path.length && path[0].id ? "#" + path[0].id : location.pathname); if (focus) h.focus();
  };
  const h = location.hash.slice(1), p = D.problems.find(x => x.id === h); if (p) path = [{ pick: p.l, to: p.to, id: p.id }];
  draw(false); document.addEventListener("county", () => draw(false));
})();
