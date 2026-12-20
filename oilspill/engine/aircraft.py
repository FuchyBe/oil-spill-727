# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Boeing 727-2S2F(RE) spray aircraft and dispersant parameters for the game.

Sources: research/dispersant_ops_rules.md and dispersant_ops_params.json (OSRL / BSEE public sheets, ITOPF, API,
Bonn Agreement), and the 727 add-on's own oil-spill mission (spray profile, 270 kt with booms). Values marked
"notional" are game choices, not published figures.
"""

AIRCRAFT = {
    "type": "B722",                 # ICAO type for SimBrief
    "name": "Boeing 727-2S2F(RE)",
    "payload_l": 15000,             # dispersant per sortie (public sheets)
    "dispersant_density": 1.02,     # kg/L, notional
    "oew_kg": 44212,                # add-on figure
    "mtow_kg": 92124,               # add-on figure
    "max_fuel_kg": 24631,           # add-on figure
    "crew_kg": 400,                 # notional
    "min_runway_ft": 6000,          # OSRL sheet
    "transit_kt": 270,              # max with spray booms fitted
    "boom_range_nm": 1400,          # range with booms fitted
    "spray_kt": 150,
    "spray_ft": 150,
    "turn_ft": 300,
    "reposition_ft": 500,
    "ip_ft": 1000,
    "inbound_ft": 2500,
    "transit_fl": 90,               # notional transit level with booms
    "swath_m": 33.5,
    "u_turn_min": 4,
    "endurance_h": 3.6,             # at full payload
    "burn_transit_kg_h": 4300,      # notional
    "burn_low_kg_h": 4800,          # notional, low level and turns
    "taxi_kg": 300,                 # notional
    "reserve_min": 45,              # notional final reserve
    "alternate_min": 30,            # notional
    "turnaround_min": 60,           # reload and refuel (research: 45-120)
    "activation_h": 2.0,            # alert to wheels up (research: 2-8 h)
}

SPRAY = {
    "dor": 0.05,                    # dispersant-to-oil ratio 1:20
    "rate_l_ha": 50,                # application rate for 0.1 mm oil at 1:20
    "pass_nm": 4.0,
    "setup_min": 10,                # spotter check-in and first run-in
    "thick_um": 200,                # Bonn code 4-5 mean thickness used for area estimates
}

LIMITS = {
    "wind_max_kt": 25,
    "wind_min_kt": 8,               # below this, little mixing energy: reduced effect
    "vis_min_km": 5,
    "ceiling_min_ft": 1000,
    "sea_state_min": 3,
    "daylight_margin_min": 15,
}

BONN = {
    1: ("Sheen", 0.04, 0.3),
    2: ("Rainbow", 0.3, 5),
    3: ("Metallic", 5, 50),
    4: ("Discontinuous true colour", 50, 200),
    5: ("Continuous true colour", 200, None),
}
