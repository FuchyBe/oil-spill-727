import json, math
AP = {  # icao: (name, lat, lon) approximate
"EGCN":("Doncaster Sheffield",53.48,-1.00),"BIKF":("Keflavik",63.99,-22.61),"BGBW":("Narsarsuaq",61.16,-45.43),
"BGSF":("Kangerlussuaq",67.02,-50.69),"CYYR":("Goose Bay",53.32,-60.43),"CYQX":("Gander",48.94,-54.57),
"CYYT":("St John's",47.62,-52.75),"CYHZ":("Halifax",44.88,-63.51),"KJFK":("New York JFK",40.64,-73.78),
"KMIA":("Miami",25.79,-80.29),"KMSY":("New Orleans",29.99,-90.26),"KHOU":("Houston Hobby",29.65,-95.28),
"MYGF":("Freeport Grand Bahama",26.56,-78.70),"TNCM":("St Maarten",18.04,-63.11),"TNCA":("Aruba",12.50,-70.02),
"TTPP":("Port of Spain Piarco",10.60,-61.34),"SVJC":("Paraguana Josefa Camejo",11.78,-70.15),
"SYCJ":("Georgetown Cheddi Jagan",6.50,-58.25),"MMVR":("Villahermosa",17.99,-92.82),
"LPPT":("Lisbon",38.77,-9.13),"GCRR":("Lanzarote",28.95,-13.61),"GVAC":("Sal",16.74,-22.95),
"SBFZ":("Fortaleza",-3.78,-38.53),"SBSV":("Salvador",-12.91,-38.33),"SBGL":("Rio Galeao",-22.81,-43.25),
"SBGR":("Sao Paulo Guarulhos",-23.43,-46.47),"CYFB":("Iqaluit",63.75,-68.55),"CYYQ":("Churchill",58.74,-94.07),
"CYEG":("Edmonton",53.31,-113.58),"CYXY":("Whitehorse",60.71,-135.07),"PACV":("Cordova Mudhole Smith",60.49,-145.48),
"LIRF":("Rome Fiumicino",41.80,12.25),"HECA":("Cairo",30.12,31.41),"OBBI":("Bahrain",26.27,50.63),
"VABB":("Mumbai",19.09,72.87),"VCBI":("Colombo",7.18,79.88),"WMKP":("Penang",5.30,100.28),
"WSSS":("Singapore Changi",1.36,103.99),"WMKK":("Kuala Lumpur",2.75,101.71),"VHHH":("Hong Kong",22.31,113.91),"WIDD":("Batam Hang Nadim",1.12,104.12),
"VTBU":("U-Tapao Rayong",12.68,101.01),"ZSYT":("Yantai",37.66,120.99),"ZSPD":("Shanghai Pudong",31.14,121.80),
"RKSI":("Seoul Incheon",37.46,126.44),"WIII":("Jakarta",-6.13,106.66),"WRRR":("Bali",-8.75,115.17),
"YPDN":("Darwin",-12.41,130.88),"YPPH":("Perth",-31.94,115.97),"YPAD":("Adelaide",-34.95,138.53),"YMML":("Melbourne",-37.67,144.84)}
def gc(a,b):
    la1,lo1=map(math.radians,AP[a][1:]);la2,lo2=map(math.radians,AP[b][1:])
    d=2*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
    return round(d*3440.065)
def route(seq):
    legs=[]
    for a,b in zip(seq,seq[1:]):
        d=gc(a,b); legs.append({"from":a,"to":b,"nm":d,"status":"ok_boom_config" if d<=1400 else ("ferry_config_only_unverified" if d<=2000 else "infeasible")})
    tot=sum(l["nm"] for l in legs)
    return {"stops":seq,"legs":legs,"total_nm":tot,"est_block_hours_at_270kt_plus_45min_per_stop":round(tot/270+0.75*(len(seq)-2),1)}
NA=["EGCN","BIKF","BGBW","CYYR"]
GULF=NA+["CYHZ","KJFK"]
CAR=GULF+["KMIA"]
SAT=["EGCN","LPPT","GCRR","GVAC","SBFZ","SBSV"]
AK=["EGCN","BIKF","BGSF","CYFB","CYYQ","CYEG","CYXY","PACV"]
AS=["EGCN","LIRF","HECA","OBBI","VABB","VCBI","WMKP"]
R={"gulf":lambda t:GULF+t,"car":lambda t:CAR+t,"nf":lambda t:NA+t,"br":lambda t:SAT+t,"ak":lambda t:AK,"as":lambda t:AS+t}
W="https://en.wikipedia.org/wiki/"
S_OSRL="https://admin.osrl.com/globalassets/technical-information-sheets/wide-area-aerial-dispersant-service-b727-tis.pdf"
S_NCP="https://www.epa.gov/system/files/documents/2023-06/FACT%20SHEET%20-%20NCP%20Subpart%20J_508v3.pdf"
S_DWH=W+"Deepwater_Horizon_oil_spill";S_IXTOC=W+"Ixtoc_I_oil_spill";S_EV=W+"Exxon_Valdez_oil_spill"
S_GULF="https://www.itopf.org/in-action/case-studies/gulfstream-trinidad-and-tobago-2024/"
S_MH="https://www.itopf.org/in-action/case-studies/marine-honour-singapore-2024/"
S_MON="https://amsa.gov.au/marine-environment/incidents-and-exercises/montara-well-head-platform-21-august-2009"
S_SAN="https://cedre.fr/en/resources/incident-information-sheets/mt-sanchi"
S_WAK="https://cedre.fr/en/resources/incident-information-sheets/wakashio"
S_HEB=W+"Hebei_Spirit_oil_spill";S_BR="https://www.normasbrasil.com.br/norma/resolucao-472-2015_313469.html"
S_BRI="https://www.itopf.org/knowledge-resources/countries-territories-regions/brazil/"
S_EXX="https://corporate.exxonmobil.com/-/media/global/files/locations/guyana-operations/oil-spill-response-plan_emgl.pdf"
S_DOR=W+"Hurricane_Dorian";S_PEN=W+"2011_Bohai_Bay_oil_spill"
def sc(id,title,area,lat,lon,cause,oil,disp,why,vmin,vmax,vnote,season,sens,policy,apt,aname,rwy,rv,tail,rkey,brief,srcs,analog,conf):
    return dict(id=id,title=title,area=area,lat=lat,lon=lon,cause_type=cause,oil_type=oil,dispersibility=disp,dispersibility_reason=why,
      volume_tonnes_min=vmin,volume_tonnes_max=vmax,volume_note=vnote,season_weather=season,sensitivities=sens,dispersant_policy=policy,
      nearest_airport_icao=apt,nearest_airport_name=aname,runway_ft_approx=rwy,runway_verified=rv,
      deployment_route=route(R[rkey](tail)),briefing_situation=brief,source_urls=srcs,historical_analogue=analog,confidence=conf)
U="unverified"
SC=[
sc("am_gom_mc_blowout","Deepwater subsea blowout, Mississippi Canyon","Gulf of Mexico, northern deepwater",28.74,-88.37,"deepwater_blowout",
 "Light sweet Gulf crude (~35-40 API, notional); fresh oil + gas","good","Light, low-viscosity, low-asphaltene crude disperses well when fresh; windows narrow as it weathers/emulsifies",
 20000,300000,"cumulative over weeks; DWH released roughly 600,000+ t over 87 days (approx, recalled); scenario range notional","Hurricane season Jun-Nov; Loop Current eddies can carry slicks east/south; summer calm gives good spraying windows",
 "Deep-sea corals, Louisiana marsh/Chandeleur, shrimp/oyster grounds, Loop Current to Florida Keys","US NCP: dispersant use needs OSC authorization with RRT consultation; regional RRT pre-authorization zones exist offshore (distance/depth thresholds "+U+" in this session). Subpart J requires monitoring for major/subsurface use",
 "KMSY","Louis Armstrong New Orleans",10100,False,["KMSY"],"gulf",
 "A drilling rig working a deepwater prospect in the northern Gulf has lost well control. A subsea plume is feeding a surface slick that is spreading in a light south-easterly flow, and a floating sheen is already within a day's drift of fishing grounds. The unified command has asked for aerial dispersant sorties against the thickest fresh oil while source-control is prepared. Your sortie window is limited by daylight, a developing sea breeze and coordination with other spray and surveillance aircraft in the response area.",
 [S_DWH,S_NCP,S_OSRL],"Deepwater Horizon 2010","medium (analogue values from memory; NCP page fetched)"),
sc("am_gom_loop_spm","LOOP single-point-mooring hose failure","Gulf of Mexico, offshore Louisiana (LOOP)",28.89,-90.03,"terminal_spm",
 "Medium sour crude (~30 API, notional)","good","Medium crude, fresh, offshore, warm water; disperses well in first 24-48 h",
 500,5000,"notional","Winter fronts bring sudden wind shifts; summer thunderstorms and hurricanes",
 "Barataria/Timbalier marshes, barrier islands, Grand Isle, Fourchon port facilities","US NCP/RRT VI offshore pre-authorization concept applies beyond a minimum distance/depth ("+U+")",
 "KMSY","Louis Armstrong New Orleans",10100,False,["KMSY"],"gulf",
 "During VLCC offloading at a deepwater single-point mooring about 20 NM off the Louisiana coast, a floating hose string has parted and crude is leaking before pumps were stopped. A slick of several kilometres is drifting north-west toward the barrier islands in light winds. Response contractors are mobilising vessels; aerial dispersant is requested to treat the thick core before it reaches the 3 NM line and shallow water.",
 [S_NCP,S_OSRL],"US Gulf terminal casualties (generic)","low-medium (notional site; LOOP offshore location approximate)"),
sc("am_houston_ship_channel","Tanker collision, Galveston Bay approaches","Texas coast, Houston Ship Channel entrance",29.33,-94.62,"tanker_collision",
 "Mixed: heavy bunker/HFO plus part-cargo crude or condensate","limited","Shallow, turbid bay water and HFO fraction reduce dispersant effectiveness; use mostly outside the bay",
 500,6000,"notional; Texas City Y 2014 bunker spill was a few hundred tonnes (recalled)","Spring fog closures of the channel; Gulf fronts; hurricane season",
 "Galveston Bay oyster reefs, bird rookeries on spoil islands, Bolivar Peninsula beaches","Nearshore/bay: dispersant normally not pre-authorized; case-by-case OSC approval ("+U+")",
 "KHOU","Houston Hobby",7600,False,["KHOU"],"gulf",
 "Two vessels have collided in fog at the entrance to the Houston Ship Channel and a tanker's cargo and bunker tanks are open. Oil is moving out of the channel with the ebb and toward Bolivar Roads. Most of it is inside waters where dispersants are rarely approved, so aerial spraying is limited to the offshore edge of the slick while booming and skimming protect the bay. The planner must decide where spraying is permitted and where it is not.",
 [S_NCP],"Houston Ship Channel collisions","low (notional)"),
sc("am_campeche_blowout","Shallow-water blowout, Campeche Sound","Southern Gulf of Mexico, Mexico",19.40,-92.32,"shallow_blowout",
 "Medium crude (~22-30 API, notional); Maya-like heavier components","limited","Medium-heavy crude with higher viscosity and emulsification; dispersants help in first hours only",
 10000,100000,"Ixtoc I leaked roughly 400,000+ t over ~9 months (recalled); scenario notional","Hurricane/northers season; hot summers",
 "Laguna de Terminos, mangroves, sea-turtle nesting beaches (Mexico and Texas)","Mexico dispersant policy "+U+"; Pemex is lead operator",
 "MMVR","Villahermosa",7900,False,["KMSY","MMVR"],"gulf",
 "A production-platform well in the Campeche Sound has blown out. Surface oil of medium weight is already forming mousse and moving west with the prevailing current. International support has been requested; the 727 would fly spray sorties in the first days while heavier mousse is handled by vessels. Cross-border drift toward Texas is a political and planning factor.",
 [S_IXTOC,S_OSRL],"Ixtoc I 1979","low (Mexican policy not researched)"),
sc("am_gom_hurricane_infra","Hurricane damage to platforms and pipelines","Northern Gulf of Mexico shelf",29.00,-89.50,"hurricane_damage",
 "Mixed condensate/crude from multiple points","good","Mostly fresh, light-to-medium crude and condensate",
 500,10000,"notional; Katrina/Rita 2005 produced many spill points (recalled)","Peak Aug-Oct; spills appear after storm passage with debris and damaged helidecks",
 "Marshes, Chandeleur Islands, commercial fisheries","US NCP OSC authorization; offshore pre-authorization zones ("+U+")",
 "KMSY","Louis Armstrong New Orleans",10100,False,["KMSY"],"gulf",
 "After a major hurricane crossed the shelf, aerial surveys show multiple sheens near damaged platforms and a ruptured pipeline. No single source dominates but several slicks total thousands of tonnes and the storm surge has left airfields debris-strewn. Aerial dispersant is requested on the larger offshore slicks; the planner must account for airport closures and residual winds.",
 [S_NCP],"Katrina/Rita 2005, Ida 2021 (analogues)","low-medium"),
sc("am_bahamas_gb","Hurricane-damaged tank farm, Grand Bahama","Bahamas, north shore of Grand Bahama",26.62,-78.37,"terminal_hurricane",
 "Crude/condensate and fuel from storage tanks (notional)","limited","Mix of fuels; shallow coastal water and reef flats",
 200,3000,"notional; Dorian 2019 tank-farm release volumes unverified","Hurricane season Jun-Nov; storm surge flooding",
 "Coral reefs, mangrove creeks, Lucayan National Park","Bahamas dispersant policy "+U,
 "MYGF","Grand Bahama International",11000,False,["MYGF"],"car",
 "A category-4 hurricane has stalled over Grand Bahama and surge has flooded a large oil terminal. Tank damage has released oil into creeks and nearshore waters. Most oil is in very shallow water where dispersants are doubtful, and the airport is only now reopening. The 727 may be tasked with offshore slicks and aerial surveillance.",
 [S_DOR],"Hurricane Dorian 2019","low (volumes unverified)"),
sc("am_statia_sts","Ship-to-ship transfer leak, St Eustatius","Eastern Caribbean, St Eustatius",17.48,-62.98,"sts_terminal",
 "Crude or heavy fuel oil, transshipment (notional)","good_to_limited","Depends on cargo; fresh medium crude disperses well, HFO does not",
 1000,20000,"notional","Trade winds 15-25 kt; hurricane season",
 "Statia Marine Park coral reefs, turtle nesting, St Kitts/Saba/St Barts","Local/Dutch Caribbean policy "+U,
 "TNCM","Princess Juliana, St Maarten",7150,False,["TNCM"],"car",
 "A hose coupling has failed during a ship-to-ship transfer of crude near the St Eustatius terminal, releasing oil before emergency shutdown. Trade winds are driving the slick west toward Saba and St Kitts reefs. St Maarten is the only nearby airport with a runway suitable for the 727.",
 [S_OSRL],"Caribbean transshipment risk (generic)","low-medium (notional)"),
sc("am_aruba_bunker","Bunkering collision off Aruba","Southern Caribbean, Aruba and Curacao",12.50,-70.02,"bunkering_collision",
 "IFO/HFO bunker","poor","Heavy bunker fuel; high viscosity, dispersant ineffective unless fresh and warm",
 300,3000,"notional","Easterly trade winds, calm west-coast lee",
 "Coral reefs, mangroves at Spaans Lagoen, tourism beaches","Local policy "+U,
 "TNCA","Aruba Reina Beatrix",9000,False,["TNCA"],"car",
 "A bunkering barge and a tanker have collided in the lee of the island and fuel oil is spreading north along the tourist coast. The oil is heavy and sticky, so aerial dispersant has little value; the 727 is more useful for spotting and tracking slicks. This scenario demonstrates a case where the planner should flag dispersant as poorly suited.",
 [S_GULF],"Trinidad 2024 (analogue for HFO)","medium"),
sc("am_trinidad_tobago","Barge capsize, heavy fuel oil, Tobago","Trinidad and Tobago, Tobago southwest",11.18,-60.77,"barge_capsize",
 "Heavy fuel oil","poor","HFO is persistent and viscous",
 1000,5000,"IOPC estimated 4,652 t in the 2024 Gulfstream case","Swell and trade winds; hurricane season edge",
 "Buccoo Reef, Bon Accord lagoon, Tobago shoreline tourism","Local policy "+U,
 "TTPP","Piarco, Trinidad",10500,False,["TNCM","TTPP"],"car",
 "A tug-barge unit carrying heavy fuel oil has capsized off Tobago. The oil is leaking and drifting to the shore; dispersant is not suitable for HFO. The response is dominated by shoreline clean-up, wreck salvage and logistics.",
 [S_GULF],"Gulfstream 2024","high (ITOPF fetched)"),
sc("am_venezuela_paraguana","Refinery terminal release, Paraguana","Gulf of Venezuela, Paraguana Peninsula",11.74,-70.22,"terminal_failure",
 "Medium/heavy crude (notional)","limited","Heavier crude, warm water; limited effectiveness",
 500,10000,"notional; access and sanctions constraints","Strong east winds; hurricane belt margin",
 "Mangroves, reefs, flamingo wetlands","Venezuela dispersant policy "+U,
 "SVJC","Josefa Camejo, Paraguana",9800,False,["TNCA","SVJC"],"car",
 "A leak at a large refinery export terminal has produced an oil slick in the Gulf of Venezuela that is moving onto the Paraguana coast. Sanctions, airspace and permissions may complicate any foreign aircraft deployment. Treat as a political-access exercise in the planner.",
 [S_OSRL],"Venezuela terminal spills (generic)","low"),
sc("am_guyana_stabroek","FPSO riser or offloading leak, Stabroek Block","Offshore Guyana (Stabroek) and Suriname Block 58 region",7.60,-57.30,"fpso_riser_offloading",
 "Light sweet crude (~32 API)","good","Light, low-wax crude; warm tropical water",
 500,25000,"notional","Guiana Current 1-2 kt NW; ITCZ squalls, little hurricane risk",
 "Mangrove coast, turtle nesting, Shell Beach, fisheries","Guyana EPA/operator OSRP includes dispersant planning ("+U+" details)",
 "SYCJ","Cheddi Jagan, Georgetown",7400,False,["TNCM","TTPP","SYCJ"],"car",
 "An FPSO offloading hose or riser leak has released crude about 100 NM offshore. The Guiana Current is carrying the slick north-west along the coast. Vessels from the operator are deploying; the 727 is requested for the first 48 h to treat offshore slicks away from mangroves.",
 [S_EXX,S_OSRL],"Generic FPSO","low-medium"),
sc("am_brazil_santos","FPSO offloading incident, Santos Basin pre-salt","South Atlantic, Santos Basin",-25.20,-42.80,"fpso_offloading",
 "Medium crude (~28-30 API)","good","Medium crude, moderate wax; warm/cool mix",
 500,15000,"notional","Winter fronts; southwesterlies",
 "Rio and Santos coast, Ilha Grande, Cabo Frio upwelling","Brazil: CONAMA 472/2015 regulates dispersant use, with ANVISA/IBAMA product approval ("+U+" details)",
 "SBGL","Rio Galeao",13100,False,["SBGL"],"br",
 "A shuttle tanker has parted its hawser during offloading at a pre-salt FPSO. Oil is spreading in rough winter seas. Brazil has strict dispersant rules so aerial spraying requires approval; the planner must show a pre-approval step.",
 [S_BR,S_BRI],"Campos Basin Frade 2011","low-medium"),
sc("am_brazil_campos","Shuttle-tanker collision, Campos Basin","South Atlantic, Campos Basin",-22.50,-40.00,"tanker_collision",
 "Medium/heavy crude","limited","Heavier Campos crudes, emulsify rapidly",
 1000,15000,"notional","Southwest swell, cold-front winds",
 "Cabo Frio, Abrolhos, coastal resorts","CONAMA 472/2015 ("+U+" details)",
 "SBGL","Rio Galeao",13100,False,["SBGL"],"br",
 "A shuttle tanker has collided with an FPSO supply vessel. Medium to heavy crude is forming mousse. Dispersant window is short.",
 [S_BR],"Frade 2011","low"),
sc("am_newfoundland_hibernia","Iceberg or storm damage, Grand Banks","Offshore Newfoundland, Jeanne d'Arc Basin",46.75,-48.78,"platform_vessel_incident",
 "Light crude (~34 API)","good_when_warm_poor_when_cold","Cold water raises viscosity",
 1000,20000,"notional","Fog, icebergs spring, North Atlantic storms",
 "Seabird colonies, cod/crab fisheries, Witless Bay","Canadian dispersant approval via C-NLOPB/ECCC ("+U+")",
 "CYYT","St John's",8500,False,["CYYT"],"nf",
 "A shuttle tanker has been damaged and is leaking crude near an offshore platform in poor visibility. Cold sea and strong winds shorten dispersant windows. Icebergs are tracked.",
 [S_OSRL],"Generic Grand Banks","low-medium"),
sc("am_alaska_pws","Tanker grounding, Prince William Sound","Alaska, Prince William Sound",60.85,-147.00,"tanker_grounding",
 "Alaska North Slope crude (~30 API)","good_if_fresh","Fresh ANS disperses well; Exxon Valdez trials showed window under ~day in calm",
 5000,40000,"Exxon Valdez ~37,000 t (recalled)","Cold, storms",
 "Salmon hatcheries, otters, seabird colonies, fjord shorelines","Alaska RRT pre-approval zones ("+U+")",
 "PACV","Cordova Mudhole Smith",7500,False,["PACV"],"ak",
 "A laden tanker has grounded after leaving Valdez. Crude is emerging. Local resources are first responders; the 727 is flown from the UK as a special case with a very long positioning route.",
 [S_EV],"Exxon Valdez","medium"),
sc("ap_singapore_strait","Collision in the Singapore Strait","Singapore Strait / Phillip Channel",1.17,103.70,"tanker_collision",
 "IFO 380 or crude","limited","Dense traffic, shallow water; MPA decision",
 800,10000,"Marine Honour 2024: ~817 m3 IFO 380","Monsoons NE Dec-Mar, SW Jun-Sep; squalls",
 "Sentosa beaches, coral at Pulau Hantu, mangroves","MPA approval needed ("+U+")",
 "WSSS","Changi",13000,False,["WSSS"],"as",
 "A collision in the Singapore Strait has opened a tank. Fuel oil is drifting toward Johor and Singapore islands. Dispersants are rarely used inside the strait; most of the response is mechanical.",
 [S_MH],"Marine Honour 2024","high (ITOPF fetched)"),
sc("ap_malacca_north","Tanker collision, Strait of Malacca","Strait of Malacca off Port Klang",2.70,101.00,"tanker_collision",
 "Crude or fuel oil","limited","Shallow, silty, busy lanes",
 2000,20000,"notional","Sumatra squalls, SW monsoon",
 "Mangroves, fish farms, Pulau Carey","Malaysia DOE approval ("+U+")",
 "WMKK","KLIA",13000,False,["WMKK"],"as",
 "A VLCC and a container vessel have collided in the Malacca Strait traffic lane. Oil is leaking south-east toward mangroves. Multiple states are involved and dispersant approval is slow.",
 [S_MH],"Generic","low"),
sc("ap_natuna","FPSO leak, Natuna Sea","South China Sea, Natuna / Anambas",4.50,107.50,"fpso_leak",
 "Light crude/condensate","good","Light crude, warm; evaporates quickly",
 500,10000,"notional","Monsoon winds, rare cyclones",
 "Reefs, Natuna islands fisheries","Indonesia approval ("+U+")",
 "WIDD","Batam Hang Nadim",11150,False,["WSSS","WIDD"],"as",
 "An FPSO offloading incident has released light crude; most of it evaporates but a slick persists.",
 [S_OSRL],"Generic","low"),
sc("ap_gulf_thailand","SPM hose failure, Map Ta Phut","Gulf of Thailand, Rayong",12.55,101.20,"spm_terminal",
 "Crude, medium","good","Medium crude, warm",
 200,2000,"notional","NE monsoon Nov-Feb; SW May-Oct",
 "Samet Island, coral, tourist beaches","Thailand policy "+U,
 "VTBU","U-Tapao",11500,False,["WMKP","VTBU"],"as",
 "A hose failure at a single point mooring has released crude near Rayong. Wind is pushing slicks toward tourist beaches.",
 [S_OSRL],"Rayong 2013","low"),
sc("ap_bohai","Platform leak, Bohai Bay","Bohai Bay, China",38.30,120.00,"platform_leak",
 "Medium crude plus drilling mud","limited","Shallow, cold/winter",
 100,2000,"notional; 2011 incident figures unverified","Winter ice, summer typhoon fringe",
 "Fisheries, Yellow River Delta","China MSA policy "+U,
 "ZSYT","Yantai",10000,False,["VHHH","ZSYT"],"as",
 "An offshore platform leak in Bohai Bay is spreading through shallow semi-enclosed water.",
 [S_PEN],"Penglai 19-3 2011","low"),
sc("ap_east_china_sea","Condensate tanker collision, East China Sea","East China Sea",30.00,125.00,"tanker_collision_fire",
 "Condensate","poor","Evaporates and burns; dispersant not useful",
 20000,136000,"Sanchi 2018: 136,000 t cargo","Winter monsoon",
 "Ryukyu Islands, fisheries","Chinese/Japanese authorities "+U,
 "ZSPD","Pudong",12000,False,["VHHH","ZSPD"],"as",
 "A condensate tanker collision and fire; oil mostly burns or evaporates; no dispersant.",
 [S_SAN],"Sanchi 2018","high (Cedre fetched)"),
sc("ap_korea_taean","Storm collision, Yellow Sea","West coast of South Korea, Taean",36.87,126.05,"barge_collision_storm",
 "Mixed crude","limited","Cold, near shore, multiple crudes",
 5000,15000,"Hebei Spirit ~10,800 t","Winter storms",
 "Beaches, aquaculture farms","Korea policy "+U,
 "RKSI","Incheon",12300,False,["VHHH","RKSI"],"as",
 "A towed crane barge has broken free in a gale and holed an anchored tanker, spilling crude near Daesan.",
 [S_HEB],"Hebei Spirit 2007","medium"),
sc("ap_java_sea","Well blowout, North West Java","Java Sea, Indonesia",-5.90,107.75,"shallow_blowout",
 "Light crude","good","Light crude",
 500,5000,"notional; 2019 YYA-1 incident unverified","Monsoon",
 "Mangroves, Thousand Islands","Indonesia policy "+U,
 "WIII","Jakarta Soekarno-Hatta",12000,False,["WSSS","WIII"],"as",
 "A shallow well off Java has blown out.",
 [S_OSRL],"Pertamina 2019","low"),
sc("ap_montara","Wellhead platform blowout, Timor Sea","Timor Sea, NW Australia",-12.67,124.54,"wellhead_blowout",
 "Light sweet crude","good","Light crude, warm",
 2000,10000,"Operator estimate ~64 t/day over 74 days","Wet season Nov-Apr, dry May-Oct",
 "Ashmore Reef, Browse Basin, Rowley Shoals","AMSA National Plan permits dispersant use; dedicated contracted aircraft",
 "YPDN","Darwin",10000,False,["WSSS","WRRR","YPDN"],"as",
 "A wellhead platform blowout in the Timor Sea; AMSA is lead agency and light crude is spreading.",
 [S_MON],"Montara 2009","high (AMSA fetched)"),
sc("ap_bass_strait","Tanker grounding, Bass Strait","Bass Strait, Australia",-39.80,144.00,"tanker_grounding",
 "HFO bunker","poor","HFO",
 300,3000,"notional; Iron Baron 1995 ~300 t","Southern Ocean swell, westerlies",
 "Penguin colonies, King Island","AMSA/NatPlan",
 "YMML","Melbourne",11900,False,["WSSS","WRRR","YPPH","YPAD","YMML"],"as",
 "An iron-ore carrier has grounded near King Island and fuel oil is leaking.",
 [S_MON],"Iron Baron 1995","low"),
]
# fix route tails for Asia: remove duplicated AS prefix handled by R lambda; alaska fixed
for s in SC:
    for l in s["deployment_route"]["legs"]:
        pass
HR=[
("hr_gom_mc_loop","Mississippi Canyon / LOOP / Louisiana shelf",28.80,-89.50,"Densest deepwater drilling and VLCC offloading in the Americas; hurricane exposure",5),
("hr_houston_sc","Houston Ship Channel / Galveston Bay",29.33,-94.62,"Heavy tanker traffic and fog closures",4),
("hr_florida_bahamas","Straits of Florida / Bahamas",26.50,-78.50,"Hurricane exposure, tank farms, cruise and tanker traffic",3),
("hr_caribbean_hubs","Caribbean transshipment hubs (Statia, Aruba, Curacao)",15.00,-66.00,"STS transfers, bunkering",3),
("hr_guyana","Guyana/Suriname FPSO cluster",7.60,-57.30,"Rapid growth of FPSO operations",3),
("hr_santos_campos","Santos/Campos pre-salt",-23.50,-41.80,"Shuttle tanker traffic, many FPSOs",4),
("hr_singapore_malacca","Singapore Strait / Malacca",2.00,102.00,"Highest tanker traffic density in region",5),
("hr_scs","South China Sea",8.00,110.00,"Offshore platforms, typhoons",3),
("hr_yellow_bohai","Bohai / Yellow Sea",38.00,121.00,"Shallow, platforms, winter ice",3),
("hr_timor","Timor Sea / NW Shelf",-12.50,124.50,"Remote production, cyclones",3),
]
HRJ=[dict(id=a,name=b,lat=c,lon=d,why=e,risk_index_1_5_notional=f) for a,b,c,d,e,f in HR]
for s_ in SC:
    print(s_["id"],s_["deployment_route"]["total_nm"],s_["deployment_route"]["est_block_hours_at_270kt_plus_45min_per_stop"],[ (l["from"]+"-"+l["to"],l["nm"]) for l in s_["deployment_route"]["legs"] if l["status"]!="ok_boom_config"])
json.dump({"scenarios":SC,"high_risk_zones":HRJ,"aircraft_notes":{}}, open("/tmp/ra/x.json","w"))

NOTES={
 "oil_spill_response_727":{"fleet":"OSRL's two B727-2S2F(RE), G-OSRA and G-OSRB (per OSRL page); OSRL's own pages say Southend EGMC is the base. EGCN is used here as requested; Doncaster has hosted the type but its role as base is unverified.",
  "dispersant_l":15000,"range_nm_with_booms":1400,"range_nm_max_ferry":2500,"cruise_kt_max_no_booms":507,
  "spray":"110 ft swath at 150 ft AGL / 150 kt, 500-1,200 L/min (OSRL TIS)","min_runway_ft":6000,"deployment":"primary aircraft within 4 h, backup within 48 h (OSRL TIS, for UKCS/regional)",
  "feasibility":"Boom-config legs (<=1,400 NM) make the transatlantic route EGCN-BIKF-BGBW-CYYR feasible in 4 legs; Gulf of Mexico about 20 h block / 4-5 stops. Asia via Rome-Cairo-Bahrain-Mumbai-Colombo-Penang is 6,600-10,500 NM, 29-47 h block, 2-3 days; honestly implausible for response timing, and OSRL maintains regional stockpiles and Singapore-based capability (unverified). Only GVAC-SBFZ (1,540 NM) exceeds the boom-config range and needs the ferry configuration (max range 2,500 NM, margins unverified). Great-circle distances computed from approximate coordinates, no winds, no ATC routing, overflight/landing permissions not checked.",
  "caveat_planner":"Treat the 727 as a first-days wide-area asset; once on site, planner should model reload turnarounds (15,000 L ≈ 12-30 min of spraying at 500-1,200 L/min) and base the aircraft at the suggested airport."}}
out={"scenarios":SC,"high_risk_zones":HRJ,"aircraft_notes":NOTES}
json.dump(out,open("/home/claude/oil-spill-727-research/region_americas_asia.json","w"),indent=1,ensure_ascii=False)
L=["# Region: Americas + Asia-Pacific — oil-spill scenarios for the 727 dispersant planner\n",
"GAME SIMULATION. Public sources only; positions are area-level (2 decimals, approximate); anything not fetched this session is marked *unverified*/*notional*.\n",
"## Aircraft and feasibility notes\n"]
n=NOTES["oil_spill_response_727"]
L+= [f"- **Fleet/base:** {n['fleet']}",f"- **Capacity/performance (OSRL TIS, fetched):** 15,000 L Tersus system; range 2,500 NM max or 1,400 NM with spray booms; 507 kt max cruise without booms; swath 110 ft at 150 ft/150 kt; 500-1,200 L/min; min runway 6,000 ft; primary aircraft deployment within 4 h.",
 f"- **Feasibility:** {n['feasibility']}",f"- {n['caveat_planner']}","",
 "**Verified this session:** OSRL 727 specs/base; Gulfstream 2024 (4,652 t HFO per IOPC); Marine Honour 2024 (IFO 380, ~817 m3); Montara (64 t/day operator estimate, 21 Aug-3 Nov 2009); Sanchi (136,000 t condensate); Wakashio (~3,800 t VLSFO aboard, 500-1,000 m3 estimated spill); Hebei Spirit (~10,800 t); US NCP Subpart J general rules. **From memory (unverified):** Deepwater Horizon/Ixtoc/Exxon Valdez volumes, runway lengths, coordinates of fields, national dispersant zones for Brazil/Canada/Alaska/Asia.\n",
 "## Scenarios\n"]
for s in SC:
    r=s["deployment_route"]
    L.append(f"### {s['id']} — {s['title']}")
    L.append(f"- **Area:** {s['area']} ({s['lat']}, {s['lon']})  \n- **Cause:** {s['cause_type']}  \n- **Oil:** {s['oil_type']} — dispersibility **{s['dispersibility']}** ({s['dispersibility_reason']})")
    L.append(f"- **Volume:** {s['volume_tonnes_min']:,}–{s['volume_tonnes_max']:,} t ({s['volume_note']})")
    L.append(f"- **Season/weather:** {s['season_weather']}  \n- **Sensitivities:** {s['sensitivities']}  \n- **Dispersant policy:** {s['dispersant_policy']}")
    L.append(f"- **Airport:** {s['nearest_airport_icao']} {s['nearest_airport_name']}, runway ~{s['runway_ft_approx']} ft (unverified)")
    L.append(f"- **Route from EGCN:** {' → '.join(r['stops'])} — {r['total_nm']} NM, ~{r['est_block_hours_at_270kt_plus_45min_per_stop']} h block; leg NM: "+", ".join(f"{l['from']}-{l['to']} {l['nm']}" for l in r['legs']))
    L.append(f"- **Briefing:** {s['briefing_situation']}")
    L.append(f"- **Analogue:** {s['historical_analogue']} | **Confidence:** {s['confidence']}")
    L.append("- **Sources:** "+"; ".join(s['source_urls'])+"\n")
L.append("## High-risk zones\n")
for z in HRJ: L.append(f"- **{z['name']}** ({z['lat']}, {z['lon']}), risk {z['risk_index_1_5_notional']}/5 notional: {z['why']}")
open("/home/claude/oil-spill-727-research/region_americas_asia.md","w").write("\n".join(L)+"\n")
