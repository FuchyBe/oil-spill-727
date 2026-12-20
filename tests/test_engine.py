# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import pytest

from oilspill.engine import briefing, exports, geo
from oilspill.engine.aircraft import AIRCRAFT as AC
from oilspill.engine.data import airport, incidents
from oilspill.engine.mission import plan_mission, spray_plan

T0 = datetime(2026, 12, 20, 11, 5, tzinfo=timezone.utc)


def test_library_two_levels_only():
    inc = incidents()
    assert len(inc) == 74
    assert {i["level"] for i in inc} == {"dispersible", "urgent"}
    for i in inc:
        assert (i["level"] == "urgent") == (i["window_h"] <= 24)
        assert i["window_h"] > 0, "no non-dispersible oil in the game"
        assert -90 <= i["lat"] <= 90 and -180 <= i["lon"] <= 180


def test_no_undispersible_oil_left_unadapted():
    for i in incidents():
        o = i["oil"].lower()
        if "ifo 380" in o or "hfo" in o or "condensate" in o:
            assert i["adapted"] or "crude" in o or "ifo 180" in o, i["id"]


def test_every_airport_known():
    for i in incidents():
        for icao in [i["airport"]["icao"]] + list(i["route"] or []):
            assert airport(icao)["lat"]


def test_geo_formats():
    p = (52.505, 2.4553)
    assert geo.fmt_dmss(p) == "523018N0022719E"
    assert geo.fmt_simbrief((51.6667, -5.0)) == "5140N00500W"
    assert re.match(r"N51 \d\d\.\d W005 \d\d\.\d", geo.fmt_ins((51.65, -5.3)))
    assert geo.fmt_pln((51.5, -5.25), 150).startswith('N51° 30\' 0.00",W5° 15\' 0.00",+000150.00')
    assert abs(geo.dist_nm((51.0, 1.0), (52.0, 1.0)) - 60.0) < 0.2


def test_sun_times_reasonable():
    rise, sset = geo.sun_times_utc((51.57, 0.70), datetime(2026, 12, 20).date())
    assert 7 <= rise.hour <= 8 and 15 <= sset.hour <= 16


def test_spray_plan_numbers():
    sp = spray_plan(600)                      # 600 m3 of thick oil
    assert sp["dispersant_need_l"] == 30000   # 1:20
    assert sp["sorties_needed"] == 2
    assert sp["passes"] == 12                 # 15,000 L at 50 L/ha on 4 NM x 33.5 m passes
    assert 60 <= sp["on_station_min"] <= 80


@pytest.mark.parametrize("iid", ["NWE-06", "NWE-01", "NWE-03", "ME-01", "am_gom_mc_blowout", "ap_montara"])
def test_mission_consistent(iid):
    m = plan_mission(iid, T0)
    t = m["times"]
    assert t["alert"] < t["wheels_up"] < t["on_station"] < t["off_station"] < t["landing"]
    if t["sunrise"]:
        assert t["sunrise"] <= t["on_station"] and t["off_station"] <= t["sunset"]
    assert m["weights"]["tow_kg"] <= AC["mtow_kg"]
    assert m["operating_base"]["runway_ft"] >= AC["min_runway_ft"]
    passes = [w for w in m["waypoints"] if w["id"].endswith("S")]
    assert len(passes) == m["spray"]["passes"]
    assert all(w["alt_ft"] == AC["spray_ft"] for w in passes)
    assert m["waypoints"][0]["id"] == "IP" and m["waypoints"][0]["alt_ft"] == AC["ip_ft"]
    if m["deployment"]:
        assert m["deployment"]["stops"][0] == "EGMC"
        assert m["deployment"]["stops"][-1] == m["operating_base"]["icao"]


def test_deterministic():
    a, b = plan_mission("NWE-06", T0, seed=3), plan_mission("NWE-06", T0, seed=3)
    assert a["weather"] == b["weather"] and a["oil"] == b["oil"] and a["id"] == b["id"]


def test_passes_into_wind():
    m = plan_mission("NWE-06", T0)
    s, e = m["waypoints"][1]["pos"], m["waypoints"][2]["pos"]
    brg = geo.bearing(s, e)
    assert abs((brg - m["weather"]["wind_dir"] + 180) % 360 - 180) < 2
    assert abs(geo.dist_nm(s, e) - 4.0) < 0.05


def test_pln_is_valid_xml(tmp_path):
    m = plan_mission("NWE-06", T0)
    root = ET.fromstring(exports.pln(m).encode("utf-8"))
    wps = root.findall(".//ATCWaypoint")
    assert len(wps) == len(m["waypoints"]) + 2
    assert wps[0].find("ATCWaypointType").text == "Airport"


def test_simbrief_and_ins():
    m = plan_mission("NWE-06", T0)
    url = exports.simbrief_url(m)
    assert url.startswith("https://dispatch.simbrief.com/options/custom?") and "type=B722" in url
    page = exports.ins_page(m)
    assert "LOAD 1" in page and "simulation only" in page


def test_briefing_pdf(tmp_path):
    m = plan_mission("NWE-06", T0)
    out = tmp_path / "brief.pdf"
    briefing.write_pdf(m, out)
    data = out.read_bytes()
    assert data[:4] == b"%PDF" and len(data) > 20000
