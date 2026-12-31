# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mission planning: weather, oil on the water, spray plan, sorties, route, timeline, weight and fuel, checks.

Everything is deterministic for a given (incident, start time, seed). Simulation only - notional data.
"""
from __future__ import annotations

import math
import random
import re
from datetime import datetime, timedelta, timezone

from . import geo
from . import units as units_mod
from .aircraft import AIRCRAFT as AC, LIMITS, SPRAY
from .data import airport, incident

DEFAULT_BASE = "EGMC"


def _beaufort(kt: float) -> int:
    for b, top in enumerate((1, 3, 6, 10, 16, 21, 27, 33, 40, 47, 55, 63)):
        if kt <= top:
            return b
    return 12


def _sea_state(kt: float) -> int:
    """Douglas sea state, rough match with the wind for an open-sea fetch."""
    return min(6, max(0, _beaufort(kt) - 1))


def weather(inc: dict, when: datetime, rng: random.Random) -> dict:
    lat = abs(inc["lat"])
    winter = when.month in (11, 12, 1, 2, 3) if inc["lat"] >= 0 else when.month in (5, 6, 7, 8, 9)
    base = 14 if winter and lat > 40 else 11
    wind = max(4, min(30, round(rng.gauss(base, 5))))
    wdir = round(rng.choice([rng.uniform(200, 290), rng.uniform(0, 360)]) / 10) * 10 % 360 or 360
    poor = rng.random() < 0.12                               # now and then the weather is the problem of the day
    vis = round(rng.uniform(3, 6) if poor else rng.uniform(6, 15), 0)
    ceil_ = int(round(rng.uniform(700, 1400) if poor else rng.uniform(1200, 3500), -2))
    sst = round(max(-1.0, min(31.0, 30 - lat * 0.4 - (2 if winter else 0) + rng.uniform(-1.5, 1.5))), 0)
    return {"wind_dir": int(wdir), "wind_kt": int(wind), "beaufort": _beaufort(wind), "sea_state": _sea_state(wind),
            "vis_km": vis, "ceiling_ft": ceil_, "sea_temp_c": sst, "notional": True}


def oil_on_water(inc: dict, rng: random.Random) -> dict:
    lo, hi = inc["volume_t"]
    spilled = round(rng.uniform(lo, max(lo, min(hi, lo * 4))), -1) or lo
    on_water_t = spilled * rng.uniform(0.15, 0.35)            # first response: part only reaches the sea so far
    m3 = on_water_t / inc["density_t_m3"]
    thick_frac = rng.uniform(0.45, 0.65)                     # Bonn code 4-5 share (targets)
    thick_m3 = m3 * thick_frac
    thick_km2 = thick_m3 / SPRAY["thick_um"]                 # 1 um = 1 m3/km2
    return {"spilled_t": int(spilled), "on_water_m3": round(m3), "thick_m3": round(thick_m3),
            "thick_km2": round(thick_km2, 1), "thick_bonn": "4-5", "drift_dir": None, "drift_kt": 0.0}


def spray_plan(thick_m3: float) -> dict:
    need_l = thick_m3 * 1000 * SPRAY["dor"]
    pass_m = SPRAY["pass_nm"] * 1852
    pass_ha = pass_m * AC["swath_m"] / 1e4
    l_per_pass = pass_ha * SPRAY["rate_l_ha"]
    full_passes = max(1, round(AC["payload_l"] / l_per_pass))
    sorties = max(1, math.ceil(need_l / AC["payload_l"]))
    first_load = min(AC["payload_l"], need_l)
    passes = max(1, min(full_passes, math.ceil(first_load / l_per_pass)))
    pass_min = SPRAY["pass_nm"] / AC["spray_kt"] * 60
    on_station = SPRAY["setup_min"] + passes * pass_min + (passes - 1) * AC["u_turn_min"]
    return {"dispersant_need_l": int(round(need_l, -2)), "sorties_needed": sorties, "passes": passes,
            "pass_nm": SPRAY["pass_nm"], "swath_m": AC["swath_m"], "l_per_pass": int(round(l_per_pass)),
            "load_l": int(min(AC["payload_l"], round(passes * l_per_pass, -1))),
            "area_ha": int(round(passes * pass_ha)), "on_station_min": int(round(on_station)),
            "dor": SPRAY["dor"], "rate_l_ha": SPRAY["rate_l_ha"]}


def for_sortie(sp: dict, k: int) -> dict:
    """The spray plan of sortie k: full loads first, the last sortie carries what is left."""
    if k <= 1:
        return dict(sp, sortie=1)
    pass_ha = SPRAY["pass_nm"] * 1852 * AC["swath_m"] / 1e4
    left = max(sp["l_per_pass"], sp["dispersant_need_l"] - (k - 1) * sp["passes"] * sp["l_per_pass"])
    passes = max(1, min(sp["passes"], math.ceil(left / sp["l_per_pass"])))
    pass_min = SPRAY["pass_nm"] / AC["spray_kt"] * 60
    return dict(sp, sortie=k, passes=passes, load_l=int(min(AC["payload_l"], round(passes * sp["l_per_pass"], -1))),
                area_ha=int(round(passes * pass_ha)),
                on_station_min=int(round(SPRAY["setup_min"] + passes * pass_min + (passes - 1) * AC["u_turn_min"])))


def next_daylight(site, earliest: datetime, length: timedelta):
    """First daylight period (with margins) that holds the whole spray period, from `earliest` on."""
    m = timedelta(minutes=LIMITS["daylight_margin_min"])
    for k in range(-1, 4):
        d = (earliest + timedelta(days=k)).date()
        rise, sset = geo.sun_times_utc(site, d)
        if not rise:
            return earliest, None, None
        start = max(earliest, rise + m)
        if start + length <= sset - m:
            return start, rise, sset
    return earliest, None, None


def sortie_radius_nm(on_station_min: float) -> float:
    """Farthest work area for one sortie: endurance minus time on station, climb/descent (2 x 10 min) and taxi."""
    return max(0.0, (AC["endurance_h"] * 60 - on_station_min - 35) / 120 * AC["transit_kt"])


def racetrack(center, heading: float, passes: int, pass_nm: float, swath_m: float):
    """Passes flown into wind (heading = wind direction), side by side one swath apart, first pass on the left."""
    out = []
    half = pass_nm / 2
    for i in range(passes):
        off_nm = (i - (passes - 1) / 2) * swath_m / 1852
        mid = geo.destination(center, (heading + 90) % 360, off_nm) if off_nm >= 0 else \
            geo.destination(center, (heading - 90) % 360, -off_nm)
        start = geo.destination(mid, (heading + 180) % 360, half)
        end = geo.destination(mid, heading, half)
        out.append((start, end))
    return out


def _legs(points: list[str]):
    legs = []
    for a, b in zip(points, points[1:]):
        pa, pb = airport(a), airport(b)
        d = geo.dist_nm((pa["lat"], pa["lon"]), (pb["lat"], pb["lon"]))
        legs.append({"from": a, "to": b, "nm": int(round(d)), "boom_ok": d <= AC["boom_range_nm"],
                     "min": int(round(d / AC["transit_kt"] * 60 + 15))})
    return legs


def plan_mission(iid: str, alert_utc: datetime | None = None, seed: int = 1, base: str = DEFAULT_BASE,
                 callsign: str = "BROADSWORD 27A", sortie: int = 1, units: str = "metric") -> dict:
    inc = incident(iid)
    rng = random.Random(f"{iid}-{seed}")
    alert = (alert_utc or datetime.now(timezone.utc).replace(hour=9, minute=0, second=0, microsecond=0))
    if alert.tzinfo is None:
        alert = alert.replace(tzinfo=timezone.utc)
    site = (inc["lat"], inc["lon"])
    wx = weather(inc, alert, rng)
    oil = oil_on_water(inc, rng)
    oil["drift_dir"] = int((wx["wind_dir"] + 180) % 360)      # oil drifts downwind (about 3 % of the wind)
    oil["drift_kt"] = round(0.03 * wx["wind_kt"] + 0.3, 1)
    sp = spray_plan(oil["thick_m3"])
    spill_time = alert - timedelta(minutes=rng.randint(45, 150))
    continuous = bool(re.search(r"blowout|well|riser|pipeline|leak|continuous|seep", inc["cause"], re.I))
    still_leaking = bool(re.search(r"ground|aground|collision|breach|hull|tanker|damage|sink|fpso|terminal|sts|"
                                   r"transfer|bunker|storm|hurricane|typhoon|explosion|fire", inc["cause"] + " " +
                                   inc["title"], re.I))
    window_close = spill_time + timedelta(hours=inc["window_h"])

    # Where the sorties fly from: the home base, or a forward base after a deployment.
    home = airport(base)
    radius = sortie_radius_nm(sp["on_station_min"])
    d_home = geo.dist_nm((home["lat"], home["lon"]), site)
    deployment = None
    if d_home <= radius:
        op = home
    else:
        op = airport(inc["airport"]["icao"] or base)
        if geo.dist_nm((op["lat"], op["lon"]), site) > radius:
            op = _nearest_base(site) or op
        stops = list(inc["route"] or [base, op["icao"]])
        if stops[0] != base:
            stops = [base] + stops
        if stops[-1] != op["icao"]:
            stops.append(op["icao"])
        legs = _legs(stops)
        hours = sum(l["nm"] / AC["transit_kt"] + 0.25 for l in legs) + 0.75 * (len(legs) - 1)
        deployment = {"stops": stops, "legs": legs, "total_nm": sum(l["nm"] for l in legs),
                      "block_h": round(hours, 1), "ferry_legs": [l for l in legs if not l["boom_ok"]]}
    d_op = geo.dist_nm((op["lat"], op["lon"]), site)
    transit_min = d_op / AC["transit_kt"] * 60 + 10           # + climb / descent

    # Timeline (UTC): ready time, then the first daylight slot that fits the whole spray period
    ready = alert + timedelta(hours=AC["activation_h"])
    rest = None
    if deployment:
        ready += timedelta(hours=deployment["block_h"]) + timedelta(minutes=AC["turnaround_min"])
        if deployment["block_h"] > 8:                         # crew rest after a long deployment (notional)
            rest = 10
            ready += timedelta(hours=rest)
        deployment["crew_rest_h"] = rest
    # Sortie 1, then the next ones: each takes off one turnaround after the landing before it, in daylight.
    sortie = max(1, min(int(sortie), sp["sorties_needed"], 20))
    sp1, first, landing = sp, None, None
    for k in range(1, sortie + 1):
        sp = for_sortie(sp1, k)
        spray_len = timedelta(minutes=sp["on_station_min"])
        earliest = ready if k == 1 else landing + timedelta(minutes=AC["turnaround_min"])
        on_station, rise, sset = next_daylight(site, earliest + timedelta(minutes=transit_min), spray_len)
        wheels_up = on_station - timedelta(minutes=transit_min)
        off_station = on_station + spray_len
        landing = off_station + timedelta(minutes=transit_min)
        if k == 1:
            first = (wheels_up, landing, sset, on_station)
    # Sortie k works the next strip of the slick, which has drifted downwind since the first one.
    work = site
    if sortie > 1:
        drift_nm = oil["drift_kt"] * (on_station - first[3]).total_seconds() / 3600
        work = geo.destination(site, oil["drift_dir"], drift_nm)
        work = geo.destination(work, (wx["wind_dir"] + 90) % 360, (sortie - 1) * sp1["passes"] * sp["swath_m"] / 1852)

    # Spray geometry: passes into wind over the thick part of the slick
    heading = float(wx["wind_dir"] % 360)
    passes = racetrack(work, heading, sp["passes"], sp["pass_nm"], sp["swath_m"])
    first_start = passes[0][0]
    ip = geo.destination(first_start, (heading + 180) % 360, 5.0)
    wpts = [{"id": "IP", "name": "Initial point", "pos": ip, "alt_ft": AC["ip_ft"], "action": "Configure for spray"}]
    for n, (s, e) in enumerate(passes, 1):
        wpts.append({"id": f"P{n:02d}S", "name": f"Pass {n} start", "pos": s, "alt_ft": AC["spray_ft"],
                     "action": "Spray on"})
        wpts.append({"id": f"P{n:02d}E", "name": f"Pass {n} end", "pos": e, "alt_ft": AC["turn_ft"],
                     "action": "Spray off, turn" if n < len(passes) else "Spray off, climb for transit"})

    # Weight and fuel (notional burns)
    spray_h = sp["on_station_min"] / 60
    trip_kg = 2 * transit_min / 60 * AC["burn_transit_kg_h"] + spray_h * AC["burn_low_kg_h"]
    fuel_kg = trip_kg + AC["taxi_kg"] + (AC["reserve_min"] + AC["alternate_min"]) / 60 * AC["burn_transit_kg_h"]
    fuel_kg = int(math.ceil(fuel_kg / 100) * 100)
    disp_kg = int(sp["load_l"] * AC["dispersant_density"])
    tow = AC["oew_kg"] + AC["crew_kg"] + disp_kg + fuel_kg
    block_min = 2 * transit_min + sp["on_station_min"] + 15

    # Further sorties possible before the window closes and before sunset
    turn = timedelta(minutes=AC["turnaround_min"])
    sortie_len = first[1] - first[0]
    possible, t = 1, first[1]
    end_limit = first[2] if continuous else (min(window_close, first[2]) if first[2] else window_close)
    while possible < sp["sorties_needed"] and t + turn + sortie_len - timedelta(minutes=transit_min) <= end_limit:
        possible += 1
        t = t + turn + sortie_len

    if not continuous and still_leaking and off_station > window_close:
        continuous = True                                     # the damaged ship or plant keeps releasing fresh oil
    checks = _checks(inc, wx, sp, op, fuel_kg, tow, block_min, on_station, off_station, window_close, rise, sset,
                     deployment, d_op, radius, continuous, units)
    alternates = _alternates(op, site)
    return {
        "format": "oil-spill-727-mission", "version": 1,
        "id": f"{alert:%y}-{rng.randint(1000, 9999)}", "seed": seed, "callsign": callsign,
        "incident": inc, "weather": wx, "oil": oil, "spray": sp,
        "base": {"icao": home["icao"], "name": home["name"], "runway_ft": home["runway_ft"]},
        "operating_base": {"icao": op["icao"], "name": op["name"], "runway_ft": op["runway_ft"],
                           "lat": op["lat"], "lon": op["lon"]},
        "deployment": deployment, "home_nm": int(round(d_home)), "site": work, "sortie": sortie, "units": units, "dist_nm": int(round(d_op)), "sortie_radius_nm": int(radius),
        "heading": int(heading) or 360, "waypoints": wpts, "alternates": alternates,
        "times": {"spill": spill_time, "alert": alert, "wheels_up": wheels_up, "on_station": on_station,
                  "off_station": off_station, "landing": landing, "window_close": window_close,
                  "sunrise": rise, "sunset": sset},
        "transit_min": int(round(transit_min)), "block_min": int(round(block_min)),
        "weights": {"fuel_kg": fuel_kg, "dispersant_kg": disp_kg, "tow_kg": int(tow), "mtow_kg": AC["mtow_kg"]},
        "sorties_possible": possible, "checks": checks, "continuous_release": continuous,
        "spotter": {"callsign": "SPOTTER 1", "type": "Piper Navajo", "height": "about 2,000 ft above the work area"},
        "frequencies": {"work_area": "123.450", "note": "notional"},
    }


def _nearest_base(site):
    from .data import airports
    best = None
    for a in airports().values():
        if a["runway_ft"] < AC["min_runway_ft"] or len(a["icao"]) != 4:
            continue
        d = geo.dist_nm(site, (a["lat"], a["lon"]))
        if best is None or d < best[0]:
            best = (d, a)
    return best[1] if best else None


def _alternates(op: dict, site) -> list[dict]:
    from .data import airports
    cand = []
    for a in airports().values():
        if a["icao"] == op["icao"] or a["runway_ft"] < AC["min_runway_ft"] or len(a["icao"]) != 4:
            continue
        d = geo.dist_nm((op["lat"], op["lon"]), (a["lat"], a["lon"]))
        if d < 250:
            cand.append((d, a))
    cand.sort(key=lambda x: x[0])
    return [{"icao": a["icao"], "name": a["name"], "runway_ft": a["runway_ft"], "nm": int(round(d))}
            for d, a in cand[:2]]


def _checks(inc, wx, sp, op, fuel_kg, tow, block_min, on_station, off_station, window_close, rise, sset,
            deployment, d_op, radius, continuous, units="metric") -> list[dict]:
    c = []
    W, wu = (lambda v: units_mod.kg(v, units)[0]), units_mod.kg(0, units)[1]

    def add(key, ok, text, fr, level="fail"):
        c.append({"key": key, "status": "ok" if ok else level, "text": text, "text_fr": fr})

    def n(v):
        return f"{v:,.0f}".replace(",", " ")

    add("wind", wx["wind_kt"] <= LIMITS["wind_max_kt"], f"Wind {wx['wind_kt']} kt (max {LIMITS['wind_max_kt']})",
        f"Vent {wx['wind_kt']} kt (max {LIMITS['wind_max_kt']})")
    mix = wx["wind_kt"] >= LIMITS["wind_min_kt"] and wx["sea_state"] >= LIMITS["sea_state_min"]
    add("mixing", mix, f"Sea state {wx['sea_state']}: {'enough' if mix else 'little'} mixing energy",
        f"État de la mer {wx['sea_state']} : {'assez' if mix else 'peu'} de brassage", "warn")
    add("visibility", wx["vis_km"] >= LIMITS["vis_min_km"], f"Visibility {wx['vis_km']:.0f} km (min 5)",
        f"Visibilité {wx['vis_km']:.0f} km (min 5)")
    add("ceiling", wx["ceiling_ft"] >= LIMITS["ceiling_min_ft"], f"Ceiling {wx['ceiling_ft']:,} ft (min 1,000)",
        f"Plafond {n(wx['ceiling_ft'])} ft (min 1 000)")
    if rise and sset:
        m = timedelta(minutes=LIMITS["daylight_margin_min"])
        add("daylight", on_station >= rise + m and off_station <= sset - m,
            f"Daylight: on station {on_station:%H%M}Z-{off_station:%H%M}Z, sunset {sset:%H%M}Z",
            f"Jour : sur zone {on_station:%H%M}Z-{off_station:%H%M}Z, coucher du soleil {sset:%H%M}Z")
    else:
        add("daylight", False, "No sunrise or sunset at this date and latitude",
            "Pas de lever ni de coucher du soleil à cette date et cette latitude", "warn")
    if continuous:
        add("window", True, f"Continuous release: fresh oil keeps surfacing ({inc['window_h']} h window per batch)",
            f"Fuite continue : du pétrole frais remonte toujours (fenêtre de {inc['window_h']} h par arrivée)")
    else:
        add("window", off_station <= window_close,
            f"Dispersibility window closes {window_close:%d %H%M}Z ({inc['window_h']} h after the spill)",
            f"La fenêtre de dispersion ferme le {window_close:%d à %H%M}Z ({inc['window_h']} h après la fuite)")
    add("radius", d_op <= radius, f"Work area {d_op:.0f} NM from {op['icao']} (sortie radius {radius:.0f} NM)",
        f"Zone de travail à {d_op:.0f} NM de {op['icao']} (rayon d'une sortie {radius:.0f} NM)")
    add("runway", op["runway_ft"] >= AC["min_runway_ft"], f"{op['icao']} runway {op['runway_ft']:,} ft (min 6,000)",
        f"Piste de {op['icao']} {n(op['runway_ft'])} ft (min 6 000)")
    add("fuel", fuel_kg <= AC["max_fuel_kg"], f"Fuel {W(fuel_kg):,.0f} {wu} (max {W(AC['max_fuel_kg']):,.0f})",
        f"Carburant {n(W(fuel_kg))} {wu} (max {n(W(AC['max_fuel_kg']))})")
    add("mtow", tow <= AC["mtow_kg"], f"Take-off weight {W(tow):,.0f} {wu} (max {W(AC['mtow_kg']):,.0f})",
        f"Masse au décollage {n(W(tow))} {wu} (max {n(W(AC['mtow_kg']))})")
    add("endurance", block_min / 60 <= AC["endurance_h"], f"Sortie {block_min / 60:.1f} h (endurance 3.6 h)",
        f"Sortie de {block_min / 60:.1f} h (autonomie 3,6 h)".replace(".", ",", 1))
    if deployment:
        nf = len(deployment["ferry_legs"])
        add("deployment", not nf,
            f"Deployment {deployment['total_nm']:,} NM in {len(deployment['legs'])} legs"
            + (f"; {nf} leg(s) over 1,400 NM need the ferry configuration" if nf else ""),
            f"Déploiement de {n(deployment['total_nm'])} NM en {len(deployment['legs'])} étapes"
            + (f" ; {nf} étape(s) de plus de 1 400 NM à faire sans les rampes" if nf else ""), "warn")
    state = inc["coastal_state"] or "coastal state"
    add("approval", False, f"Dispersant approval: {state} (see briefing)",
        f"Autorisation d'emploi du dispersant : {state} (voir le briefing)", "warn")
    return c
