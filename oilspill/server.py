# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Local server (127.0.0.1 only): the interface in web/ and its JSON API."""
from __future__ import annotations

import json
import mimetypes
import os
import subprocess
import sys
import threading
import traceback
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import core, flight, realwx
from .engine import exports
from .engine.aircraft import AIRCRAFT, LIMITS
from .paths import AIR, load_json, resource_dir

HOST = "127.0.0.1"
PORT = 47840
MAX_BODY = 64 * 1024
TRACK_BODY = 512 * 1024
_audio: dict = {}
WEB = resource_dir() / "web"
STATIC_EXT = {".html", ".css", ".js", ".png", ".svg", ".ico"}
LINKS = {"kofi": core.KOFI, "discord": core.DISCORD}
_land = None


def _open_path(p: Path):
    if os.environ.get("OILSPILL_NO_OPEN"):
        return
    if sys.platform == "win32":
        os.startfile(str(p))  # noqa: S606 - a file or folder this app wrote
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(p)])
    else:
        subprocess.Popen(["xdg-open", str(p)])


class Handler(BaseHTTPRequestHandler):
    server_version = "oilspill727"

    def log_message(self, *a):
        pass

    def _send(self, code, body: bytes, ctype="application/json; charset=utf-8", cors=None):
        self.send_response(code)
        if cors:
            self.send_header("Access-Control-Allow-Origin", cors)
            self.send_header("Vary", "Origin")
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        if ctype.startswith("text/html"):
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
                             "script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; "
                             "frame-ancestors 'none'")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _tablet(self):
        """The tablet app runs on a coui:// page inside the simulator. It may read this one answer, nothing else;
        a web page in a browser has another origin and is refused."""
        origin = self.headers.get("Origin") or ""
        if not (origin.startswith("coui://") and self._host_ok()) and not self._local():
            return self._json({"error": "forbidden"}, 403)
        body = json.dumps(core.for_tablet(), ensure_ascii=False).encode("utf-8")
        return self._send(200, body, cors=origin if origin.startswith("coui://") else None)

    def _tablet_ok(self) -> str | None:
        """'' for this app's own page, the origin for the simulator's pages, None for anybody else."""
        origin = self.headers.get("Origin") or ""
        if origin.startswith("coui://") and self._host_ok():
            return origin
        return "" if self._local() else None

    def _track(self):
        """The tablet sends the flight, one sample a second. Only for the mission open in this app."""
        origin = self._tablet_ok()
        if origin is None:
            return self._json({"error": "forbidden"}, 403)
        b = self._body(TRACK_BODY)
        cur = core.for_tablet()["mission"]
        if not cur or b.get("key") != flight.key_of(cur):
            return self._send(409, b'{"ok": false}', cors=origin or None)
        n = flight.add(b["key"], b.get("samples"))
        return self._send(200, json.dumps({"ok": True, "n": n}).encode(), cors=origin or None)

    def do_OPTIONS(self):
        origin = self.headers.get("Origin") or ""
        if not (urlparse(self.path).path.startswith("/api/efb/") and origin.startswith("coui://") and self._host_ok()):
            return self._json({"error": "forbidden"}, 403)
        self.send_response(204)
        for k, v in (("Access-Control-Allow-Origin", origin), ("Access-Control-Allow-Methods", "GET, POST"),
                     ("Access-Control-Allow-Headers", "Content-Type"), ("Access-Control-Max-Age", "600"),
                     ("Vary", "Origin"), ("Content-Length", "0")):
            self.send_header(k, v)
        self.end_headers()

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _body(self, limit=MAX_BODY):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > limit:
            return {}
        try:
            d = json.loads(self.rfile.read(n).decode("utf-8"))
            return d if isinstance(d, dict) else {}
        except ValueError:
            return {}

    def _host_ok(self) -> bool:
        return (self.headers.get("Host") or "").lower() in (f"{HOST}:{PORT}", f"localhost:{PORT}")

    def _local(self) -> bool:
        """Only the page served by this app may call actions; requests must also target this host."""
        if not self._host_ok():
            return False
        return self.headers.get("Origin") in (None, f"http://{HOST}:{PORT}", f"http://localhost:{PORT}")

    def do_GET(self):
        global _land
        u = urlparse(self.path)
        if u.path == "/api/efb/mission":
            return self._tablet()
        if not self._local():
            return self._json({"error": "forbidden"}, 403)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path == "/api/saved":
                return self._json(core.list_saved())
            if u.path == "/api/update":
                return self._json(dict(core.update_state, version=core.VERSION, auto=core.load_settings()["update_check"]))
            if u.path == "/api/audio/status":
                return self._json(_audio)
            if u.path == "/api/info":
                return self._json({"app": core.APP_NAME, "version": core.VERSION, "settings": core.load_settings(),
                                   "aircraft": AIRCRAFT, "limits": LIMITS, "spacing": core.SPACING,
                                   "base": "EGMC", "missions_dir": str(core.missions_dir())})
            if u.path == "/api/incidents":
                return self._json(core.summaries(datetime.now(timezone.utc).strftime("%Y-%m-%d")))
            if u.path == "/api/land":
                if _land is None:
                    _land = json.dumps(load_json(AIR / "land_light.json")["rings"], separators=(",", ":")).encode()
                return self._send(200, _land)
            if u.path == "/api/mission":
                m = core.to_json(core.build(q.get("id", ""), q.get("alert"), q.get("seed"), q.get("sortie")))
                core.set_current(m["incident"]["id"], m["times"]["alert"], m["seed"], m["sortie"])
                return self._json(m)
            if u.path == "/api/weather":
                return self._json(realwx.check(core.to_json(core.build(q.get("id", ""), q.get("alert"), q.get("seed"), q.get("sortie")))))
            if u.path == "/api/flight":
                return self._json(flight.state(core.to_json(core.build(q.get("id", ""), q.get("alert"), q.get("seed"), q.get("sortie")))))
            return self._static(u.path)
        except KeyError as e:
            return self._json({"error": f"not found: {e}"}, 404)
        except Exception as e:  # noqa: BLE001 - shown to the user, details in the console
            traceback.print_exc()
            return self._json({"error": str(e)}, 500)

    def _static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        f = (WEB / path.lstrip("/")).resolve()
        if WEB.resolve() not in f.parents or f.suffix.lower() not in STATIC_EXT or not f.is_file():
            return self._send(404, b"not found", "text/plain")
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "text/javascript"):
            ctype += "; charset=utf-8"
        return self._send(200, f.read_bytes(), ctype)

    def do_POST(self):
        if urlparse(self.path).path == "/api/efb/track":
            return self._track()
        if not self._local():
            return self._json({"error": "forbidden"}, 403)
        path = urlparse(self.path).path
        b = self._body()
        try:
            if path == "/api/audio/status":                      # what this PC can play: shown in the build log, no personal data
                _audio.update(voices=int(b.get("voices") or 0), langs=[str(x)[:8] for x in (b.get("langs") or [])][:40],
                              context=str(b.get("context"))[:16])
                return self._json({"ok": True})
            if path == "/api/update/check":
                return self._json(core.check_update())
            if path == "/api/update/install":
                return self._json(core.install_update())
            if path == "/api/settings":
                return self._json(core.save_settings(b))
            if path == "/api/export":
                m = core.build(b.get("id", ""), b.get("alert"), b.get("seed"), b.get("sortie"))
                res = core.export(m)
                what = b.get("open")
                if what in res["files"]:
                    _open_path(Path(res["files"][what]))
                elif what == "folder":
                    _open_path(Path(res["folder"]))
                elif what == "leg" and m["deployment"] and 0 <= core._int(b.get("leg"), 0, 99) < len(m["deployment"]["legs"]):
                    res["simbrief"] = exports.leg_url(m, core._int(b.get("leg"), 0, 99))
                    if not os.environ.get("OILSPILL_NO_OPEN"):
                        webbrowser.open(res["simbrief"])
                elif what == "simbrief":
                    if not os.environ.get("OILSPILL_NO_OPEN"):
                        webbrowser.open(exports.simbrief_url(m))
                    res["simbrief"] = exports.simbrief_url(m)
                return self._json(res)
            if path == "/api/saved":
                return self._json(core.save_progress(b.get("id", ""), b.get("alert"), b.get("seed"), b.get("sortie"), b.get("legs_done")))
            if path == "/api/saved/forget":
                return self._json(core.forget_saved(b.get("id", ""), b.get("alert"), b.get("seed")))
            if path in ("/api/flight/reset", "/api/debrief", "/api/wpr"):
                m = core.build(b.get("id", ""), b.get("alert"), b.get("seed"), b.get("sortie"))
                mj = core.to_json(m)
                if path == "/api/wpr":
                    return self._json(realwx.write_wpr(m, mj))
                if path == "/api/flight/reset":
                    flight.reset(flight.key_of(mj))
                    return self._json({"ok": True})
                f = core.export_debrief(m, flight.state(mj))
                _open_path(f)
                return self._json({"file": str(f)})
            if path == "/api/open":
                if b.get("link") in LINKS:
                    if not os.environ.get("OILSPILL_NO_OPEN"):
                        webbrowser.open(LINKS[b["link"]])
                    return self._json({"ok": True})
                return self._json({"error": "unknown link"}, 400)
            return self._json({"error": "not found"}, 404)
        except KeyError as e:
            return self._json({"error": f"not found: {e}"}, 404)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            return self._json({"error": str(e)}, 500)


def make_server() -> ThreadingHTTPServer:
    return ThreadingHTTPServer((HOST, PORT), Handler)


def start_in_thread() -> ThreadingHTTPServer:
    srv = make_server()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def run() -> int:
    srv = make_server()
    print(f"{core.APP_NAME} {core.VERSION} on http://{HOST}:{PORT}/")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0
