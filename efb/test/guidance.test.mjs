// SPDX-License-Identifier: GPL-3.0-or-later
import test from "node:test";
import assert from "node:assert/strict";
import { bearingDist, litresLeft, newProgress, onPass, passesOf, step, windowLeft } from "../src/guidance.js";
import { TEXTS } from "../src/texts.js";

// Two passes due north at 50N, 4 NM long, the second one 33.5 m to the east.
const dLon = 33.5 / 1852 / 60 / Math.cos((50 * Math.PI) / 180);
const at = (n, nm, m = 0) => [50 + nm / 60, n * dLon + (m / 33.5) * dLon];
const mission = {
  incident: { window_h: 8 }, times: { window_close: "2026-12-30T16:00Z" },
  spray: { passes: 2, pass_nm: 4, load_l: 2480 },
  waypoints: [{ id: "IP", pos: at(0, -5) }, { id: "P01S", pos: at(0, 0) }, { id: "P01E", pos: at(0, 4) },
    { id: "P02S", pos: at(1, 0) }, { id: "P02E", pos: at(1, 4) }],
};
const passes = passesOf(mission);
const ac = (pos, o = {}) => ({ pos, track: 0, ft: 150, kt: 152, ground: false, ...o });

test("position on a pass: right is positive", () => {
  const g = onPass(passes[0], at(0, 1, 20));
  assert.ok(Math.abs(g.right - 20) < 0.5 && Math.abs(g.along - 1) < 0.01 && Math.abs(g.len - 4) < 0.01);
  assert.ok(onPass(passes[0], at(0, 1, -20)).right < 0);
});

test("a whole sortie: transit, run-in, spray, turn, second pass, done", () => {
  const p = newProgress("k"), seen = [];
  const go = (s) => { const r = step(mission, passes, p, s); if (seen[seen.length - 1] !== r.phase) seen.push(r.phase); return r; };
  assert.equal(go(ac(at(0, -40), { ground: true })).next, "IP");
  const t = go(ac(at(0, -40), { ft: 2500 }));
  assert.ok(Math.abs(t.nm - 35) < 0.2 && (t.brg < 1 || t.brg > 359));
  assert.ok(Math.abs(go(ac(at(0, -2))).onIn - 2) < 0.01);
  for (let d = 0.1; d < 4; d += 0.1) { const r = go(ac(at(0, d, 6))); assert.equal(r.spray, "on"); assert.equal(Math.round(r.right), 6); }
  const e = go(ac(at(0, 4.1)));
  assert.equal(e.pass, 1);
  assert.equal(e.spray, "off");
  go(ac(at(1, 2, 900), { track: 180 })); // downwind
  assert.equal(p.pass, 1);
  go(ac(at(1, -1)));
  for (let d = 0.1; d < 4; d += 0.1) go(ac(at(1, d)));
  assert.equal(go(ac(at(1, 4.05))).phase, "done");
  assert.deepEqual(seen, ["ground", "transit", "runin", "spray", "turn", "runin", "spray", "done"]);
});

test("no pass is counted when it is only crossed, flown the other way or joined near its end", () => {
  for (const track of [90, 180]) {
    const p = newProgress("k");
    for (let d = 3.9; d > 0; d -= 0.1) assert.equal(step(mission, passes, p, ac(at(0, d), { track })).spray, "off");
    step(mission, passes, p, ac(at(0, 4.2), { track }));
    assert.equal(p.pass, 0);
  }
  const p = newProgress("k");
  step(mission, passes, p, ac(at(0, 3.5)));
  step(mission, passes, p, ac(at(0, 4.2)));
  assert.equal(p.pass, 0);
});

test("stop cue above 200 ft or below 140 kt", () => {
  assert.equal(step(mission, passes, newProgress("k"), ac(at(0, 1), { ft: 210 })).why, "high");
  assert.equal(step(mission, passes, newProgress("k"), ac(at(0, 1), { kt: 135 })).why, "slow");
});

test("dispersant left and window", () => {
  const r = step(mission, passes, newProgress("k"), ac(at(0, 2)));
  assert.equal(litresLeft(mission, r), 1860);
  assert.equal(litresLeft(mission, { phase: "done", pass: 2 }), 0);
  assert.equal(windowLeft(mission, Date.UTC(2026, 11, 30, 14, 44)), 76);
  assert.equal(windowLeft(mission, Date.UTC(2026, 5, 1)), null);
  assert.ok(windowLeft(mission, Date.UTC(2026, 11, 30, 17)) < 0);
});

test("across the date line", () => {
  assert.ok(Math.abs(bearingDist([0, 179.5], [0, -179.5]).nm - 60) < 0.2);
});

test("texts in English and French", () => {
  assert.deepEqual(Object.keys(TEXTS.en).sort(), Object.keys(TEXTS.fr).sort());
});
