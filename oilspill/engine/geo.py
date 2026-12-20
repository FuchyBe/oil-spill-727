# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Great-circle helpers, coordinate formats and sun times (no external dependency)."""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta, timezone

R_NM = 3440.065


def dist_nm(a, b) -> float:
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_NM * math.asin(min(1.0, math.sqrt(h)))


def bearing(a, b) -> float:
    (la1, lo1), (la2, lo2) = a, b
    p1, p2, dl = math.radians(la1), math.radians(la2), math.radians(lo2 - lo1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360


def destination(p, brg_deg: float, d_nm: float):
    la1, lo1 = map(math.radians, p)
    th, dr = math.radians(brg_deg), d_nm / R_NM
    la2 = math.asin(math.sin(la1) * math.cos(dr) + math.cos(la1) * math.sin(dr) * math.cos(th))
    lo2 = lo1 + math.atan2(math.sin(th) * math.sin(dr) * math.cos(la1), math.cos(dr) - math.sin(la1) * math.sin(la2))
    return (math.degrees(la2), (math.degrees(lo2) + 540) % 360 - 180)


def _dms(v: float):
    v = abs(v)
    d = int(v)
    m_full = (v - d) * 60
    m = int(m_full)
    s = (m_full - m) * 60
    if round(s) == 60:
        s, m = 0, m + 1
    if m == 60:
        m, d = 0, d + 1
    return d, m, s


def fmt_simbrief(p) -> str:
    """5140N00500W (degrees + whole minutes), the lat/lon form SimBrief and most FMS accept."""
    lat, lon = p
    la = round(abs(lat) * 60)
    lo = round(abs(lon) * 60)
    return f"{la // 60:02d}{la % 60:02d}{'N' if lat >= 0 else 'S'}{lo // 60:03d}{lo % 60:02d}{'E' if lon >= 0 else 'W'}"


def fmt_dmss(p) -> str:
    """523018N0022719E (degrees, minutes, seconds), the form of the 727 add-on's own mission."""
    lat, lon = p

    def part(v, width):
        s = round(abs(v) * 3600)
        return f"{s // 3600:0{width}d}{s % 3600 // 60:02d}{s % 60:02d}"
    return f"{part(lat, 2)}{'N' if lat >= 0 else 'S'}{part(lon, 3)}{'E' if lon >= 0 else 'W'}"


def fmt_ins(p) -> str:
    """N51 39.0 W005 18.0 (degrees and decimal minutes, INS keyboard style)."""
    lat, lon = p
    d1, m1 = int(abs(lat)), (abs(lat) - int(abs(lat))) * 60
    d2, m2 = int(abs(lon)), (abs(lon) - int(abs(lon))) * 60
    return f"{'N' if lat >= 0 else 'S'}{d1:02d} {m1:04.1f} {'E' if lon >= 0 else 'W'}{d2:03d} {m2:04.1f}"


def fmt_pln(p, alt_ft: float) -> str:
    """MSFS .pln WorldPosition: N51° 39' 0.00",W5° 18' 0.00",+000150.00"""
    lat, lon = p
    d1, m1, s1 = _dms(lat)
    d2, m2, s2 = _dms(lon)
    return (f"{'N' if lat >= 0 else 'S'}{d1}° {m1}' {s1:.2f}\",{'E' if lon >= 0 else 'W'}{d2}° {m2}' {s2:.2f}\","
            f"{'+' if alt_ft >= 0 else '-'}{abs(alt_ft):09.2f}")


def sun_times_utc(p, day: date):
    """Sunrise and sunset (UTC datetimes) with the NOAA approximation; None where the sun does not rise or set."""
    lat, lon = p
    n = day.timetuple().tm_yday
    g = 2 * math.pi / 365 * (n - 1)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    cos_ha = (math.cos(math.radians(90.833)) / (math.cos(math.radians(lat)) * math.cos(decl))
              - math.tan(math.radians(lat)) * math.tan(decl))
    if not -1 <= cos_ha <= 1:
        return None, None
    ha = math.degrees(math.acos(cos_ha))
    base = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    rise = 720 - 4 * (lon + ha) - eqt
    sset = 720 - 4 * (lon - ha) - eqt
    return base + timedelta(minutes=rise), base + timedelta(minutes=sset)
