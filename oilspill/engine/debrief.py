# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""In-flight tracking and debrief: what was flown, pass by pass, from the samples sent by the tablet app.

A sample is one second of flight as the pilot saw it on the tablet: time of the simulator (ms), position, radio
height, speeds, and the tablet's own guidance (phase, pass, metres right of the pass, spray cue).
The spray is a cue worked out from the position: the aircraft's spray switch is not read.
"""
from __future__ import annotations

import math
from datetime import datetime, timezone

from . import geo

PHASES = ("ground", "transit", "runin", "spray", "turn", "done")
CUES = ("on", "off", "stop")
MAX_FT, MIN_KT, BOOM_KT, LOW_FT = 200, 140, 270, 100
NM_M = 1852.0


def _num(v, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) and lo <= v <= hi else None


def clean(raw) -> dict | None:
    """One sample from the tablet, checked field by field; None when it is not usable."""
    if not isinstance(raw, dict):
        return None
    s = {"t": _num(raw.get("t"), 0, 4.2e12), "lat": _num(raw.get("lat"), -90, 90), "lon": _num(raw.get("lon"), -180, 180),
         "ft": _num(raw.get("ft"), -1000, 99999), "kt": _num(raw.get("kt"), 0, 999), "gs": _num(raw.get("gs"), 0, 999),
         "trk": _num(raw.get("trk"), 0, 360)}
    if any(v is None for v in s.values()):
        return None
    p = _num(raw.get("p"), 0, 99)
    s.update(g=1 if raw.get("g") else 0, ph=raw.get("ph") if raw.get("ph") in PHASES else "transit",
             p=int(p or 0), r=_num(raw.get("r"), -99999, 99999), s=raw.get("s") if raw.get("s") in CUES else "off",
             wd=_num(raw.get("wd"), 0, 360), wk=_num(raw.get("wk"), 0, 300), vis=_num(raw.get("vis"), 0, 1e6))
    return s


def _frame(mj: dict) -> dict:
    by = {w["id"]: w["pos"] for w in mj["waypoints"]}
    n = mj["spray"]["passes"]
    o, e = by["P01S"], by["P01E"]
    hdg = geo.bearing(o, e)
    fr = {"o": o, "hdg": hdg, "len": geo.dist_nm(o, e), "n": n}
    fr["cross"] = [round(_local(fr, *by[f"P{i:02d}S"])[1], 1) for i in range(1, n + 1)]
    return fr


def _local(fr: dict, lat: float, lon: float):
    """Along the first pass (NM from its start) and across it (metres, right is positive)."""
    o = fr["o"]
    north = (lat - o[0]) * 60
    east = ((lon - o[1] + 180) % 360 - 180) * 60 * math.cos(math.radians((lat + o[0]) / 2))
    h = math.radians(fr["hdg"])
    return east * math.sin(h) + north * math.cos(h), (east * math.cos(h) - north * math.sin(h)) * NM_M


def _iso(ms) -> str:
    return datetime.fromtimestamp(ms / 1000, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def _note(p: dict, tol: float):
    """(code, English, French) for one pass."""
    n = p["n"]
    if not p["flown"]:
        return "not_flown", "Not flown", "Non volée"
    if p["high_s"] >= 4:
        return ("high", f"High: {p['ft_max']:.0f} ft, spray cut for {p['high_s']:.0f} s",
                f"Trop haut : {p['ft_max']:.0f} ft, épandage coupé {p['high_s']:.0f} s")
    if p["slow_s"] >= 4:
        return ("slow", f"Slow: below {MIN_KT} kt for {p['slow_s']:.0f} s", f"Trop lent : sous {MIN_KT} kt pendant {p['slow_s']:.0f} s")
    if p["cover"] > 0 and p["in_tol"] / p["cover"] < 0.8:
        side = ("left", "à gauche") if p["dev_side"] < 0 else ("right", "à droite")
        return ("off_track", f"Off track: up to {p['dev_max']:.0f} m {side[0]} (tolerance {tol:.0f} m)",
                f"Hors axe : jusqu'à {p['dev_max']:.0f} m {side[1]} (tolérance {tol:.0f} m)")
    if p["cover"] < 0.85:
        return "partial", f"Partial: {p['cover'] * 100:.0f} % of the pass sprayed", f"Partielle : {p['cover'] * 100:.0f} % de la passe traitée"
    return "good", "Good", "Bonne"


def analyse(mj: dict, samples: list[dict]) -> dict:
    """Everything the In flight and Debrief screens show. `mj` is the mission as sent to the interface."""
    fr, sp, tol = _frame(mj), mj["spray"], float(mj["spacing"]["tolerance_m"])
    n, plen = fr["n"], fr["len"]
    acc = [dict(n=i + 1, on=0.0, tol=0.0, secs=0.0, ft=0.0, kt=0.0, ft_max=0.0, dev=0.0, dev_sum=0.0, dev_max=0.0,
                high_s=0.0, slow_s=0.0, t_end=None) for i in range(n)]
    over_s = low_s = 0.0
    first_air = last_ground_after = first_work = last_spray = None
    trail, prev = [], None
    for s in samples:
        dt = 0.0 if prev is None else (s["t"] - prev["t"]) / 1000
        prev = s
        if not s["g"] and first_air is None:
            first_air = s["t"]
        if s["g"] and last_spray is not None and last_ground_after is None:
            last_ground_after = s["t"]
        if s["ph"] in ("runin", "spray") and first_work is None:
            first_work = s["t"]
        a, c = _local(fr, s["lat"], s["lon"])
        state = 0
        if 0 < dt <= 20:                                  # up to 16x time acceleration
            if s["kt"] > BOOM_KT + 5:
                over_s += dt
            if s["ph"] == "spray" and not s["g"] and s["ft"] < LOW_FT:
                low_s += dt
            if s["ph"] == "spray" and s["p"] < n:
                p, d = acc[s["p"]], s["gs"] * dt / 3600
                p["t_end"] = s["t"]
                if s["s"] == "on":
                    r = abs(s["r"] or 0.0)
                    ok = r <= tol
                    p["on"] += d
                    p["tol"] += d if ok else 0
                    p["secs"] += dt
                    p["ft"] += s["ft"] * dt
                    p["kt"] += s["kt"] * dt
                    p["dev"] += r * dt
                    p["dev_sum"] += (s["r"] or 0.0) * dt
                    p["dev_max"] = max(p["dev_max"], r)
                    last_spray = s["t"]
                    state = 1 if ok else 2
                elif s["s"] == "stop":
                    state = 3
                    if s["ft"] > MAX_FT:
                        p["high_s"] += dt
                    else:
                        p["slow_s"] += dt
                p["ft_max"] = max(p["ft_max"], s["ft"])
        if -7 <= a <= plen + 3 and abs(c) < 3000:
            trail.append([round(a, 3), round(c, 1), state])
    passes = []
    for p in acc:
        sec = p["secs"] or 1
        row = dict(n=p["n"], flown=p["on"] / plen > 0.05 or p["high_s"] + p["slow_s"] >= 4, cover=min(1.0, p["on"] / plen),
                   in_tol=min(1.0, p["tol"] / plen), ft=p["ft"] / sec, kt=p["kt"] / sec, ft_max=p["ft_max"],
                   dev=p["dev"] / sec, dev_max=p["dev_max"], dev_side=p["dev_sum"], high_s=p["high_s"], slow_s=p["slow_s"],
                   t_end=p["t_end"])
        row["code"], row["note"], row["note_fr"] = _note(row, tol)
        if row["flown"] and row["code"] == "partial" and samples and samples[-1]["p"] == p["n"] - 1 and samples[-1]["ph"] != "done":
            row["code"], row["note"], row["note_fr"] = "flying", "In progress", "En cours"
        passes.append({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()})
    last = samples[-1] if samples else None
    cur = last["p"] if last else 0
    flown = [p for p in passes if p["flown"]]
    on_nm, tol_nm = sum(p["on"] for p in acc), sum(p["tol"] for p in acc)
    secs = sum(p["secs"] for p in acc) or 1
    used = sp["l_per_pass"] * sum(p["cover"] for p in passes)
    good = sum(1 for p in passes if p["code"] == "good")
    thick = sum(p["in_tol"] for p in passes) / n

    window = {"state": "unknown", "spare_min": None}
    if mj["continuous_release"]:
        window = {"state": "continuous", "spare_min": None}
    elif last_spray is not None:
        close = datetime.fromisoformat(mj["times"]["window_close"].replace("Z", "+00:00")).timestamp() * 1000
        spare = (close - last_spray) / 60000
        if -1440 <= spare <= mj["incident"]["window_h"] * 60:
            window = {"state": "inside" if spare >= 0 else "late", "spare_min": round(spare)}
    safety = []
    if over_s >= 5:
        safety.append({"code": "overspeed", "text": f"Above {BOOM_KT} kt with the booms fitted for {over_s:.0f} s",
                       "text_fr": f"Au-dessus de {BOOM_KT} kt avec les rampes pendant {over_s:.0f} s"})
    if low_s >= 3:
        safety.append({"code": "low", "text": f"Below {LOW_FT} ft over the water for {low_s:.0f} s",
                       "text_fr": f"Sous {LOW_FT} ft au-dessus de l'eau pendant {low_s:.0f} s"})
    score = grade = None
    if flown:
        w = {"inside": 1.0, "continuous": 1.0, "unknown": 0.5, "late": 0.0}[window["state"]]
        score = round(50 * thick + 20 * good / n + 15 * w + 15 * max(0.0, 1 - 0.5 * len(safety)))
        grade = "excellent" if score >= 90 else "good" if score >= 65 else "fair" if score >= 50 else "redo"

    msgs = []
    if first_work is not None:
        msgs.append({"t": _iso(first_work), "text": f"{mj['callsign']}, {mj['spotter']['callsign']}, you are visual, cleared into the work area.",
                     "text_fr": f"{mj['callsign']}, {mj['spotter']['callsign']}, visuel sur vous, autorisé dans la zone de travail."})
    spoken = {"good": ("good, oil turning grey behind you.", "bonne, le pétrole grisonne derrière vous."),
              "high": ("you were high, part of the swath is under-dosed.", "trop haut, une partie de la bande est sous-dosée."),
              "slow": ("you were slow, spray was cut.", "trop lent, l'épandage a été coupé."),
              "off_track": ("off the line, you left a gap.", "hors de l'axe, il reste une bande non traitée."),
              "partial": ("only part of the line was sprayed.", "une partie seulement de la ligne a été traitée.")}
    done_all = bool(last) and (last["ph"] == "done" or cur >= n)
    for p in passes:
        if p["flown"] and p["t_end"] and (p["n"] - 1 < cur or done_all) and p["code"] in spoken:
            en, frt = spoken[p["code"]]
            msgs.append({"t": _iso(p["t_end"]), "text": f"Pass {p['n']}, {en}", "text_fr": f"Passe {p['n']}, {frt}"})
    if done_all and flown:
        msgs.append({"t": _iso(last_spray or last["t"]), "text": "All passes flown. Climb out, good work.",
                     "text_fr": "Toutes les passes sont faites. Remontez, bon travail."})
    work_on = [{"pass": p["n"], "text": f"Pass {p['n']}: {p['note']}", "text_fr": f"Passe {p['n']} : {p['note_fr']}"}
               for p in sorted(flown, key=lambda p: p["in_tol"]) if p["code"] not in ("good", "flying")][:4]
    missed = [p["n"] for p in passes if not p["flown"]]
    if missed and flown and done_all:
        lst = ", ".join(map(str, missed[:8]))
        work_on.append({"pass": missed[0], "text": f"Not flown: pass {lst}", "text_fr": f"Non volée(s) : passe {lst}"})

    step = max(1, len(trail) // 1500)
    end = last_ground_after or (last["t"] if last else None)
    live = None
    if last:
        a, c = _local(fr, last["lat"], last["lon"])
        live = dict(last, along=round(a, 3), cross=round(c, 1), time=_iso(last["t"]),
                    elapsed_min=round((last["t"] - first_air) / 60000) if first_air is not None else None)
    return {
        "samples": len(samples), "live": live, "passes": passes, "current_pass": min(cur, n), "done": done_all,
        "geometry": {"len_nm": round(plen, 2), "cross": fr["cross"], "tol_m": tol, "swath_m": sp["swath_m"]},
        "trail": trail[::step] + (trail[-1:] if step > 1 else []),
        "totals": {"used_l": round(used), "left_l": max(0, round(sp["load_l"] - used)), "area_ha": round(on_nm * NM_M * sp["swath_m"] / 1e4),
                   "area_plan_ha": sp["area_ha"], "thick_pct": round(thick * 100), "passes_good": good, "passes_flown": len(flown),
                   "passes": n, "on_target_pct": round(100 * tol_nm / on_nm) if on_nm else None,
                   "ft_mean": round(sum(p["ft"] for p in acc) / secs) if flown else None,
                   "kt_mean": round(sum(p["kt"] for p in acc) / secs) if flown else None,
                   "station_min": round((last_spray - first_work) / 60000) if last_spray and first_work is not None else None,
                   "block_min": round((end - first_air) / 60000) if first_air is not None and end else None,
                   "wheels_up": _iso(first_air) if first_air is not None else None, "landed": last_ground_after is not None},
        "window": window, "safety": safety, "score": score, "grade": grade, "messages": msgs[::-1], "work_on": work_on,
    }
