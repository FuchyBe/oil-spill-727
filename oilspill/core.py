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

VERSION = "0.1.0-beta.6"
APP_NAME = "oil-spill-727"
KOFI = "https://ko-fi.com/fabianfuchs"
DISCORD = "https://discord.gg/DM8kzF3gJE"
DEFAULTS = {"lang": "en", "spacing": "realistic", "real_weather": True, "audio": "voice"}   # real_weather: METAR download allowed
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


def build(iid: str, alert: str | None, seed) -> dict:
    from .engine.mission import plan_mission
    try:
        seed = max(1, min(9999, int(seed)))
    except (TypeError, ValueError):
        seed = 1
    m = plan_mission(iid, parse_alert(alert), seed=seed)
    sp = load_settings()["spacing"]
    m["spacing"] = {"mode": sp, "tolerance_m": SPACING[sp]}
    return m


def set_current(iid: str, alert: str | None, seed) -> None:
    """Remember the mission open in the window: the tablet app in the simulator shows the same one."""
    cur = {"id": iid, "alert": f"{parse_alert(alert):%Y-%m-%dT%H:%MZ}", "seed": seed}
    (user_dir() / "current.json").write_text(json.dumps(cur), encoding="utf-8")


def for_tablet() -> dict:
    """What the MSFS 2024 tablet app reads: the current mission (or none) and the language. No folder, no user name."""
    out = {"app": APP_NAME, "version": VERSION, "lang": load_settings()["lang"], "mission": None}
    try:
        c = json.loads((user_dir() / "current.json").read_text("utf-8"))
        out["mission"] = to_json(build(c["id"], c["alert"], c["seed"]))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return out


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
    d = missions_dir() / f"{m['id']}_{iid}"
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
    d = missions_dir() / f"{m['id']}_{iid}"
    d.mkdir(parents=True, exist_ok=True)
    files = {"pdf": d / f"briefing_{iid}.pdf", "pln": d / f"{iid}.pln", "ins": d / f"{iid}_INS.txt"}
    briefing.write_pdf(m, files["pdf"])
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
