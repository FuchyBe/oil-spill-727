// SPDX-License-Identifier: GPL-3.0-or-later
"use strict";
const $ = (s, r = document) => r.querySelector(s);
const S = { lang: "en", info: null, rows: [], land: [], region: "nw_europe", filter: "all", sel: null, mission: null, seed: 1, alert: null, sortie: 1, legs: 0, saved: [], view: "incident" };
const mq = () => `id=${encodeURIComponent(S.sel)}&seed=${S.seed}&alert=${encodeURIComponent(S.alert)}&sortie=${S.sortie}`;
const mb = () => ({ id: S.sel, seed: S.seed, alert: S.alert, sortie: S.sortie });
const T = (k) => (window.I18N[S.lang][k] ?? window.I18N.en[k] ?? k);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const US = () => S.info && S.info.settings.units === "us";
const qL = (v) => (US() ? `${n0(v * 0.264172)} US gal` : `${n0(v)} L`);
const qKg = (v) => (US() ? `${n0(v * 2.20462)} lb` : `${n0(v)} kg`);
const n0 = (v) => Number(v).toLocaleString(S.lang === "fr" ? "fr-FR" : "en-GB", { maximumFractionDigits: 0 });
const fill = (k, a) => T(k).replace(/\{(\d)\}/g, (_, d) => a[+d]);
const hm = (min) => `${Math.floor(min / 60)} h ${String(Math.round(min % 60)).padStart(2, "0")}`;
const z = (iso) => (iso ? `${iso.slice(8, 10)} ${iso.slice(11, 13)}${iso.slice(14, 16)}Z` : "–");

async function api(path, body) {
  const r = await fetch(path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : undefined);
  const d = await r.json();
  if (!r.ok || d.error) throw new Error(d.error || r.statusText);
  return d;
}
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => (t.hidden = true), 4000); }
const fail = (e) => toast(`${T("error")}: ${e.message}`);

/* ---------- texts, tabs ---------- */
function applyTexts() {
  document.documentElement.lang = S.lang;
  document.querySelectorAll("[data-i18n]").forEach((e) => (e.textContent = T(e.dataset.i18n)));
  renderRegions(); renderFilters(); renderList(); renderDetail();
  if (S.mission) { renderPlan(); renderBriefing(); window.renderFlight && window.renderFlight(true); }
}
function show(view) {
  if (view !== "incident" && !S.mission) return toast(T("choose_first"));
  S.view = view;
  document.querySelectorAll(".view").forEach((v) => (v.hidden = v.id !== `v-${view}`));
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.view === view));
  if (view === "incident") drawMap();
  if (view === "flight" || view === "debrief") window.pollFlight();
}

/* ---------- map (Mercator on a canvas) ---------- */
const VIEWS = { all: [-170, -55, 180, 72], nw_europe: [-13, 46, 14, 63], med_africa_mideast: [-20, -12, 62, 47], americas_asia: [-170, -45, 180, 68] };
const M = { cx: 0, cy: 0, k: 1 };
const my = (lat) => Math.log(Math.tan(Math.PI / 4 + (Math.max(-80, Math.min(80, lat)) * Math.PI) / 360)) * 180 / Math.PI;
function fit(region) {
  const c = $("#map"), [w, s, e, n] = VIEWS[region];
  M.k = Math.min(c.clientWidth / (e - w), c.clientHeight / (my(n) - my(s)));
  M.cx = (w + e) / 2; M.cy = (my(n) + my(s)) / 2;
}
const px = (lon, lat) => { const c = $("#map"); return [c.clientWidth / 2 + (lon - M.cx) * M.k, c.clientHeight / 2 - (my(lat) - M.cy) * M.k]; };
function visibleRows() {
  return S.rows.filter((r) => (S.region === "all" || r.region === S.region) && (
    S.filter === "all" || (S.filter === "short" && r.kind === "sortie" && r.sortie_min <= 120) ||
    (S.filter === "long" && r.kind === "sortie" && r.sortie_min > 120) || (S.filter === "deploy" && r.kind === "deployment") ||
    (S.filter === "urgent" && r.level === "urgent")));
}
function drawMap() {
  const c = $("#map"); if (!c.clientWidth) return;
  const dpr = window.devicePixelRatio || 1;
  if (c.width !== Math.round(c.clientWidth * dpr) || c.height !== Math.round(c.clientHeight * dpr)) { c.width = Math.round(c.clientWidth * dpr); c.height = Math.round(c.clientHeight * dpr); }
  const g = c.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.fillStyle = "#2B3944"; g.fillRect(0, 0, c.clientWidth, c.clientHeight);
  g.fillStyle = "#3B4955"; g.beginPath();
  for (const r of S.land) { for (let i = 0; i < r.length; i += 2) { const [x, y] = px(r[i], r[i + 1]); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.closePath(); }
  g.fill();
  const [bx, by] = px(0.6956, 51.5714), rows = visibleRows(), sel = rows.find((r) => r.id === S.sel);
  if (sel) { const [x, y] = px(sel.lon, sel.lat); g.strokeStyle = "#fff"; g.lineWidth = 2; g.setLineDash([6, 5]); g.beginPath(); g.moveTo(bx, by); g.lineTo(x, y); g.stroke(); g.setLineDash([]); }
  for (const r of rows) { const [x, y] = px(r.lon, r.lat), on = r.id === S.sel; g.beginPath(); g.arc(x, y, on ? 10 : 6, 0, 7); g.fillStyle = "#E1251B"; g.fill(); g.lineWidth = on ? 3 : 2; g.strokeStyle = "#fff"; g.stroke(); }
  g.save(); g.translate(bx, by); g.rotate(Math.PI / 4); g.fillStyle = "#fff"; g.strokeStyle = "#E1251B"; g.lineWidth = 3; g.fillRect(-6, -6, 12, 12); g.strokeRect(-6, -6, 12, 12); g.restore();
  g.fillStyle = "#fff"; g.font = "600 12px 'Segoe UI',sans-serif"; g.fillText("EGMC", bx + 11, by - 9);
}
function mapEvents() {
  const c = $("#map"); let drag = null, moved = false;
  c.addEventListener("mousedown", (e) => { drag = [e.clientX, e.clientY, M.cx, M.cy]; moved = false; });
  window.addEventListener("mousemove", (e) => { if (!drag) return; if (Math.abs(e.clientX - drag[0]) + Math.abs(e.clientY - drag[1]) > 4) moved = true; M.cx = drag[2] - (e.clientX - drag[0]) / M.k; M.cy = drag[3] + (e.clientY - drag[1]) / M.k; drawMap(); });
  window.addEventListener("mouseup", () => (drag = null));
  c.addEventListener("wheel", (e) => { e.preventDefault(); M.k = Math.max(2, Math.min(400, M.k * (e.deltaY < 0 ? 1.25 : 0.8))); drawMap(); }, { passive: false });
  c.addEventListener("click", (e) => {
    if (moved) return; const b = c.getBoundingClientRect(); let best = null;
    for (const r of visibleRows()) { const [x, y] = px(r.lon, r.lat), d = Math.hypot(x - (e.clientX - b.left), y - (e.clientY - b.top)); if (d < 14 && (!best || d < best[0])) best = [d, r]; }
    if (best) pick(best[1].id);
  });
  window.addEventListener("resize", () => { fit(S.region); drawMap(); });
}

/* ---------- incident list ---------- */
function renderRegions() {
  const counts = {}; S.rows.forEach((r) => (counts[r.region] = (counts[r.region] || 0) + 1));
  $("#regions").innerHTML = ["nw_europe", "med_africa_mideast", "americas_asia", "all"].map((k) =>
    `<button data-r="${k}" class="${S.region === k ? "on" : ""}">${esc(T("r_" + k))} · ${k === "all" ? S.rows.length : counts[k] || 0}</button>`).join("") +
    `<button data-r="random">${esc(T("random"))}</button>`;
}
function renderFilters() {
  $("#filters").innerHTML = ["all", "short", "long", "deploy", "urgent"].map((k) => `<button data-f="${k}" class="${S.filter === k ? "on" : ""}">${esc(T("f_" + k))}</button>`).join("");
}
const durText = (r) => (r.kind === "sortie" ? `${T("sortie")} ~${hm(r.sortie_min)}` : `${T("deployment")}, ${r.flights} ${T("flights")}`);
const tagText = (r) => `${T(r.level)}${r.level === "urgent" ? ` · ${r.window_h} h` : ""}`;
function renderList() {
  const rows = visibleRows();
  $("#list").innerHTML = rows.length ? rows.map((r) => `<button class="row ${r.id === S.sel ? "on" : ""}" data-id="${esc(r.id)}"><span><b>${esc(r.title)}</b><small>${n0(r.base_nm)} NM ${esc(T("from_base"))} · ${esc(durText(r))}</small></span><span class="tag ${r.level}">${esc(tagText(r))}</span></button>`).join("")
    : `<p class="dim" style="padding:12px">${esc(T("none"))}</p>`;
}
function renderDetail() {
  const r = S.rows.find((x) => x.id === S.sel), d = $("#detail"), m = S.mission;
  if (!r || !m || m.incident.id !== r.id) { d.innerHTML = `<p class="dim">${esc(T("choose_first"))}</p>`; return; }
  const i = m.incident;
  d.innerHTML = `<div class="head"><h3>${esc(i.title)}</h3><span class="tag ${i.level}">${esc(tagText(r))}</span></div>
    <p>${esc(i.situation)}</p>${i.adapted ? `<p class="dim"><i>${esc(T("adapted"))}</i></p>` : ""}
    <div class="kv"><span><span>${esc(T("oil"))} </span>${esc(i.oil)}</span><span><span>${esc(T("volume"))} </span>${n0(i.volume_t[0])}–${n0(i.volume_t[1])} t</span>
    <span><span>${esc(T("distance"))} </span>${n0(r.base_nm)} NM ${esc(T("from_base"))}</span><span><span>${esc(T("duration"))} </span>${esc(durText(r))}</span>
    <span><span>${esc(T("state"))} </span>${esc(i.coastal_state)}</span><span><span>${esc(T("airport"))} </span>${esc(i.airport.icao)} · ${n0(i.airport.runway_ft || 0)} ft</span></div>
    <div><span class="lbl">${esc(T("sens"))} </span>${esc(i.sensitivities)}</div>
    <div><span class="lbl">${esc(T("weather_season"))} </span>${esc(i.weather)}</div>
    <div class="actions"><button class="btn primary" id="go-plan">${esc(T("plan_btn"))}</button></div>`;
}
async function loadMission() {
  S.mission = await api(`/api/mission?${mq()}`);
  S.flight = null; S.wx = null; S.wpr = null;
  renderDetail(); renderPlan(); renderBriefing();
  if (window.checkWeather) window.checkWeather();
}
async function pick(id) {
  S.sel = id; S.seed = 1; S.sortie = 1; S.legs = 0; S.alert = new Date().toISOString().slice(0, 16) + "Z";
  renderList(); drawMap();
  try { await loadMission(); } catch (e) { fail(e); }
  const el = document.querySelector(`.row[data-id="${CSS.escape(id)}"]`); if (el) el.scrollIntoView({ block: "nearest" });
}

/* ---------- plan ---------- */
function workArea(m) {
  // Schematic, not to scale: the passes are 33 m apart over 4 NM, and the IP is 5 NM before the first pass.
  const W = 760, H = 420, cx = W / 2, cy = H / 2, n = m.spray.passes, len = 220, band = Math.max(12, Math.min(44, n * 3.2));
  const deg = m.heading - 90, hd = String(m.heading).padStart(3, "0");
  let s = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="${esc(T("spray_plan"))}"><g transform="rotate(${deg} ${cx} ${cy})">`;
  s += `<ellipse cx="${cx}" cy="${cy}" rx="${len * 0.7}" ry="84" fill="#14181B" opacity=".85"/><ellipse cx="${cx}" cy="${cy}" rx="${len * 0.52}" ry="50" fill="#000" opacity=".55"/>`;
  for (let i = 0; i < n; i++) { const y = cy - band / 2 + (band * (i + 0.5)) / n; s += `<line x1="${cx - len / 2}" y1="${y}" x2="${cx + len / 2}" y2="${y}" stroke="#fff" stroke-width="1.4"/>`; }
  const y0 = cy - band / 2 + band / (2 * n), ipx = cx - len / 2 - 62;
  s += `<path d="M${ipx},${y0} L${cx - len / 2},${y0}" stroke="#FF8A83" stroke-width="2" stroke-dasharray="6 5"/><circle cx="${ipx}" cy="${y0}" r="6" fill="#fff"/>`;
  s += `<path d="M${cx + len / 2 + 14},${cy} l34,0 m-10,-6 l10,6 l-10,6" stroke="#fff" stroke-width="2" fill="none"/></g>`;
  const r = (deg * Math.PI) / 180, lx = cx + (ipx - cx) * Math.cos(r) - (y0 - cy) * Math.sin(r), ly = cy + (ipx - cx) * Math.sin(r) + (y0 - cy) * Math.cos(r);
  s += `<text x="${Math.max(12, Math.min(W - 150, lx + 12))}" y="${Math.max(40, Math.min(H - 34, ly + 5))}" fill="#fff" font-size="13" font-weight="600">IP · 1,000 ft · 5 NM</text>`;
  const wa = ((m.weather.wind_dir - 90) * Math.PI) / 180, ax = W - 60, ay = H - 62, ux = Math.cos(wa), uy = Math.sin(wa);
  s += `<path d="M${ax + ux * 24},${ay + uy * 24} L${ax - ux * 24},${ay - uy * 24}" stroke="#C5CCD2" stroke-width="2"/><path d="M${ax - ux * 24},${ay - uy * 24} l${ux * 10 - uy * 6},${uy * 10 + ux * 6} M${ax - ux * 24},${ay - uy * 24} l${ux * 10 + uy * 6},${uy * 10 - ux * 6}" stroke="#C5CCD2" stroke-width="2" fill="none"/>`;
  s += `<text x="${W - 16}" y="${H - 14}" text-anchor="end" fill="#C5CCD2" font-size="12">${esc(T("wind"))} ${String(m.weather.wind_dir).padStart(3, "0")}° / ${m.weather.wind_kt} kt</text><text x="14" y="24" fill="#fff" font-size="13" font-weight="600">N ↑</text>`;
  s += `<text x="14" y="${H - 14}" fill="#C5CCD2" font-size="12">${n} × ${m.spray.pass_nm} NM · ${hd}° · ${Math.round(m.spray.swath_m)} m · ${esc(T("schematic"))}</text></svg>`;
  return s;
}
function profile() {
  const L = (x, k) => `<text x="${x}" y="212" text-anchor="middle">${esc(T(k))}</text>`;
  return `<svg viewBox="0 0 760 220" preserveAspectRatio="xMidYMid meet" role="img" aria-label="${esc(T("profile"))}" style="width:100%;height:auto;display:block">
  <g stroke="#E1E5E8"><path d="M44 20 H750 M44 70 H750 M44 120 H750 M44 170 H750"/></g>
  <g fill="#5B6670" font-size="11"><text x="2" y="24">FL090</text><text x="8" y="74">2,500</text><text x="8" y="124">1,000</text><text x="18" y="174">150</text></g>
  <path d="M44 182 L110 20 L225 20 L262 70 L292 120 L330 120 L350 170 L410 170 L420 152 L436 152 L446 170 L506 170 L516 152 L532 152 L542 170 L602 170 L622 100 L650 20 L715 20 L750 182" stroke="#1E2328" stroke-width="2.5" fill="none"/>
  <g stroke="#E1251B" stroke-width="5"><path d="M350 170 H410 M446 170 H506 M542 170 H602"/></g>
  <g fill="#5B6670" font-size="11">${L(62, "p_to")}${L(168, "p_transit")}${L(300, "p_ip")}${L(476, "p_runs")}${L(690, "p_back")}</g></svg>`;
}
const MARK = { ok: ["ok", "OK", "✓"], warn: ["warn", "CHECK", "▲"], fail: ["fail", "NOGO", "✕"] };
function checksHtml(m) { return `<div class="checks">${m.checks.map((c) => { const k = MARK[c.status]; return `<div class="chk"><b class="${k[0]}">${k[2]} ${esc(T(k[1]))}</b><span>${esc(S.lang === "fr" ? c.text_fr : c.text)}</span></div>`; }).join("")}</div>`; }
function wpTable(m) { return `<table><thead><tr><th>${esc(T("point"))}</th><th>${esc(T("name"))}</th><th>${esc(T("alt"))}</th><th>${esc(T("action"))}</th></tr></thead><tbody>${m.rows.map((r) => `<tr><td class="num">${esc(r.point)}</td><td>${esc(r.name)}</td><td class="${r.alt === "150 ft" ? "spray" : ""}">${esc(r.alt)}</td><td>${esc(r.action)}</td></tr>`).join("")}</tbody></table>`; }
function renderPlan() {
  const m = S.mission, sp = m.spray, o = m.oil, mode = m.spacing.mode;
  const tile = (k, v) => `<div class="tile"><div>${esc(T(k))}</div><div>${v}</div></div>`;
  $("#v-plan").innerHTML = `<div class="cols plan"><div class="col">
    <section class="card dark">${workArea(m)}<div class="maplegend"><b>—</b> ${esc(T("leg_pass"))}<br><span style="color:#FF8A83"><b>- -</b></span> ${esc(T("leg_run"))}<br>${esc(T("leg_oil"))}</div></section>
    ${window.deploymentHtml ? window.deploymentHtml(m) : ""}<section class="card"><h2>${esc(T("profile"))}</h2>${profile()}</section>
    <section class="card grow"><h2>${esc(T("waypoints"))}</h2>${wpTable(m)}</section></div>
  <div class="col"><section class="card red grow"><div class="head"><h1>${esc(T("spray_plan"))}</h1><span class="dim">${esc(m.incident.id)} · ${esc(m.callsign)}</span></div>
    <div class="tiles">${tile("on_water", `${n0(o.on_water_m3)} m³`)}${tile("thick", `${n0(o.thick_m3)} m³`)}${tile("dispersant", qL(sp.dispersant_need_l))}
    ${tile("sorties", sp.sorties_needed > 1 ? `<span class="stepper"><button data-camp="sortie" data-n="${m.sortie - 1}" ${m.sortie <= 1 ? "disabled" : ""} aria-label="${esc(T("prev_sortie"))}">‹</button> ${m.sortie} / ${sp.sorties_needed} <button data-camp="sortie" data-n="${m.sortie + 1}" ${m.sortie >= Math.min(sp.sorties_needed, 20) ? "disabled" : ""} aria-label="${esc(T("next_sortie"))}">›</button></span>` : "1 / 1")}${tile("passes", `${sp.passes} × ${sp.pass_nm} NM`)}${tile("load", qL(sp.load_l))}
    ${tile("area", `${n0(sp.area_ha)} ha`)}${tile("station", hm(sp.on_station_min))}${tile("block", hm(m.block_min))}</div>
    <div><span class="lbl">${esc(T("spacing"))} </span><span class="seg" id="spacing"><button data-s="realistic" class="${mode === "realistic" ? "on" : ""}">${esc(T("realistic"))}</button><button data-s="relaxed" class="${mode === "relaxed" ? "on" : ""}">${esc(T("relaxed"))}</button></span></div>
    <h2 style="margin-top:12px">${esc(T("checks"))}</h2>${checksHtml(m)}<div id="wx">${window.weatherHtml ? window.weatherHtml() : ""}</div></section>
    <section class="grid2"><button class="btn primary" data-x="simbrief">${esc(T("simbrief"))}</button><button class="btn" data-x="pln">${esc(T("pln"))}</button>
    <button class="btn" data-x="ins">${esc(T("ins"))}</button><button class="btn dark" data-go="briefing">${esc(T("to_brief"))}</button>
    <button class="btn" data-redraw="1">${esc(T("redraw"))}</button><button class="btn" data-camp="keep">${esc(T("keep"))}</button></section></div></div>`;
}

/* ---------- briefing ---------- */
function renderBriefing() {
  const m = S.mission, i = m.incident, t = m.times, sp = m.spray, wx = m.weather, o = m.oil, op = m.operating_base, A = S.info.aircraft, w = m.weights;
  const kv = (rows) => `<table><tbody>${rows.map(([a, b]) => `<tr><td class="dim" style="width:34%">${esc(a)}</td><td>${b}</td></tr>`).join("")}</tbody></table>`;
  const tl = [[T("alert"), z(t.alert)]];
  if (m.deployment) tl.push([T("deploy"), `${esc(m.deployment.stops.join(" – "))} · ${n0(m.deployment.total_nm)} NM · ~${m.deployment.block_h} h${m.deployment.crew_rest_h ? ` · ${esc(T("crew_rest"))} ${m.deployment.crew_rest_h} h` : ""}`]);
  tl.push([T("wheels"), `${z(t.wheels_up)} · ${esc(op.icao)} · FL0${A.transit_fl}, ${A.transit_kt} kt max (${m.transit_min} min)`], [T("onst"), `${z(t.on_station)} · IP ${n0(A.ip_ft)} ft`],
    [T("offst"), `${z(t.off_station)} · ${sp.on_station_min} min`], [T("landing"), `${z(t.landing)} · ${esc(op.icao)}`], [T("daylight"), `${esc(T("sunrise"))} ${z(t.sunrise)} · ${esc(T("sunset"))} ${z(t.sunset)}`]);
  tl.push([T("window"), m.continuous_release ? esc(T("continuous")) : `<b style="color:#9A1209">${esc(T("closes"))} ${z(t.window_close)} (${i.window_h} h)</b>`]);
  $("#v-briefing").innerHTML = `<div class="cols brief"><div class="col">
    <section class="title"><small>MISSION ${esc(m.id)} · ${esc(m.callsign)} · ${esc(A.name)}</small><h1>${esc(i.title)}</h1><small>${esc(T("sim_only"))}</small></section>
    <section class="card"><h2>${esc(T("s1"))}</h2><p>${esc(i.situation)} ${esc(fill("sit_t", [n0(o.on_water_m3), n0(o.thick_m3), o.thick_bonn, o.thick_km2, String(o.drift_dir).padStart(3, "0"), o.drift_kt]))}</p></section>
    <section class="card"><h2>${esc(T("s2"))}</h2><p>${esc(fill("mis_t", [qL(sp.load_l), sp.passes, n0(sp.area_ha), i.oil, qL(sp.dispersant_need_l), sp.sorties_needed]))}</p></section>
    <section class="card"><h2>${esc(T("s3"))}</h2>${kv(tl)}</section></div>
  <div class="col"><section class="card"><h2>${esc(T("s4"))}</h2>${kv([[T("runin"), `${String(m.heading).padStart(3, "0")}° ${esc(T("into_wind"))}`], [T("hs"), `${A.spray_ft} ft / ${A.spray_kt} kt`], [T("passes"), `${sp.passes} × ${sp.pass_nm} NM · ${Math.round(sp.swath_m)} m`],
      [T("spacing"), esc(T(m.spacing.mode))], [T("turns"), `${esc(T("spray_off"))}, ${A.turn_ft} ft`], [T("reposition"), `${A.reposition_ft} ft`], [T("dose"), `1:20 · ${sp.rate_l_ha} L/ha`], [T("abort"), "> 200 ft / < 140 kt"]])}</section>
    <section class="card"><h2>${esc(T("s5"))}</h2>${kv([[T("wind"), `${String(wx.wind_dir).padStart(3, "0")}° / ${wx.wind_kt} kt (Beaufort ${wx.beaufort})`], [T("sea"), wx.sea_state], [T("visibility"), `${wx.vis_km} km`], [T("ceiling"), `${n0(wx.ceiling_ft)} ft`], [T("sst"), `${wx.sea_temp_c} °C`]])}</section>
    <section class="card"><h2>${esc(T("s6"))}</h2><p>${esc(T("danger"))}</p><p style="margin-top:6px"><span class="lbl">${esc(T("policy"))} </span>${esc(i.policy)}</p></section>
    <section class="card"><h2>${esc(T("s7"))}</h2>${kv([[T("spotter"), `${esc(m.spotter.callsign)} · ${esc(m.spotter.type)}`], [T("freq"), `${esc(m.frequencies.work_area)} (notional)`], [T("vessels"), esc(T("vessels_t"))]])}</section></div>
  <div class="col"><section class="card red"><h2>${esc(T("s8"))}</h2><p><span class="lbl">${esc(T("sens"))} </span>${esc(i.sensitivities)}</p><p style="margin-top:6px">${esc(T("safety_t"))}</p></section>
    <section class="card"><h2>${esc(T("s9"))}</h2>${kv([[T("load"), `${qL(sp.load_l)} · ${qKg(w.dispersant_kg)}`], [T("fuel"), qKg(w.fuel_kg)], [T("tow"), `${qKg(w.tow_kg)} (max ${qKg(w.mtow_kg)})`], [T("runway"), `${esc(op.icao)} · ${n0(op.runway_ft)} ft (min ${n0(A.min_runway_ft)})`]])}
      <div style="margin-top:8px"><span class="lbl">${esc(T("units"))} </span><span class="seg"><button data-u="metric" class="${US() ? "" : "on"}">kg · L</button><button data-u="us" class="${US() ? "on" : ""}">lb · US gal</button></span></div></section>
    <section class="card"><h2>${esc(T("s10"))}</h2><p>${m.alternates.map((a) => `${esc(a.icao)} ${esc(a.name)} (${n0(a.runway_ft)} ft, ${a.nm} NM)`).join(" · ") || "–"}</p></section>
    <section class="card"><h2>${esc(T("checks"))}</h2>${checksHtml(m)}</section>
    <section class="card"><h2>${esc(T("send"))}</h2><div class="grid2"><button class="btn primary" data-x="pdf">${esc(T("pdf"))}</button><button class="btn" data-x="knee">${esc(T("knee"))}</button><button class="btn" data-x="folder" style="grid-column:1/-1">${esc(T("folder"))}</button></div></section></div></div>`;
}

/* ---------- events ---------- */
document.addEventListener("click", async (e) => {
  const b = e.target.closest("button"); if (!b) return;
  try {
    if (b.dataset.view) return show(b.dataset.view);
    if (b.dataset.go) return show(b.dataset.go);
    if (b.id === "go-plan") return show("plan");
    if (b.id === "lang") { S.lang = S.lang === "en" ? "fr" : "en"; await api("/api/settings", { lang: S.lang }); return applyTexts(); }
    if (b.dataset.link) return void (await api("/api/open", { link: b.dataset.link }));
    if (b.dataset.r) {
      if (b.dataset.r === "random") { const rows = visibleRows(); if (rows.length) await pick(rows[Math.floor(Math.random() * rows.length)].id); return; }
      S.region = b.dataset.r; fit(S.region); renderRegions(); renderList(); return drawMap();
    }
    if (b.dataset.f) { S.filter = b.dataset.f; renderFilters(); renderList(); return drawMap(); }
    if (b.dataset.id) return void (await pick(b.dataset.id));
    if (b.dataset.u) { S.info.settings = await api("/api/settings", { units: b.dataset.u }); await loadMission(); return void (window.renderFlight && S.flight && window.renderFlight(true)); }
    if (b.dataset.s) { await api("/api/settings", { spacing: b.dataset.s }); return void (await loadMission()); }
    if (b.dataset.camp) return void (await window.campaignAction(b.dataset.camp, b.dataset.n));
    if (b.dataset.redraw) { S.seed += 1; S.sortie = 1; S.legs = 0; return void (await loadMission()); }
    if (b.dataset.wx) return void (await window.weatherAction(b.dataset.wx));
    if (b.dataset.fl) return void (await window.flightAction(b.dataset.fl));
    if (b.dataset.x) { await api("/api/export", { ...mb(), open: b.dataset.x }); return toast(T("written")); }
  } catch (err) { fail(err); }
});
setInterval(() => { const d = new Date(); $("#clock").textContent = `${String(d.getUTCHours()).padStart(2, "0")}:${String(d.getUTCMinutes()).padStart(2, "0")}Z`; }, 1000);

(async function init() {
  try {
    S.info = await api("/api/info"); S.lang = S.info.settings.lang; $("#ver").textContent = `v${S.info.version}`;
    [S.rows, S.land] = await Promise.all([api("/api/incidents"), api("/api/land")]);
    mapEvents(); applyTexts(); show("incident"); fit(S.region); drawMap();
  } catch (e) { fail(e); }
})();
