# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Weights and volumes as the pilot wants to read them: kg and litres, or lb and US gallons. The plan itself stays metric."""
LB_PER_KG, GAL_PER_L = 2.20462, 0.264172
UNITS = ("metric", "us")


def kg(v: float, units: str) -> tuple[float, str]:
    return (v * LB_PER_KG, "lb") if units == "us" else (v, "kg")


def litres(v: float, units: str) -> tuple[float, str]:
    return (v * GAL_PER_L, "US gal") if units == "us" else (v, "L")


def kg_txt(v: float, units: str) -> str:
    x, u = kg(v, units)
    return f"{x:,.0f} {u}"


def l_txt(v: float, units: str) -> str:
    x, u = litres(v, units)
    return f"{x:,.0f} {u}"
