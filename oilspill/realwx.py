# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real weather near the work area: public METARs from aviationweather.gov (HTTPS, can be switched off in the
settings), checked against the mission limits; and the scenario weather written as an MSFS 2024 preset (.WPR)."""
from __future__ import annotations

import json
import math
import os
import re
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

from . import core
from .engine import geo
from .engine.aircraft import LIMITS

HOST = "aviationweather.gov"
RADIUS_NM = 150
MAX_AGE_MIN = 180
_cache: dict = {}


class _SameHost(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith(f"https://{HOST}/"):
            raise OSError("redirect to another host refused")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _get(lat0: float, lon0: float, lat1: float, lon1: float) -> list:
    """The METARs inside a box. Nothing about the user or the mission is sent: only the four numbers."""
    url = f"https://{HOST}/api/site/metar?bbox={lat0:.1f},{lon0:.1f},{lat1:.1f},{lon1:.1f}&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": f"oil-spill-727/{core.VERSION} (flight simulator game)"})
    with urllib.request.build_opener(_SameHost).open(req, timeout=8) as r:
        data = json.loads(r.read(2_000_000) or b"[]")
    return data if isinstance(data, list) else []


def _f(v):
    try:
        return float(str(v).rstrip("+"))
    except (TypeError, ValueError):
        return None


def station(rec: dict, site, now: float) -> dict | None:
    """One METAR as the app uses it; None when it is too old, too far or unreadable."""
    lat, lon, obs = _f(rec.get("lat")), _f(rec.get("lon")), _f(rec.get("obsTime"))
    if lat is None or lon is None or obs is None:
        return None
    nm, age = geo.dist_nm(site, (lat, lon)), (now - obs) / 60
    if nm > RADIUS_NM or not -30 <= age <= MAX_AGE_MIN:
        return None
    vis = _f(rec.get("visib"))
    bases = [_f(c.get("base")) for c in rec.get("clouds") or [] if isinstance(c, dict) and str(c.get("cover")) in ("BKN", "OVC", "OVX")]
    bases = [b for b in bases if b is not None]
    wind, gust, wdir = _f(rec.get("wspd")), _f(rec.get("wgst")), _f(rec.get("wdir"))
    s = {"icao": re.sub(r"[^A-Z0-9]", "", str(rec.get("icaoId", "")).upper())[:4], "name": str(rec.get("name", ""))[:40],
         "nm": round(nm), "age_min": max(0, round(age)), "wind_dir": None if wdir is None else int(wdir) % 360 or 360,
         "wind_kt": None if wind is None else round(wind), "gust_kt": None if gust is None else round(gust),
         "vis_km": None if vis is None else round(min(vis * 1.609, 10.0), 1), "vis_more": str(rec.get("visib", "")).endswith("+") or (vis or 0) * 1.609 > 10,
         "ceiling_ft": round(min(bases)) if bases else None, "raw": str(rec.get("rawOb", ""))[:200]}
    bad = []
    if s["wind_kt"] is not None and s["wind_kt"] > LIMITS["wind_max_kt"]:
        bad.append("wind")
    if s["vis_km"] is not None and not s["vis_more"] and s["vis_km"] < LIMITS["vis_min_km"]:
        bad.append("vis")
    if s["ceiling_ft"] is not None and s["ceiling_ft"] < LIMITS["ceiling_min_ft"]:
        bad.append("ceiling")
    s["bad"] = bad
    s["known"] = s["wind_kt"] is not None and s["vis_km"] is not None
    return s if s["icao"] else None


def check(mj: dict, now: float | None = None) -> dict:
    """Real weather against the limits. status: off | none | error | ok; verdict: go | nogo | unknown."""
    lim = {"wind_max_kt": LIMITS["wind_max_kt"], "vis_min_km": LIMITS["vis_min_km"], "ceiling_min_ft": LIMITS["ceiling_min_ft"]}
    out = {"status": "off", "verdict": "unknown", "stations": [], "limits": lim, "radius_nm": RADIUS_NM}
    if not core.load_settings()["real_weather"]:
        return out
    site, now = tuple(mj["site"]), now or time.time()
    key = (round(site[0], 1), round(site[1], 1))
    hit = _cache.get(key)
    if not hit or now - hit[0] > 600:
        try:
            dlon = min(8.0, 2.5 / max(0.2, math.cos(math.radians(site[0]))))
            hit = _cache[key] = (now, _get(site[0] - 2.5, site[1] - dlon, site[0] + 2.5, site[1] + dlon))
        except (OSError, ValueError):
            return dict(out, status="error")
    rows = sorted((s for s in (station(r, site, now) for r in hit[1][:400] if isinstance(r, dict)) if s), key=lambda s: s["nm"])
    rows = [s for s in rows if s["known"]][:3]
    if not rows:
        return dict(out, status="none")
    return dict(out, status="ok", stations=rows, verdict="nogo" if rows[0]["bad"] else "go")


# ---------------------------------------------------------------- scenario weather for MSFS 2024
def wpr(mj: dict) -> str:
    """The mission's own weather as an MSFS 2024 weather preset: three cloud layers (the simulator wants three),
    wind at the surface and aloft. Visibility has no field of its own: it is approximated with the haze."""
    wx, ft = mj["weather"], 0.3048
    base = wx["ceiling_ft"] * ft
    haze = 1.0 if wx["vis_km"] >= 15 else 2.0 if wx["vis_km"] >= 10 else 3.0 if wx["vis_km"] >= 7 else 4.5 if wx["vis_km"] >= 5 else 6.0
    v = lambda tag, val, unit: f'    <{tag} Value="{val:.3f}" Unit="{unit}"/>\n'
    clouds = "".join(
        "    <CloudLayer>\n  " + v("CloudLayerDensity", d, "(0 - 1)") + "  " + v("CloudLayerAltitudeBot", b, "m") + "  " +
        v("CloudLayerAltitudeTop", t, "m") + "  " + v("CloudLayerScattering", 0.0, "(0 - 1)") + "    </CloudLayer>\n"
        for d, b, t in ((0.75, base, base + 700), (0.0, base + 2500, base + 3000), (0.0, base + 6000, base + 6500)))
    winds = "".join(
        "    <WindLayer>\n  " + v("WindLayerAltitude", alt, "m") + "  " + v("WindLayerAngle", wx["wind_dir"] % 360, "degrees") + "  " +
        v("WindLayerSpeed", kt, "knts") + "    </WindLayer>\n"
        for alt, kt in ((0, wx["wind_kt"]), (900, wx["wind_kt"] * 1.4), (3000, wx["wind_kt"] * 1.9)))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<SimBase.Document Type="WeatherPreset" version="1,3">\n'
            "  <Descr>AceXML Document</Descr>\n  <WeatherPreset.Preset>\n"
            f"    <Name>{escape(preset_name(mj))}</Name>\n    <Order>90</Order>\n    <IsAltitudeAMGL>False</IsAltitudeAMGL>\n"
            + clouds + winds + v("MSLPressure", 101325.0, "Pa") + v("MSLTemperature", wx["sea_temp_c"] + 1 + 273.15, "K")
            + v("AerosolDensity", haze, "(0 - 1)") + v("Precipitations", 0.0, "mm/h") + v("SnowCover", 0.0, "m")
            + v("ThunderstormIntensity", 0.0, "(0 - 1)") + "  </WeatherPreset.Preset>\n</SimBase.Document>\n")


def preset_name(mj: dict) -> str:
    return f"OilSpill727 {re.sub(r'[^A-Za-z0-9-]', '', mj['id'])}"


def msfs_preset_dirs() -> list[Path]:
    """The weather preset folders of MSFS 2024 found on this PC (Steam and Microsoft Store installs)."""
    out = []
    for env, sub in (("APPDATA", "Microsoft Flight Simulator 2024/Weather"),
                     ("LOCALAPPDATA", "Packages/Microsoft.Limitless_8wekyb3d8bbwe/LocalState/Weather")):
        root = os.environ.get(env)
        if root and (Path(root) / sub).is_dir():
            out.append(Path(root) / sub / "Presets")
    return out


def write_wpr(m: dict, mj: dict) -> dict:
    """Write the preset in the mission folder and, when MSFS 2024 is found, in its weather presets."""
    name, text = preset_name(mj) + ".WPR", wpr(mj)
    f = core.mission_folder(m) / name
    f.write_text(text, encoding="utf-8")
    done = 0
    for d in msfs_preset_dirs():
        try:
            d.mkdir(exist_ok=True)
            (d / name).write_text(text, encoding="utf-8")
            done += 1
        except OSError:
            pass
    return {"file": str(f), "name": preset_name(mj), "in_msfs": done > 0}
