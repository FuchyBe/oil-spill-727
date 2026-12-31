# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Several sorties on one slick, deployment legs, and the missions kept to be resumed."""
from datetime import timedelta

import pytest

ALERT = "2026-06-15T06:00Z"


@pytest.fixture()
def core(tmp_path, monkeypatch):
    monkeypatch.setenv("OILSPILL_DATA", str(tmp_path))
    monkeypatch.setenv("OILSPILL_NO_OPEN", "1")
    from oilspill import core
    return core


def test_second_sortie_follows_the_first(core):
    from oilspill import flight
    from oilspill.engine import geo
    from oilspill.engine.aircraft import AIRCRAFT as AC
    a, b = core.build("NWE-06", ALERT, 1), core.build("NWE-06", ALERT, 1, 2)
    assert a["sortie"] == 1 and b["sortie"] == 2 and a["spray"]["sorties_needed"] == 2 and a["id"] == b["id"]
    assert b["times"]["wheels_up"] >= a["times"]["landing"] + timedelta(minutes=AC["turnaround_min"])
    assert a["spray"]["load_l"] + b["spray"]["load_l"] >= a["spray"]["dispersant_need_l"] and b["spray"]["passes"] < a["spray"]["passes"]
    hours = (b["times"]["on_station"] - a["times"]["on_station"]).total_seconds() / 3600
    drift, side = a["oil"]["drift_kt"] * hours, a["spray"]["passes"] * a["spray"]["swath_m"] / 1852
    assert hours > 2 and abs(geo.dist_nm(a["site"], b["site"]) - (drift ** 2 + side ** 2) ** 0.5) < 0.02, "next strip, moved with the drift"
    assert core.build("NWE-06", ALERT, 1, 99)["sortie"] == 2 and core.build("NWE-06", ALERT, 1, "x")["sortie"] == 1
    ka, kb = flight.key_of(core.to_json(a)), flight.key_of(core.to_json(b))
    assert kb == ka + "|2" and ka.count("|") == 2, "sortie 1 keeps the key of older tablet apps"
    assert core.mission_folder(b).name == core.mission_folder(a).name + "_sortie2"


def test_every_incident_plans_all_its_sorties(core):
    from oilspill.engine.data import incidents
    for inc in incidents():
        n = core.build(inc["id"], ALERT, 1)["spray"]["sorties_needed"]
        last = None
        for k in range(1, min(n, 20) + 1):
            m = core.build(inc["id"], ALERT, 1, k)
            assert m["sortie"] == k and m["spray"]["passes"] >= 1 and len(m["waypoints"]) == 1 + 2 * m["spray"]["passes"]
            assert last is None or m["times"]["wheels_up"] > last, inc["id"]
            last = m["times"]["landing"]
            core.to_json(m)


def test_kept_missions(core):
    from oilspill.engine.data import incidents
    dep = max((core.build(i["id"], ALERT, 1) for i in incidents()), key=lambda m: len(m["deployment"]["legs"]) if m["deployment"] else 0)
    iid, legs = dep["incident"]["id"], len(dep["deployment"]["legs"])
    assert legs >= 2 and all(l["min"] > 15 for l in dep["deployment"]["legs"])
    assert core.list_saved() == []
    core.save_progress(iid, ALERT, 1, 1, 1)
    rows = core.save_progress("NWE-06", ALERT, 1, 2, 0)
    assert [r["id"] for r in rows] == ["NWE-06", iid] and rows[0]["sortie"] == 2 and rows[1] | {} == dict(rows[1], legs_done=1, legs=legs)
    rows = core.save_progress(iid, ALERT, 1, 1, 99)
    assert len(rows) == 2 and rows[0]["id"] == iid and rows[0]["legs_done"] == legs, "same mission: updated, not added"
    assert [r["id"] for r in core.forget_saved(iid, ALERT, 1)] == ["NWE-06"] and len(core.list_saved()) == 1
    with pytest.raises(KeyError):
        core.save_progress("NOPE-1", ALERT, 1)
    (core.user_dir() / "saved.json").write_text("not json", encoding="utf-8")
    assert core.list_saved() == []


def test_leg_link(core):
    from oilspill.engine import exports
    from oilspill.engine.data import incidents
    dep = next(m for m in (core.build(i["id"], ALERT, 1) for i in incidents()) if m["deployment"])
    leg = dep["deployment"]["legs"][0]
    url = exports.leg_url(dep, 0)
    assert url.startswith("https://dispatch.simbrief.com/options/custom?") and f"orig={leg['from']}" in url and f"dest={leg['to']}" in url


def test_units_and_kneeboard(core):
    import subprocess
    m = core.build("NWE-06", ALERT, 1)
    fuel = m["weights"]["fuel_kg"]
    assert m["units"] == "metric" and any(f"Fuel {fuel:,} kg" in c["text"] for c in m["checks"])
    files = core.export(m)["files"]
    assert open(files["knee"], "rb").read(4) == b"%PDF"
    core.save_settings({"units": "us"})
    us = core.build("NWE-06", ALERT, 1)
    assert us["units"] == "us" and us["weights"] == m["weights"], "the plan stays metric, only the display changes"
    assert any(f"Fuel {fuel * 2.20462:,.0f} lb" in c["text"] for c in us["checks"])
    assert any("lb" in c["text_fr"] for c in us["checks"]) and not any(" kg" in c["text"] for c in us["checks"])
    core.export(us)
    try:
        text = subprocess.run(["pdftotext", "-layout", files["knee"], "-"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        text = ""
    if text:                                     # where pdftotext exists: one page, in the chosen units
        assert "US gal" in text and " lb" in text and "Run-in" in text and text.count("\f") <= 1
    assert core.save_settings({"units": "stone"})["units"] == "metric"


def test_kneeboard_is_one_page_for_every_incident(core, tmp_path):
    import re
    from oilspill.engine import briefing
    from oilspill.engine.data import incidents
    for units in ("metric", "us"):
        core.save_settings({"units": units})
        for inc in incidents():
            f = tmp_path / "k.pdf"
            briefing.write_kneeboard(core.build(inc["id"], ALERT, 1), f)
            assert len(re.findall(rb"/Type\s*/Page\b(?!s)", f.read_bytes())) == 1, inc["id"]
