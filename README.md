# oil-spill-727 — Boeing 727 aerial dispersant missions for MSFS 2024

Plan oil-spill response missions in a Boeing 727-2S2F(RE) spray aircraft: incident, deployment, flight plan
(SimBrief / FMS), spray plan, briefing and debrief.

Status: **beta 0.1** — incident library, mission plan, briefing and exports (MSFS `.pln`, SimBrief, INS page, PDF).
In-flight tracking and debrief come next. Windows 10/11, 64-bit. Made for the FlightSim Studio B727-200F
(Oil Spill Response variant); not affiliated with FlightSim Studio, Oil Spill Response Limited or 2Excel. Simulation only — notional data — not for real-world use.

## Install
Run `OilSpill727_setup.exe` (no administrator rights needed). To update, run the newer installer: it replaces the
older version and keeps your settings and missions. A portable zip is also provided.

## Several sorties, deployments, missions to resume
When one load is not enough, the **Sortie** tile of the mission plan steps to sortie 2, 3…; the debrief offers the next
one. A deployment lists its legs (SimBrief link and a "flown" box for each). A mission kept for later is in the list
**To resume** on the Incident screen, with the same alert time, weather and oil.

## Real weather and scenario weather
The mission plan asks aviationweather.gov for the METARs near the work area (HTTPS; only a box of coordinates is
sent; can be switched off) and checks them against the limits. **Scenario weather for MSFS** writes the mission's
own weather as `OilSpill727 <mission>.WPR` in the mission folder and, when MSFS 2024 is found, in its weather
presets. Visibility is approximated (MSFS has no visibility setting, only haze).

## In flight and debrief
With the tablet app open in MSFS, the **In flight** screen of the PC app follows the sortie (height, speed, spray cue,
passes as flown, spotter messages) and the **Debrief** screen scores it pass by pass, with a PDF. The flight is kept in
the app's data folder (`flights/`). Without MSFS: `python tools/sim_flight.py` plays a scripted flight into the running app.

The PC app also plays the calls while you fly: tones for spray on / off / stop, a voice for the run-in, the track
corrections and the spotter (Windows voices; French when a French voice is installed). The **Sound** button on the In
flight screen switches between voice, tones only and silence.

## Tablet app (MSFS 2024)
`OilSpill727_tablet_MSFS2024.zip` adds **Oil Spill 727** to the simulator's own tablet (EFB): mission card, in-flight
guidance pass by pass, and the INS / FMS points. Close MSFS, unzip the folder `fuchybe-oilspill727-efb` into your MSFS 2024
`Community` folder, start MSFS. Keep oil-spill-727 running on the same PC and open a mission: the tablet shows it. The
last mission stays on the tablet when the PC app is closed. The spray ON / OFF shown is a cue worked out from your position;
the app does not read or move the aircraft's spray switch. The dispersant left is an estimate from the plan.

## Updates
The app looks for a newer version on GitHub at start-up (Help menu to switch it off, or to check now). When there is
one, a button appears at the top: two clicks download it, check its size and SHA-256, install it and restart the app.
Your settings, missions and flights are kept.

## Licence
Copyright (C) 2026 Fabian Fuchs. GNU General Public License v3.0 or later — see `LICENSE`. Missions you generate are yours.

## Support
- Support the project (Ko-fi): https://ko-fi.com/fabianfuchs
- Join the Discord (support, bugs, ideas): Cross-Tell Sim Companion — https://discord.gg/DM8kzF3gJE

---

**FR** — Planificateur de missions de lutte contre les marées noires en Boeing 727 (épandage aérien de dispersant)
pour MSFS 2024. En cours de développement. Simulation uniquement, données fictives.
