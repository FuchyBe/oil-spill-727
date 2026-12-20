# Decisions (settled)

- 2026-12-20 — Oil-spill dispersant missions in a Boeing 727 are a **separate app**, not a STRATA module.
- 2026-12-20 — Name and repository: **oil-spill-727** (FuchyBe/oil-spill-727), **public**, code and releases in the same repo.
- 2026-12-20 — App colours follow the aircraft livery (red / white).
- 2026-12-20 — Pull requests are merged automatically once tests are green.
- 2026-12-20 — Licence of the code: **GPL-3.0-or-later** (Fabian Fuchs, copyright holder), as STRATA. Generated missions are not covered.
- 2026-12-20 — Two incident levels only: **Dispersible** and **Urgent** (short dispersibility window, shown as a
  countdown). No "wrong tool" incidents in the game: research scenarios whose oil cannot be dispersed (HFO / IFO 380,
  gas oil, condensate) are rewritten with a dispersible oil (fresh IFO 180, crude cargo) and become Urgent.
- 2026-12-20 — Mock-up approved (Incident and Mission plan screens). Priority: **mission briefing, in-flight tracking and debrief**.
