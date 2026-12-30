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

from . import core
from .engine import exports
from .engine.aircraft import AIRCRAFT, LIMITS
from .paths import AIR, load_json, resource_dir

HOST = "127.0.0.1"
PORT = 47840
MAX_BODY = 64 * 1024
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

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_BODY:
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
                m = core.to_json(core.build(q.get("id", ""), q.get("alert"), q.get("seed")))
                core.set_current(m["incident"]["id"], m["times"]["alert"], m["seed"])
                return self._json(m)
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
        if not self._local():
            return self._json({"error": "forbidden"}, 403)
        path = urlparse(self.path).path
        b = self._body()
        try:
            if path == "/api/settings":
                return self._json(core.save_settings(b))
            if path == "/api/export":
                m = core.build(b.get("id", ""), b.get("alert"), b.get("seed"))
                res = core.export(m)
                what = b.get("open")
                if what in res["files"]:
                    _open_path(Path(res["files"][what]))
                elif what == "folder":
                    _open_path(Path(res["folder"]))
                elif what == "simbrief":
                    if not os.environ.get("OILSPILL_NO_OPEN"):
                        webbrowser.open(exports.simbrief_url(m))
                    res["simbrief"] = exports.simbrief_url(m)
                return self._json(res)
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
