(() => {
  "use strict";
  const box = document.getElementById("q"), out = document.getElementById("results"), all = document.getElementById("all-questions"), count = document.getElementById("count"), bar = document.getElementById("filters"), rest = count.textContent;
  const D = window.TPB_INDEX || [];
  const same = [["cop","police","officer"],["cops","police"],["trash","garbage"],["garbage","trash"],["tpia","records"],["foia","records"],["toma","meeting"],["pothole","road","street"],["street","road"],["shutoff","disconnect","shut"],["rent","tenant","landlord"],["evicted","eviction"],["vote","voting"],["fired","fire"],["ada","disability"],["wheelchair","disability"],["vet","veteran"],["hoa","association"],["septic","sewage"],["ems","ambulance"],["sped","special"],["cps","child"],["texts","text"],["bodycam","camera"],["weeds","grass"],["mow","grass"],["mowed","grass"],["corrupt","misconduct"],["corruption","misconduct"],["bribe","gifts"],["isd","school"],["dmv","title"],["plates","registration"],["foodstamps","snap"],["welfare","snap"],["light","electricity","power"],["electric","electricity","power"],["interpreter","language"],["translator","language"],["spanish","language"],["dump","dumped"],["gunk","drainage"],["fix","repair"],["fixed","repair"],["broken","damage"],["appraisal","value"],["assessment","value"],["complain","complaint"],["report","complaint"],["petition","signatures"],["hospital","medical"],["doctor","medical"]];
  const stop = new Set("a an and are as at be been by can cant could did do does doesnt dont for from get gets got have has how i if im in is it its keep keeps me my not of on or our should so some that the their them there they this to too up us was we what when where which who why will with wont would you your".split(" "));
  const words = s => (s || "").toLowerCase().replace(/[’']/g, "").replace(/[^a-z0-9.§ ]+/g, " ").split(/\s+/).filter(Boolean);
  const stem = a => a.length > 4 ? a.replace(/(ies|es|s|ing|ed)$/, "") : a;
  const vocab = new Set(); const J = a => " " + a.join(" ") + " ";
  D.forEach(d => { const q = words(d.q); d._q = J(q); d._p = J(words(d.p)); d._s = J(words(d.a)); d._b = J(words((d.b || "") + " " + (d.c || ""))); [...q, ...words(d.p), ...words(d.a), ...(d.t === "County" || d.t === "Place" ? [] : words(d.b || ""))].forEach(w => { if (w.length > 3) vocab.add(w); }); });
  // One or two typing mistakes are fine.
  const dist = (a, b, max) => { if (Math.abs(a.length - b.length) > max) return 9; let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const c = [i]; let m = i; for (let j = 1; j <= b.length; j++) { c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); m = Math.min(m, c[j]); } if (m > max) return 9; p = c; } return p[b.length]; };
  const known = w => { const s = stem(w); for (const v of vocab) if (v.startsWith(s)) return true; return false; };
  const near = w => { if (w.length < 4 || /\d/.test(w) || known(w)) return w; let best = w, bd = w.length > 6 ? 3 : 2; for (const v of vocab) { const d = dist(w, v, bd - 1); if (d < bd || (d === bd && d < 9 && v[0] === w[0] && best[0] !== w[0])) { bd = d; best = v; } } return best; };
  const weight = { "Next step": 1.12, Answer: 1, Letter: .95, Tool: .95, Office: .97, Program: .93, Guide: 1.05, Course: .8, Glossary: .85, County: 1, Place: .8, Document: .8, Page: .8 };
  let type = "";
  const run = () => {
    const raw = box.value.trim(), typed = words(raw).filter(w => !stop.has(w)); out.textContent = "";
    if (!typed.length) { all.hidden = false; bar.hidden = true; count.textContent = rest; return; } all.hidden = true;
    const ws = typed.map(near), fixed = ws.some((w, i) => w !== typed[i]);
    const alt = ws.map(w => [w, ...same.filter(g => g[0] === w || g[0] === stem(w) || (stem(w).length > 4 && g[0].startsWith(stem(w)))).flatMap(g => g.slice(1))]);
    // A rare word such as "pothole" says more than a common one such as "city".
    const rare = alt.map(as => { const ts = as.map(a => " " + stem(a)); const n = D.filter(d => ts.some(t => d._q.includes(t) || d._s.includes(t) || d._p.includes(t))).length; return Math.max(.25, Math.min(1, Math.log((D.length + 1) / (n + 1)) / 5)); });
    const sum = rare.reduce((a, b) => a + b, 0);
    const hits = D.map(d => { let total = 0, hit = 0;
      ws.forEach((w, i) => { const alts = alt[i]; let best = 0;
        for (const a of alts) { const t = " " + stem(a), f = a === w ? 1 : .8; best = Math.max(best, d._q.includes(t) ? 9 * f : 0, d._p.includes(t) ? 6 * f : 0, d._s.includes(t) ? 4 * f : 0, d._b.includes(t) ? 1.6 * f : 0); }
        if (best) hit += rare[i]; total += best * rare[i]; });
      return { d, s: total * (hit / sum) ** 2 * (weight[d.t] || 1) }; }).filter(x => x.s > 1).sort((a, b) => b.s - a.s);
    const n = {}; hits.forEach(h => { n[h.d.t] = (n[h.d.t] || 0) + 1; }); if (type && !n[type]) type = "";
    bar.textContent = ""; bar.hidden = !hits.length; const btn = (l, v, c) => { const b = document.createElement("button"); b.type = "button"; b.textContent = l + " (" + c + ")"; b.setAttribute("aria-pressed", type === v); b.onclick = () => { type = v; run(); }; bar.append(b); };
    btn("Everything", "", hits.length); Object.keys(weight).filter(k => n[k]).forEach(k => btn({ "Next step": "Next steps", Answer: "Answers", Letter: "Letters", Tool: "Tools", Office: "Complaint offices", Program: "Programs", Guide: "Guides", Course: "Courses", County: "Counties", Place: "Cities, schools and districts", Document: "Documents", Page: "Pages" }[k] || k, k, n[k]));
    const list = hits.filter(h => !type || h.d.t === type).slice(0, 40);
    count.textContent = list.length ? (fixed ? "Showing results for “" + ws.join(" ") + "”. " : "") + (hits.length > 40 && list.length === 40 ? "Here are the best 40." : list.length + (list.length === 1 ? " result" : " results")) : "";
    if (!list.length) { const p = document.createElement("p"); p.textContent = "Nothing matches that. Try one or two plain words, such as water, ticket, fence or appraisal. You can also use the problem finder."; out.append(p); return; }
    for (const { d } of list) { const h = document.createElement("article"); h.className = "hit"; const t = document.createElement("h2"), a = document.createElement("a"); a.href = d.u.startsWith("http") ? d.u : window.siteUrl(d.u); a.textContent = d.q; t.append(a); const p = document.createElement("p"); p.textContent = d.a; const w = document.createElement("p"); w.className = "where"; w.textContent = d.t + (d.p ? ", " + d.p : "") + (d.c ? ". " + d.c.split("; ").slice(0, 2).join("; ") : ""); h.append(t, p, w); out.append(h); }
  };
  const fromHash = () => { const m = /[#&]q=([^&]*)/.exec(location.hash); if (m) { box.value = decodeURIComponent(m[1]); run(); } };
  let timer; box.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(run, 140); }); addEventListener("hashchange", fromHash); fromHash();
})();
