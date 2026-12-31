# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exports: MSFS flight plan (.pln), SimBrief link, INS waypoint page, add-on style waypoint table."""
from __future__ import annotations

from urllib.parse import urlencode
from xml.sax.saxutils import escape

from . import geo
from .aircraft import AIRCRAFT as AC


def _route_points(m: dict) -> list[dict]:
    op = m["operating_base"]
    apt = {"id": op["icao"], "name": op["name"], "pos": (op["lat"], op["lon"]), "alt_ft": 0, "airport": True}
    return [apt] + m["waypoints"] + [dict(apt)]


def pln(m: dict) -> str:
    """MSFS flight plan: base -> IP -> passes -> base. Pass points keep second-level precision."""
    pts = _route_points(m)
    op = m["operating_base"]
    cruise = AC["transit_fl"] * 100
    title = f"{m['callsign']} {m['incident']['id']} spray mission"
    wp = []
    for p in pts:
        kind = "Airport" if p.get("airport") else "User"
        ident = p["id"][:8]
        icao = f"<ICAO><ICAOIdent>{escape(ident)}</ICAOIdent></ICAO>" if p.get("airport") else ""
        wp.append(f'    <ATCWaypoint id="{escape(ident)}">\n'
                  f"      <ATCWaypointType>{kind}</ATCWaypointType>\n"
                  f"      <WorldPosition>{geo.fmt_pln(p['pos'], p['alt_ft'])}</WorldPosition>\n"
                  f"      {icao}\n"
                  f"    </ATCWaypoint>")
    pos = geo.fmt_pln((op["lat"], op["lon"]), 0)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<SimBase.Document Type="AceXML" version="1,0">
  <Descr>AceXML Document</Descr>
  <FlightPlan.FlightPlan>
    <Title>{escape(title)}</Title>
    <FPType>VFR</FPType>
    <RouteType>LowAlt</RouteType>
    <CruisingAlt>{cruise}</CruisingAlt>
    <DepartureID>{op['icao']}</DepartureID>
    <DepartureLLA>{pos}</DepartureLLA>
    <DestinationID>{op['icao']}</DestinationID>
    <DestinationLLA>{pos}</DestinationLLA>
    <Descr>{escape(title)} - simulation only, notional data</Descr>
    <DepartureName>{escape(op['name'])}</DepartureName>
    <DestinationName>{escape(op['name'])}</DestinationName>
    <AppVersion><AppVersionMajor>12</AppVersionMajor><AppVersionBuild>282174</AppVersionBuild></AppVersion>
{chr(10).join(wp)}
  </FlightPlan.FlightPlan>
</SimBase.Document>
"""


def simbrief_url(m: dict) -> str:
    """SimBrief custom-flight link. Lat/lon in SimBrief keeps whole minutes (about 1 NM), so the route holds the IP
    and the centre of the work area; the passes go into the FMS from the .pln or the INS page."""
    op = m["operating_base"]["icao"]
    route = f"{geo.fmt_simbrief(m['waypoints'][0]['pos'])} {geo.fmt_simbrief(m['site'])}"
    alt = m["alternates"][0]["icao"] if m["alternates"] else ""
    q = {"orig": op, "dest": op, "altn": alt, "type": AC["type"], "route": route, "fl": AC["transit_fl"] * 100,
         "callsign": m["callsign"].replace(" ", ""), "manualrmk": "SPRAY MISSION - SIMULATION ONLY"}
    return "https://dispatch.simbrief.com/options/custom?" + urlencode(q)


def leg_url(m: dict, i: int) -> str:
    """SimBrief link for one leg of the deployment (airport to airport)."""
    leg = m["deployment"]["legs"][i]
    q = {"orig": leg["from"], "dest": leg["to"], "type": AC["type"], "fl": AC["transit_fl"] * 100,
         "callsign": m["callsign"].replace(" ", ""),
         "manualrmk": "DEPLOYMENT FLIGHT - SIMULATION ONLY" + ("" if leg["boom_ok"] else " - SPRAY BOOMS REMOVED")}
    return "https://dispatch.simbrief.com/options/custom?" + urlencode(q)


def waypoint_rows(m: dict) -> list[dict]:
    """Rows like the 727 add-on's own mission table: waypoint, name, altitude, action."""
    op = m["operating_base"]
    rows = [{"point": f"{op['icao']}", "name": f"Take-off {op['name']}", "alt": "0 ft",
             "action": f"Transit FL{AC['transit_fl']:03d}, {AC['transit_kt']} kt max"}]
    for w in m["waypoints"]:
        rows.append({"point": geo.fmt_dmss(w["pos"]), "name": w["name"], "alt": f"{w['alt_ft']:,} ft",
                     "action": w["action"]})
    rows.append({"point": op["icao"], "name": f"Landing {op['name']}", "alt": "0 ft", "action": "Check active runway"})
    return rows


def ins_page(m: dict) -> str:
    """INS waypoint page: nine points per load, degrees and decimal minutes."""
    lines = [f"INS WAYPOINTS - {m['callsign']} - mission {m['id']} - simulation only", ""]
    pts = m["waypoints"]
    for load in range(0, len(pts), 9):
        lines.append(f"LOAD {load // 9 + 1}")
        for n, w in enumerate(pts[load:load + 9], 1):
            lines.append(f"  {n}  {geo.fmt_ins(w['pos'])}   {w['id']:<5} {w['alt_ft']:>5} ft  {w['action']}")
        lines.append("")
    return "\n".join(lines)
