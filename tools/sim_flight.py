# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""A scripted flight, as the tablet app would send it: to try the In flight and Debrief screens without MSFS.

    python tools/sim_flight.py            sends the flight of the mission open in the running app, 60x faster
    python tools/sim_flight.py --speed 1  in real time

`samples(mj)` is also used by the tests. Flaws are flown on purpose: pass 3 high, pass 5 off the line, last pass
cut short.
"""
import json
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oilspill.engine import geo  # noqa: E402

URL = "http://127.0.0.1:47840"


def samples(mj: dict, flaws: bool = True, upto: int | None = None) -> list[dict]:
    by = {w["id"]: w["pos"] for w in mj["waypoints"]}
    n, hdg, tol = mj["spray"]["passes"], mj["heading"], mj["spacing"]["tolerance_m"]
    t = datetime.fromisoformat(mj["times"]["wheels_up"].replace("Z", "+00:00")).timestamp() * 1000
    op = (mj["operating_base"]["lat"], mj["operating_base"]["lon"])
    out = []

    def add(pos, ph, p, secs=1.0, ft=150.0, kt=152.0, r=None, s="off", g=0, trk=hdg):
        nonlocal t
        t += secs * 1000
        out.append({"t": t, "lat": pos[0], "lon": pos[1], "ft": ft, "kt": kt, "gs": kt if not g else 0, "trk": trk % 360,
                    "g": g, "ph": ph, "p": p, "r": r, "s": s, "wd": mj["weather"]["wind_dir"], "wk": mj["weather"]["wind_kt"],
                    "vis": mj["weather"]["vis_km"] * 1000})

    for _ in range(5):
        add(op, "ground", 0, g=1, ft=0, kt=0)
    ip = tuple(by["IP"])
    d, brg = geo.dist_nm(op, ip), geo.bearing(op, ip)
    for k in range(1, 40):                                   # transit, 40 points
        add(geo.destination(op, brg, d * k / 40), "transit", 0, secs=d / 265 * 3600 / 40, ft=2500, kt=265, trk=brg)
    last = n if upto is None else min(n, upto)
    for i in range(last):
        a, b = tuple(by[f"P{i + 1:02d}S"]), tuple(by[f"P{i + 1:02d}E"])
        plen = geo.dist_nm(a, b)
        off = 0.6 * tol * (1 if i % 2 else -1)
        if flaws and i == 4:
            off = tol * 2.2
        at = lambda x, o=off: geo.destination(geo.destination(a, hdg, x) if x >= 0 else geo.destination(a, hdg + 180, -x), hdg + 90, o / 1852)
        for x in (-1.5, -1.0, -0.5, -0.1):
            add(at(x), "runin", i, secs=10, ft=200, kt=158, r=off)
        end = plen * (0.6 if flaws and i == n - 1 else 1.0)
        x = 0.0
        while x < end:
            x += 152 / 3600
            high = flaws and i == 2 and 1.0 < x < 1.6
            add(at(x), "spray", i, ft=215 if high else 150 + (i % 3) * 3, r=off, s="stop" if high else "on")
        for k in range(1, 9):                                 # racetrack back
            add(geo.destination(at(plen / 2), hdg + 45 * k, 1.2), "turn", min(i + 1, n) if not (flaws and i == n - 1) else i,
                secs=20, ft=300, kt=160, trk=hdg + 45 * k + 90)
    if upto is None:
        add(at(plen + 0.3), "done", n, ft=400, kt=180)
        for k in range(1, 40):
            add(geo.destination(ip, (brg + 180) % 360, d * k / 40), "done", n, secs=d / 265 * 3600 / 40, ft=2500, kt=265, trk=brg + 180)
        for _ in range(3):
            add(op, "done", n, g=1, ft=0, kt=0)
    return out


def _call(path, body=None):
    req = urllib.request.Request(URL + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "text/plain"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def main(argv):
    speed = float(argv[argv.index("--speed") + 1]) if "--speed" in argv else 60.0
    mj = _call("/api/efb/mission")["mission"]
    if not mj:
        return print("Open a mission in oil-spill-727 first.")
    key = f"{mj['incident']['id']}|{mj['seed']}|{mj['times']['alert']}"
    rows, i = samples(mj), 0
    while i < len(rows):
        j = i + 1
        while j < len(rows) and rows[j]["t"] - rows[i]["t"] < 2000 * speed:
            j += 1
        _call("/api/efb/track", {"key": key, "samples": rows[i:j]})
        i = j
        time.sleep(2)
    print(f"{len(rows)} samples sent")


if __name__ == "__main__":
    main(sys.argv)
