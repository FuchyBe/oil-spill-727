// SPDX-License-Identifier: GPL-3.0-or-later
// Updates: the app asks GitHub at start-up (Help menu to switch it off); installing waits for two clicks here.
"use strict";
(function () {
  const btn = $("#upd");
  let st = { status: "idle" }, armed = 0, shownError = "";
  function render() {
    const lab = st.available ? st.available.label : "";
    const txt = st.status === "available" ? fill(armed ? "upd_confirm" : "upd_available", [lab])
      : st.status === "downloading" ? fill("upd_downloading", [st.progress]) : ["installing", "restarting"].includes(st.status) ? T("upd_installing") : "";
    btn.hidden = !txt; btn.textContent = txt; btn.disabled = st.status !== "available";
    btn.title = st.available ? st.available.notes : "";
    if (st.status === "error" && shownError !== st.msg && st.busyBefore) toast(fill("upd_failed", [st.msg]));
    if (st.status === "error") shownError = st.msg; else shownError = "";
  }
  let timer = 0;
  async function poll() {
    clearTimeout(timer);
    try { const was = st.status; st = await api("/api/update"); st.busyBefore = ["downloading", "installing"].includes(was); render(); } catch (e) { /* app closing */ }
    timer = setTimeout(poll, ["checking", "downloading", "installing", "restarting"].includes(st.status) ? 700 : 15000);
  }
  window.checkUpdate = async function (manual) {
    try {
      st = await api("/api/update/check", {}); render();
      if (manual && st.status === "uptodate") toast(fill("upd_latest", [st.msg]));
      if (manual && st.status === "error") toast(st.msg === "offline" ? T("upd_offline") : fill("upd_failed", [st.msg]));
    } catch (e) { toast(`${T("error")}: ${e.message}`); }
  };
  btn.addEventListener("click", async () => {
    if (!armed) { armed = 1; render(); return void setTimeout(() => { armed = 0; render(); }, 5000); }
    armed = 0;
    try { await api("/api/update/install", {}); st.status = "downloading"; st.progress = 0; render(); timer = setTimeout(poll, 400); } catch (e) { toast(`${T("error")}: ${e.message}`); }
  });
  document.addEventListener("click", (e) => { if (e.target.id === "lang") setTimeout(render, 50); });
  timer = setTimeout(poll, 2500);
})();
