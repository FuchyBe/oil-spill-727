// SPDX-License-Identifier: GPL-3.0-or-later
// In flight and Debrief screens. The flight comes from the tablet app in MSFS, through this app's local server.
"use strict";
(function () {
  const L = (o) => (S.lang === "fr" ? o.text_fr : o.text);
  const pct = (v) => `${Math.round(v * 100)} %`;
  const hmin = (v) => (v == null ? "–" : `${Math.floor(v / 60)}:${String(Math.round(v % 60)).padStart(2, "0")}`);
  const qs = () => `${mq()}`;
  let armed = 0;

  /** The passes as flown. Along the passes to scale, across them stretched: they are one wingspan apart. */
  function strip(d, live) {
    const g = d.geometry, W = 900, H = 500, lo = Math.min(...g.cross), hi = Math.max(...g.cross), pad = Math.max(60, (hi - lo) * 0.25);
    const x0 = -6, x1 = g.len_nm + 1.5, y0 = lo - pad, y1 = hi + pad;
    const X = (a) => 20 + ((Math.max(x0, Math.min(x1, a)) - x0) / (x1 - x0)) * (W - 40), Y = (c) => 26 + ((Math.max(y0, Math.min(y1, c)) - y0) / (y1 - y0)) * (H - 70);
    let s = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="${esc(T("passes_t"))}">`;
    s += `<rect x="${X(0)}" y="${Y(lo) - 14}" width="${X(g.len_nm) - X(0)}" height="${Y(hi) - Y(lo) + 28}" rx="14" fill="#14181B" opacity=".8"/>`;
    g.cross.forEach((c, i) => {
      const cur = !d.done && i === d.current_pass;
      s += `<line x1="${X(0)}" y1="${Y(c)}" x2="${X(g.len_nm)}" y2="${Y(c)}" stroke="${cur ? "#fff" : "#6B7A86"}" stroke-width="${cur ? 1.6 : 1}"/>`;
      if (i === 0 || i === g.cross.length - 1 || cur) s += `<text x="${X(g.len_nm) + 8}" y="${Y(c) + 4}" fill="${cur ? "#fff" : "#A9B4BC"}" font-size="12">${i + 1}</text>`;
    });
    s += `<path d="M${X(-5)},${Y(g.cross[0])} L${X(0)},${Y(g.cross[0])}" stroke="#FF8A83" stroke-width="1.5" stroke-dasharray="6 5"/><circle cx="${X(-5)}" cy="${Y(g.cross[0])}" r="5" fill="#fff"/><text x="${X(-5) - 6}" y="${Y(g.cross[0]) - 10}" fill="#fff" font-size="12" font-weight="600">IP</text>`;
    const col = ["#7C8B97", "#FF5A4F", "#FFC040", "#FFC040"], wid = [1, 3, 2.5, 1.5];
    let run = null;
    const flush = () => { if (run && run.pts.length > 1) s += `<polyline points="${run.pts.join(" ")}" fill="none" stroke="${col[run.st]}" stroke-width="${wid[run.st]}"${run.st === 3 ? ' stroke-dasharray="4 4"' : ""}${run.st === 0 ? ' opacity=".55"' : ""}/>`; };
    let last = null;
    for (const [a, c, st] of d.trail) {
      if (a < x0 || a > x1 || c < y0 || c > y1) { flush(); run = null; last = null; continue; } // outside the picture: the turns
      const jump = last && Math.abs(a - last[0]) > 1.2;
      if (!run || run.st !== st || jump) { flush(); run = { st, pts: last && !jump ? [`${X(last[0]).toFixed(1)},${Y(last[1]).toFixed(1)}`] : [] }; }
      run.pts.push(`${X(a).toFixed(1)},${Y(c).toFixed(1)}`); last = [a, c];
    }
    flush();
    if (live && d.live && d.live.along >= x0 && d.live.along <= x1 && d.live.cross >= y0 && d.live.cross <= y1) {
      const v = d.live, h = ((v.trk - (S.mission.heading - 90)) * Math.PI) / 180; // screen: passes run left to right
      s += `<g transform="translate(${X(v.along)} ${Y(v.cross)}) rotate(${(h * 180) / Math.PI - 90})"><path d="M12,0 L-9,-8 L-4,0 L-9,8 Z" fill="#fff" stroke="#1E2328" stroke-width="1.5"/></g>`;
    }
    s += `<text x="20" y="${H - 12}" fill="#C5CCD2" font-size="12"><tspan fill="#FF5A4F" font-weight="700">—</tspan> ${esc(T("lg_in"))}   <tspan fill="#FFC040" font-weight="700">—</tspan> ${esc(T("lg_out"))}   ·   ${esc(T("strip_note"))}</text>`;
    s += `<text x="${W - 20}" y="18" text-anchor="end" fill="#C5CCD2" font-size="12">${String(S.mission.heading).padStart(3, "0")}° →</text></svg>`;
    return s;
  }

  function windowText(d) {
    const m = S.mission, v = d.live;
    if (m.continuous_release) return [T("win_cont"), ""];
    if (!v) return ["–", ""];
    const left = (Date.parse(m.times.window_close) - v.t) / 60000;
    if (left > m.incident.window_h * 60 || left < -1440) return ["–", T("win_date")];
    return left <= 0 ? [T("win_closed"), ""] : [hmin(left), left <= 30 ? "warn" : ""];
  }

  function flightHtml(d) {
    const m = S.mission, v = d.live, t = d.totals, n = t.passes;
    const tile = (k, big, sub, cls = "") => `<div class="ftile ${cls}"><div>${esc(T(k))}</div><div class="big num">${big}</div><div class="sub">${sub}</div></div>`;
    const conn = `<span class="conn ${d.connected ? "on" : ""}">● ${esc(T(d.connected ? "sim_on" : "sim_off"))}</span>`;
    if (!v) return `<div class="fwait"><div><h1>${esc(T("flight_wait"))}</h1><p>${esc(T("flight_wait_t"))}</p><p>${conn}</p></div></div>`;
    const spraying = v.ph === "spray", low = spraying || v.ph === "runin";
    const hBad = low && v.s !== "off" && (v.ft > 180 || v.ft < 120), kBad = spraying && (v.kt < 145 || v.kt > 165);
    const cur = d.passes[Math.min(d.current_pass, n - 1)];
    const [wt, wc] = windowText(d);
    const alerts = d.passes.filter((p) => p.flown && p.code !== "good" && p.code !== "flying").slice(-4).reverse().map((p) => `<div class="al"><b>▲ ${esc(fill("pass_of", [p.n, n]))}</b> · ${esc(S.lang === "fr" ? p.note_fr : p.note)}</div>`)
      .concat(d.safety.map((x) => `<div class="al"><b>▲ ${esc(T("safety"))}</b> · ${esc(L(x))}</div>`)).join("");
    const cap = [T("ph_" + v.ph), v.r != null && low ? (Math.round(Math.abs(v.r)) === 0 ? "" : fill(v.r < 0 ? "m_left" : "m_right", [n0(Math.abs(v.r))])) : "", `${String(Math.round(v.trk) % 360).padStart(3, "0")}°`].filter(Boolean).join(" · ");
    return `<div class="fl"><div class="ftiles">
      ${tile("height", `${n0(v.ft)} <small>ft</small>`, `${esc(T("target"))} 150 · ±30`, hBad ? "warn" : "")}
      ${tile("ias", `${n0(v.kt)} <small>kt</small>`, `${esc(T("target"))} 150–160`, kBad ? "warn" : "")}
      ${tile("spray", esc(T(v.s)), d.done ? esc(T("all_done")) : `${esc(fill("pass_of", [Math.min(d.current_pass + 1, n), n]))}${spraying ? ` · ${pct(cur.cover)}` : ""}`, v.s === "on" ? "red" : v.s === "stop" ? "amber" : "")}
      ${tile("left_l", qL(t.left_l).replace(/ (\D+)$/, " <small>$1</small>"), `${qL(t.used_l)} · ${esc(T("used"))}`)}
      ${tile("win_in", esc(wt), esc(wc === "warn" ? "" : wc), wc === "warn" ? "warn" : "")}</div>
    <div class="fmid"><section class="card dark fmap">${strip(d, true)}<div class="fcap"><span>${esc(cap)}</span>${conn}</div></section>
      <div class="col fside"><section class="card"><h2>${esc(T("alerts"))}</h2>${alerts || `<p class="dim">${esc(T("no_alert"))}</p>`}</section>
        <section class="card grow"><h2>${esc(T("spot_msgs"))} · ${esc(m.frequencies.work_area)}</h2>${d.messages.map((x) => `<div class="msg"><b class="num">${esc(x.t.slice(11, 13) + x.t.slice(14, 16))}Z</b><span>« ${esc(L(x))} »</span></div>`).join("") || `<p class="dim">${esc(T("no_msg"))}</p>`}</section></div></div>
    <div class="fbot"><span><span class="lbl">${esc(T("wind"))}</span> ${v.wd == null ? "–" : `${String(Math.round(v.wd)).padStart(3, "0")}° / ${n0(v.wk)} kt`}</span>
      <span><span class="lbl">${esc(T("area_done"))}</span> ${n0(t.area_ha)} / ${n0(t.area_plan_ha)} ha</span>
      <span><span class="lbl">${esc(T("elapsed"))}</span> ${hmin(v.elapsed_min)}</span><span class="dim grow">${esc(T("spray_note"))}</span>
      <button class="btn" data-fl="audio" title="${esc(T("audio_tip"))}">${esc(T("audio_" + S.info.settings.audio))}</button>
      <button class="btn dark" data-go="debrief">${esc(T("to_debrief"))}</button></div></div>`;
  }

  function debriefHtml(d) {
    const m = S.mission, t = d.totals, w = d.window;
    const line = (k, v) => `<div class="sline"><span>${esc(T(k))}</span><b>${v}</b></div>`;
    const kv = (k, v) => `<div class="tile"><div>${esc(T(k))}</div><div>${v}</div></div>`;
    const wtxt = w.state === "inside" ? fill("w_inside", [hmin(w.spare_min)]) : w.state === "late" ? fill("w_late", [hmin(-w.spare_min)]) : w.state === "continuous" ? T("win_cont") : T("w_unknown");
    const head = d.score == null ? `<div class="scorebox"><div><h1>${esc(T("no_flight"))}</h1><p>${esc(T("no_flight_t"))}</p></div></div>`
      : `<div class="scorebox"><div class="score num">${d.score}<small> / 100</small></div><div><h1>${esc(T("g_" + d.grade))}</h1><p>${esc(m.incident.title)}</p></div></div>`;
    const rows = d.passes.map((p) => `<tr class="${p.code}"><td class="num">${p.n}</td><td class="num">${p.cover ? `${n0(p.ft)} ft` : "–"}</td><td class="num">${p.cover ? `${n0(p.kt)} kt` : "–"}</td><td class="num">${pct(p.cover)}</td><td class="num">${pct(p.in_tol)}</td><td>${["good", "not_flown", "flying"].includes(p.code) ? "" : "▲ "}${esc(S.lang === "fr" ? p.note_fr : p.note)}</td></tr>`).join("");
    return `<div class="cols deb"><div class="col">
      <section class="title"><small>MISSION ${esc(m.id)} · ${esc(m.callsign)} · ${esc(T("tab_debrief").replace(/^\d /, "").toUpperCase())}</small>${head}</section>
      <section class="card"><h2>${esc(T("score"))}</h2>${line("thick_cov", `${t.thick_pct} %`)}${line("in_tol", `${t.passes_good} / ${t.passes}`)}${line("on_target", t.on_target_pct == null ? "–" : `${t.on_target_pct} %`)}${line("in_window", esc(wtxt))}
        ${line("safety", d.safety.length ? d.safety.map((x) => "▲ " + esc(L(x))).join("<br>") : esc(T("no_viol")))}</section>
      <section class="card"><div class="tiles">${kv("used", qL(t.used_l))}${kv("area_done", `${n0(t.area_ha)} ha`)}${kv("ft_mean", t.ft_mean == null ? "–" : `${n0(t.ft_mean)} ft`)}
        ${kv("kt_mean", t.kt_mean == null ? "–" : `${n0(t.kt_mean)} kt`)}${kv("station_t", hmin(t.station_min))}${kv("block_t", hmin(t.block_min))}</div></section>
      <section class="card grow"><h2>${esc(T("work_on"))}</h2>${d.work_on.map((x) => `<p>· ${esc(L(x))}</p>`).join("") || `<p class="dim">${esc(T("nothing"))}</p>`}<p class="dim" style="margin-top:8px">${esc(T("spray_note"))}</p></section>
      <section class="grid2"><button class="btn primary" data-fl="pdf">${esc(T("debrief_pdf"))}</button><button class="btn" data-fl="reset">${esc(T(armed ? "confirm_reset" : "new_flight"))}</button>
        ${m.sortie < Math.min(m.spray.sorties_needed, 20) ? `<button class="btn dark" data-camp="sortie" data-n="${m.sortie + 1}" style="grid-column:1/-1">${esc(fill("plan_next", [m.sortie + 1, m.spray.sorties_needed]))}</button>` : ""}</section></div>
    <div class="col"><section class="card dark fmap">${strip(d, false)}</section>
      <section class="card grow"><h2>${esc(T("passes_t"))}</h2><table class="ptab"><thead><tr><th>#</th><th>${esc(T("height"))}</th><th>${esc(T("ias"))}</th><th>${esc(T("sprayed"))}</th><th>${esc(T("in_tol_s"))}</th><th>${esc(T("note"))}</th></tr></thead><tbody>${rows}</tbody></table></section></div></div>`;
  }

  window.renderFlight = function (force) {
    const d = S.flight; if (!d || !S.mission) return;
    if (S.view === "flight" || force) $("#v-flight").innerHTML = flightHtml(d);
    if (S.view === "debrief" || force) {
      const k = `${d.samples}|${S.lang}|${armed}`, el = $("#v-debrief");
      if (el.dataset.k !== k || force) { const sc = el.querySelector(".grow table") ? el.querySelector(".col:last-child .grow").scrollTop : 0; el.innerHTML = debriefHtml(d); el.dataset.k = k; const g = el.querySelector(".col:last-child .grow"); if (g) g.scrollTop = sc; }
    }
  };
  let busy = false;
  window.pollFlight = async function () {
    if (busy || !S.mission || !S.sel) return;
    busy = true;
    try { const d = await api(`/api/flight?${qs()}`); if (window.flightSounds) window.flightSounds(S.flight, d); S.flight = d; window.renderFlight(); } catch (e) { /* shown at the next poll */ } finally { busy = false; }
  };
  window.flightAction = async function (what) {
    const body = mb();
    if (what === "audio") return window.cycleAudio();
    if (what === "pdf") { await api("/api/debrief", body); return toast(T("written")); }
    if (what === "reset") {
      if (!armed) { armed = 1; setTimeout(() => { armed = 0; window.renderFlight(); }, 4000); return window.renderFlight(); }
      armed = 0; await api("/api/flight/reset", body); await window.pollFlight(); window.renderFlight(true);
    }
  };
  // Every second on these two screens or while the aircraft is flying (for the sound); otherwise every five seconds.
  let beat = 0;
  setInterval(() => { beat++; if (S.view === "flight" || S.view === "debrief" || (S.flight && S.flight.connected) || beat % 5 === 0) window.pollFlight(); }, 1000);
})();
