# Region: Americas + Asia-Pacific — oil-spill scenarios for the 727 dispersant planner

GAME SIMULATION. Public sources only; positions are area-level (2 decimals, approximate); anything not fetched this session is marked *unverified*/*notional*.

## Aircraft and feasibility notes

- **Fleet/base:** OSRL's two B727-2S2F(RE), G-OSRA and G-OSRB (per OSRL page); OSRL's TIS states the service is based at London Southend EGMC. Earlier moves: Doncaster Sheffield EGCN (closed Nov 2022) -> Teesside -> Southend. Routes now start from EGMC.
- **Capacity/performance (OSRL TIS, fetched):** 15,000 L Tersus system; range 2,500 NM max or 1,400 NM with spray booms; 507 kt max cruise without booms; swath 110 ft at 150 ft/150 kt; 500-1,200 L/min; min runway 6,000 ft; primary aircraft deployment within 4 h.
- **Feasibility:** Boom-config legs (<=1,400 NM) make the transatlantic route EGMC-BIKF-BGBW-CYYR feasible in 4 legs; Gulf of Mexico about 20 h block / 4-5 stops. Asia via Rome-Cairo-Bahrain-Mumbai-Colombo-Penang (Egypt/Saudi airspace, no Syria/Iraq) is 6,500-10,400 NM, 28-46 h block, 2-3 days; honestly implausible for response timing, and OSRL maintains regional stockpiles and Singapore-based capability (unverified). Only GVAC-SBFZ (1,540 NM) exceeds the boom-config range and needs the ferry configuration (max range 2,500 NM, margins unverified). Great-circle distances computed from approximate coordinates, no winds, no ATC routing, overflight/landing permissions not checked.
- Treat the 727 as a first-days wide-area asset; once on site, planner should model reload turnarounds (15,000 L ≈ 12-30 min of spraying at 500-1,200 L/min) and base the aircraft at the suggested airport.

**Verified this session:** OSRL 727 specs/base; Gulfstream 2024 (4,652 t HFO per IOPC); Marine Honour 2024 (IFO 380, ~817 m3); Montara (64 t/day operator estimate, 21 Aug-3 Nov 2009); Sanchi (136,000 t condensate); Wakashio (~3,800 t VLSFO aboard, 500-1,000 m3 estimated spill); Hebei Spirit (~10,800 t); US NCP Subpart J general rules. **Verified later (Dec 2026 pass):** runway lengths (OurAirports), historical volumes (NOAA/ITOPF; see VERIFICATION_LOG.md). **From memory (unverified):** coordinates of fields, national dispersant zones for Brazil/Canada/Alaska/Asia.

## Scenarios

### am_gom_mc_blowout — Deepwater subsea blowout, Mississippi Canyon
- **Area:** Gulf of Mexico, northern deepwater (28.74, -88.37)  
- **Cause:** deepwater_blowout  
- **Oil:** Light sweet Gulf crude (~35-40 API, notional); fresh oil + gas — dispersibility **good** (Light, low-viscosity, low-asphaltene crude disperses well when fresh; windows narrow as it weathers/emulsifies)
- **Volume:** 20,000–300,000 t (cumulative over weeks; Deepwater Horizon: NOAA lists 3.19 M bbl (133.98 M gal) for US waters; US government estimate ~4.9 M bbl released from the well over 87 days (800,000 bbl captured) = roughly 430,000-670,000 t (tonnes converted at ~7.3 bbl/t, my approximation); scenario range notional)
- **Season/weather:** Hurricane season Jun-Nov; Loop Current eddies can carry slicks east/south; summer calm gives good spraying windows  
- **Sensitivities:** Deep-sea corals, Louisiana marsh/Chandeleur, shrimp/oyster grounds, Loop Current to Florida Keys  
- **Dispersant policy:** US NCP: dispersant use needs OSC authorization with RRT consultation; regional RRT pre-authorization zones exist offshore (distance/depth thresholds unverified in this session). Subpart J requires monitoring for major/subsurface use
- **Airport:** KMSY Louis Armstrong New Orleans, runway 10,104 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMSY — 4435 NM, ~20.2 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMSY 1027
- **Briefing:** A drilling rig working a deepwater prospect in the northern Gulf has lost well control. A subsea plume is feeding a surface slick that is spreading in a light south-easterly flow, and a floating sheen is already within a day's drift of fishing grounds. The unified command has asked for aerial dispersant sorties against the thickest fresh oil while source-control is prepared. Your sortie window is limited by daylight, a developing sea breeze and coordination with other spray and surveillance aircraft in the response area.
- **Analogue:** Deepwater Horizon 2010 | **Confidence:** medium (DWH volumes verified: NOAA ORR and PBS/government estimate; tonne conversion approximate)
- **Sources:** https://en.wikipedia.org/wiki/Deepwater_Horizon_oil_spill; https://response.restoration.noaa.gov/node/1385; https://www.pbs.org/newshour/science/new-estimate-puts-oil-leak-at-49-million-barrels; https://www.epa.gov/system/files/documents/2023-06/FACT%20SHEET%20-%20NCP%20Subpart%20J_508v3.pdf; https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_gom_loop_spm — LOOP single-point-mooring hose failure
- **Area:** Gulf of Mexico, offshore Louisiana (LOOP) (28.89, -90.03)  
- **Cause:** terminal_spm  
- **Oil:** Medium sour crude (~30 API, notional) — dispersibility **good** (Medium crude, fresh, offshore, warm water; disperses well in first 24-48 h)
- **Volume:** 500–5,000 t (notional)
- **Season/weather:** Winter fronts bring sudden wind shifts; summer thunderstorms and hurricanes  
- **Sensitivities:** Barataria/Timbalier marshes, barrier islands, Grand Isle, Fourchon port facilities  
- **Dispersant policy:** US NCP/RRT VI offshore pre-authorization concept applies beyond a minimum distance/depth (unverified)
- **Airport:** KMSY Louis Armstrong New Orleans, runway 10,104 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMSY — 4435 NM, ~20.2 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMSY 1027
- **Briefing:** During VLCC offloading at a deepwater single-point mooring about 20 NM off the Louisiana coast, a floating hose string has parted and crude is leaking before pumps were stopped. A slick of several kilometres is drifting north-west toward the barrier islands in light winds. Response contractors are mobilising vessels; aerial dispersant is requested to treat the thick core before it reaches the 3 NM line and shallow water.
- **Analogue:** US Gulf terminal casualties (generic) | **Confidence:** low-medium (notional site; LOOP offshore location approximate)
- **Sources:** https://www.epa.gov/system/files/documents/2023-06/FACT%20SHEET%20-%20NCP%20Subpart%20J_508v3.pdf; https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_houston_ship_channel — Tanker collision, Galveston Bay approaches
- **Area:** Texas coast, Houston Ship Channel entrance (29.33, -94.62)  
- **Cause:** tanker_collision  
- **Oil:** Mixed: heavy bunker/HFO plus part-cargo crude or condensate — dispersibility **limited** (Shallow, turbid bay water and HFO fraction reduce dispersant effectiveness; use mostly outside the bay)
- **Volume:** 500–6,000 t (notional; Texas City Y 2014 bunker spill was a few hundred tonnes (recalled))
- **Season/weather:** Spring fog closures of the channel; Gulf fronts; hurricane season  
- **Sensitivities:** Galveston Bay oyster reefs, bird rookeries on spoil islands, Bolivar Peninsula beaches  
- **Dispersant policy:** Nearshore/bay: dispersant normally not pre-authorized; case-by-case OSC approval (unverified)
- **Airport:** KHOU Houston Hobby, runway 7,602 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KHOU — 4648 NM, ~21.0 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KHOU 1240
- **Briefing:** Two vessels have collided in fog at the entrance to the Houston Ship Channel and a tanker's cargo and bunker tanks are open. Oil is moving out of the channel with the ebb and toward Bolivar Roads. Most of it is inside waters where dispersants are rarely approved, so aerial spraying is limited to the offshore edge of the slick while booming and skimming protect the bay. The planner must decide where spraying is permitted and where it is not.
- **Analogue:** Houston Ship Channel collisions | **Confidence:** low (notional)
- **Sources:** https://www.epa.gov/system/files/documents/2023-06/FACT%20SHEET%20-%20NCP%20Subpart%20J_508v3.pdf

### am_campeche_blowout — Shallow-water blowout, Campeche Sound
- **Area:** Southern Gulf of Mexico, Mexico (19.4, -92.32)  
- **Cause:** shallow_blowout  
- **Oil:** Medium crude (~22-30 API, notional); Maya-like heavier components — dispersibility **limited** (Medium-heavy crude with higher viscosity and emulsification; dispersants help in first hours only)
- **Volume:** 10,000–100,000 t (Ixtoc I: ~126 M gal (~3.0 M bbl) released 3 Jun 1979-23 Mar 1980 (WHOI, NOAA) = roughly 410,000 t (converted at ~7.3 bbl/t, my approximation); scenario notional)
- **Season/weather:** Hurricane/northers season; hot summers  
- **Sensitivities:** Laguna de Terminos, mangroves, sea-turtle nesting beaches (Mexico and Texas)  
- **Dispersant policy:** Mexico dispersant policy unverified; Pemex is lead operator
- **Airport:** MMVR Villahermosa, runway 7,874 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMSY → MMVR — 5162 NM, ~23.6 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMSY 1027, KMSY-MMVR 727
- **Briefing:** A production-platform well in the Campeche Sound has blown out. Surface oil of medium weight is already forming mousse and moving west with the prevailing current. International support has been requested; the 727 would fly spray sorties in the first days while heavier mousse is handled by vessels. Cross-border drift toward Texas is a political and planning factor.
- **Analogue:** Ixtoc I 1979 | **Confidence:** low (Mexican policy not researched)
- **Sources:** https://en.wikipedia.org/wiki/Ixtoc_I_oil_spill; https://www.whoi.edu/oil/ixtoc-I; https://response.restoration.noaa.gov/node/1385; https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_gom_hurricane_infra — Hurricane damage to platforms and pipelines
- **Area:** Northern Gulf of Mexico shelf (29.0, -89.5)  
- **Cause:** hurricane_damage  
- **Oil:** Mixed condensate/crude from multiple points — dispersibility **good** (Mostly fresh, light-to-medium crude and condensate)
- **Volume:** 500–10,000 t (notional; Katrina/Rita 2005 produced many spill points (recalled))
- **Season/weather:** Peak Aug-Oct; spills appear after storm passage with debris and damaged helidecks  
- **Sensitivities:** Marshes, Chandeleur Islands, commercial fisheries  
- **Dispersant policy:** US NCP OSC authorization; offshore pre-authorization zones (unverified)
- **Airport:** KMSY Louis Armstrong New Orleans, runway 10,104 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMSY — 4435 NM, ~20.2 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMSY 1027
- **Briefing:** After a major hurricane crossed the shelf, aerial surveys show multiple sheens near damaged platforms and a ruptured pipeline. No single source dominates but several slicks total thousands of tonnes and the storm surge has left airfields debris-strewn. Aerial dispersant is requested on the larger offshore slicks; the planner must account for airport closures and residual winds.
- **Analogue:** Katrina/Rita 2005, Ida 2021 (analogues) | **Confidence:** low-medium
- **Sources:** https://www.epa.gov/system/files/documents/2023-06/FACT%20SHEET%20-%20NCP%20Subpart%20J_508v3.pdf

### am_bahamas_gb — Hurricane-damaged tank farm, Grand Bahama
- **Area:** Bahamas, north shore of Grand Bahama (26.62, -78.37)  
- **Cause:** terminal_hurricane  
- **Oil:** Crude/condensate and fuel from storage tanks (notional) — dispersibility **limited** (Mix of fuels; shallow coastal water and reef flats)
- **Volume:** 200–3,000 t (notional; Dorian 2019 tank-farm release volumes unverified)
- **Season/weather:** Hurricane season Jun-Nov; storm surge flooding  
- **Sensitivities:** Coral reefs, mangrove creeks, Lucayan National Park  
- **Dispersant policy:** Bahamas dispersant policy unverified
- **Airport:** MYGF Grand Bahama International, runway 11,019 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → MYGF — 4454 NM, ~21.0 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-MYGF 97
- **Briefing:** A category-4 hurricane has stalled over Grand Bahama and surge has flooded a large oil terminal. Tank damage has released oil into creeks and nearshore waters. Most oil is in very shallow water where dispersants are doubtful, and the airport is only now reopening. The 727 may be tasked with offshore slicks and aerial surveillance.
- **Analogue:** Hurricane Dorian 2019 | **Confidence:** low (volumes unverified)
- **Sources:** https://en.wikipedia.org/wiki/Hurricane_Dorian

### am_statia_sts — Ship-to-ship transfer leak, St Eustatius
- **Area:** Eastern Caribbean, St Eustatius (17.48, -62.98)  
- **Cause:** sts_terminal  
- **Oil:** Crude or heavy fuel oil, transshipment (notional) — dispersibility **good_to_limited** (Depends on cargo; fresh medium crude disperses well, HFO does not)
- **Volume:** 1,000–20,000 t (notional)
- **Season/weather:** Trade winds 15-25 kt; hurricane season  
- **Sensitivities:** Statia Marine Park coral reefs, turtle nesting, St Kitts/Saba/St Barts  
- **Dispersant policy:** Local/Dutch Caribbean policy unverified
- **Airport:** TNCM Princess Juliana, St Maarten, runway 7,546 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → TNCM — 5420 NM, ~24.6 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-TNCM 1063
- **Briefing:** A hose coupling has failed during a ship-to-ship transfer of crude near the St Eustatius terminal, releasing oil before emergency shutdown. Trade winds are driving the slick west toward Saba and St Kitts reefs. St Maarten is the only nearby airport with a runway suitable for the 727.
- **Analogue:** Caribbean transshipment risk (generic) | **Confidence:** low-medium (notional)
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_aruba_bunker — Bunkering collision off Aruba
- **Area:** Southern Caribbean, Aruba and Curacao (12.5, -70.02)  
- **Cause:** bunkering_collision  
- **Oil:** IFO/HFO bunker — dispersibility **poor** (Heavy bunker fuel; high viscosity, dispersant ineffective unless fresh and warm)
- **Volume:** 300–3,000 t (notional)
- **Season/weather:** Easterly trade winds, calm west-coast lee  
- **Sensitivities:** Coral reefs, mangroves at Spaans Lagoen, tourism beaches  
- **Dispersant policy:** Local policy unverified
- **Airport:** TNCA Aruba Reina Beatrix, runway 9,000 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → TNCA — 5344 NM, ~24.3 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-TNCA 987
- **Briefing:** A bunkering barge and a tanker have collided in the lee of the island and fuel oil is spreading north along the tourist coast. The oil is heavy and sticky, so aerial dispersant has little value; the 727 is more useful for spotting and tracking slicks. This scenario demonstrates a case where the planner should flag dispersant as poorly suited.
- **Analogue:** Trinidad 2024 (analogue for HFO) | **Confidence:** medium
- **Sources:** https://www.itopf.org/in-action/case-studies/gulfstream-trinidad-and-tobago-2024/

### am_trinidad_tobago — Barge capsize, heavy fuel oil, Tobago
- **Area:** Trinidad and Tobago, Tobago southwest (11.18, -60.77)  
- **Cause:** barge_capsize  
- **Oil:** Heavy fuel oil — dispersibility **poor** (HFO is persistent and viscous)
- **Volume:** 1,000–5,000 t (IOPC estimated 4,652 t in the 2024 Gulfstream case)
- **Season/weather:** Swell and trade winds; hurricane season edge  
- **Sensitivities:** Buccoo Reef, Bon Accord lagoon, Tobago shoreline tourism  
- **Dispersant policy:** Local policy unverified
- **Airport:** TTPP Piarco, Trinidad, runway 10,500 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → TNCM → TTPP — 5879 NM, ~27.0 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-TNCM 1063, TNCM-TTPP 459
- **Briefing:** A tug-barge unit carrying heavy fuel oil has capsized off Tobago. The oil is leaking and drifting to the shore; dispersant is not suitable for HFO. The response is dominated by shoreline clean-up, wreck salvage and logistics.
- **Analogue:** Gulfstream 2024 | **Confidence:** high (ITOPF fetched)
- **Sources:** https://www.itopf.org/in-action/case-studies/gulfstream-trinidad-and-tobago-2024/

### am_venezuela_paraguana — Refinery terminal release, Paraguana
- **Area:** Gulf of Venezuela, Paraguana Peninsula (11.74, -70.22)  
- **Cause:** terminal_failure  
- **Oil:** Medium/heavy crude (notional) — dispersibility **limited** (Heavier crude, warm water; limited effectiveness)
- **Volume:** 500–10,000 t (notional; access and sanctions constraints)
- **Season/weather:** Strong east winds; hurricane belt margin  
- **Sensitivities:** Mangroves, reefs, flamingo wetlands  
- **Dispersant policy:** Venezuela dispersant policy unverified
- **Airport:** SVJC Josefa Camejo, Paraguana, runway 9,186 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → TNCA → SVJC — 5388 NM, ~25.2 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-TNCA 987, TNCA-SVJC 44
- **Briefing:** A leak at a large refinery export terminal has produced an oil slick in the Gulf of Venezuela that is moving onto the Paraguana coast. Sanctions, airspace and permissions may complicate any foreign aircraft deployment. Treat as a political-access exercise in the planner.
- **Analogue:** Venezuela terminal spills (generic) | **Confidence:** low
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_guyana_stabroek — FPSO riser or offloading leak, Stabroek Block
- **Area:** Offshore Guyana (Stabroek) and Suriname Block 58 region (7.6, -57.3)  
- **Cause:** fpso_riser_offloading  
- **Oil:** Light sweet crude (~32 API) — dispersibility **good** (Light, low-wax crude; warm tropical water)
- **Volume:** 500–25,000 t (notional)
- **Season/weather:** Guiana Current 1-2 kt NW; ITCZ squalls, little hurricane risk  
- **Sensitivities:** Mangrove coast, turtle nesting, Shell Beach, fisheries  
- **Dispersant policy:** Guyana EPA/operator OSRP includes dispersant planning (unverified details)
- **Airport:** SYCJ Cheddi Jagan, Georgetown, runway 11,023 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYHZ → KJFK → KMIA → TNCM → TTPP → SYCJ — 6186 NM, ~28.9 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYHZ 521, CYHZ-KJFK 519, KJFK-KMIA 949, KMIA-TNCM 1063, TNCM-TTPP 459, TTPP-SYCJ 307
- **Briefing:** An FPSO offloading hose or riser leak has released crude about 100 NM offshore. The Guiana Current is carrying the slick north-west along the coast. Vessels from the operator are deploying; the 727 is requested for the first 48 h to treat offshore slicks away from mangroves.
- **Analogue:** Generic FPSO | **Confidence:** low-medium
- **Sources:** https://corporate.exxonmobil.com/-/media/global/files/locations/guyana-operations/oil-spill-response-plan_emgl.pdf; https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_brazil_santos — FPSO offloading incident, Santos Basin pre-salt
- **Area:** South Atlantic, Santos Basin (-25.2, -42.8)  
- **Cause:** fpso_offloading  
- **Oil:** Medium crude (~28-30 API) — dispersibility **good** (Medium crude, moderate wax; warm/cool mix)
- **Volume:** 500–15,000 t (notional)
- **Season/weather:** Winter fronts; southwesterlies  
- **Sensitivities:** Rio and Santos coast, Ilha Grande, Cabo Frio upwelling  
- **Dispersant policy:** Brazil: CONAMA 472/2015 regulates dispersant use, with ANVISA/IBAMA product approval (unverified details)
- **Airport:** SBGL Rio Galeao, runway 13,123 ft (verified)
- **Route from EGMC:** EGMC → LPPT → GCRR → GVAC → SBFZ → SBSV → SBGL — 5145 NM, ~22.8 h block; leg NM: EGMC-LPPT 872, LPPT-GCRR 631, GCRR-GVAC 896, GVAC-SBFZ 1540, SBFZ-SBSV 548, SBSV-SBGL 658
- **Briefing:** A shuttle tanker has parted its hawser during offloading at a pre-salt FPSO. Oil is spreading in rough winter seas. Brazil has strict dispersant rules so aerial spraying requires approval; the planner must show a pre-approval step.
- **Analogue:** Campos Basin Frade 2011 | **Confidence:** low-medium
- **Sources:** https://www.normasbrasil.com.br/norma/resolucao-472-2015_313469.html; https://www.itopf.org/knowledge-resources/countries-territories-regions/brazil/

### am_brazil_campos — Shuttle-tanker collision, Campos Basin
- **Area:** South Atlantic, Campos Basin (-22.5, -40.0)  
- **Cause:** tanker_collision  
- **Oil:** Medium/heavy crude — dispersibility **limited** (Heavier Campos crudes, emulsify rapidly)
- **Volume:** 1,000–15,000 t (notional)
- **Season/weather:** Southwest swell, cold-front winds  
- **Sensitivities:** Cabo Frio, Abrolhos, coastal resorts  
- **Dispersant policy:** CONAMA 472/2015 (unverified details)
- **Airport:** SBGL Rio Galeao, runway 13,123 ft (verified)
- **Route from EGMC:** EGMC → LPPT → GCRR → GVAC → SBFZ → SBSV → SBGL — 5145 NM, ~22.8 h block; leg NM: EGMC-LPPT 872, LPPT-GCRR 631, GCRR-GVAC 896, GVAC-SBFZ 1540, SBFZ-SBSV 548, SBSV-SBGL 658
- **Briefing:** A shuttle tanker has collided with an FPSO supply vessel. Medium to heavy crude is forming mousse. Dispersant window is short.
- **Analogue:** Frade 2011 | **Confidence:** low
- **Sources:** https://www.normasbrasil.com.br/norma/resolucao-472-2015_313469.html

### am_newfoundland_hibernia — Iceberg or storm damage, Grand Banks
- **Area:** Offshore Newfoundland, Jeanne d'Arc Basin (46.75, -48.78)  
- **Cause:** platform_vessel_incident  
- **Oil:** Light crude (~34 API) — dispersibility **good_when_warm_poor_when_cold** (Cold water raises viscosity)
- **Volume:** 1,000–20,000 t (notional)
- **Season/weather:** Fog, icebergs spring, North Atlantic storms  
- **Sensitivities:** Seabird colonies, cod/crab fisheries, Witless Bay  
- **Dispersant policy:** Canadian dispersant approval via C-NLOPB/ECCC (unverified)
- **Airport:** CYYT St John's, runway 8,502 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGBW → CYYR → CYYT — 2818 NM, ~12.7 h block; leg NM: EGMC-BIKF 1043, BIKF-BGBW 650, BGBW-CYYR 675, CYYR-CYYT 450
- **Briefing:** A shuttle tanker has been damaged and is leaking crude near an offshore platform in poor visibility. Cold sea and strong winds shorten dispersant windows. Icebergs are tracked.
- **Analogue:** Generic Grand Banks | **Confidence:** low-medium
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### am_alaska_pws — Tanker grounding, Prince William Sound
- **Area:** Alaska, Prince William Sound (60.85, -147.0)  
- **Cause:** tanker_grounding  
- **Oil:** Alaska North Slope crude (~30 API) — dispersibility **good_if_fresh** (Fresh ANS disperses well; Exxon Valdez trials showed window under ~day in calm)
- **Volume:** 5,000–40,000 t (Exxon Valdez ~37,000 t (ITOPF statistics 2025, Table 1); NOAA lists 11 M gal (261,905 bbl))
- **Season/weather:** Cold, storms  
- **Sensitivities:** Salmon hatcheries, otters, seabird colonies, fjord shorelines  
- **Dispersant policy:** Alaska RRT pre-approval zones (unverified)
- **Airport:** PACV Cordova Mudhole Smith, runway 7,500 ft (verified)
- **Route from EGMC:** EGMC → BIKF → BGSF → CYFB → CYYQ → CYEG → CYXY → PACV — 4893 NM, ~22.6 h block; leg NM: EGMC-BIKF 1043, BIKF-BGSF 716, BGSF-CYFB 485, CYFB-CYYQ 789, CYYQ-CYEG 728, CYEG-CYXY 825, CYXY-PACV 307
- **Briefing:** A laden tanker has grounded after leaving Valdez. Crude is emerging. Local resources are first responders; the 727 is flown from the UK as a special case with a very long positioning route.
- **Analogue:** Exxon Valdez | **Confidence:** medium
- **Sources:** https://en.wikipedia.org/wiki/Exxon_Valdez_oil_spill; https://www.itopf.org/fileadmin/uploads/itopf/data/Stats/Oil_Spill_Stats_brochure_2025_lo.pdf; https://response.restoration.noaa.gov/node/1385

### ap_singapore_strait — Collision in the Singapore Strait
- **Area:** Singapore Strait / Phillip Channel (1.17, 103.7)  
- **Cause:** tanker_collision  
- **Oil:** IFO 380 or crude — dispersibility **limited** (Dense traffic, shallow water; MPA decision)
- **Volume:** 800–10,000 t (Marine Honour 2024: ~817 m3 IFO 380)
- **Season/weather:** Monsoons NE Dec-Mar, SW Jun-Sep; squalls  
- **Sensitivities:** Sentosa beaches, coral at Pulau Hantu, mangroves  
- **Dispersant policy:** MPA approval needed (unverified)
- **Airport:** WSSS Changi, runway 13,123 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WSSS — 6631 NM, ~29.1 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WSSS 325 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A collision in the Singapore Strait has opened a tank. Fuel oil is drifting toward Johor and Singapore islands. Dispersants are rarely used inside the strait; most of the response is mechanical.
- **Analogue:** Marine Honour 2024 | **Confidence:** high (ITOPF fetched)
- **Sources:** https://www.itopf.org/in-action/case-studies/marine-honour-singapore-2024/

### ap_malacca_north — Tanker collision, Strait of Malacca
- **Area:** Strait of Malacca off Port Klang (2.7, 101.0)  
- **Cause:** tanker_collision  
- **Oil:** Crude or fuel oil — dispersibility **limited** (Shallow, silty, busy lanes)
- **Volume:** 2,000–20,000 t (notional)
- **Season/weather:** Sumatra squalls, SW monsoon  
- **Sensitivities:** Mangroves, fish farms, Pulau Carey  
- **Dispersant policy:** Malaysia DOE approval (unverified)
- **Airport:** WMKK KLIA, runway 13,530 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WMKK — 6482 NM, ~28.5 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WMKK 176 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A VLCC and a container vessel have collided in the Malacca Strait traffic lane. Oil is leaking south-east toward mangroves. Multiple states are involved and dispersant approval is slow.
- **Analogue:** Generic | **Confidence:** low
- **Sources:** https://www.itopf.org/in-action/case-studies/marine-honour-singapore-2024/

### ap_natuna — FPSO leak, Natuna Sea
- **Area:** South China Sea, Natuna / Anambas (4.5, 107.5)  
- **Cause:** fpso_leak  
- **Oil:** Light crude/condensate — dispersibility **good** (Light crude, warm; evaporates quickly)
- **Volume:** 500–10,000 t (notional)
- **Season/weather:** Monsoon winds, rare cyclones  
- **Sensitivities:** Reefs, Natuna islands fisheries  
- **Dispersant policy:** Indonesia approval (unverified)
- **Airport:** WIDD Batam Hang Nadim, runway 13,218 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WSSS → WIDD — 6647 NM, ~29.9 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WSSS 325, WSSS-WIDD 16 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** An FPSO offloading incident has released light crude; most of it evaporates but a slick persists.
- **Analogue:** Generic | **Confidence:** low
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### ap_gulf_thailand — SPM hose failure, Map Ta Phut
- **Area:** Gulf of Thailand, Rayong (12.55, 101.2)  
- **Cause:** spm_terminal  
- **Oil:** Crude, medium — dispersibility **good** (Medium crude, warm)
- **Volume:** 200–2,000 t (notional)
- **Season/weather:** NE monsoon Nov-Feb; SW May-Oct  
- **Sensitivities:** Samet Island, coral, tourist beaches  
- **Dispersant policy:** Thailand policy unverified
- **Airport:** VTBU U-Tapao, runway 11,500 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → VTBU — 6751 NM, ~29.5 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-VTBU 445 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A hose failure at a single point mooring has released crude near Rayong. Wind is pushing slicks toward tourist beaches.
- **Analogue:** Rayong 2013 | **Confidence:** low
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### ap_bohai — Platform leak, Bohai Bay
- **Area:** Bohai Bay, China (38.3, 120.0)  
- **Cause:** platform_leak  
- **Oil:** Medium crude plus drilling mud — dispersibility **limited** (Shallow, cold/winter)
- **Volume:** 100–2,000 t (notional; 2011 incident figures unverified)
- **Season/weather:** Winter ice, summer typhoon fringe  
- **Sensitivities:** Fisheries, Yellow River Delta  
- **Dispersant policy:** China MSA policy unverified
- **Airport:** ZSYT Yantai, runway 11,155 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → VHHH → ZSYT — 8589 NM, ~37.1 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-VHHH 1292, VHHH-ZSYT 991 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** An offshore platform leak in Bohai Bay is spreading through shallow semi-enclosed water.
- **Analogue:** Penglai 19-3 2011 | **Confidence:** low
- **Sources:** https://en.wikipedia.org/wiki/2011_Bohai_Bay_oil_spill

### ap_east_china_sea — Condensate tanker collision, East China Sea
- **Area:** East China Sea (30.0, 125.0)  
- **Cause:** tanker_collision_fire  
- **Oil:** Condensate — dispersibility **poor** (Evaporates and burns; dispersant not useful)
- **Volume:** 20,000–136,000 t (Sanchi 2018: 136,000 t cargo)
- **Season/weather:** Winter monsoon  
- **Sensitivities:** Ryukyu Islands, fisheries  
- **Dispersant policy:** Chinese/Japanese authorities unverified
- **Airport:** ZSPD Pudong, runway 13,123 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → VHHH → ZSPD — 8276 NM, ~35.9 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-VHHH 1292, VHHH-ZSPD 678 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A condensate tanker collision and fire; oil mostly burns or evaporates; no dispersant.
- **Analogue:** Sanchi 2018 | **Confidence:** high (Cedre fetched)
- **Sources:** https://cedre.fr/en/resources/incident-information-sheets/mt-sanchi

### ap_korea_taean — Storm collision, Yellow Sea
- **Area:** West coast of South Korea, Taean (36.87, 126.05)  
- **Cause:** barge_collision_storm  
- **Oil:** Mixed crude — dispersibility **limited** (Cold, near shore, multiple crudes)
- **Volume:** 5,000–15,000 t (Hebei Spirit ~10,800 t)
- **Season/weather:** Winter storms  
- **Sensitivities:** Beaches, aquaculture farms  
- **Dispersant policy:** Korea policy unverified
- **Airport:** RKSI Incheon, runway 13,123 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → VHHH → RKSI — 8715 NM, ~37.5 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-VHHH 1292, VHHH-RKSI 1117 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A towed crane barge has broken free in a gale and holed an anchored tanker, spilling crude near Daesan.
- **Analogue:** Hebei Spirit 2007 | **Confidence:** medium
- **Sources:** https://en.wikipedia.org/wiki/Hebei_Spirit_oil_spill

### ap_java_sea — Well blowout, North West Java
- **Area:** Java Sea, Indonesia (-5.9, 107.75)  
- **Cause:** shallow_blowout  
- **Oil:** Light crude — dispersibility **good** (Light crude)
- **Volume:** 500–5,000 t (notional; 2019 YYA-1 incident unverified)
- **Season/weather:** Monsoon  
- **Sensitivities:** Mangroves, Thousand Islands  
- **Dispersant policy:** Indonesia policy unverified
- **Airport:** WIII Jakarta Soekarno-Hatta, runway 12,008 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WSSS → WIII — 7107 NM, ~31.6 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WSSS 325, WSSS-WIII 476 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A shallow well off Java has blown out.
- **Analogue:** Pertamina 2019 | **Confidence:** low
- **Sources:** https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf

### ap_montara — Wellhead platform blowout, Timor Sea
- **Area:** Timor Sea, NW Australia (-12.67, 124.54)  
- **Cause:** wellhead_blowout  
- **Oil:** Light sweet crude — dispersibility **good** (Light crude, warm)
- **Volume:** 2,000–10,000 t (Operator estimate ~64 t/day over 74 days)
- **Season/weather:** Wet season Nov-Apr, dry May-Oct  
- **Sensitivities:** Ashmore Reef, Browse Basin, Rowley Shoals  
- **Dispersant policy:** AMSA National Plan permits dispersant use; dedicated contracted aircraft
- **Airport:** YPDN Darwin, runway 11,004 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WSSS → WADD → YPDN — 8487 NM, ~37.4 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WSSS 325, WSSS-WADD 903, WADD-YPDN 953 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** A wellhead platform blowout in the Timor Sea; AMSA is lead agency and light crude is spreading.
- **Analogue:** Montara 2009 | **Confidence:** high (AMSA fetched)
- **Sources:** https://amsa.gov.au/marine-environment/incidents-and-exercises/montara-well-head-platform-21-august-2009

### ap_bass_strait — Tanker grounding, Bass Strait
- **Area:** Bass Strait, Australia (-39.8, 144.0)  
- **Cause:** tanker_grounding  
- **Oil:** HFO bunker — dispersibility **poor** (HFO)
- **Volume:** 300–3,000 t (notional; Iron Baron 1995 ~300 t)
- **Season/weather:** Southern Ocean swell, westerlies  
- **Sensitivities:** Penguin colonies, King Island  
- **Dispersant policy:** AMSA/NatPlan
- **Airport:** YMML Melbourne, runway 11,998 ft (verified)
- **Route from EGMC:** EGMC → LIRF → HECA → OBBI → VABB → VCBI → WMKP → WSSS → WADD → YPPH → YPAD → YMML — 10415 NM, ~46.1 h block; leg NM: EGMC-LIRF 753, LIRF-HECA 1161, HECA-OBBI 1043, OBBI-VABB 1303, VABB-VCBI 824, VCBI-WMKP 1222, WMKP-WSSS 325, WSSS-WADD 903, WADD-YPPH 1393, YPPH-YPAD 1142, YPAD-YMML 346 (HECA-OBBI crosses Egyptian then Saudi airspace (no Syria/Iraq). Overflight permissions unverified.)
- **Briefing:** An iron-ore carrier has grounded near King Island and fuel oil is leaking.
- **Analogue:** Iron Baron 1995 | **Confidence:** low
- **Sources:** https://amsa.gov.au/marine-environment/incidents-and-exercises/montara-well-head-platform-21-august-2009

## High-risk zones

- **Mississippi Canyon / LOOP / Louisiana shelf** (28.8, -89.5), risk 5/5 notional: Densest deepwater drilling and VLCC offloading in the Americas; hurricane exposure
- **Houston Ship Channel / Galveston Bay** (29.33, -94.62), risk 4/5 notional: Heavy tanker traffic and fog closures
- **Straits of Florida / Bahamas** (26.5, -78.5), risk 3/5 notional: Hurricane exposure, tank farms, cruise and tanker traffic
- **Caribbean transshipment hubs (Statia, Aruba, Curacao)** (15.0, -66.0), risk 3/5 notional: STS transfers, bunkering
- **Guyana/Suriname FPSO cluster** (7.6, -57.3), risk 3/5 notional: Rapid growth of FPSO operations
- **Santos/Campos pre-salt** (-23.5, -41.8), risk 4/5 notional: Shuttle tanker traffic, many FPSOs
- **Singapore Strait / Malacca** (2.0, 102.0), risk 5/5 notional: Highest tanker traffic density in region
- **South China Sea** (8.0, 110.0), risk 3/5 notional: Offshore platforms, typhoons
- **Bohai / Yellow Sea** (38.0, 121.0), risk 3/5 notional: Shallow, platforms, winter ice
- **Timor Sea / NW Shelf** (-12.5, 124.5), risk 3/5 notional: Remote production, cyclones
