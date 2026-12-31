# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def srv(tmp_path_factory):
    import os
    os.environ["OILSPILL_DATA"] = str(tmp_path_factory.mktemp("data"))
    os.environ["OILSPILL_NO_OPEN"] = "1"
    from oilspill import server
    s = server.start_in_thread()
    yield f"http://{server.HOST}:{server.PORT}"
    s.shutdown()
    s.server_close()


def call(url, body=None, headers=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def test_info_and_incidents(srv):
    code, info = call(srv + "/api/info")
    assert code == 200 and info["app"] == "oil-spill-727" and info["base"] == "EGMC"
    code, rows = call(srv + "/api/incidents")
    assert len(rows) == 74 and {r["kind"] for r in rows} == {"sortie", "deployment"}
    assert rows == sorted(rows, key=lambda r: r["base_nm"])
    assert any(r["kind"] == "sortie" and r["sortie_min"] <= 120 for r in rows)


def test_mission_and_export(srv):
    q = "/api/mission?id=NWE-06&seed=1&alert=2026-12-20T11:05Z"
    code, m = call(srv + q)
    assert code == 200 and m["incident"]["id"] == "NWE-06" and m["times"]["alert"] == "2026-12-20T11:05Z"
    assert m["rows"][0]["point"] == "EGMC" and all("text_fr" in c for c in m["checks"])
    assert call(srv + q)[1] == m, "same request, same mission"
    code, res = call(srv + "/api/export", {"id": "NWE-06", "seed": 1, "alert": "2026-12-20T11:05Z", "open": "pdf"})
    assert code == 200
    for f in res["files"].values():
        assert Path(f).is_file() and Path(f).stat().st_size > 200
    assert Path(res["files"]["pdf"]).read_bytes()[:4] == b"%PDF"


def test_settings_and_spacing(srv):
    assert call(srv + "/api/settings", {"spacing": "relaxed", "lang": "fr", "other": 1})[1] == {"lang": "fr", "spacing": "relaxed", "real_weather": True, "audio": "voice", "update_check": True, "update_channel": "beta", "units": "metric"}
    assert call(srv + "/api/mission?id=NWE-06")[1]["spacing"] == {"mode": "relaxed", "tolerance_m": 50}
    assert call(srv + "/api/settings", {"spacing": "x", "lang": "de"})[1] == {"lang": "en", "spacing": "realistic", "real_weather": True, "audio": "voice", "update_check": True, "update_channel": "beta", "units": "metric"}


def test_refuses_other_origins_and_unknown(srv):
    assert call(srv + "/api/settings", {}, {"Origin": "http://example.com"})[0] == 403
    assert call(srv + "/api/info", None, {"Host": "example.com"})[0] == 403
    assert call(srv + "/api/mission?id=NOPE")[0] == 404
    assert call(srv + "/api/open", {"link": "http://example.com"})[0] == 400
    with pytest.raises(urllib.error.HTTPError):
        urllib.request.urlopen(srv + "/../LICENSE", timeout=5)


def test_tablet_reads_the_current_mission_and_nothing_else(srv):
    sim = {"Origin": "coui://html_ui"}
    q = "/api/mission?id=NWE-06&seed=2&alert=2026-12-20T11:05Z"
    shown = call(srv + q)[1]
    req = urllib.request.Request(srv + "/api/efb/mission", headers=sim)
    with urllib.request.urlopen(req, timeout=20) as r:
        assert r.headers["Access-Control-Allow-Origin"] == "coui://html_ui"
        d = json.loads(r.read())
    assert d["mission"] == shown and d["app"] == "oil-spill-727" and set(d) == {"app", "version", "lang", "mission"}
    assert call(srv + "/api/efb/mission", None, {"Origin": "http://example.com"})[0] == 403
    assert call(srv + "/api/efb/mission", None, {"Origin": "null"})[0] == 403
    assert call(srv + "/api/efb/mission", None, {**sim, "Host": "example.com"})[0] == 403
    for path, body in (("/api/info", None), (q, None), ("/api/settings", {"lang": "fr"}), ("/api/export", {"id": "NWE-06"})):
        assert call(srv + path, body, sim)[0] == 403, path


def test_texts_in_english_and_french():
    src = (ROOT / "web" / "i18n.js").read_text("utf-8")
    en, fr = src.split("\nfr: {")
    keys = lambda block: set(re.findall(r"(?:^|[,{\s])([a-zA-Z_][a-zA-Z0-9_]*): \"", block))  # noqa: E731
    assert keys(en) == keys(fr) and len(keys(en)) > 100
    used = set(re.findall(r'T\("([a-zA-Z0-9_]+)"', (ROOT / "web" / "app.js").read_text("utf-8")))
    used |= set(re.findall(r'data-i18n="([a-z0-9_]+)"', (ROOT / "web" / "index.html").read_text("utf-8")))
    assert {k for k in used if not k.endswith("_")} - keys(en) == set()
    from oilspill.app_texts import TEXTS
    assert set(TEXTS["en"]) == set(TEXTS["fr"])
