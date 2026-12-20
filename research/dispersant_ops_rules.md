# Aerial dispersant operations (B727 / OSRL-2Excel style) — rules for the STRATA-style mission planner

**Game simulation, public sources only, paraphrased.** Anything marked **(notional)** is a game design choice or an extrapolation not stated by a source. Researched 20 Dec 2026. Several PDFs were only partly readable (fetch truncation / OCR); gaps are listed in section 9.

## 0. Sources used
| Tag | URL |
|---|---|
| OSRL-TIS | https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf |
| OSRL-page | https://www.osrl.com/services/response/aviation/aerial-dispersant-application/ |
| OSRL-news | https://www.osrl.com/media/news/osrl-boeing-727-advanced-aerial-dispersant-capability-for-global-oil-spill-response/ |
| BSEE-EDSP | https://www.bsee.gov/sites/bsee.gov/files/instructions-for-adding-the-osrl-b727-jet-aircraft-to-the-edsp-calculator-database.pdf |
| ITOPF-TIP4 | https://www.itopf.org/fileadmin/uploads/itopf/data/Documents/TIPS_TAPS_new/TIP_4_Use_of_Dispersants_to_Treat_Oil_Spills.pdf |
| ITOPF-TIP2 | https://www.itopf.org/fileadmin/uploads/itopf/data/Documents/TIPS_TAPS_new/TIP_2_Fate_of_Marine_Oil_Spills.pdf |
| ITOPF-UK | https://www.itopf.org/knowledge-resources/countries-territories-regions/united-kingdom/ |
| MarineScot | https://www.marine.gov.scot/node/12639 |
| GOV.UK-spray | https://www.gov.uk/government/publications/how-to-use-oil-spill-treatment-products-and-equipment/spraying |
| IMO-2024 | https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/OPRC%20&%20HNS/IMO%20Dispersants%20Guidelines%202024_Final.pdf |
| NAS-ch7 | https://nap.nationalacademies.org/read/736/chapter/7 |
| NAS-ch8 | https://www.nap.edu/read/736/chapter/8 |
| API-1148 | https://www.api.org/-/media/Files/EHS/Clean_Water/Oil_Spill_Prevention/API-Technical-Report-1148.pdf |
| API-2013 | https://filelib.wildlife.ca.gov/public/OSPR/rimai/2014_EROS/EROS_CD/Industry/API/Dispersants/2013_AerialVessel-API.pdf |
| RRT4 | https://nrt.org/sites/52/files/2-RRT4DI_2.PDF (US RRT4 dispersant site-safety template) |
| SMART | https://www.nrt.org/sites/2/files/SMART.pdf |
| RRT6-zone | https://www.glo.texas.gov/es/node/841 |
| AMSA-aerial | https://amsa.gov.au/node/339/printable/print |
| AMSA-disp | https://www.amsa.gov.au/marine-environment/pollution-response/should-we-use-dispersants |
| AMSA-BAOAC | https://www.amsa.gov.au/sites/default/files/2014-01-mp-amsa22-identification-oil-on-water.pdf |
| Bonn-code | https://www.bonnagreement.org/site/assets/files/3953/661044-661138-colour-code-main-report---small-scale.pdf |
| NOAA-OWJA | https://response.restoration.noaa.gov/sites/default/files/OWJA_2016.pdf |
| ITOPF-Tiers | https://www.itopf.org/fileadmin/uploads/itopf/data/Documents/Papers/Session_2_-_1_Global_Perspective_on_Tiered_Preparedness___Response_-_Andy_Nicoll__OSRL.pdf |

## 1. The aircraft (what sources say)
- OSRL operates two modified B727-200 (G-OSRA, G-OSRB) with the Tersus system, developed with T2 Aviation / 2Excel; based at London Southend EGMC (OSRL TIS, "based at the London Southend Airport"; airport page: stationed from 1 Aug 2023). Earlier: Doncaster Sheffield EGCN (closed 30 Nov 2022) then Teesside (from Nov 2022). Southend runway 05/23 = 1,856 m (6,089 ft); OSRL TIS minimum runway 6,000 ft - Southend meets it by only ~89 ft.
- Payload: OSRL says **up to 15,000 L**, **seven tanks** (OSRL-TIS). BSEE gives max dispersant 3,960 US gal (= ~14,990 L). **The 15,370 L figure from the brief was not found in any source read** → treat 15,000 L as default, 15,370 L as editable max (notional).
- Spray: **150 ft AGL, 150 kt IAS, swath 110 ft (33.5 m)**, pump 132–316.8 gpm (500–1,200 L/min) (OSRL-TIS, BSEE-EDSP). Reposition speed while spray is off: 170 kt IAS (BSEE-EDSP). 180° U-turn takes about 4 min (BSEE-EDSP).
- Transit: 400–460 kt TAS; 34,000–36,000 ft; 30,000 ft staging↔spill (BSEE-EDSP). Max range 2,500 nm (1,400 nm with booms fitted); runway ≥ 6,000 ft (OSRL-TIS).
- Endurance 3.6 h at max payload, 4.2 h max fuel/no payload, both excluding 1 h reserve (BSEE-EDSP). Weights: empty 97,471 lb, MTOW 203,100 lb, max payload 56,672 lb (OSRL-TIS).
- Dispersant is flammable cargo since 2014 rule change (hence Tersus; 9 g crash-load design) (OSRL resource page, OSRL-news).

**Consistency check (my calculation):** 150 kt = 77.2 m/s; × 33.5 m swath × 0.00468 L/m² (5 gal/acre) = 12.1 L/s ≈ **727 L/min**, inside the 500–1,200 L/min pump range. Good — the published numbers hang together.

## 2. Dosage, area, sorties
**Published figures**
- DOR (dispersant:oil): third-gen concentrate **1:5 to 1:50, 1:20 commonly used for planning** (ITOPF-TIP4). Product label starting ratios 1:10–1:50 (Corexit 9500), 1:20–1:30 (9527), 1:25 (Slickgone), 1:10–1:25 (Finasol) (AMSA-disp). API capability planning uses 1:20, with 1:40 only if proven for that oil (API-1148).
- Reference slick thickness for planning: **0.1 mm = 1 m³ oil per ha**; at 1:20 → **50 L dispersant/ha** (ITOPF-TIP4). API/BSEE/EDSP use **5 gal/acre = ~47 L/ha** (API-1148, API-2013, BSEE-EDSP). NAS: 20–70 L/ha (2–7 gal/acre) for films 0.02–0.2 mm, deposition efficiency 45–90 %, mostly 65–85 % (NAS-ch7).
- API planning assumptions: 0.1 mm thickness, effectiveness 50–90 %, **pass length 4 nm**, 12-h daylight day, 100 nm transit, race-track pattern (API-1148).
- Droplets: 350–700 µm recommended for aerial (IMO-2024, NAS-ch7); ITOPF quotes 600–800 µm. Aerial dispersant viscosity: <30 cSt not recommended, 30–60 cSt small aircraft, >60 cSt all aircraft (NAS-ch7).
- Target the **thickest part** of the slick; repeated passes on thick parts work; do not wrap spray around the outside onto sheen (NAS-ch7, GOV.UK-spray: prioritise thick patches over sheen, start at the most threatening edge).

**Formulas for the planner**
```
dose_L_per_ha      = DOR_fraction × thickness_mm × 10 000        (thickness 0.1 mm, DOR 1/20 → 50 L/ha)
swath_m            = 33.5   (110 ft)
spray_speed_ms     = 77.2   (150 kt)
flow_L_per_min     = dose_L_per_ha/10 000 × swath_m × speed_ms × 60      (≈ 727 at 46.8 L/ha; clamp 500–1 200)
area_per_sortie_ha = payload_L / dose_L_per_ha                    (15 000 L / 46.8 → ~320 ha; /50 → 300 ha)
track_length_km    = area_ha×10 000 / swath_m / 1 000             (~96 km ≈ 52 nm of live spray)
spray_minutes      = payload_L / flow_L_per_min                   (~21 min)
oil_treatable_m3   = area_ha × thickness_mm × 10 × effectiveness  (320 ha × 1 m³/ha × 0.5–0.9 → 160–290 m³ effectively dispersed)
sorties            = ceil(oil_m3 × 1000 × DOR / (payload_L × effectiveness))   # DOR=1/20: 15 000 L covers 300 m³ of oil
```
So **one 727 sortie ≈ 300–320 ha / ~300 m³ of oil at 0.1 mm** (notional derived; no source states ha per sortie). Thin sheen should not be sprayed: the spray tool should reject targets below the Bonn "metallic" class (see §4).

**Pass geometry (notional, derived)**
- Adjacent tracks spaced at one swath (≈ 35 m, ±10 % overlap). In the sim, use 2–3 NM-long passes inside the slick; API uses 4 nm for capability maths. 4 nm at 150 kt = 1.6 min of spray per pass → full load ≈ 13 passes of 4 nm.
- Between passes: spray off, climb to 300 ft, 180° turn (~4 min per BSEE figure, includes re-alignment) → a full 13-pass sortie spends ~21 min spraying + ~48 min turning ≈ **70 min in the target area**, well within 3.6 h endurance with transit (transit 100 nm at 400 kt = 15 min each way).
- Pass-to-pass lateral shift is called by the spotter (it "controls the operational area, lines up sprayers, calls pumps on/off") (RRT4; AMSA-aerial; API-2013).

## 3. Dispersibility windows
**Published**
- Viscosity at spill temperature: effective up to ~2,000–5,000 cSt; 5,000–10,000 cSt reduced; >10,000 cSt generally not dispersible (ITOPF-TIP4, IMO-2024, NAS-ch8). AMSA cites inefficacy above ~2,000–2,500 cSt for the product it modelled (AMSA-disp).
- Pour point: oils with pour point near/above sea temperature will not disperse; dispersibility ends when sea temperature is within roughly a few °C to 10–15 °C margin of pour point (ITOPF-TIP4, IMO-2024). Below its pour point, an oil behaves as Group 4 (ITOPF-TIP2).
- Weathering: window is "hours to a few days" depending on oil/conditions; spray before water-in-oil emulsion forms; slick averages ~0.1 mm within 1–2 h (ITOPF-TIP4, NAS-ch8). Emulsion tendency high with asphaltenes >0.5 % or Ni+V >15 ppm; stable emulsions 70–80 % water, up to ~5× volume; forms most readily in seas above Beaufort 3 (ITOPF-TIP2, ITOPF-TIP4).
- Do not use on diesel/gas oil/light distillates that evaporate (GOV.UK-spray).
- Salinity: ~20–40 ppt OK; falls off sharply under 5–10 ppt; not for freshwater (IMO-2024, ITOPF-TIP4, GOV.UK-spray).
- HFO/IFO380 (Group 4, SG >0.95, ≥1,500 cSt) very persistent and poor dispersal candidates; IFO180 (Group 3) about 2,400 cSt at 15 °C — borderline/poor when cool (ITOPF-TIP2, AMSA-disp).

**Game rules (notional mapping)**
| Oil class (ITOPF group) | Examples | Dispersible? | Window from release (notional) |
|---|---|---|---|
| Group 1 (light, <3 cSt) | condensate, kerosene, gasoline | No — evaporates, don't spray | — |
| Marine diesel / gas oil | | No (evaporates, GOV.UK) | — |
| Group 2 | Brent, Arabian Light, Statfjord | Yes | ~48 h; emulsion risk rises after ~24 h in Beaufort >3 |
| Group 3 | Alaska North Slope, Minas, Cabinda | Yes while <5,000 cSt | ~24 h (shorter if cold or emulsifying) |
| Group 3 fuel | IFO 180 | Poor: only first few hours and only if warm | ~6 h, effectiveness ×0.4 |
| Group 4 | IFO 380, heavy crude (Merey, Boscan) | No (>10,000 cSt or high pour point) | — |
| Waxy high-pour crude | | treat as Group 4 if sea temp < pour point + 5 °C | — |
Effectiveness multiplier (notional): ≤2,000 cSt 1.0; 2,000–5,000 linear 1.0→0.6; 5,000–10,000 linear 0.6→0.1; >10,000 0.0. Emulsified fraction multiplies by 0.3. Viscosity growth with time per oil is a per-oil `weathering_k` in the params file.

## 4. Seeing the oil: Bonn Agreement Oil Appearance Code (BAOAC)
Source (AMSA-BAOAC; confirmed in Bonn-code report which re-expresses as L/km²). Thickness estimates are rough; NOAA says aerial volume estimates can be off by 10× or more (NOAA-OWJA).

| Code | Appearance | Thickness µm | Volume m³/km² (1 m³/km² = 1 µm) |
|---|---|---|---|
| 1 | Sheen (silvery/grey) | 0.04–0.30 | 0.04–0.3 |
| 2 | Rainbow | 0.30–5.0 | 0.3–5 |
| 3 | Metallic | 5–50 | 5–50 |
| 4 | Discontinuous true oil colour | 50–200 | 50–200 |
| 5 | Continuous true oil colour | >200 | >200 |
| – | Mousse / emulsion | n/a (brown–orange–red; lighter brown = slightly emulsified, darker = emulsified, NOAA-OWJA) | |

Handy rule: **1 µm of thickness = 1 m³/km²**; and 0.1 mm = 100 µm = 100 m³/km² = **1 m³/ha** (matches the planning figure). **Spotter report volume**: `volume_m3 = Σ area_km²(code) × thickness(code)` with ±factor 2–10 uncertainty (notional spread by code: codes 1–2 ×5, code 3 ×3, codes 4–5 ×2). Dispersant targeting: codes 3–5 only; codes 1–2 are not worth spraying (they carry a vanishing share of the volume — thick patches hold >90 % of oil).
Observation practice: photo series from 1,000 / 500 / 200 / 100 ft, sun behind observer (AMSA-BAOAC); SMART Tier I observer at 200–300 ft, 30° angle to slick, sun behind (SMART, RRT4).

## 5. Regulatory and environmental constraints
- **UK**: dispersant use needs regulator approval (MMO England/Wales, Marine Scotland, DAERA-NI). **Specific case-by-case approval if water <20 m deep or within 1 nm of such depth**; elsewhere prior consultation normally expected (force majeure and "standing approvals" aside). Verified in ITOPF-UK and MarineScot (the Scottish page confirms 20 m / 1 nm; standing approvals e.g. Sullom Voe, Hound Point). Not in GOV.UK: no separate distance-from-shore figure.
- **US pre-approval zone (RRT6 Gulf)**: boundary = the farther of the **10 m depth contour or 3 nm from shore** (RRT6-zone). Other RRTs have own zones; Alaska/Northeast have pre-authorisation guides (not read in depth).
- IMO says nothing numeric on depth beyond "most applications in deep water >10 m; dispersed oil mostly in top 10 m"; shallow use only with adequate water exchange (IMO-2024, ITOPF-TIP4).
- Exclusions: freshwater, mudflats, saltmarsh unless nature conservation agency says otherwise (GOV.UK-spray); sensitive sites (fisheries, mariculture, bird colonies, MPAs) are case-by-case — game: polygons with `no_spray` flag + buffer.
- Game default (notional composite): **min depth 20 m (UK) / 10 m (US) and min 3 nm offshore → player picks regime**; inside = needs "authority approval" step in the planner with a delay (default 60 min, notional).
- Monitoring/approval: SMART Tier I (visual) is the RRT minimum; Tier II fluorometry on a vessel at ~1 m depth (pre/post transects, post-application 15–20 min after spraying); Tier III multiple depths to ~10 m (SMART). Dispersed concentrations ~30–50 ppm just under slick falling to ~1–10 ppm in top 10 m within hours (ITOPF-TIP4, IMO-2024).
- Effectiveness check: a visible change (milky-brown plume under the slick) should appear shortly after spraying; if not, stop and reassess (ITOPF-TIP4, TIP2: "monitor and stop if ineffective").

## 6. Weather and sea limits
| Item | Value | Source |
|---|---|---|
| Wind max for spraying | ≤ 25 kt (RRT4 template); UK: not above Beaufort 6 (22–27 kt) | RRT4, GOV.UK-spray |
| Wind min / mixing energy | natural dispersion needs >~5 m/s (10 kt); optimum 4–12 m/s (8–25 kt, Bft 3–6); below ~7 m/s effectiveness may be lower (not firm) | ITOPF-TIP4, NAS-ch8 |
| Sea state | very high (≥ SS5) treatment often unnecessary/impractical; too calm = poor dispersion | NAS-ch8 |
| Visibility | ≥ 3 mi | RRT4 |
| Ceiling | ≥ 1,000 ft (a 200 ft base can still find oil but not safe for 727) | RRT4; NAS-ch7 |
| Light | daylight only (12-h day assumption) | RRT4, API-1148 |
| Fog/low cloud | stop | NAS-ch7, API-2013 |
| Rain | no limit found → notional: abort if heavy rain/vis <3 mi | — |
| Spray drift | avoid if spray could blow onto land | GOV.UK-spray |

## 7. Flight operations
- **Spotter/command aircraft**: separate, trained air attack supervisor flying **above** the sprayer; finds dispersible thick oil, directs the pilot, calls start/stop spray to avoid overspray, assesses effect (AMSA-aerial, API-2013, IMO-2024, RRT4). One spotter per spray aircraft in multi-area operations; spotter speed must match sprayer (RRT4). Check-in rhythm ~10 min per API-2013 diagram. Air Operations Branch sets altitude separation, frequencies and safety criteria per incident (API-1148).
- **Altitudes**: 727 spray **150 ft** (OSRL). Smaller/other aircraft 50–100 ft (API-2013), 7–10 m (AMSA), larger aircraft prefer ≥50 ft (NAS-ch7). Game (as briefed, notional): 1,000 ft IP configure, 500 ft reposition, 300 ft in turns spray off, 150 ft spraying.
- **Safety**: multi-engine over water; safety zones/restricted airspace; monitoring vessels stay upwind ≥300 yd during aerial application; cold-water suits if water <59 °F (RRT4). Birds, vessels, platforms, mast heights: hazards from general low-level practice (notional; no numeric source). NOTAM / danger-area / temporary reserved airspace around the spray area are standard practice (RRT4 "restricted airspace"; specifics notional).
- **Coordination with surface vessels**: spotter also directs spray vessels (API-2013); SMART vessel sits upwind (see above).
- **Phraseology** (all notional; sources only say spotter calls pumps on/off, controls traffic, sets protocol): "Check-in", "Target is the thick oil, brown/black, bearing/range from you", "Pump on in 3, 2, 1 — pump on", "Pump off", "Turn left, 300 ft, line up on the next track one swath east", "Pass complete, load remaining 9,000 L", "Overspray on sheen, shift 100 m", "Dispersion confirmed: milky plume".

## 8. Response timeline and tiers
- OSRL B727: **primary aircraft mobilised within 4 h, backup within 48 h** (OSRL-TIS; "mobilisation/response time" exact meaning — notified-to-airborne vs on-scene — is not defined in the TIS; treat as 4 h to wheels-up, notional). AMSA aircraft ≤ 4 h notice (AMSA-aerial). API: dedicated aircraft 2–4 h to launch, arrival on scene 4–8 h for offshore spills; refill turnaround typically <60 min (API-2013). Duty manager 24/7 (OSRL-page).
- Tier 1 = local/facility; Tier 2 = national/regional supplement; Tier 3 = global (OSRL). High-volume aerial dispersant is a Tier 3 asset (ITOPF-Tiers). Access via OSRL membership and only where technically appropriate and authorised (OSRL-page).
- Game timeline (notional): alert T0 → authority approval (0–60 min) → wheels-up T0+4 h → transit (Southend→spill) → on-scene → N sorties with ≥ 60 min turnaround (reload 15,000 L, refuel) → debrief/SMART.

## 9. Uncertainties / gaps
- 15,370 L not found (OSRL says 15,000 L, BSEE 3,960 gal).
- No source gave ha/sortie, pass spacing, or phraseology; those are derived/notional.
- Two documents (BSEE 1070aa, PMC8989030) could not be processed; CEDRE and IPIECA aerial guides only found as links, not read.
- Rain, bird and obstacle rules: no numeric source.
- BAOAC table is from the AMSA reproduction; the Bonn Agreement report expresses it in L/km² with "Silvery/Grey" split in sheen.
