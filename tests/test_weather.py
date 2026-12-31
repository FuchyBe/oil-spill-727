# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
import os
import xml.etree.ElementTree as ET

import pytest

NOW = 1798703400 + 1200          # twenty minutes after the observations below
# Records as aviationweather.gov sends them (fields seen on 2026-12-31).
EGOP = {"icaoId": "EGOP", "obsTime": 1798703400, "wdir": 290, "wspd": 34, "visib": "6+", "lat": 51.714, "lon": -4.367,
        "name": "Pembrey, WL, GB", "clouds": [{"cover": "FEW", "base": 2500}, {"cover": "BKN", "base": 3300}], "rawOb": "METAR EGOP ..."}
EGFF = {"icaoId": "EGFF", "obsTime": 1798703400, "wdir": 290, "wspd": 22, "wgst": 33, "visib": "6+", "lat": 51.397, "lon": -3.343,
        "name": "Cardiff Intl, WL, GB", "clouds": [], "rawOb": "METAR EGFF ..."}


@pytest.fixture()
def wx(tmp_path, monkeypatch):
    monkeypatch.setenv("OILSPILL_DATA", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path / "roaming"))
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    from oilspill import core, realwx
    realwx._cache.clear()
    core.save_settings({"real_weather": True, "spacing": "realistic"})
    m = core.build("NWE-06", "2026-12-31T08:00Z", 1)
    return realwx, core, m, core.to_json(m), monkeypatch


def test_real_weather_against_the_limits(wx):
    realwx, core, m, mj, mp = wx
    calls = []
    mp.setattr(realwx, "_get", lambda *box: calls.append(box) or [EGFF, EGOP, {"icaoId": "KJFK", "lat": 40.6, "lon": -73.8, "obsTime": NOW}])
    r = realwx.check(mj, NOW)
    assert r["status"] == "ok" and [s["icao"] for s in r["stations"]] == ["EGOP", "EGFF"] and r["verdict"] == "nogo"
    a, b = r["stations"]
    assert a["bad"] == ["wind"] and a["wind_kt"] == 34 and a["ceiling_ft"] == 3300 and a["vis_more"] and a["age_min"] == 20 and 30 < a["nm"] < 40
    assert b["bad"] == [] and b["gust_kt"] == 33 and b["ceiling_ft"] is None
    box = calls[0]
    assert box[0] < mj["site"][0] < box[2] and box[1] < mj["site"][1] < box[3] and len(calls) == 1
    realwx.check(mj, NOW + 60)
    assert len(calls) == 1, "kept ten minutes: one request"
    mp.setattr(realwx, "_get", lambda *box: [dict(EGFF, lat=51.7, lon=-5.0, wspd=12, visib="2", clouds=[{"cover": "OVC", "base": 600}])])
    realwx._cache.clear()
    s = realwx.check(mj, NOW)["stations"][0]
    assert s["bad"] == ["vis", "ceiling"] and s["vis_km"] == 3.2


def test_no_station_error_old_and_switched_off(wx):
    realwx, core, m, mj, mp = wx
    mp.setattr(realwx, "_get", lambda *box: [dict(EGOP, obsTime=NOW - 4 * 3600), {"icaoId": "X"}, "junk"])
    assert realwx.check(mj, NOW)["status"] == "none"
    realwx._cache.clear()

    def boom(*box):
        raise OSError("no network")
    mp.setattr(realwx, "_get", boom)
    assert realwx.check(mj, NOW) | {} == dict(realwx.check(mj, NOW), status="error", verdict="unknown")
    core.save_settings({"real_weather": False})
    mp.setattr(realwx, "_get", lambda *box: pytest.fail("no request when switched off"))
    assert realwx.check(mj, NOW)["status"] == "off"
    assert core.save_settings({"real_weather": "yes"})["real_weather"] is True


def test_request_goes_to_aviationweather_over_https_only(wx):
    realwx, core, m, mj, mp = wx
    seen = {}

    class Opener:
        def open(self, req, timeout):
            seen.update(url=req.full_url, ua=req.get_header("User-agent"))
            raise OSError("stop here")
    mp.setattr(realwx.urllib.request, "build_opener", lambda *h: Opener())
    with pytest.raises(OSError):
        realwx._get(49.1, -9.3, 54.1, -1.2)
    assert seen["url"] == "https://aviationweather.gov/api/site/metar?bbox=49.1,-9.3,54.1,-1.2&format=json"
    assert seen["ua"].startswith("oil-spill-727/") and os.environ.get("USERNAME", "\0") not in seen["url"]
    with pytest.raises(OSError):
        realwx._SameHost().redirect_request(None, None, 302, "", {}, "https://example.com/x")


def test_scenario_weather_preset(wx):
    realwx, core, m, mj, mp = wx
    (core.user_dir() / "roaming" / "Microsoft Flight Simulator 2024" / "Weather").mkdir(parents=True)
    res = realwx.write_wpr(m, mj)
    assert res["name"] == f"OilSpill727 {mj['id']}" and res["in_msfs"]
    copy = core.user_dir() / "roaming" / "Microsoft Flight Simulator 2024" / "Weather" / "Presets" / f"{res['name']}.WPR"
    assert copy.read_text("utf-8") == open(res["file"], encoding="utf-8").read()
    root = ET.parse(res["file"]).getroot()
    p = root.find("WeatherPreset.Preset")
    assert root.attrib == {"Type": "WeatherPreset", "version": "1,3"} and p.findtext("Name") == res["name"]
    clouds, winds = p.findall("CloudLayer"), p.findall("WindLayer")
    assert len(clouds) == 3 and len(winds) == 3
    assert abs(float(clouds[0].find("CloudLayerAltitudeBot").get("Value")) - mj["weather"]["ceiling_ft"] * 0.3048) < 0.01
    assert float(winds[0].find("WindLayerSpeed").get("Value")) == mj["weather"]["wind_kt"] and winds[0].find("WindLayerSpeed").get("Unit") == "knts"
    assert float(winds[0].find("WindLayerAngle").get("Value")) == mj["weather"]["wind_dir"] % 360
    mp.setenv("APPDATA", str(core.user_dir() / "nowhere"))
    assert realwx.write_wpr(m, mj)["in_msfs"] is False
