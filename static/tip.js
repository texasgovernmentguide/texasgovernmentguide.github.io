(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const form = $("tip-form");
  if (form) {
    const recipient = String(form.dataset.to || "");
    const active = /^[^\s@?&#]+@[^\s@?&#]+\.[^\s@?&#]+$/.test(recipient);
    const fields = $("tip-fields"), status = $("form-status"),
      identity = $("named-fields"), name = $("tip-name"), email = $("tip-email"),
      draft = $("tip-draft"), draftText = $("draft-text");
    const showStatus = (message, type = "") => { status.textContent = message; status.className = "status " + type; };
    const syncIdentity = () => {
      const named = form.querySelector('input[name="identity"]:checked')?.value === "named";
      identity.hidden = !named; name.disabled = !named; email.disabled = !named; name.required = named;
      if (!named) { name.value = ""; email.value = ""; }
    };
    form.querySelectorAll('input[name="identity"]').forEach(x => x.addEventListener("change", syncIdentity));
    syncIdentity();
    fields.disabled = !active;
    const subject = "Public interest concern";
    const prepare = () => {
      if (!active || !form.reportValidity()) return null;
      const data = new FormData(form);
      const get = (key) => String(data.get(key) || "").trim();
      const named = get("identity") === "named";
      const body = [
        "PUBLIC INTEREST CONCERN",
        "Government: " + get("agency"),
        "Type of concern: " + get("topic"),
        "When: " + (get("when") || "Not provided"),
        "How I know: " + get("basis"),
        "From: " + (named ? get("name") : "Name left out"),
        ...(named && get("email") ? ["Contact: " + get("email")] : []),
        "", "What happened:", get("summary"),
        "", "Records that might show it:", get("evidence") || "Not provided",
        "", "Please keep out of print:", get("risk") || "Not provided",
        "", "I believe this is true. Please check it before you use it."
      ].join("\r\n");
      draftText.value = body;
      draft.hidden = false;
      return body;
    };
    const openDraft = (body) => {
      const base = "mailto:" + recipient + "?subject=" + encodeURIComponent(subject);
      const url = base + "&body=" + encodeURIComponent(body);
      if (url.length > 1800) {
        showStatus("Your message is ready below. It is too long to open by itself, so copy it and paste it into an email. Nothing has been sent.");
        draftText.focus(); draftText.select();
        // Do not launch a partial message silently. The user can open an empty draft below.
        return;
      }
      showStatus("Your email app should open with the draft. Read it and press Send there. This website has not sent anything.");
      location.href = url;
    };
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      const body = prepare();
      if (body !== null) openDraft(body);
    });
    $("copy-tip").addEventListener("click", async () => {
      const body = prepare();
      if (body === null) return;
      try {
        await navigator.clipboard.writeText(body);
        showStatus("Copied. Open your email, address it to " + recipient + ", and paste the message. Nothing has been sent.");
      } catch {
        draftText.focus(); draftText.select();
        showStatus("Your message is ready below. Select and copy the text into your email app. Nothing has been sent.");
      }
    });
    $("copy-draft").addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(draftText.value); showStatus("Copied. Paste it into your email message. Nothing has been sent."); }
      catch { draftText.focus(); draftText.select(); showStatus("Select and copy the draft below. Nothing has been sent."); }
    });
  }
})();
