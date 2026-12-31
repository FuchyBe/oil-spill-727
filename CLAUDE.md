# oil-spill-727 — project rules (read by every agent)

oil-spill-727: Windows application for **Microsoft Flight Simulator 2024** that plans **aerial oil-dispersant missions
flown in a Boeing 727-2S2F(RE)** spray aircraft: incident scenario, deployment and flight plan (SimBrief / FMS export,
lat/lon waypoints), spray plan (racetrack, passes, sorties), full briefing and debrief.
Author: Fabian Fuchs (Cross-Tell). Status: **BETA**. It is a **game simulation**: notional data, not for real-world use.
Separate app from STRATA (decided 2026-12-20). Public repository, code and releases in the same repo.

Architecture: `oilspill/engine/` (mission plan, exports, briefing PDF — testable without Qt), `oilspill/core.py`
(version, settings, mission files), `oilspill/flight.py` (flight received from the tablet), `oilspill/realwx.py` (METAR check, `.WPR` preset), `oilspill/server.py` (local API, **127.0.0.1:47840 only**), `oilspill/app.py`
(Qt window), `web/` (interface), `efb/` (MSFS 2024 tablet app,
plain JS, `npm test` / `npm run build`; reads `/api/efb/mission`, sends the flight to `/api/efb/track`), `data/` (incidents, airports, land), `research/`, `tools/`, `tests/`, `docs/`.

## Fabian decides

- `docs/DECISIONS.md` is settled. A new idea goes to `docs/ROADMAP.md` ("To sort"), never straight into the code.
- Visible interface change: mock-up or screenshots first, Fabian's approval second.
- Pull requests are merged by Claude, automatically, once tests are green (Fabian, 2026-12-20, repeated 2026-12-31).
  Never leave one open to wait for Fabian: his remarks on a beta or its screens go into the next pull request.
- Always give Fabian the **direct link to the executable** to test.
- Verify every beta before handing it over: run the announced steps on the launched app (screenshots), tests green.

## Rules (non-negotiable)

1. Data: public sources only, area-level positions; anything not verified is marked "notional" or "unverified".
   Briefings carry "simulation only - notional data". Research files live in `research/` with their sources.
2. No real organisation's logo or name as the app's branding; the colour scheme follows the aircraft livery
   (red, white, dark grey).
3. Network: nothing leaves the PC except links the user clicks (Ko-fi, Discord), the public METAR/TAF download
   from aviationweather.gov (HTTPS, can be switched off; Fabian, 2026-12-21) and the update check (at every
   start-up, can be switched off in the Help menu; HTTPS to GitHub only; size and SHA-256 checked before installing;
   installing waits for the user's click). No telemetry.
4. No personal data (e-mail, user paths) in code, logs or published screenshots.
5. Interface texts in English and French.
6. Support links: Ko-fi https://ko-fi.com/fabianfuchs and Discord "Cross-Tell Sim Companion" https://discord.gg/DM8kzF3gJE.

## Working

- Tests must pass before every merge.
- Version: `VERSION` in `oilspill/core.py`. Release (automatic, done by Claude, who tells Fabian each time what was
  published): bump `VERSION`, write `docs/release-notes/vX.Y.Z.md`, merge to `main`. The workflow builds, then creates
  the tag and the release with the installer, the portable zip and the tablet app (`X.Y.Z-beta.N` = pre-release).
  A merge without new notes publishes nothing.
- Agents: set effort and model per task (Haiku for simple checks, Sonnet for code and research, Opus for security review).
