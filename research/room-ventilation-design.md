# Four-room ventilation: distribution, pressure and commissioning

Design study, 15 October 2026. The owner describes a large, filtered AliExpress heat-exchange ventilator with two speeds. Its manufacturer, model, electrical supply, fan curves, port arrangement and heat-exchanger type remain unidentified. The concepts and calculations below are useful layout and test scenarios; they do not select that unit or establish code compliance.

The purchase itself is now matched: **AliExpress, 16 September 2024**, truncated order title **“Household Whole House Purific...”**, variant **“1000, Ordinary type”**, quantity one. A related shopping reminder has the title **“Household Whole House Purification Air Ventilation Recycle Systems Two-Way Flow Exhaust”**. This is corroborating category evidence, not a technical datasheet or proof of exact model. **Do not interpret “1000” as m³/h, CFM or any other capacity.** [Purchase record](../source/room-ventilator.json).

The owner cannot currently provide the nameplate or a public listing and describes the unit as powerful and bulky. Reserve an accessible service zone, but do not treat that description as a verified fan duty or assume that it fits between framing members. Equipment-specific duct diameters, electrical wiring and cutout dimensions remain deferred.

## Keep three duct networks separate

The four target rooms are **the living room (L), studio (B3), second bedroom (B2) and far bedroom (B1)**. The original exhaust request concerns the attic. This room system is a separate addition. Its outdoor intake and exhaust must not connect to attic ventilation, the garage, or the Rheem's process-air ducts.

The owner plans to install the Rheem in the garage below the living room, in front of the upstairs clock position, and reports no winter freezing there. The clock is photo-estimated at **X=5.83, Y=1.77, Z=15.53 m** in `home-floorplan-3d/inventories/unit778.json`; a candidate water-heater anchor **X=5.83, Z=16.10 m** uses an assumed **+0.57 m Z offset**, with floor **Y=−2.86 m** also assumed. This replaces the generic fixture anchor and remains unmeasured. That does not make garage air a room-ventilation source, nor establish the winter minimum at an attic intake. Keep the garage separation intact. [PNNL garage separation](https://basc.pnnl.gov/resource-guides/air-sealing-attached-garage).

A genuine two-stream recovery unit ordinarily has four functions: outdoor air into the unit (OA), fresh supply to rooms (SA), room extract into the unit (RA), and exhaust outdoors (EA). Trace the actual arrows and manual labels before assigning ducts. An HRV transfers sensible heat; an ERV also transfers moisture. Neither description means that stale exhaust should be deliberately mixed into fresh supply. Filtration and two fan speeds alone do not prove recovery capability. [PNNL system descriptions](https://basc.pnnl.gov/resource-guides/whole-house-ventilation-strategies-existing-homes).

## Layout 1: supply and extract in each room

Use one supply manifold with four room branches and a separate extract manifold with four room branches. This produces **eight room terminals: four supplies and four extracts**, plus the two outdoor connections. The recovery unit still has its own supply/extract fans; this does not mean installing eight fans.

Place each room's supply to distribute air through the occupied part of the room, without directing a cold jet at a bed, desk or sofa. Place its extract sufficiently apart to avoid immediately collecting the supply jet. The final diffuser throw and placement depend on its tested flow pattern, ceiling height and furnishing positions. Two adjacent grilles above the door are not a complete distribution design.

Balance each room's supply and extract to approximately the same design rate, while also balancing the two totals at the unit. Closed bedroom doors then have much less effect on the dedicated ventilation circuit. Other exhaust appliances, wind, leakage and imperfect balancing can still create pressure differences; check with doors closed.

This arrangement is attractive when the studio and bedrooms need closed-door privacy and large transfer grilles would transmit unacceptable sound. It needs twice as many room branches and terminals as the supply side alone, more balancing points and more service space. Common manifolds can still transmit speech between rooms: allow for suitable acoustic treatment and verify noise at both speeds. More parallel branches do **not** mean adding their pressure drops together; the most resistant path governs each fan's duty.

## Layout 2: four supplies and central extract

Use the same four supply branches, with **one central extract near the hall/dining transition**, located away from kitchen cooking emissions. This gives **five room terminals**. Two smaller central extracts are an optional distribution variant, giving six terminals; they must still sum to the supply total. The central extract path carries the entire system flow, so it generally needs a larger duct/terminal than an individual bedroom branch.

The intended route is outdoors → recovery unit → clean rooms → designed transfer paths → hall/dining extract → recovery unit → outdoors. Do not use the kitchen hood, a garage opening, the attic hatch or arbitrary envelope leaks as the return route. Bathroom fans and the range hood retain their independent outside exhaust. A balanced room ventilator does not automatically provide makeup air for a high-flow hood or dryer. [PNNL balanced ventilation principles](https://basc.pnnl.gov/home-improvement-expert/checklists/balanced-hrverv), [PNNL local exhaust](https://basc.pnnl.gov/resource-guides/air-sealing-bathroom-and-kitchen-exhaust-fans).

The living room already has a modeled open passage toward dining. The far bedroom, second bedroom and studio have doors and require particular attention. An adequately sized undercut, acoustic transfer grille/jump duct or separate extract must carry each closed room's full supply. Do not count air moving through a closed door without a measured or calculated path. Keep transfer ducts sealed from attic air. [PNNL transfer paths](https://basc.pnnl.gov/resource-guides/transfer-grilles).

This is the lower-duct-count option if quiet transfer paths are acceptable. Prefer the first layout where a closed-door room cannot transfer its airflow without noise, drafts or loss of acoustic privacy. Neither arrangement can be chosen solely by shortest duct length.

## Airflow scenarios to make the layout concrete

Use three **illustrative commissioning/design test points**, pending actual occupancy and applicable requirements:

- **25 m³/h per room:** 100 m³/h total supply and the same total extract, about **58.9 CFM** each way.
- **40 m³/h per room:** 160 m³/h total supply and extract, about **94.2 CFM** each way.
- **60 m³/h per room:** 240 m³/h total supply and extract, about **141.3 CFM** each way.

These equal splits simplify comparison; final room rates need not be equal. A bedroom with two sleepers may need more outdoor air than an intermittently occupied studio. The four-room study does not establish the whole house's required rate: the occupied lower floor, bedroom classification, actual floor area, existing ventilation and jurisdiction must also be considered. Do not mistake “160 supply plus 160 extract” for 320 m³/h of fresh air delivered to the rooms.

A simple CO₂ mass balance illustrates why occupancy matters. Assume one adult generates **18 L/h** of CO₂, a perfectly mixed room, constant occupancy and no other sources. At 25, 40 and 60 m³/h of outdoor air, the steady rise above outdoor concentration is **720, 450 and 300 ppm**, respectively; two adults double those rises. Add the measured outdoor level to estimate concentration. This is an assumed adult rate, not a measurement of the household. Body size and activity matter, and CO₂ is not a general measure of all indoor pollutants or a universal safety threshold. [NIST generation-rate research](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=920870), [NIST CO₂ interpretation](https://www.nist.gov/publications/indoor-carbon-dioxide-metric-analysis-tool).

The model's assumed 2.7 m ceiling and room areas give approximate room volumes of 29.83 m³ (far bedroom), 39.56 m³ (second bedroom), 35.65 m³ (studio), and 60.05 m³ (living room). These are useful for transient calculations, not a substitute for outdoor-air requirements. At 40 m³/h, the ideal mixing time constant is roughly 45, 59, 53 and 90 minutes, respectively. A brief sensor reading just after switching speeds cannot establish the steady result.

## What a door gap can actually pass

An illustrative opening model uses `Q = Cd × A × sqrt(2 × pressure / density)`, with **Cd=0.6** and air density **1.2 kg/m³**. At a diagnostic **2 Pa** pressure difference, passing 25, 40 and 60 m³/h needs about **63, 101 and 152 cm²** of ideal clear opening. These are clear areas, not grille face dimensions.

A nominal **800 mm-wide door with a 10 mm clear gap** has 80 cm² area. Under the same assumptions, it needs about **1.26, 3.22 and 7.23 Pa** for those three rates. Carpet, a threshold, a long narrow slot or a grille can change the result substantially. The coefficient and 2 Pa target are explicit engineering examples, not product ratings or an asserted code limit. Use the actual transfer product's pressure/flow data and measure the room with its door closed. Larger, acoustically baffled transfer paths can avoid relying on a small gap, but their own resistance must be included.

## Duct pressure calculation: useful numbers before the unit is known

For one fan's most resistant external path, use the Darcy-Weisbach form:

`pressure loss = (f × length / diameter + sum of fitting K) × density × velocity² / 2`

Here velocity is volume flow divided by duct cross-sectional area. The formula separates straight-duct friction and fittings; the example uses assumed **f=0.025**, not a claim about the purchased ducts. Manufacturer fitting data and actual geometry supersede it. [ASHRAE 2025 Duct Design](https://handbook.ashrae.org/Handbooks/F25/IP/F25_Ch21/F25_Ch21_ip.aspx).

The modeled path contains **10 m of common duct at total flow**, with total fitting coefficient **K=3**, then **14 m of the longest room branch**, with **K=4**. Assume a room terminal losing **10 Pa at 40 m³/h**, a silencer losing **10 Pa at 160 m³/h**, and an outdoor hood losing **15 Pa at 160 m³/h**. Scale those assumed accessory losses with flow squared. These lengths are test allowances, not measured routes; the 10 m common path includes the external intake side and downstream trunk relevant to that fan.

With **125 mm room branches and a 160 mm common duct**, the estimated external path loss is **20.2 / 51.7 / 116.4 Pa** at the 100 / 160 / 240 m³/h system test points. At 160 m³/h total, branch velocity is **0.91 m/s** and common-duct velocity is **2.21 m/s**. At 240 m³/h these become **1.36 and 3.32 m/s**. These are hydraulic results, not certified noise predictions.

Reducing those diameters to **100 mm branches and 125 mm common duct** raises the losses to **32.6 / 83.4 / 187.6 Pa**. At the highest point the common-duct velocity reaches **5.43 m/s**. This is a strong reason to assess generous trunk space before committing to small ceiling penetrations. The generated calculation also includes 200 mm common ducts and 160 mm branches for comparison.

An extra filter imposing **30 Pa** would raise the 125/160 mm middle case from 51.7 to **81.7 Pa**; an **80 Pa** filter scenario raises it to **131.7 Pa**. These are sensitivity values, not asserted clean/dirty ratings. Do not add the unit's own filter or core loss again if its published available-external-pressure curve already includes them. Conversely, a bare-fan/free-air figure does not include those losses. Pressure and flow must be compared using the same static/total-pressure convention as the manufacturer's curve.

Do not sum four parallel branch pressure drops. Sum their flows in the common duct and calculate each complete path; balance shorter paths to the selected operating point. Check supply and extract fans separately. A central extract has a different critical path from four room extracts and needs its own calculation. The two fixed speeds may deliver quite different flows after filters and ducts are attached; they must both be measured. An arbitrary motor controller or severe damper throttling is not a substitute for a supported operating range.

## Location, servicing and outdoor terminations

Reserve a serviceable location near the central distribution route before cutting holes. The actual unit needs its approved orientation, structural support, vibration isolation, filter/core removal space and access to electrical controls. Avoid placing it directly over a bed or the studio's quiet work area if another accessible location works. A hot attic is not automatically an acceptable installation space: obtain the ambient rating for the entire unit, including motors, electronics, filter seals and condensate arrangements. Coordinate the ceiling location with the separate geometry study.

Use sealed, insulated ducts where they cross the hot attic, with suitable vapor control to prevent condensation and reduce unwanted heat gain. Keep service paths, attic ventilation baffles, AP mounting space and the HPWH's separate ducts clear. Locate outdoor intake/exhaust using the verified manufacturer's distances and applicable requirements, avoiding mutual recirculation, range-hood/dryer exhaust and garage pollutants. Do not invent a universal separation distance from the incomplete product description.

Confirm whether the actual core needs a condensate drain, the drain/trap orientation, and its frost/defrost provisions. “No winter freezing in the garage” does not establish the outdoor intake or attic equipment conditions. Cold-weather protection and a summer bypass must follow the particular unit; never improvise a bypass that mixes exhaust into supply. [DOE recovery ventilation and frost](https://www.energycodes.gov/sites/default/files/2019-09/BECP_Resource_Guide_Air_Leakage.pdf).

## Practical sequence to reach an installable design

1. **Identify and inspect the equipment.** Record the nameplate, four port labels if present, manual, voltage/frequency, approved mounting orientation, external-pressure curves at both speeds, filter specification, core type, drain and defrost behavior. If it is a supply-only filtered fan, redesign the topology accordingly; do not pretend it is balanced recovery.
2. **Set room and total duties.** Record typical/max occupancy, sleeping arrangements, closed-door use and studio noise needs. Establish the applicable whole-house and local-exhaust requirements separately. Use the three test points above to compare layouts, not as automatic final settings.
3. **Choose the transfer strategy.** Use four paired room branches if quiet transfers are impractical. Otherwise verify the door/transfer path for each room and reserve the central hall/dining extract outside the cooking zone.
4. **Measure every route.** Record branch/trunk diameters, centerline lengths, bends, tees, silencers, terminals, filters, support and insulation space. Calculate the critical supply and extract paths at both speeds against verified fan curves, with filter-loading allowance.
5. **Install and label separate paths.** Keep intake, supply, extract and discharge unambiguous; seal ducts and maintain access. Balance with measured flows, not by counting equal duct lengths or matching grille positions.
6. **Commission actual operation.** Measure every room terminal and outdoor supply/extract total at both speeds, first with doors open, then closed. Check pressure, objectionable drafts/noise, filter pressure drop, condensate and all damper/defrost states. Repeat pressure checks with bathroom fans, the range hood and dryer operating; the room ventilator does not cancel those loads automatically.
7. **Log and adjust.** Compare occupied-room CO₂ trends, humidity, outdoor conditions and comfort over representative periods. Recheck flows as filters load. Preserve the attic ventilation and HPWH controls independently throughout.

The complete calculation is stored under `room_ventilation_scenarios` in [ventilation-heat-recovery.json](../data/ventilation-heat-recovery.json). Reproduce it with [analyze_ventilation.py](../scripts/analyze_ventilation.py). Download the [27 pressure scenarios](../exports/ventilation-room-pressure.csv), [three room-flow scenarios](../exports/ventilation-room-flow.csv) and [three transfer-opening scenarios](../exports/ventilation-room-transfer.csv). None is a manufacturer performance curve or a final duct schedule.
