(() => {
  "use strict";
  const $ = i => document.getElementById(i), D = window.TPB_PROBLEMS, L = window.TPB_LETTERS, out = $("pk"); if (!out || !D) return;
  const el = (t, x, c) => { const e = document.createElement(t); if (x != null) e.textContent = x; if (c) e.className = c; return e; };
  const link = (u, t) => { const a = el("a", t); a.href = u.startsWith("http") ? u : new URL(window.siteUrl(u), location.href).href; return a; };
  const v = i => $(i).value.trim(), nice = s => { const [y, m, d] = s.split("-"); return new Date(+y, m - 1, +d).toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }); }, low = t => "[" + t[0].toLowerCase() + t.slice(1) + "]";
  const list = (a, c) => { const u = el("ul", null, c); a.filter(Boolean).forEach(x => { const li = el("li"); li.append(x); u.append(li); }); return u; };
  const grid = (heads, n) => { const t = el("table", null, "pkgrid"), r = el("tr"); heads.forEach(h => { const th = el("th", h); th.scope = "col"; r.append(th); }); t.append(r); for (let i = 0; i < n; i++) { const q = el("tr"); heads.forEach(() => q.append(el("td", "\u00a0"))); t.append(q); } return t; };
  const local = r => {
    const c = (window.TPB_CO || {})[window.county.get()]; if (!c || !r.office) return [];
    if (r.office === "city") return (c.c || []).map(x => x[0] + " city hall: " + (x[1] || "phone not confirmed"));
    const o = c.o[r.office]; return o ? [[o[0] + ", " + c.n + " County", o[1], o[2]].filter(Boolean).join(". ")] : [];
  };
  const letter = id => {
    const x = L[id]; if (!x) return "";
    const f = { name: v("pk-name") || "[your name]", contact: v("pk-contact") || "[your address, phone or email]", agency: v("pk-agency") || "[agency or person]", date: v("pk-date") ? nice(v("pk-date")) : "[date]", subject: low(x.subject), facts: v("pk-facts") || low(x.facts), ask: v("pk-ask") || low(x.ask), today: new Date().toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }) };
    return ("{today}\n\n{agency}\n\n" + x.body + "\n\n{name}\n{contact}").replace(/\{(\w+)\}/g, (_, k) => f[k]);
  };
  const draw = () => {
    const id = $("pk-r").value, r = D.results[id]; $("pk-btns").hidden = !r; out.textContent = ""; if (!r) { out.append(el("p", "Your packet will show up here.")); return; }
    const sec = (t, ...k) => { const s = el("section"); s.append(el("h3", t), ...k); out.append(s); };
    out.append(el("h2", r.t + ".")); out.append(el("p", ["Made " + new Date().toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" }), v("pk-name") && "for " + v("pk-name")].filter(Boolean).join(" ")));
    sec("My problem", el("p", v("pk-facts") || "What happened: ______________________________"), el("p", "What I want: " + (v("pk-ask") || "______________________________")), el("p", "Office: " + (v("pk-agency") || "______________________________") + (v("pk-date") ? ". Date it happened: " + nice(v("pk-date")) : "")));
    sec("Deadline", el("p", r.due), el("p", "My next date: " + (v("pk-due") ? nice(v("pk-due")) : "______________________________")));
    const reqs = el("ul"); r.bring.forEach(b => reqs.append(el("li", b))); const got = el("li", "Get these together:"); got.append(reqs);
    const steps = list([r.first], "box"); steps.append(got); [r.letter && "Fill in the letter below, read it over and send it. Keep a copy.", "Write down the name of each person you talk to and the date.", "If you hear nothing by your date, write again and ask for the person in charge.", "If that does not work: " + r.up].filter(Boolean).forEach(t => steps.append(el("li", t)));
    sec("My steps", steps); if (r.alt) sec("Something else to try", el("p", r.alt));
    const who = [el("p", r.who + " (" + r.level + ")")], lc = local(r); if (lc.length) who.push(list(lc)); sec("Who handles it", ...who);
    sec("My rights", el("p", r.rights)); if ((r.law || []).length) sec("The law", list(r.law.map(([t, u, g]) => { const s = el("span"); s.append(link(u, t)); if (g) s.append(": " + g); return s; })));
    if (r.letter) sec("Letter: " + D.letters[r.letter], el("p", L[r.letter].tip, "tag2"), el("div", letter(r.letter), "pkletter"));
    const w = (r.watch || []).map(k => [k, D.watch[k]]);
    if (w.length) sec("Who can step in", ...w.flatMap(([k, a]) => { const h = el("h4"); h.append(link("/get-help/oversight/#" + k, a.n)); return [h, el("p", "Can it force a fix? " + a.y + ". " + a.h), el("p", "What it cannot do: " + a.c.join(" ")), el("p", "How to file: " + a.f + " " + a.t)]; }));
    sec("Contact log", grid(["Date", "Who I talked to", "What they said", "Next step"], 7)); sec("My proof", grid(["Item", "Date", "What it shows", "Where I keep it"], 7));
    out.append(el("p", "Made with The People\u2019s Business, texasgovernmentguide.github.io. We are not attorneys, and this is not a substitute for the advice of an attorney. Check each deadline before you count on it.", "tag2"));
  };
  const h = location.hash.slice(1); if (D.results[h]) $("pk-r").value = h;
  $("packet").addEventListener("input", draw); document.addEventListener("county", draw); draw();
  $("pk-print").onclick = () => print();
  $("pk-word").onclick = () => window.saveFile("action-packet.doc", "<html><head><meta charset='utf-8'><title>Action packet</title><style>body{font-family:Arial;font-size:11pt}table{border-collapse:collapse;width:100%}td,th{border:1px solid #777;padding:5pt;text-align:left}.pkletter{white-space:pre-wrap}</style></head><body>" + out.innerHTML.replace(/(<div class="pkletter">)([\s\S]*?)(<\/div>)/, (_, a, b, c) => a + b.replace(/\n/g, "<br>") + c) + "</body></html>", "application/msword");
})();
