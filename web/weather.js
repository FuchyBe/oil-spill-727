// SPDX-License-Identifier: GPL-3.0-or-later
// Mission plan: the real weather near the work area (public METARs) against the limits, and the scenario weather for MSFS.
"use strict";
(function () {
  const qs = () => `id=${encodeURIComponent(S.sel)}&seed=${S.seed}&alert=${encodeURIComponent(S.alert)}`;
  const d3 = (v) => String(v).padStart(3, "0");
  function line(s) {
    const bad = (k, txt) => (s.bad.includes(k) ? `<b class="wxbad">▲ ${txt}</b>` : txt);
    const wind = s.wind_dir == null ? `${s.wind_kt} kt` : `${d3(s.wind_dir)}° / ${s.wind_kt} kt`;
    return `<div class="wxrow"><b>${esc(s.icao)}</b><span>${s.nm} NM · ${esc(fill("wx_ago", [s.age_min]))}</span><span>${bad("wind", esc(wind))}${s.gust_kt ? ` (${esc(T("wx_gust"))} ${s.gust_kt})` : ""} · ${bad("vis", `${s.vis_more ? "10+" : s.vis_km} km`)} · ${s.ceiling_ft == null ? esc(T("wx_no_ceiling")) : bad("ceiling", `${esc(T("wx_ceiling"))} ${n0(s.ceiling_ft)} ft`)}</span></div>`;
  }
  window.weatherHtml = function () {
    const w = S.wx, on = S.info.settings.real_weather;
    let body = `<p class="dim">${esc(T("wx_checking"))}</p>`;
    if (!on) body = `<p class="dim">${esc(T("wx_off"))}</p>`;
    else if (w && w.status === "none") body = `<p>${esc(fill("wx_none", [w.radius_nm]))}</p>`;
    else if (w && w.status === "error") body = `<p><b class="wxbad">▲</b> ${esc(T("wx_error"))}</p>`;
    else if (w && w.status === "ok") {
      const k = w.verdict === "go" ? ["ok", "✓", "wx_go"] : ["warn", "▲", "wx_nogo"];
      body = `<p><b class="chkmark ${k[0]}">${k[1]}</b> ${esc(fill(k[2], [w.stations[0].icao]))}</p>${w.stations.map(line).join("")}<p class="dim">${esc(fill("wx_limits", [w.limits.wind_max_kt, w.limits.vis_min_km, n0(w.limits.ceiling_min_ft)]))}</p>`;
    }
    const done = S.wpr ? `<p class="wxdone">${esc(fill(S.wpr.in_msfs ? "wpr_msfs" : "wpr_file", [S.wpr.name]))}</p>` : "";
    return `<h2 style="margin-top:12px">${esc(T("wx_title"))}</h2>${body}${done}
      <div class="wxact"><button class="btn small ${w && w.verdict === "nogo" ? "primary" : ""}" data-wx="wpr">${esc(T("wpr_btn"))}</button>${on ? `<button class="btn small" data-wx="again">${esc(T("wx_again"))}</button>` : ""}
      <label><input type="checkbox" id="wx-allow" ${on ? "checked" : ""}> ${esc(T("wx_allow"))}</label></div>`;
  };
  const redraw = () => { const el = $("#wx"); if (el) el.innerHTML = window.weatherHtml(); };
  window.checkWeather = async function () {
    if (!S.mission || !S.info.settings.real_weather) return redraw();
    const sel = S.sel;
    try { const w = await api(`/api/weather?${qs()}`); if (sel === S.sel) S.wx = w; } catch (e) { S.wx = { status: "error" }; }
    redraw();
  };
  window.weatherAction = async function (what) {
    if (what === "wpr") { S.wpr = await api("/api/wpr", { id: S.sel, seed: S.seed, alert: S.alert }); return redraw(); }
    S.wx = null; redraw(); return window.checkWeather();
  };
  document.addEventListener("change", async (e) => {
    if (e.target.id !== "wx-allow") return;
    try { S.info.settings = await api("/api/settings", { real_weather: e.target.checked }); S.wx = null; redraw(); await window.checkWeather(); } catch (err) { toast(`${T("error")}: ${err.message}`); }
  });
})();
