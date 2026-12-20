# Verification log (Dec 2026)

Simulation only - notional scenario data. All source text paraphrased.

## 1. OSRL 727 base and runway minimum
- OSRL B727 Technical Information Sheet says the service is based at London Southend Airport, lists "Minimum Runway: 6,000 ft", max range 2,500 nm (1,400 nm with booms), 15,000 L: https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf
- OSRL news page (7 Jul 2016, edited later) names Southend: https://www.osrl.com/media/news/osrl-boeing-727-advanced-aerial-dispersant-capability-for-global-oil-spill-response/
- Southend airport page: 2Excel stations the two 727s at Southend from 1 Aug 2023: https://londonsouthendairport.com/frequently-asked-questions/2excel-faqs/
- History: Doncaster Sheffield (EGCN) -> Teesside (Nov 2022, https://teesvalley-ca.gov.uk/news/boost-as-two-oil-busting-boeing-727s-to-be-based-at-airport) -> Southend (https://aviationsourcenews.com/airline/2-excel-aviation-transfers-oil-spill-response-base-to-london-southend/). EGCN closed 30 Nov 2022, freight reopening planned 2027 (https://aviationweek.com/air-transport/airports-networks/doncaster-sheffield-plans-two-stage-reopening-2027, https://wikiwand.com/en/articles/Doncaster_Sheffield_Airport). Verdict: **EGMC is the base; EGCN is not.**
- Southend runway 05/23: 1,856 m = 6,089 ft (OurAirports 6,089 ft; airfield chart https://cixvfrclub.org.uk/operations/airfieldData/UK/EGMC_Southend.pdf). Only ~89 ft above the 6,000 ft OSRL minimum. The UK AIP/CAA PDF was not reachable from this environment (host blocked) - so "official" confirmation is TIS + chart + OurAirports, not the AIP itself.
- Changed: NWE-01 runway 5,280 -> 6,089 ft (no longer under 6,000). All routes now start at EGMC (were EGCN). dist_nm_from_egcn kept as legacy. NWE-16 nearest airport EGCN -> EGNJ Humberside (EGCN closed). Fleet text in region_americas_asia.json/.md and dispersant_ops_rules.md corrected.

## 2. Runway lengths (all ICAOs, ~95 airports)
- Source: OurAirports runways.csv (longest non-closed runway) https://github.com/davidmegginson/ourairports-data (fetched via raw.githubusercontent.com). Not a primary AIP source; spot-checks: EGMC (chart), OKKK and EGCN (Wikipedia infobox).
- Keys: region_nw_europe.json `runway_ft_approx_unverified` renamed `runway_ft_verified` (+ `runway_verified`, `runway_source`, `runway_under_6000_ft`, `dist_nm_from_egcn_note`); region_med... `airport_runway_ft` updated (+ `airport_runway_verified`, `_source`, `_under_6000_ft`, `route_stops_min_runway_ft`); region_americas... `runway_ft_approx` updated, `runway_verified` now true (+ source, under_6000 flag, `deployment_route.stops_runway_ft`).
- Many values changed by 1-100 ft; notable: LEJR 11,400 -> 7,546; EDDW 6,670 -> 8,642; EGPD 6,400 -> 6,407; EKYT 9,100 -> 8,707; MMVR 7,900 -> 7,874; TNCM 7,150 -> 7,546; LICJ ok; LIMJ 9,600 -> 9,564; EGCN 9,400 -> 9,491 (closed).
- Under 6,000 ft: none among the airports used. Marginal (<= 6,100 ft): EGMC 6,089, BGBW Narsarsuaq 6,004 (transatlantic fuel stop), LXGB Gibraltar 6,000 (not used). Also tight: EGPD 6,407 (serves NWE-09..14), SBFN 6,053 (not used).
- ICAO code errors fixed: OKBK -> **OKKK** (Kuwait Intl; OKBK does not exist), WRRR -> **WADD** (Bali Ngurah Rai; WRRR is a legacy code). OKKK longest civil runway 11,483 ft (the 15,000+ ft runway in some databases was not used).
- Not verified: pavement strength/PCN, TORA/LDA vs 727 field length at weight, landing permissions.

## 3. Historical volumes (tonnes)
- Torrey Canyon 1967: 119,000 t (ITOPF stats brochure 2025, Table 1) https://www.itopf.org/fileadmin/uploads/itopf/data/Stats/Oil_Spill_Stats_brochure_2025_lo.pdf
- Erika 1999: ~31,000 t carried, ~19,800 t spilled, broke in two 12 Dec 1999, ~400 km coast oiled (ITOPF) https://www.itopf.org/in-action/case-studies/erika-west-of-france-1999/ (old text said "~20,000 t cargo" - corrected)
- Exxon Valdez 1989: 37,000 t (ITOPF stats 2025); NOAA 11 M gal / 261,905 bbl https://response.restoration.noaa.gov/node/1385
- Deepwater Horizon 2010: NOAA 3.19 M bbl (133.98 M gal) for US waters; US government estimate ~4.9 M bbl released, ~800,000 bbl captured https://www.pbs.org/newshour/science/new-estimate-puts-oil-leak-at-49-million-barrels. Tonnes = my conversion at ~7.3 bbl/t: ~430,000-670,000 t. Old "600,000+ t" is within range.
- Ixtoc I 1979-80: ~126 M gal (~3.0 M bbl), 3 Jun 1979 - 23 Mar 1980 (WHOI https://www.whoi.edu/oil/ixtoc-I; NOAA). ~410,000 t is my conversion. Old text "~9 months" corrected to nearly 10 months.
- Scenario volume ranges stay notional.

## 4. Middle East routing (no Syria/Iraq)
- ME-01/02 (Fujairah): EGMC-LIRF-HECA-OBBI-OMFJ = 753/1,161/1,043/316 NM.
- ME-03 (Ras Tanura): EGMC-LIRF-HECA-OEDF = 753/1,161/996. ME-04/05 (Kuwait, Basrah): EGMC-LIRF-HECA-OKKK = 753/1,161/865 (keep to Saudi airspace via Tabuk/Hail; do not cut towards Iraq).
- All stops >= 9,800 ft; all legs <= 1,400 NM (great-circle from OurAirports coordinates, no wind/airway allowance; overflight permissions unverified). Larnaca no longer used as a gateway to the Gulf (still used for MED-09/10, Levant, via the Mediterranean).
- ME-06/07 Red Sea route already used Egypt/Saudi (Cairo-Jeddah-Djibouti); added note to avoid Yemeni airspace (unverified).
- MED-02: route ended at LEMG but nearest airport is LEJR - route end corrected to LEJR. MED-01 single leg 1,100 -> 921 NM (from EGMC).
- Americas/Asia: legs from EGMC recomputed (totals/block hours updated); duplicate zero-length WMKP-WMKP leg removed in ap_gulf_thailand; Asia legs HECA-OBBI cross Egypt/Saudi (note added). GVAC-SBFZ 1,540 NM still exceeds boom range (ferry config only); suggested alternative, not applied: GVAC-SBFN (Fernando de Noronha, 1,358 NM, runway 6,053 ft but restricted/tourist island - unverified) then SBFN-SBSV 647 NM.

## Not done / caveats
- Not independently confirmed: leg lengths vs real airway routing; Southend AIP (blocked); each airport's runway at a second source beyond OurAirports (only 3 spot-checks).
- Backups of the originals: /tmp/scr/*.orig.* (temporary).
