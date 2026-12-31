# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))


@pytest.fixture(scope="module")
def mj(tmp_path_factory):
    os.environ["OILSPILL_DATA"] = str(tmp_path_factory.mktemp("data"))
    os.environ["OILSPILL_NO_OPEN"] = "1"
    from oilspill import core
    core.save_settings({"spacing": "realistic", "lang": "en"})
    return core.to_json(core.build("NWE-06", "2026-12-30T08:00Z", 1))


def run(mj, **kw):
    from oilspill.engine import debrief
    from sim_flight import samples
    return debrief.analyse(mj, [debrief.clean(s) for s in samples(mj, **kw)])


def test_clean_flight_scores_high(mj):
    d = run(mj, flaws=False)
    t = d["totals"]
    assert d["done"] and d["score"] >= 95 and d["grade"] == "excellent" and not d["work_on"] and not d["safety"]
    assert t["passes_good"] == t["passes"] == 12 and t["thick_pct"] >= 98
    assert abs(t["used_l"] - mj["spray"]["load_l"]) < 200 and t["left_l"] < 200
    assert abs(t["area_ha"] - mj["spray"]["area_ha"]) <= 6
    assert 148 <= t["ft_mean"] <= 158 and t["kt_mean"] == 152 and t["landed"] and t["block_min"] > t["station_min"] > 20
    assert d["window"]["state"] == "inside" and d["messages"][0]["text"].startswith("All passes flown")


def test_flaws_are_found_pass_by_pass(mj):
    d = run(mj)
    code = {p["n"]: p["code"] for p in d["passes"]}
    assert code[3] == "high" and code[5] == "off_track" and code[12] == "partial" and code[1] == "good"
    p3, p5 = d["passes"][2], d["passes"][4]
    assert p3["ft_max"] == 215 and 10 <= p3["high_s"] <= 18 and 0.8 < p3["cover"] < 0.9
    assert p5["in_tol"] == 0 and p5["cover"] > 0.95 and 30 <= p5["dev_max"] <= 36 and "right" in p5["note"] and "droite" in p5["note_fr"]
    assert d["totals"]["passes_good"] == 9 and 60 <= d["score"] < 90
    assert [w["pass"] for w in d["work_on"]][0] == 5 and all(w["text_fr"] for w in d["work_on"])
    assert {m["text"][:6] for m in d["messages"]} >= {"Pass 3", "Pass 5"}
    assert {s for _, _, s in d["trail"]} == {0, 1, 2, 3} and len(d["trail"]) <= 1501


def test_in_progress_and_empty(mj):
    from oilspill.engine import debrief
    e = debrief.analyse(mj, [])
    assert e["score"] is None and e["live"] is None and e["totals"]["left_l"] == mj["spray"]["load_l"] and not e["messages"]
    d = run(mj, upto=4)
    assert not d["done"] and d["totals"]["passes_flown"] == 4 and d["current_pass"] == 4 and d["live"]["ph"] == "turn"
    half = debrief.analyse(mj, [debrief.clean(x) for x in [y for y in __import__("sim_flight").samples(mj) if y["p"] == 0][:100]])
    assert half["passes"][0]["code"] == "flying" and not half["work_on"] and half["totals"]["passes_good"] == 0
    assert d["totals"]["left_l"] > 9000 and d["messages"][-1]["text"].endswith("cleared into the work area.")
    assert len(d["geometry"]["cross"]) == 12 and abs(abs(d["geometry"]["cross"][1]) - 33.5) < 1


def test_bad_samples_are_dropped():
    from oilspill.engine import debrief
    ok = {"t": 1e12, "lat": 51, "lon": -5, "ft": 150, "kt": 150, "gs": 150, "trk": 280, "ph": "spray", "p": 1, "r": 3, "s": "on"}
    assert debrief.clean(ok)["s"] == "on"
    for bad in ({**ok, "lat": 95}, {**ok, "t": "x"}, {**ok, "kt": float("nan")}, {k: v for k, v in ok.items() if k != "ft"}, [], "x"):
        assert debrief.clean(bad) is None
    assert debrief.clean({**ok, "ph": "<b>", "s": "boom", "p": "x"}) | {} == {**debrief.clean(ok), "ph": "transit", "s": "off", "p": 0}


def test_server_tracks_only_the_open_mission(mj, tmp_path):
    from oilspill import flight, server
    from sim_flight import samples
    s = server.start_in_thread()
    base = f"http://{server.HOST}:{server.PORT}"

    def call(path, body=None, headers=None, ctype="text/plain"):
        req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None,
                                     headers={"Content-Type": ctype, **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.status, json.loads(r.read()), r.headers
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}"), e.headers
    try:
        q = "id=NWE-06&seed=1&alert=2026-12-30T08:00Z"
        sim = {"Origin": "coui://html_ui"}
        assert call("/api/mission?" + q)[0] == 200
        key, rows = flight.key_of(mj), samples(mj)
        assert call("/api/efb/track", {"key": key, "samples": rows[:50]}, {"Origin": "http://example.com"})[0] == 403
        assert call("/api/efb/track", {"key": "other|1|x", "samples": rows[:50]}, sim)[0] == 409
        code, res, h = call("/api/efb/track", {"key": key, "samples": rows[:300] + [{"t": "bad"}]}, sim)
        assert (code, res) == (200, {"ok": True, "n": 300}) and h["Access-Control-Allow-Origin"] == "coui://html_ui"
        assert call("/api/flight?" + q, None, sim)[0] == 403, "the tablet may not read the debrief"
        code, d, _ = call("/api/flight?" + q)
        assert d["samples"] == 300 and d["connected"] is True and d["live"]["ph"] in ("spray", "turn", "runin")
        for i in range(300, len(rows), 800):
            assert call("/api/efb/track", {"key": key, "samples": rows[i:i + 800]}, sim)[0] == 200
        d = call("/api/flight?" + q)[1]
        assert d["done"] and d["totals"]["passes_good"] == 9
        flight._s.update(key=None, samples=[])                       # as after a restart: read back from the file
        assert call("/api/flight?" + q)[1]["samples"] == len(rows)
        code, res, _ = call("/api/debrief", {"id": "NWE-06", "seed": 1, "alert": "2026-12-30T08:00Z"}, ctype="application/json")
        assert code == 200 and Path(res["file"]).read_bytes()[:4] == b"%PDF" and Path(res["file"]).stat().st_size > 3000
        assert call("/api/flight/reset", {"id": "NWE-06", "seed": 1, "alert": "2026-12-30T08:00Z"}, ctype="application/json")[0] == 200
        assert call("/api/flight?" + q)[1]["samples"] == 0
        req = urllib.request.Request(base + "/api/efb/track", method="OPTIONS", headers=sim)
        with urllib.request.urlopen(req, timeout=5) as r:
            assert r.status == 204 and r.headers["Access-Control-Allow-Origin"] == "coui://html_ui"
    finally:
        s.shutdown()
        s.server_close()
