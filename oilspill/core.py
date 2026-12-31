# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Version, settings, mission files."""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

from .paths import user_dir

VERSION = "0.1.0-beta.10"
APP_NAME = "oil-spill-727"
KOFI = "https://ko-fi.com/fabianfuchs"
DISCORD = "https://discord.gg/DM8kzF3gJE"
DEFAULTS = {"lang": "en", "spacing": "realistic", "real_weather": True, "audio": "voice", "update_check": True, "update_channel": "beta", "units": "metric"}   # real_weather: METAR download allowed
AUDIO = ("voice", "tones", "off")
SPACING = {"realistic": 15, "relaxed": 50}      # lateral tolerance in metres either side of the pass


def load_settings() -> dict:
    s = dict(DEFAULTS)
    try:
        s.update({k: v for k, v in json.loads((user_dir() / "settings.json").read_text("utf-8")).items()
                  if k in DEFAULTS})
    except (OSError, ValueError):
        pass
    if s["lang"] not in ("en", "fr"):
        s["lang"] = "en"
    if s["spacing"] not in SPACING:
        s["spacing"] = "realistic"
    s["real_weather"] = s["real_weather"] is not False
    s["update_check"] = s["update_check"] is not False
    if s["update_channel"] not in ("release", "beta"):
        s["update_channel"] = "beta"
    if s["units"] not in ("metric", "us"):
        s["units"] = "metric"
    if s["audio"] not in AUDIO:
        s["audio"] = "voice"
    return s


def save_settings(new: dict) -> dict:
    s = load_settings()
    s.update({k: v for k, v in (new or {}).items() if k in DEFAULTS})
    (user_dir() / "settings.json").write_text(json.dumps(s), encoding="utf-8")
    return load_settings()


def missions_dir() -> Path:
    d = user_dir() / "missions"
    d.mkdir(parents=True, exist_ok=True)
    return d


def parse_alert(text: str | None) -> datetime:
    """Alert time sent by the interface (ISO, UTC); now, to the minute, when missing or wrong."""
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
        return t.astimezone(timezone.utc).replace(second=0, microsecond=0)
    except (TypeError, ValueError):
        return datetime.now(timezone.utc).replace(second=0, microsecond=0)


def _int(v, lo, hi) -> int:
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return lo


def build(iid: str, alert: str | None, seed, sortie=1) -> dict:
    from .engine.mission import plan_mission
    m = plan_mission(iid, parse_alert(alert), seed=_int(seed, 1, 9999), sortie=_int(sortie, 1, 20), units=load_settings()["units"])
    sp = load_settings()["spacing"]
    m["spacing"] = {"mode": sp, "tolerance_m": SPACING[sp]}
    return m


def set_current(iid: str, alert: str | None, seed, sortie=1) -> None:
    """Remember the mission open in the window: the tablet app in the simulator shows the same one."""
    cur = {"id": iid, "alert": f"{parse_alert(alert):%Y-%m-%dT%H:%MZ}", "seed": seed, "sortie": sortie}
    (user_dir() / "current.json").write_text(json.dumps(cur), encoding="utf-8")


def for_tablet() -> dict:
    """What the MSFS 2024 tablet app reads: the current mission (or none) and the language. No folder, no user name."""
    out = {"app": APP_NAME, "version": VERSION, "lang": load_settings()["lang"], "mission": None}
    try:
        c = json.loads((user_dir() / "current.json").read_text("utf-8"))
        out["mission"] = to_json(build(c["id"], c["alert"], c["seed"], c.get("sortie", 1)))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return out


def _saved_file() -> Path:
    return user_dir() / "saved.json"


def list_saved() -> list[dict]:
    """Missions kept to be resumed: a deployment with the legs already flown, or a mission of several sorties."""
    try:
        rows = json.loads(_saved_file().read_text("utf-8"))
    except (OSError, ValueError):
        return []
    return [r for r in rows if isinstance(r, dict) and {"id", "seed", "alert", "sortie", "legs_done"} <= set(r)][:30]


def save_progress(iid: str, alert: str | None, seed, sortie=1, legs_done=0) -> list[dict]:
    """Keep a mission and where the pilot is in it (newest first). The mission is rebuilt to check it and to label it."""
    m = build(iid, alert, seed, sortie)
    legs = len(m["deployment"]["legs"]) if m["deployment"] else 0
    row = {"id": m["incident"]["id"], "seed": m["seed"], "alert": f"{m['times']['alert']:%Y-%m-%dT%H:%MZ}", "sortie": m["sortie"],
           "sorties": m["spray"]["sorties_needed"], "legs_done": _int(legs_done, 0, legs), "legs": legs,
           "title": m["incident"]["title"], "mission": m["id"]}
    same = lambda r: (r["id"], r["seed"], r["alert"]) == (row["id"], row["seed"], row["alert"])
    rows = [row] + [r for r in list_saved() if not same(r)]
    _saved_file().write_text(json.dumps(rows[:30]), encoding="utf-8")
    return rows[:30]


def forget_saved(iid: str, alert: str | None, seed) -> list[dict]:
    key = (iid, _int(seed, 1, 9999), f"{parse_alert(alert):%Y-%m-%dT%H:%MZ}")
    rows = [r for r in list_saved() if (r["id"], r["seed"], r["alert"]) != key]
    _saved_file().write_text(json.dumps(rows), encoding="utf-8")
    return rows


def to_json(m: dict) -> dict:
    from .engine import exports

    def conv(o):
        if isinstance(o, datetime):
            return o.strftime("%Y-%m-%dT%H:%MZ")
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(v) for v in o]
        return o
    out = conv(m)
    out["rows"] = exports.waypoint_rows(m)
    return out


def mission_folder(m: dict) -> Path:
    iid = re.sub(r"[^A-Za-z0-9_-]", "_", m["incident"]["id"])
    d = missions_dir() / (f"{m['id']}_{iid}" + (f"_sortie{m['sortie']}" if m["sortie"] > 1 else ""))
    d.mkdir(parents=True, exist_ok=True)
    return d


def export_debrief(m: dict, d: dict) -> Path:
    """Write the debrief PDF next to the briefing."""
    from .engine import briefing
    f = mission_folder(m) / f"debrief_{re.sub(r'[^A-Za-z0-9_-]', '_', m['incident']['id'])}.pdf"
    briefing.write_debrief_pdf(m, d, f)
    return f


def export(m: dict) -> dict:
    """Write the briefing PDF, the .pln and the INS page into the missions folder."""
    from .engine import briefing, exports
    iid = re.sub(r"[^A-Za-z0-9_-]", "_", m["incident"]["id"])
    d = mission_folder(m)
    files = {"pdf": d / f"briefing_{iid}.pdf", "pln": d / f"{iid}.pln", "ins": d / f"{iid}_INS.txt",
             "knee": d / f"kneeboard_{iid}.pdf"}
    briefing.write_pdf(m, files["pdf"])
    briefing.write_kneeboard(m, files["knee"])
    files["pln"].write_text(exports.pln(m), encoding="utf-8")
    files["ins"].write_text(exports.ins_page(m), encoding="utf-8")
    return {"folder": str(d), "files": {k: str(v) for k, v in files.items()}}


@lru_cache(maxsize=4)
def summaries(day: str) -> list[dict]:
    """One line per incident for the list: distance, kind of mission and rough duration (seed 1, 09:00Z)."""
    from .engine.data import incidents
    from .engine.mission import plan_mission
    t = datetime.fromisoformat(day).replace(hour=9, tzinfo=timezone.utc)
    out = []
    for i in incidents():
        m = plan_mission(i["id"], t)
        dep = m["deployment"]
        out.append({"id": i["id"], "region": i["region"], "title": i["title"], "lat": i["lat"], "lon": i["lon"],
                    "oil": i["oil"], "level": i["level"], "window_h": i["window_h"], "adapted": i["adapted"],
                    "kind": "deployment" if dep else "sortie", "sortie_min": m["block_min"],
                    "flights": (len(dep["legs"]) + 1) if dep else 1,
                    "deploy_h": dep["block_h"] if dep else 0, "base_nm": m["home_nm"],
                    "op": m["operating_base"]["icao"]})
    out.sort(key=lambda r: r["base_nm"])
    return out


# ---------------------------------------------------------------- updates (see update.py)
update_state = {"status": "idle", "msg": "", "available": None, "progress": 0}
_releases: list = []


def _ua() -> str:
    return f"oil-spill-727/{VERSION} (+https://github.com/FuchyBe/oil-spill-727)"


def check_update() -> dict:
    """One call to the GitHub API (at start-up unless switched off, or on a click)."""
    global _releases
    from . import update as upd
    from .paths import is_portable
    update_state.update(status="checking", msg="", available=None, progress=0)
    try:
        rels = upd.fetch_releases(_ua(), asset=upd.ASSET_PORTABLE if is_portable() else upd.ASSET_SETUP)
        rel = upd.pick_update(rels, VERSION, load_settings()["update_channel"])
        _releases = rels
        if rel:
            update_state.update(status="available", available={"label": upd.version_label(rel.version), "notes": rel.notes[:600]},
                                msg=upd.version_label(rel.version))
        else:
            update_state.update(status="uptodate", msg=VERSION)
    except upd.UpdateError as e:
        _releases = []
        update_state.update(status="error", msg=e.kind)
    return dict(update_state)


def install_update() -> dict:
    """Download, check (size, SHA-256) and install the update found by check_update. Only on the user's click."""
    import threading
    from . import update as upd
    av = update_state.get("available")
    rel = next((r for r in _releases if upd.version_label(r.version) == (av or {}).get("label")), None)
    if not rel or update_state["status"] != "available":
        return {"ok": False}

    def work():
        try:
            update_state.update(status="downloading", progress=0)
            f = upd.download_verified(rel, user_dir() / "updates", _ua(),
                                      progress=lambda a, b: update_state.update(progress=round(100 * a / max(b, 1))))
            update_state.update(status="installing")
            upd.apply_and_relaunch(f)
            update_state.update(status="restarting")
        except upd.UpdateError as e:
            update_state.update(status="error", msg=e.kind)

    threading.Thread(target=work, daemon=True).start()
    return {"ok": True}


def check_on_start() -> None:
    import threading
    if load_settings()["update_check"]:
        threading.Thread(target=check_update, daemon=True).start()
