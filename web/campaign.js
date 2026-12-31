// SPDX-License-Identifier: GPL-3.0-or-later
// A mission over several flights: the legs of a deployment, the sorties one after the other, and the list To resume.
"use strict";
(function () {
  const same = (r) => r.id === S.sel && r.seed === S.seed && r.alert === S.alert;
  const hm2 = (min) => `${Math.floor(min / 60)} h ${String(min % 60).padStart(2, "0")}`;

  window.deploymentHtml = function (m) {
    const d = m.deployment; if (!d) return "";
    const done = Math.min(S.legs, d.legs.length), next = d.legs[done];
    const rows = d.legs.map((l, i) => `<tr class="${i < done ? "legdone" : ""}"><td><label><input type="checkbox" data-leg="${i}" ${i < done ? "checked" : ""} aria-label="${esc(T("dep_flown"))} ${esc(l.from)} ${esc(l.to)}"> <b>${esc(l.from)} → ${esc(l.to)}</b></label></td>
      <td class="num">${n0(l.nm)} NM</td><td class="num">~${hm2(l.min)}</td><td>${esc(T(l.boom_ok ? "dep_booms" : "dep_ferry"))}</td><td><button class="btn small" data-camp="leg" data-n="${i}">${esc(T("leg_simbrief"))}</button></td></tr>`).join("");
    return `<section class="card"><h2>${esc(fill("dep_title", [m.operating_base.icao]))} · ${n0(d.total_nm)} NM</h2><div class="legsbox"><table class="legs"><tbody>${rows}</tbody></table></div>
      <p style="margin-top:6px"><b>${esc(next ? fill("dep_next", [next.from, next.to]) : fill("dep_done", [m.operating_base.icao]))}</b>${d.crew_rest_h ? ` ${esc(fill("dep_rest", [d.crew_rest_h]))}` : ""}</p></section>`;
  };

  function renderSaved() {
    const el = $("#saved"); if (!el) return;
    el.innerHTML = S.saved.length ? `<div class="savedhead">${esc(T("resume"))}</div>` + S.saved.map((r, i) => `<div class="savedrow ${same(r) ? "on" : ""}"><button data-camp="resume" data-n="${i}"><b>${esc(r.title)}</b>
      <small>${esc(r.legs && r.legs_done < r.legs ? fill("resume_leg", [r.legs_done + 1, r.legs]) : fill("resume_sortie", [r.sortie, r.sorties]))} · ${esc(r.alert.slice(8, 10))}/${esc(r.alert.slice(5, 7))} ${esc(r.alert.slice(11, 16))}Z</small></button>
      <button class="x" data-camp="forget" data-n="${i}" aria-label="${esc(T("forget"))}" title="${esc(T("forget"))}">×</button></div>`).join("") : "";
  }
  window.renderSaved = renderSaved;
  const keep = async () => { S.saved = await api("/api/saved", { ...mb(), legs_done: S.legs }); renderSaved(); };

  window.campaignAction = async function (what, n) {
    n = Number(n);
    if (what === "sortie") {                      // another sortie of the same mission: kept, so that it can be resumed
      S.sortie = n; await loadMission(); await keep();
      if (S.view !== "plan") document.querySelector('#tabs button[data-view="plan"]').click();
    } else if (what === "keep") { await keep(); toast(T("kept")); }
    else if (what === "leg") { await api("/api/export", { ...mb(), open: "leg", leg: n }); toast(T("leg_opened")); }
    else if (what === "forget") { const r = S.saved[n]; S.saved = await api("/api/saved/forget", { id: r.id, seed: r.seed, alert: r.alert }); renderSaved(); }
    else if (what === "resume") {
      const r = S.saved[n];
      Object.assign(S, { sel: r.id, seed: r.seed, alert: r.alert, sortie: r.sortie, legs: r.legs_done });
      renderList(); drawMap(); await loadMission(); renderSaved();
      document.querySelector('#tabs button[data-view="plan"]').click();
    }
  };
  document.addEventListener("change", async (e) => {
    const i = e.target.dataset && e.target.dataset.leg; if (i === undefined) return;
    S.legs = e.target.checked ? Number(i) + 1 : Number(i);      // legs are flown in order
    try { await keep(); renderPlan(); } catch (err) { toast(`${T("error")}: ${err.message}`); }
  });
  document.addEventListener("click", (e) => { if (e.target.id === "lang" || e.target.closest(".row")) setTimeout(renderSaved, 60); });
  api("/api/saved").then((rows) => { S.saved = rows; renderSaved(); }).catch(() => {});
})();
