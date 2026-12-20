# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build data/incidents.json from the three research files in research/.

Run from the repository root:  python tools/build_incidents.py

Game rules (docs/DECISIONS.md, 2026-12-20):
- two levels only: "dispersible" (window > 24 h) and "urgent" (window <= 24 h);
- oils that cannot be dispersed (HFO / IFO 380, gas oil, diesel, condensate) are rewritten with a dispersible oil
  (fresh IFO 180 or crude) and the scenario is flagged "adapted".
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "research"

# oil classes: label, window (h), density (t/m3)
OILS = {
    "light_crude": ("Light crude", 48, 0.84),
    "medium_crude": ("Medium crude", 24, 0.88),
    "ifo180": ("IFO 180 (fresh)", 6, 0.95),
}
LIGHT_GRADES = ("light crude", "light sweet", "light, sweet", "light paraffinic", "brent", "forties", "gullfaks", "ekofisk", "bonny", "es sider", "sweet", "jubilee", "marib light", "arab light",
                "azeri", "cpc", "murban", "statfjord", "oseberg", "johan", "tupi", "lula", "liza")
HEAVY = ("hfo", "heavy fuel", "ifo 380", "ifo380", "ifo-380", "no. 6", "no.6", "bunker c", "vlsfo", "lsfo",
         "fuel oil", "heavy crude", "bitumen", "residual", "merey")
LIGHT_PRODUCTS = ("condensate", "gas oil", "gasoil", "diesel", "mgo", "marine gas", "jet", "naphtha", "gasoline",
                  "kerosene")


def classify(text: str) -> tuple[str, str | None]:
    """Return (oil class, original kind if the oil had to be rewritten)."""
    t = text.lower()
    if "ifo 180" in t or "ifo180" in t:
        return "ifo180", None
    has_crude = any(k in t for k in ("crude", "blend", "brent", "forties", "gullfaks", "ekofisk", "es sider",
                                         "bonny", "basrah", "arab ", "murban", "marib", "suez", "dalia", "jubilee",
                                         "bonga", "flotta", "north slope", "urals"))
    if has_crude and any(k in t for k in HEAVY):
        return ("light_crude" if any(g in t for g in LIGHT_GRADES) else "medium_crude"), "mixed"
    heavy_crude = any(k in t for k in ("heavy crude", "bitumen", "merey", "maya-like heavy"))
    if heavy_crude or (any(k in t for k in HEAVY) and not has_crude):
        return "ifo180", "heavy"
    if any(k in t for k in LIGHT_PRODUCTS) and not has_crude:
        return "light_crude", "light_product"
    if "medium" in t:
        return "medium_crude", None
    if any(g in t for g in LIGHT_GRADES):
        return "light_crude", None
    return "medium_crude", None


REWRITE = {
    "mixed": [],
    "heavy": [(r"\b(heavy fuel oil|HFO|IFO ?380|IFO-380|No\. ?6 fuel oil|bunker C|fuel oil|VLSFO|LSFO)\b",
               "intermediate fuel oil (IFO 180)")],
    "light_product": [(r"\b(marine gas ?oil|gas ?oil|diesel|MGO|condensate|naphtha|jet fuel|gasoline|kerosene)\b",
                       "light crude")],
}


def rewrite(text: str, kind: str | None) -> str:
    if not kind or not text:
        return text or ""
    for pat, rep in REWRITE[kind]:
        text = re.sub(pat, rep, text, flags=re.I)
    return text


def rng(lo, hi):
    lo, hi = (lo or 0), (hi or lo or 0)
    return [int(lo), int(max(lo, hi))]


def norm(rec: dict, region: str) -> dict:
    lat = rec.get("lat", rec.get("centre_lat"))
    lon = rec.get("lon", rec.get("centre_lon"))
    oil_src = " ".join(str(rec.get(k) or "") for k in ("oil_type", "oil_grade"))
    cls, kind = classify(oil_src)
    label, window, dens = OILS[cls]
    if kind == "heavy":
        label = "IFO 180 (fresh) — adapted from heavy fuel oil"
    elif kind == "light_product":
        label = "Light crude — adapted from a light product"
    elif kind == "mixed":
        label = f"{label} cargo — adapted (fuel oil left out)"
    else:
        label = rec.get("oil_grade") or rec.get("oil_type") or label
    if "spill_volume_tonnes" in rec:
        vol = rng(*rec["spill_volume_tonnes"])
    else:
        vol = rng(rec.get("volume_tonnes_min"), rec.get("volume_tonnes_max"))
    route = None
    if rec.get("route_icao"):
        route = list(rec["route_icao"])
    elif isinstance(rec.get("deployment_route"), dict):
        route = list(rec["deployment_route"].get("stops") or []) or None
    rwy = (rec.get("runway_ft_verified") or rec.get("airport_runway_ft") or rec.get("runway_ft_approx"))
    sens = rec.get("environmental_sensitivities") or rec.get("sensitivities") or ""
    if isinstance(sens, list):
        sens = "; ".join(sens)
    pol = rec.get("dispersant_policy") or ""
    if isinstance(pol, dict):
        pol = "; ".join(f"{k}: {v}" for k, v in pol.items())
    src = rec.get("sources") or rec.get("source_urls") or []
    if isinstance(src, str):
        src = [src]
    return {
        "id": rec["id"],
        "region": region,
        "title": rewrite(rec.get("title", ""), kind),
        "area": rec.get("area_name") or rec.get("area") or "",
        "lat": round(float(lat), 2),
        "lon": round(float(lon), 2),
        "cause": rec.get("cause_type", ""),
        "oil_class": cls,
        "oil": label,
        "level": "urgent" if window <= 24 else "dispersible",
        "window_h": window,
        "density_t_m3": dens,
        "volume_t": vol,
        "adapted": bool(kind),
        "weather": rec.get("season_weather", ""),
        "sensitivities": sens,
        "coastal_state": rec.get("coastal_state", ""),
        "policy": pol,
        "airport": {"icao": rec.get("nearest_airport_icao", ""), "name": rec.get("nearest_airport_name", ""),
                    "runway_ft": int(rwy) if rwy else None},
        "route": route,
        "situation": rewrite(rec.get("briefing_situation", ""), kind),
        "sources": [s for s in src if isinstance(s, str)][:6],
        "confidence": rec.get("confidence", ""),
    }


def load(name: str):
    d = json.loads((RES / name).read_text(encoding="utf-8"))
    return d["scenarios"] if isinstance(d, dict) else d


def main() -> int:
    out = []
    for name, region in (("region_nw_europe.json", "nw_europe"),
                         ("region_med_africa_mideast.json", "med_africa_mideast"),
                         ("region_americas_asia.json", "americas_asia")):
        out += [norm(r, region) for r in load(name)]
    ids = [o["id"] for o in out]
    assert len(ids) == len(set(ids)), "duplicate incident ids"
    (ROOT / "data" / "incidents.json").write_text(
        json.dumps({"format": "oil-spill-727-incidents", "version": 1,
                    "note": "Simulation only - notional data - built from research/ by tools/build_incidents.py",
                    "incidents": out}, indent=1, ensure_ascii=False), encoding="utf-8")
    n_ad = sum(o["adapted"] for o in out)
    print(f"{len(out)} incidents, {n_ad} adapted, {sum(o['level'] == 'urgent' for o in out)} urgent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
