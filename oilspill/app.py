# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Windows application: one window (Qt WebEngine) showing the local interface."""
from __future__ import annotations

import sys
import webbrowser

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from . import core
from .app_texts import TEXTS
from .paths import resource_dir
from .server import HOST, PORT, start_in_thread

try:
    from PySide6.QtWebEngineWidgets import QWebEngineView
except ImportError:  # pragma: no cover
    QWebEngineView = None

class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{core.APP_NAME} {core.VERSION}")
        icon = resource_dir() / "web" / "icon.png"
        if icon.exists():
            self.setWindowIcon(QIcon(str(icon)))
        T = TEXTS[core.load_settings()["lang"]]
        m = self.menuBar().addMenu(T["file"])
        a = QAction(T["quit"], self)
        a.triggered.connect(self.close)
        m.addAction(a)
        h = self.menuBar().addMenu(T["help"])
        for key, url in (("kofi", core.KOFI), ("discord", core.DISCORD)):
            act = QAction(T[key], self)
            act.triggered.connect(lambda _=False, u=url: webbrowser.open(u))
            h.addAction(act)
        h.addSeparator()
        now = QAction(T["check_now"], self)
        now.triggered.connect(lambda: self.view.page().runJavaScript("window.checkUpdate && window.checkUpdate(true)"))
        h.addAction(now)
        auto = QAction(T["check_auto"], self, checkable=True, checked=core.load_settings()["update_check"])
        auto.toggled.connect(lambda on: core.save_settings({"update_check": bool(on)}))
        h.addAction(auto)
        h.addSeparator()
        ab = QAction(T["about"], self)
        ab.triggered.connect(lambda: QMessageBox.about(
            self, T["about"], T["about_text"].format(v=core.VERSION, k=core.KOFI, d=core.DISCORD)))
        h.addAction(ab)
        if QWebEngineView is None:
            QMessageBox.critical(self, core.APP_NAME, "Qt WebEngine is missing.")
            return
        self.view = QWebEngineView(self)
        try:    # the calls in flight must play even if nothing was clicked in the window since it opened
            from PySide6.QtWebEngineCore import QWebEngineSettings
            self.view.settings().setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
        except Exception:  # noqa: BLE001 - sound then starts after the first click
            pass
        self.view.setUrl(QUrl(f"http://{HOST}:{PORT}/"))
        self.setCentralWidget(self.view)
        self._upd = QTimer(self)                 # an update being installed closes the app; the installer starts it again
        self._upd.timeout.connect(lambda: core.update_state["status"] == "restarting" and self.close())
        self._upd.start(1000)
        self.resize(1500, 940)


def main():
    app = QApplication(sys.argv)
    try:
        srv = start_in_thread()
    except OSError:
        T = TEXTS[core.load_settings()["lang"]]
        QMessageBox.critical(None, core.APP_NAME, T["busy"].format(p=PORT))
        return 1
    w = Main()
    w.show()
    core.check_on_start()
    code = app.exec()
    srv.shutdown()
    return code
