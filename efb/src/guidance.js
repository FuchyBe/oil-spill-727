// SPDX-License-Identifier: GPL-3.0-or-later
// Pass guidance: pure functions, no simulator and no page, so that they are tested in Node.
// Positions are [lat, lon] in degrees, headings are true, distances in NM, lateral deviation in metres.
const RAD = Math.PI / 180;
export const NM = 1852;
export const CAPTURE_M = 500; // farther than this from the pass, the aircraft is not flying it
export const APPROACH_NM = 6; // the run-in: the IP is 5 NM before the first pass
export const MAX_FT = 200; // abort limits of the briefing
export const MIN_KT = 140;

export function wrap180(d) { return ((((d + 180) % 360) + 360) % 360) - 180; }

/** East and north of b seen from a, in NM. Flat earth: used inside the work area and for the way to the IP. */
function offset(a, b) {
  const north = (b[0] - a[0]) * 60;
  const east = wrap180(b[1] - a[1]) * 60 * Math.cos(((a[0] + b[0]) / 2) * RAD);
  return [east, north];
}

/** Great-circle distance (NM) and first bearing (true). */
export function bearingDist(a, b) {
  const la1 = a[0] * RAD, la2 = b[0] * RAD, dl = (b[1] - a[1]) * RAD;
  const h = Math.sin((la2 - la1) / 2) ** 2 + Math.cos(la1) * Math.cos(la2) * Math.sin(dl / 2) ** 2;
  const nm = 2 * Math.asin(Math.min(1, Math.sqrt(h))) * 3440.065;
  const brg = Math.atan2(Math.sin(dl) * Math.cos(la2), Math.cos(la1) * Math.sin(la2) - Math.sin(la1) * Math.cos(la2) * Math.cos(dl)) / RAD;
  return { nm, brg: (brg + 360) % 360 };
}

/** The passes of a mission: [{ start, end }]. */
export function passesOf(mission) {
  const by = {};
  mission.waypoints.forEach((w) => { by[w.id] = w.pos; });
  const out = [];
  for (let n = 1; n <= mission.spray.passes; n++) {
    const id = "P" + (n < 10 ? "0" : "") + n;
    if (by[id + "S"] && by[id + "E"]) out.push({ start: by[id + "S"], end: by[id + "E"] });
  }
  return out;
}

/** Where the aircraft is on a pass: distance flown from its start (NM), its length, metres right of track, course. */
export function onPass(pass, pos) {
  const [ex, ey] = offset(pass.start, pass.end);
  const len = Math.sqrt(ex * ex + ey * ey);
  const [px, py] = offset(pass.start, pos);
  return {
    len,
    along: (px * ex + py * ey) / len,
    right: ((px * ey - py * ex) / len) * NM,
    course: (Math.atan2(ex, ey) / RAD + 360) % 360,
  };
}

export function newProgress(key) { return { key, pass: 0, entered: false }; }

/**
 * One step. `s` is the aircraft: { pos, track, ft, kt, ground }. `p` is the progress, changed in place.
 * Returns what the page shows. phase: ground | transit | runin | spray | turn | done.
 */
export function step(mission, passes, p, s) {
  if (!passes.length || p.pass >= passes.length) return { phase: "done", pass: passes.length, spray: "off" };
  let g = onPass(passes[p.pass], s.pos);
  let aligned = Math.abs(wrap180(s.track - g.course)) < 45;
  let near = Math.abs(g.right) <= CAPTURE_M;
  if (!s.ground && near && aligned && g.along >= 0 && g.along < g.len / 2) p.entered = true;
  if (p.entered && g.along >= g.len) { // flown to its end: the next one
    p.pass += 1;
    p.entered = false;
    if (p.pass >= passes.length) return { phase: "done", pass: passes.length, spray: "off" };
    g = onPass(passes[p.pass], s.pos);
    aligned = Math.abs(wrap180(s.track - g.course)) < 45;
    near = Math.abs(g.right) <= CAPTURE_M;
  }
  const r = { pass: p.pass, course: g.course, right: g.right, spray: "off", why: "", guide: false };
  if (s.ground) r.phase = "ground";
  else if (aligned && near && g.along >= 0 && g.along < g.len) {
    r.phase = "spray";
    r.guide = true;
    r.offIn = g.len - g.along;
    if (s.ft > MAX_FT) { r.spray = "stop"; r.why = "high"; }
    else if (s.kt < MIN_KT) { r.spray = "stop"; r.why = "slow"; }
    else r.spray = "on";
  } else if (aligned && Math.abs(g.right) <= NM && g.along < 0 && g.along >= -APPROACH_NM) {
    r.phase = "runin";
    r.guide = true;
    r.onIn = -g.along;
  } else {
    // On the way to the first pass: the IP. Later: the start of the next pass.
    r.phase = p.pass === 0 ? "transit" : "turn";
  }
  if (r.phase === "ground" || r.phase === "transit" || r.phase === "turn") {
    const toIp = p.pass === 0;
    const t = bearingDist(s.pos, toIp ? mission.waypoints[0].pos : passes[p.pass].start);
    r.next = toIp ? "IP" : "P" + (p.pass + 1);
    r.nm = t.nm;
    r.brg = t.brg;
  }
  return r;
}

/** Dispersant left if every pass is sprayed as planned (litres): an estimate, the app does not read the tanks. */
export function litresLeft(mission, r) {
  const sp = mission.spray;
  const flown = r.phase === "spray" ? 1 - r.offIn / sp.pass_nm : 0;
  const passes = r.phase === "done" ? sp.passes : r.pass + Math.max(0, Math.min(1, flown));
  return Math.max(0, Math.round((sp.load_l * (1 - passes / sp.passes)) / 10) * 10);
}

/** Minutes to the end of the dispersibility window at the simulator's own time; null when its date is another one. */
export function windowLeft(mission, simMs) {
  const left = (Date.parse(mission.times.window_close) - simMs) / 60000;
  return left > mission.incident.window_h * 60 || left < -24 * 60 ? null : left;
}
