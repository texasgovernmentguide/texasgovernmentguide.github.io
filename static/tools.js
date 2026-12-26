(() => {
  "use strict";
  const $ = id => document.getElementById(id), val = id => ($(id).value || "").trim();
  const long = d => d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" });
  const parse = s => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
  const key = d => d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
  const save = window.saveFile, CO = window.TPB_CO || {}, county = () => CO[window.county.get()];
  /* Holidays listed in Government Code 662.003(a) and (b) */
  const nth = (y, m, dow, n) => { const d = new Date(y, m, 1); d.setDate(1 + (dow - d.getDay() + 7) % 7 + (n - 1) * 7); return d; };
  const cache = {};
  const holidays = y => {
    if (cache[y]) return cache[y];
    const last = new Date(y, 5, 0); last.setDate(last.getDate() - (last.getDay() + 6) % 7);
    const thx = nth(y, 10, 4, 4), fri = new Date(y, 10, thx.getDate() + 1), h = {};
    [[new Date(y, 0, 1), "New Year's Day"], [nth(y, 0, 1, 3), "Martin Luther King, Jr., Day"], [new Date(y, 0, 19), "January 19 state holiday"], [nth(y, 1, 1, 3), "Presidents' Day"], [new Date(y, 2, 2), "Texas Independence Day"], [new Date(y, 3, 21), "San Jacinto Day"], [last, "Memorial Day"], [new Date(y, 5, 19), "Emancipation Day"], [new Date(y, 6, 4), "Independence Day"], [new Date(y, 7, 27), "Lyndon Baines Johnson Day"], [nth(y, 8, 1, 1), "Labor Day"], [new Date(y, 10, 11), "Veterans Day"], [thx, "Thanksgiving"], [fri, "Friday after Thanksgiving"], [new Date(y, 11, 24), "December 24"], [new Date(y, 11, 25), "Christmas"], [new Date(y, 11, 26), "December 26"]].forEach(([d, n]) => { h[key(d)] = h[key(d)] ? h[key(d)] : n; });
    return cache[y] = h;
  };
  const holiday = d => holidays(d.getFullYear())[key(d)], biz = d => d.getDay() % 6 !== 0 && !holiday(d);
  const addBiz = (d, n) => { const x = new Date(d), step = n < 0 ? -1 : 1, skipped = []; let left = Math.abs(n); while (left) { x.setDate(x.getDate() + step); if (biz(x)) left--; else if (x.getDay() % 6 && holiday(x)) skipped.push(holiday(x)); } x.skipped = skipped; return x; };
  const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
  window.TPB_DATES = { addBiz, biz, holiday };
  const table = (el, rows, foot) => {
    el.textContent = ""; const t = document.createElement("table"); for (const [a, b, c] of rows) { const r = t.insertRow(); r.insertCell().textContent = a; const td = r.insertCell(); const s = document.createElement("strong"); s.textContent = b; td.append(s); if (c) { td.append(document.createElement("br"), c); } } el.append(t); if (foot) { const p = document.createElement("p"); p.textContent = foot; el.append(p); } };
  if ($("dl-kind")) {
    const run = () => {
      const k = val("dl-kind"), out = $("dl-out"); $("dl-label").textContent = { records: "Date they received the request", estimate: "Date they sent the estimate", clarify: "Date they sent the clarification letter", meeting: "Date of the meeting", video: "Date they received the video request", claim: "Date of the damage or injury" }[k];
      if (!val("dl-date")) { out.textContent = ""; return; } const d = parse(val("dl-date"));
      const skip = x => x.skipped.length ? "Skips " + [...new Set(x.skipped)].join(", ") + "." : "";
      if (k === "records") { const a = addBiz(d, 10), b = addBiz(d, 15); table(out, [["10th business day", long(a), "They have to send the records, a notice with the date they will be ready, a notice that they have no records, or a copy of their request to the Attorney General. " + skip(a)], ["The day to follow up", long(addBiz(a, 1)), "If you have heard nothing, send the follow-up letter."], ["15th business day", long(b), "If they asked the Attorney General for a ruling, their reasons are due. They have to send you a copy."]], "They still have to send the records as soon as they can. This is an estimate. The dates could move if the agency has named extra days off. An agency can name up to ten each year. If a holiday lands on a weekend and the office closes that Friday or Monday, that day does not count."); }
      if (k === "video") { const a = addBiz(d, 20); table(out, [["20th business day", long(a), "This is the last day for the agency to ask the Attorney General if it can hold back body camera video. " + skip(a)], ["90 days", long(addDays(d, 90)), "Agencies must keep body camera video at least 90 days from the recording. Count from the event, not from your request."]]); }
      if (k === "estimate") { const a = addBiz(d, 10); table(out, [["Your answer is due", long(a), "Accept the cost, change your request or tell them you filed a complaint about the price. If you do not answer, they can treat your request as withdrawn. " + skip(a)]]); }
      if (k === "clarify") table(out, [["Answer before", long(addDays(d, 61)), "If you do not answer in writing by the 61st day, they can treat your request as withdrawn."]]);
      if (k === "meeting") { const a = addBiz(d, -4), b = addBiz(d, -3); table(out, [["Notice should be up by the end of", long(a), "That leaves three full business days before the meeting date. " + skip(b)]], "The Open Meetings Act does not define \"business day.\" This uses the definition in the Public Information Act. Emergency meetings need only one hour."); }
      if (k === "claim") { const x = new Date(d); x.setMonth(x.getMonth() + 6); if (x.getDate() !== d.getDate()) x.setDate(0); table(out, [["Written notice of claim due by", long(x), "A city charter or ordinance may set a shorter time. Send it as soon as you can."]]); }
    };
    ["dl-kind", "dl-date"].forEach(i => $(i).addEventListener("input", run)); run();
  }
  /* Records request builder */
  if ($("rr-out")) {
    const P = window.TPB_PRESETS;
    const make = () => {
      const agency = val("rr-agency") || "[name of agency]", known = { "city of kenedy": "Send to: citysecretary@kenedytx.gov, or City Secretary, 303 West Main Street, Kenedy, TX 78119. Call (830) 583-2230 to confirm the address.", "karnes county": "Send to: public.records@co.karnes.tx.us. Call the county to confirm the address." };
      $("rr-addr").textContent = known[agency.toLowerCase()] || "Look for the records address on the agency's website or in the Attorney General's contact list. Send your request there.";
      const on = [...document.querySelectorAll("[data-rr]")].filter(c => c.checked).map(c => c.dataset.rr), what = val("rr-what") || "[describe the records by name, subject, people and place]";
      const L = ["Subject: Public information request, Government Code Chapter 552", "", "To the Officer for Public Information, " + agency + ":", "", "Under the Texas Public Information Act, I request the following records:", "", what, "", "Date range: " + (val("rr-dates") || "[start date] to [end date]") + "."];
      L.push("", { email: "Please send electronic copies by email, in their native format where possible.", inspect: "I would like to look at these records in person. Please tell me when they will be ready.", sheet: "Please provide data in spreadsheet form (.xlsx or .csv) if it exists in a database or spreadsheet." }[val("rr-format")]);
      if (on.includes("device")) L.push("", "This request includes messages about official business on any device or account, public or personal. Please ask each named person to search private devices and accounts, as Section 552.233 allows.");
      if (on.includes("waive")) L.push("", "I ask that charges be waived under Section 552.267 because releasing these records primarily benefits the general public.");
      if (on.includes("cap")) L.push("", "If charges will be more than $40, please send the itemized estimate required by Section 552.2615 before doing the work, and tell me about any less costly way to view the records.");
      if (on.includes("rolling")) L.push("", "If some records are ready before others, please release them as they become available. If you believe part of a record is confidential, please release the rest now.");
      if (on.includes("keep")) L.push("", "Please save all of these records while my request is open, including any on personal devices. See Local Government Code Section 202.002.");
      L.push("", "The law requires you to produce these records promptly, which means as soon as possible and without delay. If you cannot do that within ten business days, please send me the written notice and date that Section 552.221(d) requires. If you have no records that match, please tell me in writing by the tenth business day, as Section 552.221(f) requires.", "", "Thank you,", val("rr-name") || "[your name]", val("rr-contact") || "[email or mailing address]");
      $("rr-out").value = L.join("\n");
    };
    const sug = () => { const c = county(), l = $("rr-list"); l.textContent = ""; if (c) [c.n + " County", ...(c.g || [])].forEach(n => { const o = document.createElement("option"); o.value = n; l.append(o); }); }; sug(); document.addEventListener("county", sug);
    P.forEach((p, i) => $("rr-preset").add(new Option(p[0], i)));
    $("rr-preset").addEventListener("change", () => { const p = P[+$("rr-preset").value]; if (p && p[1]) $("rr-what").value = p[1]; make(); });
    $("records-request").addEventListener("input", make); make();
    $("rr-copy").onclick = e => window.copyText($("rr-out").value, e.target, $("rr-out")); $("rr-save").onclick = () => save("public-information-request.txt", $("rr-out").value);
  }
  /* Letters: one page each */
  if ($("lt-data")) {
    const x = JSON.parse($("lt-data").textContent), low = t => "[" + t[0].toLowerCase() + t.slice(1) + "]", nice = d => d.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
    const fill = () => {
      const f = { name: val("lt-name") || "[your name]", contact: val("lt-contact") || "[your address, phone or email]", agency: val("lt-agency") || "[agency or person]", date: val("lt-date") ? nice(parse(val("lt-date"))) : "[date]", subject: val("lt-subject") || low(x.subject), facts: val("lt-facts") || low(x.facts), ask: val("lt-ask") || low(x.ask), today: nice(new Date()) };
      $("lt-out").value = ("{today}\n\n{agency}\n\n" + x.body + "\n\n{name}\n{contact}").replace(/\{(\w+)\}/g, (_, k) => f[k]);
    };
    $("letters").querySelector("form").addEventListener("input", fill); fill();
    $("lt-copy").onclick = e => window.copyText($("lt-out").value, e.target, $("lt-out")); $("lt-save").onclick = () => save(x.id + ".txt", $("lt-out").value);
  }
  const usd = (n, d = 0) => n.toLocaleString("en-US", { style: "currency", currency: "USD", minimumFractionDigits: d, maximumFractionDigits: d }), num = id => Math.max(0, +val(id) || 0);
  /* Tax estimate */
  if ($("tax-estimate")) {
    const run = () => {
      const v = num("tx-value"), rs = num("tx-school"), ro = num("tx-other"), home = $("tx-home").checked, old = $("tx-old").checked, full = $("tx-dv").checked; $("tx-old").disabled = !home; $("tx-dv").disabled = !home;
      const off = home ? 140000 + (old ? 60000 : 0) : 0, none = v * (rs + ro) / 100; let school = Math.max(0, v - off) * rs / 100, other = v * ro / 100; if (home && full) school = other = 0;
      table($("tx-out"), [["Estimated yearly bill", usd(school + other), "School share: " + usd(school) + ". Everyone else: " + usd(other) + "."], ["With no exemption", usd(none)], ["What the exemptions save", usd(none - school - other)]], "This is an estimate. Your tax bill has the exact amount.");
    };
    $("tax-estimate").addEventListener("input", run); run();
  }
  /* Rate comparison */
  if ($("rate-tool")) {
    const run = () => {
      const b1 = num("ra-v1") * num("ra-r1") / 100, b2 = num("ra-v2") * num("ra-r2") / 100, d = b2 - b1, n = num("ra-nnr"), r = num("ra-r2");
      const rows = [["Bill last year", usd(b1, 2)], ["Bill this year", usd(b2, 2)], ["Change", (d >= 0 ? "Up " : "Down ") + usd(Math.abs(d), 2), b1 ? Math.abs(d / b1 * 100).toFixed(1) + " percent" : ""]];
      rows.push(["Because of the rate", usd(num("ra-v1") * (r - num("ra-r1")) / 100, 2)], ["Because of your value", usd((num("ra-v2") - num("ra-v1")) * r / 100, 2)]);
      if (n) rows.push(["Compared with the no-new-revenue rate", r > n ? "Higher by " + (r - n).toFixed(4) : r < n ? "Lower by " + (n - r).toFixed(4) : "The same", r > n ? "This rate raises more from the same properties than last year." : "This rate does not raise more from the same properties than last year."]);
      table($("ra-out"), rows, "This covers one government. Add up each line on your bill to see the total.");
    };
    $("rate-tool").addEventListener("input", run); run();
  }
  /* Spending per resident */
  if ($("spend-tool")) {
    const run = () => {
      const a = [1, 2].map(i => ({ n: val("sp-n" + i) || ["First government", "Second government"][i - 1], s: num("sp-a" + i), p: num("sp-p" + i) })), out = $("sp-out"); if (a.some(x => !x.s || !x.p)) { out.textContent = "Fill in the amounts and the number of residents to see the result."; return; }
      const c = a.map(x => x.s / x.p), left = [...document.querySelectorAll(".sp-c")].filter(x => !x.checked).length;
      table(out, [...a.map((x, i) => [x.n, usd(c[i], 2) + " per resident", usd(x.s) + " for " + x.p.toLocaleString("en-US") + " people"]), ["Difference", usd(Math.abs(c[0] - c[1]), 2) + " per resident"]], left ? "Be careful. " + (left === 1 ? "One box is" : left + " boxes are") + " not checked, so these numbers may not be a fair match." : "You checked every box, so this is a fair starting point. Ask each office what explains the difference.");
    };
    $("spend-tool").addEventListener("input", run); run();
  }
  /* Fiscal year */
  if ($("fy-kind")) {
    const run = () => {
      if (!val("fy-date")) { $("fy-out").textContent = ""; return; } const d = parse(val("fy-date")), m = +$("fy-kind").value - 1, y = d.getMonth() >= m ? d.getFullYear() : d.getFullYear() - 1, s = new Date(y, m, 1), e = new Date(y + 1, m, 0);
      table($("fy-out"), [["Budget year", "Fiscal year " + e.getFullYear()], ["Runs from", long(s)], ["To", long(e)]], "Check the first page of the budget. Some governments use a different start date.");
    };
    ["fy-kind", "fy-date"].forEach(i => $(i).addEventListener("input", run)); run();
  }
  /* County office finder */
  if ($("cf-out")) {
    const run = () => {
      const out = $("cf-out"), c = county(); if (!c) { out.textContent = "Choose a county."; return; } const o = c.o[$("cf-kind").value]; out.textContent = "";
      const p = document.createElement("p"); if (!o) p.textContent = "We have not confirmed this office in " + c.n + " County. Call the county judge or county clerk and ask who handles it."; else { const s = document.createElement("strong"); s.textContent = o[0]; p.append(s); [o[4], o[1], o[2]].filter(Boolean).forEach(t => p.append(document.createElement("br"), t)); }
      out.append(p); if (o && o[3]) { const q = document.createElement("p"), a = document.createElement("a"); a.href = o[3]; a.textContent = "Official page"; q.append(a); out.append(q); }
      const l = document.createElement("p"), a = document.createElement("a"); a.href = document.querySelector("[data-county-name] a")?.href || "#"; a.textContent = "All offices in " + c.n + " County"; l.append(a); out.append(l);
    };
    $("cf-kind").addEventListener("input", run); document.addEventListener("county", run); run();
  }
  /* Exemption screener */
  if ($("exemption-screen")) {
    const run = () => {
      const c = k => $("ex-" + k).checked, r = [];
      if (c("own") && c("live")) r.push(["Residence homestead", "$140,000 off for school taxes and a 10 percent yearly cap. File Form 50-114. Late filing goes back two years.", "Tax Code 11.13, 11.431"]);
      if (c("live") && c("heir")) r.push(["Heir property homestead", "File with an affidavit, the prior owner's death certificate and a recent utility bill. You do not need a deed in your name.", "Tax Code 11.13(h), 11.41(c), 11.43"]);
      if (c("live") && c("mobile")) r.push(["Manufactured home homestead", "Bring the state statement of ownership or proof of purchase, even if you rent the lot.", "Tax Code 11.432"]);
      if (c("live") && c("old")) r.push(["65 or older", "You get another $60,000 off for school taxes and a limit on how high they can go. Ask about local freezes and about paying in four installments.", "Tax Code 11.13(c), 11.26, 31.031"]);
      if (c("live") && c("dis")) r.push(["Disability homestead", "You get the same $60,000 and limit. You cannot use both this and the over-65 exemption for the same tax.", "Tax Code 11.13(c), 11.26"]);
      if (c("va") && !c("va100")) r.push(["Disabled veteran", "$5,000 to $12,000 off one property, depending on your rating. Late filing goes back five years. Form 50-135.", "Tax Code 11.22, 11.439"]);
      if (c("live") && c("va100")) r.push(["100 percent disabled veteran", "No property tax on the home. Bring the VA award letter.", "Tax Code 11.131"]);
      if (c("live") && c("spouse")) r.push(["Surviving spouse", "A husband or wife who has not remarried may be able to keep or get an exemption. This covers spouses of disabled veterans, service members and first responders who died.", "Tax Code 11.131(c), 11.133, 11.134"]);
      if (c("ag")) r.push(["Agricultural or wildlife appraisal", "The land is taxed on what it can produce if it has been used for farming or ranching in five of the last seven years. Apply by April 30.", "Tax Code 23.51, 23.54"]);
      if (c("solar")) r.push(["Solar or wind device", "The value it adds is exempt. Form 50-123.", "Tax Code 11.27"]);
      if (c("biz")) r.push(["Business personal property", "The first $125,000 of business equipment and stock is not taxed. There are limits for related businesses.", "Tax Code 11.145"]);
      if (r.length) table($("ex-out"), r.map(x => [x[0], x[1], x[2]]), (() => { const o = county()?.o.appraisal; return "Take this list to " + (o ? "the " + o[0] + (o[1] ? ", " + o[1] : "") : "your county appraisal district") + ". Filing is free. There are other rules for each one, so ask before you file."; })()); else $("ex-out").textContent = "Check what applies to you.";
    };
    $("exemption-screen").addEventListener("input", run); document.addEventListener("county", run); run();
  }
  /* Comment timer */
  if ($("ct-clock")) {
    let left = 180, t = null, total = 180; const draw = () => { $("ct-clock").textContent = Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0"); $("ct-clock").classList.toggle("low", left <= 30); };
    const words = () => { const n = val("ct-text").split(/\s+/).filter(Boolean).length, s = Math.round(n / 135 * 60); $("ct-words").textContent = n ? n + " words, about " + Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0") + " at a normal speaking pace." + (s > total ? " Cut about " + Math.ceil((s - total) / 60 * 135) + " words." : "") : ""; };
    const stop = () => { clearInterval(t); t = null; $("ct-go").textContent = "Start"; };
    $("ct-go").onclick = () => { if (t) return stop(); if (left <= 0) left = total; $("ct-go").textContent = "Pause"; const end = Date.now() + left * 1000; t = setInterval(() => { left = Math.max(0, Math.round((end - Date.now()) / 1000)); draw(); if (!left) stop(); }, 200); };
    $("ct-reset").onclick = () => { stop(); left = total; draw(); }; $("ct-min").addEventListener("input", () => { total = Math.max(1, Math.min(10, +val("ct-min") || 3)) * 60; stop(); left = total; draw(); words(); }); $("ct-text").addEventListener("input", words); draw();
  }
  /* Evidence log. Lives in this tab only. */
  if ($("ev-body")) {
    const cols = ["Date of event", "What happened", "Source or document", "How you got it, and when", "How strong is it?", "Still need"], body = $("ev-body");
    const add = (v = []) => { const r = body.insertRow(); cols.forEach((c, i) => { const n = document.createElement("input"); n.type = i ? "text" : "date"; n.setAttribute("aria-label", c); n.value = v[i] || ""; r.insertCell().append(n); }); };
    add(); add(); add(); const rows = () => [...body.rows].map(r => [...r.querySelectorAll("input")].map(i => i.value));
    $("ev-add").onclick = () => add(); $("ev-clear").onclick = () => { if (confirm("Clear every row in this table?")) { body.textContent = ""; add(); add(); add(); } }; $("ev-sort").onclick = () => { const d = rows().sort((a, b) => (a[0] || "9") < (b[0] || "9") ? -1 : 1); body.textContent = ""; d.forEach(add); };
    // A leading apostrophe keeps spreadsheet programs from reading typed text as a formula.
    $("ev-save").onclick = () => save("evidence-log.csv", "\ufeff" + [cols, ...rows().filter(r => r.some(Boolean))].map(r => r.map(c => '"' + (/^[=+\-@]/.test(c) ? "'" : "") + c.replace(/"/g, '""') + '"').join(",")).join("\r\n"), "text/csv");
    addEventListener("beforeunload", e => { if (rows().some(r => r.some(Boolean))) e.preventDefault(); });
  }
})();
