# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Mission briefing PDF (A4): order-style sections, work-area drawing, waypoints, checks."""
from __future__ import annotations

import math

from reportlab.graphics.shapes import Drawing, Ellipse, Line, Polygon, String, Circle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from ..paths import FONT, FONT_BOLD
from . import geo
from .aircraft import AIRCRAFT as AC
from .exports import waypoint_rows

RED = colors.HexColor("#E1251B")
DARK = colors.HexColor("#1E2328")
GREY = colors.HexColor("#5B6670")
LIGHT = colors.HexColor("#F1F3F4")
RULE = colors.HexColor("#D5DADE")

_fonts = False


def _font():
    global _fonts
    if not _fonts:
        pdfmetrics.registerFont(TTFont("DV", FONT))
        pdfmetrics.registerFont(TTFont("DVB", FONT_BOLD))
        _fonts = True


def _styles():
    return {
        "body": ParagraphStyle("body", fontName="DV", fontSize=9, leading=12.5),
        "small": ParagraphStyle("small", fontName="DV", fontSize=7.5, leading=10, textColor=GREY),
        "h": ParagraphStyle("h", fontName="DVB", fontSize=9.5, leading=13, textColor=RED, spaceBefore=6,
                            spaceAfter=2),
        "title": ParagraphStyle("title", fontName="DVB", fontSize=17, leading=21, textColor=colors.white),
        "sub": ParagraphStyle("sub", fontName="DV", fontSize=8.5, leading=11, textColor=colors.HexColor("#C5CCD2")),
        "cell": ParagraphStyle("cell", fontName="DV", fontSize=8, leading=10.5),
        "cellb": ParagraphStyle("cellb", fontName="DVB", fontSize=8, leading=10.5),
    }


def _z(t) -> str:
    return t.strftime("%d %H%MZ") if t else "-"


def _table(rows, widths, st, head=False):
    data = [[Paragraph(str(c), st["cellb" if (head and i == 0) else "cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths)
    style = [("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
             ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if head:
        style.append(("BACKGROUND", (0, 0), (-1, 0), LIGHT))
    t.setStyle(TableStyle(style))
    return t


def work_area_drawing(m: dict, w=170 * mm, h=70 * mm) -> Drawing:
    """Schematic of the work area: slick, thick band, passes into wind, IP, wind, north."""
    d = Drawing(w, h)
    d.add(Polygon([0, 0, w, 0, w, h, 0, h], fillColor=colors.HexColor("#2B3944"), strokeColor=None))
    cx, cy = w * 0.55, h * 0.5
    hdg = m["heading"]
    ang = math.radians(90 - hdg)                       # screen angle of the run-in direction
    ox, oy = math.cos(ang), math.sin(ang)
    px, py = -oy, ox
    d.add(Ellipse(cx, cy, w * 0.30, h * 0.36, fillColor=colors.HexColor("#14181B"), strokeColor=None))
    d.add(Ellipse(cx, cy, w * 0.18, h * 0.22, fillColor=colors.black, strokeColor=None))
    n = m["spray"]["passes"]
    half = w * 0.19
    gap = min(3.2, (h * 0.34) / max(1, n))
    for i in range(n):
        off = (i - (n - 1) / 2) * gap
        x0, y0 = cx - ox * half + px * off, cy - oy * half + py * off
        x1, y1 = cx + ox * half + px * off, cy + oy * half + py * off
        d.add(Line(x0, y0, x1, y1, strokeColor=colors.white, strokeWidth=1.2))
    off0 = -(n - 1) / 2 * gap
    sx, sy = cx - ox * half + px * off0, cy - oy * half + py * off0
    ipx, ipy = sx - ox * w * 0.09, sy - oy * w * 0.09
    d.add(Line(ipx, ipy, sx, sy, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[3, 2]))
    d.add(Circle(ipx, ipy, 3, fillColor=colors.white, strokeColor=None))
    lx = min(max(ipx - 20, 6), w - 50)
    d.add(String(lx, ipy - 12, f"IP {AC['ip_ft']:,} ft", fontName="DVB", fontSize=7, fillColor=colors.white))
    # wind arrow (blows from wind_dir: drawn upwind -> downwind) and north
    wd = math.radians(90 - m["weather"]["wind_dir"])
    ax, ay = w - 14 * mm, 17 * mm
    ax, ay = ax - math.cos(wd) * 5 * mm, ay - math.sin(wd) * 5 * mm
    d.add(Line(ax + math.cos(wd) * 10 * mm, ay + math.sin(wd) * 10 * mm, ax, ay, strokeColor=colors.white,
               strokeWidth=1.2))
    bx, by = math.cos(wd), math.sin(wd)
    d.add(Polygon([ax, ay, ax + bx * 7 - by * 3.5, ay + by * 7 + bx * 3.5, ax + bx * 7 + by * 3.5,
                   ay + by * 7 - bx * 3.5], fillColor=colors.white, strokeColor=None))
    d.add(String(w - 40 * mm, 6, f"Wind {m['weather']['wind_dir']:03d}°/{m['weather']['wind_kt']} kt",
                 fontName="DV", fontSize=7, fillColor=colors.white))
    d.add(String(8, h - 12, "N ↑", fontName="DVB", fontSize=8, fillColor=colors.white))
    d.add(String(8, 6, f"{n} passes × {m['spray']['pass_nm']:.0f} NM, heading {m['heading']:03d}°, "
                       f"{m['spray']['swath_m']:.0f} m apart (schematic, not to scale)",
                 fontName="DV", fontSize=7, fillColor=colors.HexColor("#C5CCD2")))
    return d


def build_story(m: dict):
    _font()
    st = _styles()
    inc, wx, oil, sp, t = m["incident"], m["weather"], m["oil"], m["spray"], m["times"]
    op = m["operating_base"]
    s = []
    head = Table([[Paragraph(f"MISSION {m['id']} · SORTIE 1 OF {m['sorties_possible']} POSSIBLE · "
                             f"{t['on_station']:%d %b %Y}".upper(), st["sub"])],
                  [Paragraph(inc["title"], st["title"])],
                  [Paragraph(f"Callsign <b>{m['callsign']}</b> · Aircraft {AC['name']} · Operating from "
                             f"{op['icao']} {op['name']}", st["sub"])],
                  [Paragraph("Simulation only — notional data — not for real-world use", st["sub"])]],
                 colWidths=[180 * mm])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), DARK), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                              ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                              ("LINEBELOW", (0, -1), (-1, -1), 3, RED)]))
    s += [head, Spacer(1, 4)]

    s.append(Paragraph("1 · SITUATION", st["h"]))
    adapted = " <i>(Scenario adapted for the game: dispersible oil.)</i>" if inc.get("adapted") else ""
    s.append(Paragraph(f"{inc['situation']} Spill at about {_z(t['spill'])}. Spotter estimate: "
                       f"{oil['on_water_m3']:,} m³ on the water, {oil['thick_m3']:,} m³ thick oil "
                       f"(Bonn code {oil['thick_bonn']}, about {oil['thick_km2']} km²), drifting "
                       f"{oil['drift_dir']:03d}° at {oil['drift_kt']} kt.{adapted}", st["body"]))

    s.append(Paragraph("2 · MISSION", st["h"]))
    win = ("Fresh oil keeps surfacing at the source: treat the freshest, thickest oil first."
           if m["continuous_release"] else f"Treat before the dispersibility window closes at {_z(t['window_close'])}.")
    s.append(Paragraph(f"Treat the thick part of the slick with {sp['load_l']:,} L of dispersant in {sp['passes']} "
                       f"passes ({sp['area_ha']} ha). {win} Oil: {inc['oil']}. "
                       f"Total need {sp['dispersant_need_l']:,} L, i.e. {sp['sorties_needed']} sortie(s); "
                       f"{m['sorties_possible']} possible today.", st["body"]))

    s.append(Paragraph("3 · TIMELINE (UTC)", st["h"]))
    rows = [["Alert", _z(t["alert"])]]
    if m["deployment"]:
        dep = m["deployment"]
        rows.append(["Deployment", f"{' – '.join(dep['stops'])} · {dep['total_nm']:,} NM · "
                                   f"about {dep['block_h']} h"
                     + (f" · crew rest {dep['crew_rest_h']} h" if dep.get("crew_rest_h") else "")])
    rows += [["Wheels up", f"{_z(t['wheels_up'])} · {op['icao']} · transit FL{AC['transit_fl']:03d}, "
                           f"{AC['transit_kt']} kt max ({m['transit_min']} min)"],
             ["On station", f"{_z(t['on_station'])} · IP {AC['ip_ft']:,} ft · spotter check-in"],
             ["Off station", f"{_z(t['off_station'])} · {sp['on_station_min']} min of runs"],
             ["Landing", f"{_z(t['landing'])} · {op['icao']}"],
             ["Daylight", f"sunrise {_z(t['sunrise'])} · sunset {_z(t['sunset'])}"]]
    if not m["continuous_release"]:
        rows.append(["Window", f"closes {_z(t['window_close'])} ({inc['window_h']} h)"])
    s.append(_table(rows, [32 * mm, 148 * mm], st))

    s.append(Paragraph("4 · EXECUTION · SPRAY", st["h"]))
    s.append(_table([
        ["Run-in", f"{m['heading']:03d}° into wind", "Height / speed", f"{AC['spray_ft']} ft / {AC['spray_kt']} kt"],
        ["Passes", f"{sp['passes']} × {sp['pass_nm']:.0f} NM", "Spacing", f"{sp['swath_m']:.0f} m (one swath)"],
        ["Turns", f"spray off, {AC['turn_ft']} ft", "Reposition", f"{AC['reposition_ft']} ft"],
        ["Dose", f"1:{round(1 / sp['dor'])} · {sp['rate_l_ha']} L/ha", "Abort pass", "> 200 ft or < 140 kt"],
    ], [28 * mm, 62 * mm, 28 * mm, 62 * mm], st))
    s += [Spacer(1, 4), work_area_drawing(m)]

    s.append(Paragraph("5 · WEATHER AND SEA (notional)", st["h"]))
    s.append(_table([
        ["Wind", f"{wx['wind_dir']:03d}° / {wx['wind_kt']} kt (Beaufort {wx['beaufort']})", "Sea state",
         f"{wx['sea_state']}"],
        ["Visibility", f"{wx['vis_km']:.0f} km", "Ceiling", f"{wx['ceiling_ft']:,} ft"],
        ["Sea temperature", f"{wx['sea_temp_c']:.0f} °C", "Season", inc["weather"][:90]],
    ], [28 * mm, 62 * mm, 28 * mm, 62 * mm], st))

    s.append(Paragraph("6 · AIRSPACE, NOTAM AND APPROVAL", st["h"]))
    s.append(Paragraph(f"Temporary danger area over the work area, SFC–2,000 ft, {_z(t['on_station'])} to "
                       f"{_z(t['off_station'])} plus margins (notional). Low-level flight down to 100 ft over the "
                       f"slick only. Dispersant policy: {inc['policy'][:600]}", st["body"]))

    s.append(Paragraph("7 · COORDINATION", st["h"]))
    sp_ = m["spotter"]
    s.append(_table([["Spotter", f"{sp_['callsign']} · {sp_['type']} · {sp_['height']}"],
                     ["Frequency", f"Work area {m['frequencies']['work_area']} (notional)"],
                     ["Vessels", "Response vessels on scene: keep 500 m lateral, no pass over ships"]],
                    [32 * mm, 148 * mm], st))

    s.append(Paragraph("8 · SAFETY", st["h"]))
    s.append(Paragraph(f"Sensitive areas: {inc['sensitivities'][:400].rstrip('. ')}. Minimum {AC['spray_ft']} ft over water; "
                       "go around if the spotter calls \"break\". Stop runs if visibility drops below 5 km or the "
                       "ceiling below 1,000 ft. Birds: no passes over colonies.", st["body"]))

    s.append(Paragraph("9 · WEIGHT AND FUEL (notional)", st["h"]))
    wt = m["weights"]
    s.append(_table([
        ["Dispersant", f"{sp['load_l']:,} L · {wt['dispersant_kg']:,} kg", "Fuel", f"{wt['fuel_kg']:,} kg"],
        ["Take-off weight", f"{wt['tow_kg']:,} kg (max {wt['mtow_kg']:,})", "Runway",
         f"{op['icao']} {op['runway_ft']:,} ft (min {AC['min_runway_ft']:,})"],
    ], [28 * mm, 62 * mm, 28 * mm, 62 * mm], st))

    s.append(Paragraph("10 · DIVERSIONS", st["h"]))
    alts = " · ".join(f"{a['icao']} {a['name']} ({a['runway_ft']:,} ft, {a['nm']} NM)" for a in m["alternates"])
    s.append(Paragraph(alts or "-", st["body"]))

    s.append(Paragraph("CHECKS", st["h"]))
    mark = {"ok": "OK", "warn": "CHECK", "fail": "NO-GO"}
    s.append(_table([[mark[c["status"]], c["text"]] for c in m["checks"]], [18 * mm, 162 * mm], st))

    s.append(Paragraph("WAYPOINTS", st["h"]))
    rows = [["Point", "Name", "Altitude", "Action"]] + [[r["point"], r["name"], r["alt"], r["action"]]
                                                        for r in waypoint_rows(m)]
    s.append(KeepTogether(_table(rows, [36 * mm, 46 * mm, 24 * mm, 74 * mm], st, head=True)))
    s.append(Spacer(1, 6))
    s.append(Paragraph("Sources: research/ in the oil-spill-727 repository (public sources, area-level positions). "
                       "Simulation only — notional data — not for real-world use.", st["small"]))
    return s


def write_pdf(m: dict, path) -> None:
    _font()
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm,
                            bottomMargin=14 * mm, title=f"Mission {m['id']} briefing", author="oil-spill-727")

    def footer(canvas, _doc):
        canvas.saveState()
        canvas.setFont("DV", 7)
        canvas.setFillColor(GREY)
        canvas.drawString(15 * mm, 8 * mm, f"oil-spill-727 · mission {m['id']} · {m['callsign']} · "
                                           "simulation only - notional data")
        canvas.drawRightString(195 * mm, 8 * mm, f"page {canvas.getPageNumber()}")
        canvas.restoreState()

    doc.build(build_story(m), onFirstPage=footer, onLaterPages=footer)
