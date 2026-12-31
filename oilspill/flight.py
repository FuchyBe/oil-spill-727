# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""The flight in progress: samples received from the tablet app, kept in STRATA-style plain files
(<data folder>/flights/<mission>.jsonl) so that a debrief survives closing the app."""
from __future__ import annotations

import json
import re
import threading
import time
from pathlib import Path

from .engine import debrief
from .paths import user_dir

MAX_SAMPLES = 40000          # about eleven hours at one sample a second
_lock = threading.Lock()
_s = {"key": None, "samples": [], "rx": 0.0, "cache": None}


def key_of(mj: dict) -> str:
    """Same key as the tablet app: incident, draw and alert time."""
    return f"{mj['incident']['id']}|{mj['seed']}|{mj['times']['alert']}" + (f"|{mj['sortie']}" if mj.get("sortie", 1) > 1 else "")


def _path(key: str) -> Path:
    d = user_dir() / "flights"
    d.mkdir(parents=True, exist_ok=True)
    return d / (re.sub(r"[^A-Za-z0-9_-]", "_", key) + ".jsonl")


def _load(key: str) -> None:
    if _s["key"] == key:
        return
    rows = []
    try:
        for line in _path(key).read_text("utf-8").splitlines()[-MAX_SAMPLES:]:
            s = debrief.clean(json.loads(line))
            if s:
                rows.append(s)
    except (OSError, ValueError):
        pass
    _s.update(key=key, samples=rows, cache=None)


def add(key: str, raw: list) -> int:
    """Append the usable samples; returns how many were kept."""
    good = [s for s in (debrief.clean(r) for r in (raw if isinstance(raw, list) else [])[:900]) if s]
    with _lock:
        _load(key)
        _s["rx"] = time.monotonic()
        good = good[:max(0, MAX_SAMPLES - len(_s["samples"]))]
        if good:
            _s["samples"].extend(good)
            _s["cache"] = None
            with _path(key).open("a", encoding="utf-8") as f:
                f.write("".join(json.dumps(s, separators=(",", ":")) + "\n" for s in good))
    return len(good)


def reset(key: str) -> None:
    with _lock:
        _path(key).unlink(missing_ok=True)
        _s.update(key=key, samples=[], cache=None)


def state(mj: dict) -> dict:
    key = key_of(mj)
    with _lock:
        _load(key)
        c = _s["cache"]
        if not c or c[0] != (key, len(_s["samples"]), mj["spacing"]["tolerance_m"]):
            c = _s["cache"] = ((key, len(_s["samples"]), mj["spacing"]["tolerance_m"]), debrief.analyse(mj, _s["samples"]))
        return dict(c[1], connected=time.monotonic() - _s["rx"] < 6)
