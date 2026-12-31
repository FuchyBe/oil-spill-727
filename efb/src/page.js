// SPDX-License-Identifier: GPL-3.0-or-later
// The page itself: plain DOM. The EFB's browser (Coherent GT) is old: no flex gap, no grid, no special glyphs.
import { TEXTS } from "./texts.js";
import { passesOf, newProgress, step, litresLeft, windowLeft } from "./guidance.js";

const URL_MISSION = "http://127.0.0.1:47840/api/efb/mission";
const STORE = "OILSPILL727_EFB";
const URL_TRACK = "http://127.0.0.1:47840/api/efb/track";
const POLL_MS = 5000;
const TRACK_MS = 1000; // one sample a second, sent every two seconds
const KEEP = 900; // samples kept while the PC app is closed (15 minutes)
const DRAW_MS = 200;

function el(tag, cls, parent, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
/** Writes only what changed: the EFB is drawn in the cockpit, each change costs. */
function put(e, text) { if (e.textContent !== text) e.textContent = text; }
function cls(e, name) { if (e.className !== name) e.className = name; }
const pad = (v, n) => { let s = String(v); while (s.length < n) s = "0" + s; return s; };
const deg3 = (v) => pad(Math.round(v) % 360 || 360, 3);
const clock = (iso) => (iso ? `${iso.slice(11, 13)}${iso.slice(14, 16)}Z` : "-");
/** Time of day, with the day in front when it is not the day of the alert. */
const when = (iso, day) => (iso && iso.slice(0, 10) !== day.slice(0, 10) ? `${iso.slice(8, 10)}/${iso.slice(5, 7)} ` : "") + clock(iso);
const thousands = (v, lang) => String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, lang === "fr" ? " " : ",");

function load() {
  try { const v = window.GetStoredData && window.GetStoredData(STORE); return v ? JSON.parse(v) : null; } catch (e) { return null; }
}
function save(v) { try { if (window.SetStoredData) window.SetStoredData(STORE, JSON.stringify(v)); } catch (e) { /* kept in memory */ } }

function read(name, unit) {
  try { const v = window.SimVar.GetSimVarValue(name, unit); return typeof v === "boolean" ? Number(v) : Number(v); } catch (e) { return NaN; }
}
export function aircraft() {
  const lat = read("PLANE LATITUDE", "degrees"), lon = read("PLANE LONGITUDE", "degrees");
  if (!isFinite(lat) || !isFinite(lon) || (Math.abs(lat) < 0.01 && Math.abs(lon) < 0.01)) return null; // menu: 0/0
  const gs = read("GROUND VELOCITY", "knots");
  const secs = read("E:ZULU TIME", "seconds"), y = read("E:ZULU YEAR", "number");
  return {
    pos: [lat, lon], ft: read("RADIO HEIGHT", "feet"), kt: read("AIRSPEED INDICATED", "knots"), gs,
    track: gs > 20 ? read("GPS GROUND TRUE TRACK", "degrees") : read("PLANE HEADING DEGREES TRUE", "degrees"),
    magvar: read("MAGVAR", "degrees") || 0, ground: read("SIM ON GROUND", "bool") > 0,
    windDir: read("AMBIENT WIND DIRECTION", "degrees"), windKt: read("AMBIENT WIND VELOCITY", "knots"),
    visM: read("AMBIENT VISIBILITY", "meters"),
    ms: Date.UTC(y, read("E:ZULU MONTH OF YEAR", "number") - 1, read("E:ZULU DAY OF MONTH", "number")) + secs * 1000,
  };
}

export class Page {
  constructor(root) {
    this.root = root;
    this.tab = "card";
    this.link = "none"; // none | empty | linked | cached
    this.mission = null;
    this.lang = "en";
    this.raw = "";
    this.lastDraw = 0;
    const s = load();
    if (s && s.mission) {
      this.lang = s.lang === "fr" ? "fr" : "en";
      this.progress = s.progress;
      this.link = "cached";
      this.use(s.mission);
    }
    this.build();
  }

  T(k, ...a) { return (TEXTS[this.lang][k] || TEXTS.en[k] || k).replace(/\{(\d)\}/g, (_, d) => a[+d]); }
  n(v) { return thousands(v, this.lang); }
  vol(l) { return this.mission.units === "us" ? l * 0.264172 : l; } // the PC app's units setting
  volUnit() { return this.mission.units === "us" ? "US gal" : "L"; }

  use(m) {
    const key = [m.incident.id, m.seed, m.times.alert].join("|") + (m.sortie > 1 ? `|${m.sortie}` : ""); // same key as the PC app
    this.mission = m;
    this.passes = passesOf(m);
    if (!this.progress || this.progress.key !== key) this.progress = newProgress(key);
  }
  keep() { save({ mission: this.mission, lang: this.lang, progress: this.progress }); }

  /* ---------- link with the Windows app ---------- */
  // Timers of the page itself, not the EFB's update: the flight must be followed while another app is on the tablet.
  start() {
    if (this.timer) return;
    this.poll();
    this.timer = setInterval(() => this.poll(), POLL_MS);
    this.tracker = setInterval(() => this.track(), TRACK_MS);
  }
  stop() { clearInterval(this.timer); clearInterval(this.tracker); this.timer = null; }

  /** Follows the passes and returns what the aircraft is doing; null when there is no aircraft. */
  follow(s) {
    if (!s || !this.mission) return null;
    const before = this.progress.pass;
    const r = step(this.mission, this.passes, this.progress, s);
    if (before !== this.progress.pass) this.keep();
    return r;
  }

  /* ---------- the flight, sent to the PC app for its In flight and Debrief screens ---------- */
  track() {
    const s = aircraft(), r = this.follow(s);
    if (!r) return;
    const q = (this.queue = this.queue || []), n1 = (v) => Math.round(v * 10) / 10;
    q.push({ t: s.ms, lat: s.pos[0], lon: s.pos[1], ft: n1(s.ft), kt: n1(s.kt), gs: n1(s.gs), trk: n1(((s.track % 360) + 360) % 360), g: s.ground ? 1 : 0,
      ph: r.phase, p: r.pass, r: r.guide ? n1(r.right) : null, s: r.spray, wd: Math.round(s.windDir), wk: Math.round(s.windKt), vis: Math.round(s.visM) });
    if (q.length > KEEP) q.splice(0, q.length - KEEP);
    if (this.sending || q.length < 2 || this.link !== "linked") return;
    const sent = q.length, x = new XMLHttpRequest();
    const end = (ok) => { this.sending = false; if (ok) q.splice(0, sent); };
    this.sending = true;
    x.open("POST", URL_TRACK);
    x.setRequestHeader("Content-Type", "text/plain"); // a simple request: no preflight
    x.timeout = 4000;
    x.onerror = () => end(false);
    x.ontimeout = () => end(false);
    x.onload = () => end(x.status === 200 || x.status === 409); // 409: another mission is open on the PC, drop them
    try { x.send(JSON.stringify({ key: this.progress.key, samples: q.slice(0, sent) })); } catch (e) { end(false); }
  }
  poll() {
    if (this.busy) return;
    this.busy = true;
    const x = new XMLHttpRequest();
    const end = (link) => { this.busy = false; if (link !== this.link) { this.link = link; this.build(); } };
    const lost = () => end(this.mission ? "cached" : "none");
    x.open("GET", URL_MISSION);
    x.timeout = 4000;
    x.onerror = lost;
    x.ontimeout = lost;
    x.onload = () => {
      let d = null;
      try { d = x.status === 200 ? JSON.parse(x.responseText) : null; } catch (e) { /* not ours */ }
      if (!d || d.app !== "oil-spill-727") return lost();
      const changed = x.responseText !== this.raw;
      this.raw = x.responseText;
      this.lang = d.lang === "fr" ? "fr" : "en";
      if (d.mission && changed) { this.use(d.mission); this.keep(); }
      this.link = d.mission || this.mission ? "linked" : "empty";
      this.busy = false;
      if (changed || this.shown !== this.link) this.build();
    };
    try { x.send(); } catch (e) { lost(); }
  }

  /* ---------- building the page ---------- */
  build() {
    const T = (k, ...a) => this.T(k, ...a);
    this.shown = this.link;
    this.f = null;
    this.now = null;
    this.root.innerHTML = "";
    const head = el("div", "os-head", this.root);
    el("div", "os-brand", head, "oil-spill-727");
    const st = el("div", `os-link os-${this.link === "linked" || this.link === "empty" ? "linked" : this.link}`, head);
    el("span", "os-dot", st);
    el("span", "", st, T(this.link === "empty" ? "linked" : this.link));
    if (!this.mission) {
      const box = el("div", "os-card os-empty", this.root);
      el("div", "os-h1", box, T(this.link === "empty" ? "linked" : "none"));
      el("div", "", box, T(this.link === "empty" ? "pick_t" : "none_t"));
      return;
    }
    const nav = el("div", "os-nav", this.root);
    ["card", "flight", "points"].forEach((k) => {
      const b = el("div", `os-tab${this.tab === k ? " os-on" : ""}`, nav, T("tab_" + k));
      b.addEventListener("click", () => { this.tab = k; this.build(); });
    });
    const body = el("div", `os-body os-page-${this.tab}`, this.root);
    this[this.tab](body);
    el("div", "os-foot", body, T("sim_only"));
    this.draw(true);
  }

  section(parent, title, rows) {
    const c = el("div", "os-card", parent);
    el("div", "os-h2", c, title);
    return rows.filter(Boolean).map(([k, v, bad]) => {
      const r = el("div", "os-row", c);
      el("div", "os-k", r, k);
      return el("div", `os-v${bad ? " os-warn" : ""}`, r, v);
    });
  }

  card(body) {
    const T = (k, ...a) => this.T(k, ...a), m = this.mission, sp = m.spray, t = m.times, fr = this.lang === "fr", wx = m.weather;
    const title = el("div", "os-card os-title", body);
    el("div", "os-small", title, `${m.incident.id} / ${m.callsign} / ${m.id}${m.spray.sorties_needed > 1 ? ` / ${T("sortie")} ${m.sortie || 1}-${m.spray.sorties_needed}` : ""}`);
    el("div", "os-h1", title, m.incident.title);
    el("div", "", title, `${m.operating_base.icao} ${m.operating_base.name} - ${this.n(m.dist_nm)} NM`);
    if (m.deployment) el("div", "", title, `${T("deploy")}: ${m.deployment.stops.join(" - ")}`);
    const tiles = el("div", "os-tiles", body);
    [["load", this.n(this.vol(sp.load_l)), this.volUnit()], ["passes", sp.passes, `x ${sp.pass_nm} NM`], ["runin", deg3(m.heading), T("true_wind")],
      ["spray_at", "150 ft", "150 kt"]].forEach(([k, v, u]) => {
      const c = el("div", "os-tile", tiles);
      el("div", "os-small", c, T(k)); el("div", "os-big", c, String(v)); el("div", "os-small", c, u);
    });
    const cols = el("div", "os-cols", body), a = el("div", "os-col", cols), b = el("div", "os-col", cols);
    this.section(a, T("times"), [[T("alert"), clock(t.alert)], [T("wheels"), when(t.wheels_up, t.alert)], [T("onst"), when(t.on_station, t.alert)],
      [T("offst"), when(t.off_station, t.alert)], [T("landing"), when(t.landing, t.alert)],
      [T("window"), m.continuous_release ? T("continuous") : when(t.window_close, t.alert)], [T("sunset"), when(t.sunset, t.alert)]]);
    this.section(b, T("fly"), [[T("ip"), T("ip_t")], [T("turns"), T("turns_t")], [T("repo"), T("repo_t")], [T("abort"), T("abort_t")],
      [T("boom"), T("boom_t")], [T("tol"), `${m.spacing.tolerance_m} m ${T("either")}`]]);
    this.section(a, T("wx"), [[T("wind"), `${deg3(wx.wind_dir)} / ${wx.wind_kt} kt`], [T("vis"), `${wx.vis_km} km`], [T("ceiling"), `${this.n(wx.ceiling_ft)} ft`]]);
    const now = this.section(a, T("wx_now"), [[T("wind"), "-"], [T("vis"), "-"]]);
    this.now = { wind: now[0], vis: now[1] };
    this.section(b, T("contacts"), [[T("spotter"), m.spotter.callsign], [T("freq"), m.frequencies.work_area],
      [T("alternates"), m.alternates.map((x) => x.icao).join(", ") || "-"]]);
    const c = el("div", "os-card", b);
    el("div", "os-h2", c, T("checks"));
    const bad = m.checks.filter((x) => x.status !== "ok");
    if (!bad.length) el("div", "", c, T("all_ok"));
    bad.forEach((x) => {
      const r = el("div", "os-check", c);
      el("span", "os-tag", r, x.status === "fail" ? "NO-GO" : "CHECK");
      el("span", "", r, fr ? x.text_fr : x.text);
    });
  }

  points(body) {
    const c = el("div", "os-card", body);
    el("div", "os-h2", c, this.T("ins"));
    this.mission.rows.forEach((r, i) => {
      const w = i > 0 && this.mission.waypoints[i - 1];
      const d = el("div", "os-point", c);
      el("div", "os-pid", d, w ? w.id : r.point);
      el("div", "os-pos", d, w ? r.point : this.mission.operating_base.name);
      el("div", "os-alt", d, w ? r.alt : "");
    });
  }

  flight(body) {
    const f = (this.f = {}), T = (k) => this.T(k);
    const top = el("div", "os-top", body);
    f.pass = el("div", "os-passn", top); f.window = el("div", "", top); f.left = el("div", "", top);
    const g = el("div", "os-gauges", body);
    ["height", "speed", "spray"].forEach((k) => {
      const c = el("div", "os-gauge", g);
      f[k + "_box"] = c;
      el("div", "os-small", c, T(k)); f[k] = el("div", "os-huge", c); f[k + "_t"] = el("div", "os-sub", c);
    });
    const d = el("div", "os-card", body), h = el("div", "os-devhead", d);
    el("div", "", h, T("left")); f.dev = el("div", "os-dev", h); el("div", "", h, T("right"));
    const bar = el("div", "os-bar", d);
    el("div", "os-ok", bar); el("div", "os-mid", bar); f.mark = el("div", "os-mark", bar);
    const n = el("div", "os-card os-next", body);
    f.guide = el("div", "os-guide", n); f.next = el("div", "os-nextpt", n);
    const btn = el("div", "os-btns", body);
    [["prev", -1], ["next", 1]].forEach(([k, by]) => {
      el("div", "os-btn", btn, T(k)).addEventListener("click", () => this.shift(by));
    });
  }

  shift(by) {
    this.progress.pass = Math.max(0, Math.min(this.passes.length, this.progress.pass + by));
    this.progress.entered = false;
    this.keep();
    this.draw(true);
  }

  /* ---------- in flight: called by the EFB on every frame, drawn five times a second ---------- */
  draw(force) {
    const t = Date.now();
    if (!this.mission || (!force && t - this.lastDraw < DRAW_MS)) return;
    this.lastDraw = t;
    const s = aircraft(), r = this.follow(s);
    if (this.now && s) {
      put(this.now.wind, `${deg3(s.windDir)} / ${Math.round(s.windKt)} kt`);
      put(this.now.vis, `${s.visM >= 10000 ? "10+" : (s.visM / 1000).toFixed(1)} km`);
    }
    if (this.f) this.drawFlight(s, r);
  }

  drawFlight(s, r) {
    const f = this.f, T = (k, ...a) => this.T(k, ...a), m = this.mission, n = this.passes.length;
    if (!s) {
      ["pass", "window", "left", "dev", "next", "height_t", "speed_t", "spray_t"].forEach((k) => put(f[k], ""));
      ["height", "speed", "spray"].forEach((k) => { put(f[k], "-"); cls(f[k + "_box"], "os-gauge"); });
      put(f.guide, T("no_sim")); f.mark.style.display = "none";
      return;
    }
    const nm = (v) => { const x = v < 10 ? v.toFixed(1) : String(Math.round(v)); return (this.lang === "fr" ? x.replace(".", ",") : x) + " NM"; };
    put(f.pass, r.phase === "done" ? T("done") : T("pass_of", r.pass + 1, n));
    const w = windowLeft(m, s.ms);
    put(f.window, m.continuous_release ? T("continuous") : w === null ? T("win_date") : w <= 0 ? T("win_closed")
      : `${T("win")} ${Math.floor(w / 60)}:${pad(Math.floor(w % 60), 2)}`);
    cls(f.window, w === null || w > 30 || m.continuous_release ? "" : "os-warn");
    put(f.left, `${this.n(this.vol(litresLeft(m, r)))} ${this.volUnit()} ${T("left_l")}`);
    const low = r.phase === "spray" || (r.phase === "runin" && r.onIn < 1); // targets count on the run only
    const gauge = (k, v, lo, hi, tooLow, tooHigh, target) => {
      const bad = low && (v < lo ? tooLow : v > hi ? tooHigh : "");
      put(f[k], isFinite(v) ? this.n(k === "height" && v > 2500 ? 2500 : v) + (k === "height" && v > 2500 ? "+" : "") : "-");
      put(f[k + "_t"], bad ? T(bad) : target);
      cls(f[k + "_t"], `os-sub${bad ? " os-warn" : low ? " os-good" : ""}`);
    };
    gauge("height", s.ft, 120, 180, "too_low", "too_high", r.guide ? `ft - ${T("target")} 150` : r.phase === "turn" ? `ft - ${T("target")} 300` : "ft");
    gauge("speed", s.kt, 145, 165, "too_slow", "too_fast", r.guide || r.phase === "turn" ? `kt - ${T("target")} 150-160` : "kt - max 270");
    put(f.spray, T(r.spray));
    cls(f.spray_box, `os-gauge os-spray-${r.spray}`);
    put(f.spray_t, r.spray === "stop" ? T(r.why === "high" ? "too_high" : "too_slow") : r.phase === "spray" ? `${T("off_in")} ${nm(r.offIn)}`
      : r.phase === "runin" ? `${T("on_in")} ${nm(r.onIn)}` : T("cue"));
    f.mark.style.display = r.guide ? "block" : "none";
    if (r.guide) {
      const tol = m.spacing.tolerance_m, x = Math.max(-50, Math.min(50, (r.right / tol) * 15)), d = Math.round(Math.abs(r.right));
      f.mark.style.left = `${50 + x}%`;
      cls(f.mark, `os-mark${d > tol ? " os-out" : ""}`);
      put(f.dev, d === 0 ? T("on_track") : `${this.n(d)} ${T(r.right < 0 ? "left_of" : "right_of")}`);
    } else put(f.dev, "");
    const key = r.spray === "stop" ? (r.why === "high" ? "g_high" : "g_slow") : "g_" + r.phase;
    put(f.guide, r.phase === "done" ? T("done_t", m.operating_base.icao) : T(key));
    const mag = (v) => deg3((v - s.magvar + 360) % 360);
    put(f.next, r.next ? `${T("to")} ${r.next === "IP" ? "IP" : `${T("start_of", r.pass + 1)}`}: ${mag(r.brg)} mag, ${nm(r.nm)}`
      : r.course !== undefined ? `${T("runin")} ${mag(r.course)} mag` : "");
  }

  destroy() { this.stop(); this.keep(); }
}
