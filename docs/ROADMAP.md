# Roadmap

## To sort
- Default base London Southend EGMC (public OSRL pages), Doncaster EGCN as an option; runway check by take-off weight.
- Navigation: GPS/FMS mode by default (SimBrief plan with lat/lon waypoints, format `523018N0022719E`, as in the
  727 add-on's own oil-spill mission); INS mode (waypoint page to type in) for realism; VOR/DME backup on the briefing.
- Spray profile defaults from the add-on mission: 2,500 ft inbound, 1,000 ft at the initial point (configure),
  150 ft / 150-160 kt spray, 300 ft spray off in the turns, 500 ft to reposition, 270 kt max with booms.
- Incident library (research/): about 74 scenarios in NW Europe, Mediterranean / West Africa / Middle East,
  Americas / Asia, with high-risk zones; "wrong tool" cases (HFO, condensate) where dispersant is not the answer.
- Spray planning: dosage (about 50 L/ha), swath about 33 m, sortie capacity about 300 ha, number of sorties,
  pass axes and spacing; dispersibility window per oil type; wind / visibility / ceiling / daylight limits;
  depth and distance-to-coast limits per coastal state.
- Spotter aircraft reports using the Bonn Agreement oil appearance code (1 µm = 1 m³/km²).
- Long-range deployments with fuel stops (legs ≤ 1,400 NM with booms); Asia as long-haul exception.
- Briefing (PDF) and debrief (area treated, dispersant used, deviations).
- Visible oil slick in MSFS: a small add-on package (flat slick tiles, textures per Bonn code: sheen, rainbow,
  metallic, true colour) spawned by the app through SimConnect at the incident, drifting with wind/current; tiles
  lighten as passes treat them. Spray coverage tracked from the aircraft's position, height and speed (spray switch
  only if the 727 add-on exposes it). Needs a prototype first (sea-level rendering, tile size, performance).
- In-sim page: an **MSFS 2024 EFB app** (official EFB API; on the simulator's own tablet and its 2D window. The FSS 727 has
  its own clipboard instead, no way in found; FSS announced the native tablet for a later version)
  showing the briefing card, current pass, spray status and spotter messages; an **in-game toolbar panel** as an
  alternative. Link with the Windows app through 127.0.0.1 or SimConnect — to prototype first.
- Weather flow: real METAR/TAF check -> go with live weather, or write `OilSpill727 <mission>.WPR` (exactly 3 cloud
  layers, MSFS 2024 quirks: preset rewritten by the Flight Conditions page, wind near the ground) into the user's
  MSFS weather presets folder; StrataWx option once its interface for other apps is known. In flight: wind,
  visibility and precipitation at the aircraft from SimConnect, checked against the limits and logged for the debrief.
- R&D round 2 (technique and ergonomics): see `docs/RND-2026-12-21.md` — proposals to sort.
- Next after 0.1.0-beta.1: real-weather check (METAR/TAF) and scenario `.WPR`; EFB app: first version in `efb/` (to try in MSFS), next its install from the PC app; spray
  L-var of the FSS 727; slick tile prototype; in-flight tracking (audio, glance view) and debrief; units setting
  (kg/lb, L/US gal); save and resume a deployment; kneeboard card; first-start set-up; installer and update check.
- Done in 0.1.0-beta.4: in-flight screen and debrief from the tablet's samples. Still open there: audio cues and
  spotter voice, fuel and bingo, coverage of the thick oil itself (today: coverage of the planned lines), sortie 2,
  pilot logbook.
- Done in 0.1.0-beta.5: real METAR check and scenario `.WPR`. Still open there: TAF for the time on station,
  StrataWx, the haze-to-visibility table to tune in MSFS, weather in flight checked against the limits in the debrief.
