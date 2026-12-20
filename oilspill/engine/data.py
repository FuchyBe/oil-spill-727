# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Incident library and airports."""
from __future__ import annotations

import csv
from functools import lru_cache

from ..paths import AIR, DATA, load_json, open_text


@lru_cache(maxsize=1)
def incidents() -> list[dict]:
    return load_json(DATA / "incidents.json")["incidents"]


def incident(iid: str) -> dict:
    for i in incidents():
        if i["id"] == iid:
            return i
    raise KeyError(f"unknown incident {iid}")


@lru_cache(maxsize=1)
def airports() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for a in csv.DictReader(open_text(AIR / "airports.csv")):
        out[a["ident"]] = {"icao": a["ident"], "name": a["name"], "lat": float(a["latitude_deg"]),
                           "lon": float(a["longitude_deg"]), "elev_ft": int(float(a["elevation_ft"] or 0)),
                           "country": a["iso_country"], "runway_ft": 0, "runways": []}
    for r in csv.DictReader(open_text(AIR / "runways.csv")):
        a = out.get(r["airport_ident"])
        if not a or r.get("closed") == "1":
            continue
        ln = int(float(r["length_ft"] or 0))
        a["runways"].append({"ids": (r["le_ident"], r["he_ident"]), "length_ft": ln})
        a["runway_ft"] = max(a["runway_ft"], ln)
    for icao, e in load_json(AIR / "extra_airports.json").items():
        if not icao.startswith("_") and icao not in out:
            out[icao] = {"icao": icao, "name": e["name"], "lat": e["lat"], "lon": e["lon"], "elev_ft": 0,
                         "country": "", "runway_ft": e["runway_ft"], "runways": []}
    return out


def airport(icao: str) -> dict:
    a = airports().get(icao)
    if not a:
        raise KeyError(f"unknown airport {icao}")
    return a
