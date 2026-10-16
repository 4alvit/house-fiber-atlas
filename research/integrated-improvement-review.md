# Integrated improvement review

Independent review, 15 October 2026. This review retains the owner's current architecture: direct potable-water preheat through attic PEX into the original Rheem inlet, with no separate buffer, heat exchanger or circulation pump; two house netPower16P switches and one shed switch; independent direct-DC feeders; separate attic ventilation and room ventilation. It does not authorize construction or change live equipment. Calculated values below are scenarios, not measurements.

The strongest improvement is to commission the interfaces and measure useful outcomes before expanding equipment. The network already has a defensible layout. The thermal proposal has a plausible heat source, but its useful yield depends more on draw timing, inlet compatibility and the actual attic environment than on the nominal 100 m pipe length.

## Five priorities, in order

1. **Approve the Rheem inlet interface, then run a short instrumented PEX pilot before committing to 100 m.** Measure delivered preheat, pressure, first-draw temperature and condensation under actual use. Select final length from net electricity benefit and acceptable service, not maximum collector temperature.
2. **Commission the existing network and single-AWG10 design at its difficult operating points.** Close the real PoE load budget, verify voltage and cabinet temperature, and test the intended failure domains. Preserve V2/V3 and the shed → V3 → V2 chain unless measurements expose a specific deficiency.
3. **Survey and coordinate the attic, penetrations and water routes once.** Protect the ceiling air barrier, passive ventilation paths, service access and electrical equipment. Do not deliberately retain attic heat for the collector or use attic exhaust as a substitute for proper AP mounting.
4. **Establish the room ventilator's real duty before cutting eight openings.** The purchased “1000, Ordinary type” unit is unidentified. Compare the eight-terminal and five-terminal layouts using measured flow, closed-door behavior, pressure and noise, not cabinet size or an assumed 1000 m³/h rating.
5. **Use simple local controls and a common commissioning log.** Measure continuous loads first, use supported heater scheduling, preserve required ventilation, and keep water protection and battery control independent of a working Wi-Fi/cloud connection.

## 1. Optimize household electricity, not collector heat

The [current direct-preheat calculation](direct-inlet-preheat.md) assumes two 50 m branches, 20 m of common pipe, 45°C effective attic temperature, 20°C mains water and an unmeasured external heat-transfer coefficient of 6 W/(m²·K). At 8 L/min it predicts a 1.65°C rise, about 913 W while water flows, and 0.285 kWh of heat over a 150 L draw. At an assumed **marginal COP of 3**, the avoided heater electricity is about **0.095 kWh**. UEF 3.0 is a product test metric, not evidence that every operating interval has COP 3.

There is an additional system interaction. For fixed hot-water service, preheat `q` and unchanged marginal COP `C`, the simplified balance is:

- avoided HPWH electricity: `q / C`;
- reduced heat extraction from the garage: `q × (1 − 1/C)`.

The example therefore also removes approximately **0.190 kWh of garage cooling** that the HPWH would otherwise provide. If garage cooling is useful, some apparent water-heating saving can be offset elsewhere; during heating conditions, reducing that cooling can help. The actual garage-to-house coupling is unknown. Do not assign it the full response of a conditioned living room. PNNL's research confirms that HPWH space-conditioning interaction depends on location and building conditions; its measured percentages are not transferable to this house. [PNNL interaction study](https://www.pnnl.gov/publications/interaction-between-heat-pump-water-heaters-or-other-internal-point-source-loads-and).

Extracting heat from the attic can also change heat flow into the house. That benefit is not automatically equal to all heat collected: some energy would otherwise have left through the roof or ventilation, and the ceiling's insulation and radiant exchange matter. Count measured or defensibly modeled HVAC changes once. The correct objective is **less total electricity for equivalent hot-water service, indoor comfort and ventilation**, with water use and cost reported separately.

Continuous parasitic loads can be comparable to this thermal opportunity. If the reference 150 L event occurred once daily, its 0.095 kWh electrical equivalent would be matched by a hypothetical **4 W device running for 24 hours**. A hypothetical 20 W added fan running eight hours uses 0.160 kWh. Neither is a measured project load. These comparisons argue against adding fans or elaborate powered controls merely to increase the collector's displayed heat output.

### Pilot and acceptance evidence

First establish a manufacturer-accepted preheated-inlet arrangement for **XE50T10HM00U0**, including allowable temperatures and compatible limiting/bypass behavior. HydroBoost draws its cold mixing supply from that same inlet. Some incoming water can reach the mixed outlet without passing through the tank, and the mixer cannot cool water below both of its incoming temperatures. The exact manual does not establish a complete solar-preheat connection for this project. Preserve the factory assembly and dedicated relief/condensate connections. [Rheem AP22654 Rev01, pages 4 and 10–11](https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf).

Then test a **removable 10–25 m representative active section**, using approved potable components and the intended exposure, support and service arrangement. This is a staged experiment, not a claim that a short coil has the final two-branch hydraulics. The common risers may still be needed to reproduce the real route; inspect that route before constructing them. Keep unused wet branches out of the test arrangement or give them an explicit isolation, drainage and return-to-service procedure.

Collect the following synchronized observations:

- Flow and total volume through the **Rheem inlet branch**, including the factory mixing supply; upstream mains temperature; collector outlet temperature and temperature actually delivered to the heater after the down-riser. Other household cold-water use is not collector throughput.
- Attic air temperature/RH near the coil, representative pipe-surface temperature, garage temperature/RH, and heater electrical energy. Record incident conditions rather than equating roof temperature with effective coil temperature.
- Pressure before and after the added path during representative draws, and fixture performance during simultaneous use. Include the selected valves, strainers, backflow devices and heater in the practical check.
- First draw after sun exposure, short intermittent draws, a sustained draw, evening use, a cool morning, and the return after a normal absence. During draws, a proposed 1–5 second logging interval captures changes better than minute averages; use slower logging between events.

Pair-calibrate the water-temperature sensors before installation. A 1.65°C predicted rise is small enough that a few tenths of a degree of differential error matters. Account for probe response and transport delay. Integrate the net delivered preheat, including **negative** intervals, rather than reporting only sunny peaks. Separate initial stored heat from steady replenishment; the model's 0.657 kWh ideal warm-water inventory is not a validated bonus that can simply be added to every draw.

Compare preheat and approved-bypass operation over matched use and weather, with equivalent mixed-outlet volume and temperature. Allow the heater to return to comparable stored energy; a trial that finishes with a colder tank can appear to save electricity without doing so. A few days characterize behavior, not annual savings. Use the pilot to calibrate heat transfer and pressure, then compare candidate lengths over the observed draw profiles before scaling up.

**Decision criteria:** acceptable hot-water service and inlet/pressure limits; both final branches demonstrably flowing; no uncontrolled temperature excursion, leak or condensate damage; and positive useful benefit sufficiently above measurement uncertainty to justify the extra pipe and maintenance. Do not restrict useful fixture flow simply to make the collector outlet warmer. The existing 100 m model predicts approximately 0.51/1.75/3.63 psi of pipe/local loss at 4/8/12 L/min, but excludes several real components. An actual low-pressure supply may be much less tolerant than that isolated calculation suggests.

### Newly important interface: condensation on the active collector

During a draw, much of the bare collector can remain near mains-water temperature even when attic air is hot. **Measure outer pipe surface against local dew point.** Hot air alone does not establish that the surface stays dry. Uponor's design guidance uses this surface/dew-point comparison for condensation assessment; PNNL recommends insulating cold-water piping where condensation can occur. [Uponor design manual, chapter 5](https://www.uponor.com/getmedia/cc801bf5-7a90-426b-a4a9-5811dc4ca101/pdim-1025-rgb?sitename=USA), [PNNL pipe insulation](https://basc.pnnl.gov/resource-guides/insulating-plumbing-pipes).

Fully insulating the active collector would undermine heat collection. This is a genuine design tradeoff, not a reason to assume condensation already exists. Test it before covering a large area; keep the water route and joints away from APs, switch connections and vulnerable ceilings, and resolve any necessary drainage/containment without blocking airflow or service access. Insulate and vapor-seal the common distribution sections appropriately. Latent heat from condensation is not included in the present dry heat-transfer model and should not be advertised as free extra yield.

The owner reports frequent use and about 50 m of existing household piping. No microbial problem follows from that length, or from the proposed 27.38 L inventory. Assess actual branch throughput, temperature, disinfectant residual where appropriate, and absence/bypass handling. Generic building-water guidance identifies these factors; it does not diagnose this household or justify automatic flushing solely because a coil is long. [CDC monitoring guidance](https://www.cdc.gov/control-legionella/php/guidance/monitor-water-guidance.html).

## 2. Finish the power and network evidence, keeping the layout

The selected network is already coherent: **282 m Ethernet cut allowance**, 11 house endpoints on V2 and 13 on V3; one **39 m shed–V3 fiber cable** and a separate **15 m V3–V2 cable**. With V2 or the internal link unavailable, V3 can retain shed connectivity for all four garage endpoints and six of nine cameras. Actual recording, DHCP/DNS and control continuity still depend on service placement. This is a useful failure priority, not redundancy. [Network review](deep-network-review.md).

Retain **single AWG10 per polarity**, with independent 30 m and 35 m feeders. An optional additional cable is a disconnected spare. In the current 51.8 V / 60°C / 0.5 V internal-drop / 10 W-per-camera scenario, modeled PSE outputs are **50.598/50.488 V** and battery demand is **288.591 W**, or **6.926 kWh/day** if sustained. This covers only the defined subset. It excludes shed equipment and other unknown loads. Doubling ideal copper saves only about 2 W in that scenario; it is not the first energy improvement to pursue. [AWG10 assessment](awg10-feeders.md).

The missing evidence is actual camera demand, AP operating mode, other powered endpoints, startup behavior and internal PSE drop. Eight spare house RJ45 ports do not imply spare PoE power. Test near the owner's minimum battery voltage with night camera illumination, relevant camera heaters if fitted, AP activity and simultaneous restart. Measure the source, each switch input and PSE output under load; verify per-port, eight-port-group and total current limits. Check voltage/current readings against independent instruments and preserve units: a sensor reporting mA is current, not watts. MikroTik documents no onboard voltage conversion, a 48–57 V high-voltage input and 0.6 A per high-voltage PoE port. [netPower specification](https://mikrotik.com/product/netpower_16p).

Keep the present 21 W switch-own-power assumption until measured or resolved: the current product page states 16 W without attachments, while the user manual states 21 W. That discrepancy is a measurement opportunity, not a reason to silently lower the budget. Complete rated AWG10 termination transitions, cable-environment suitability and source-side DC protection before energizing the field feeders. [MikroTik manual](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2B16P).

Commission optics and services rather than revisiting switch locations: identify the actual 10G modules, verify complementary BiDi wavelengths, connector polish, optical power and error counts, then test sustained local traffic and recording. Preserve the distinction between the 39 m route and an intact approximately 305 m purchased fiber. Test loss of each house switch, the internal link, shed link and Internet separately during a planned test. The two feeders still share the shed battery/BMS, and the two optical strands share a cable. An independently powered Pi/Venus controller removes dependence on PoE; it does not remove those common causes.

## 3. Coordinate attic work, thermal limits and accessible installation

Survey the ceiling air barrier, actual roof ventilation, framing, cable routes and proposed plumbing/duct paths together. The approximately 120.83 m² modeled footprint is not a survey of connected attic volume, vent free area or obstructions. Keep an accessible service route and avoid routing water joints over electrical equipment. Record final paths and photographs before closing finishes.

Prioritize ceiling air sealing, insulation continuity and unobstructed passive ventilation. Powered attic exhaust can draw conditioned air through ceiling leaks and affect combustion appliances where present. A cooler attic thermometer alone does not prove lower household energy. Do not close vents or defer necessary ventilation to increase PEX gain; equally, do not add a large fan only to protect equipment whose mounting is unsuitable. [PNNL attic-fan assessment](https://basc.pnnl.gov/information/attic-ventilation-fans).

AP63 ratings are finite: 65°C without solar loading, 55°C with solar loading, and non-condensing humidity. Its mounting instructions describe supported wall/pole arrangements, not resting on mineral wool. Measure the hottest occupied equipment zone and follow approved mounting/clearance requirements; a water draw or fan call must not be necessary for the AP to remain within its limits. [AP63 datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html), [mounting instructions](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html).

For the house switches, the 78 mm body leaves only about 11 mm in a nominal 89 mm stud cavity before mounting, cables and airflow. Keep a shallow projecting or furniture-integrated, serviceable compartment as a practical option. Test temperature with the intended door/panel closed. Do not ventilate the compartment by opening an uncontrolled air path to the attic, and do not invent manufacturer-approved cavity clearances.

## 4. Treat room ventilation as its own measured air circuit

The owner's large two-speed AliExpress unit is purchased, but its exact model, fan curves, recovery type and ambient rating remain unknown. “1000” is an order variant, not a verified airflow. The eight-terminal option protects closed-door distribution; the five-terminal option saves modeled branch length, but needs quiet transfer paths. The current **51.02 m versus 31.83 m** comparison excludes several components and does not establish total installed cost or fan energy. [Room ventilation study](room-ventilation-design.md).

Use the current 100/160/240 m³/h balanced-flow cases as test scenarios. The middle 125 mm-branch/160 mm-trunk example needs about 51.7 Pa before additional filter allowance, not merely a free-air fan rating. Identify equipment before fixing openings and evaluate one representative supported ceiling terminal before repeating the lath-and-plaster work.

Commission both speeds: each terminal's actual flow, total outdoor supply/extract, clean and loaded-filter resistance, noise and room pressure with doors closed. Test interaction with independent bathroom, cooking and dryer exhaust. Maintain the distinction between room outdoor air, attic exhaust and the Rheem's approved local garage air arrangement; no garage or attic air belongs in the room supply. PNNL emphasizes accessible equipment, suitable duct routes and measured delivered flow rather than assuming a balanced system from its label. [PNNL whole-house ventilation assessment](https://basc.pnnl.gov/resource-guides/whole-house-ventilation-strategies-existing-homes).

## 5. Low-energy controls and a commissioning record

Start with measurements and supported controls, not new always-on automation hardware. Log battery-bus energy for the complete system as well as individual branches; distinguish actual watts from nameplate maximums and negotiated PoE allocations. A measured 5 W reduction sustained all day is 0.120 kWh/day, but do not switch off critical cameras or compromise radio coverage to meet that number.

Use Rheem's supported scheduling to test convenient recovery during warmer garage or solar-surplus hours, while preserving hot-water availability and approved settings. Scheduling can change self-consumption or cost without reducing total kWh. **Scheduling the HPWH does not cause mains water to flow through the attic collector.** Only real draw timing does that; do not create wasteful draws to collect heat. Rheem lists scheduling for this model, but the failure behavior of the actual installed controls still needs verification. [Rheem model information](https://www.rheem.com/product/rheem-performance-platinum-plug-in-heat-pump-water-heater-with-hydroboost-shared-circuit-xe50t10hm00u0/).

For a later approved automatic preheat bypass, specify potable-rated components, manual service operation, temperature/pressure protection and behavior on loss of sensor or power before writing software. There is no circulation pump to control. Keep any protective water-temperature function independent of Home Assistant, and prevent a failed valve sequence from isolating heated water without expansion/relief accommodation. A bypass also needs an explicit procedure for the water left in the collector.

For room ventilation, establish a measured low operating duty that satisfies the actual ventilation requirement, then a supported boost. Do not use an arbitrary CO₂ threshold or occupancy switch to erase minimum ventilation. For attic exhaust, if measurements justify it at all, define summer operating conditions and check pressure/moisture effects; a single air-temperature threshold is insufficient evidence of benefit. Keep approved equipment behavior on loss of networking and provide local manual control.

Maintain one commissioning record with sensor identity/calibration, exact equipment and firmware, valve/port labels, operating mode, weather, battery voltage, measured flow/pressure/energy, observations and corrective action. Repeat the critical measurements after final doors, insulation, filters and camera settings are in place. This produces an as-built baseline against which later optimization can be judged.

## Assumptions this review challenges

- **100 m is a candidate, not an established optimum.** Actual use timing, first-draw behavior, pressure and net energy can favor less pipe.
- **More collector heat need not mean more electrical saving.** Garage cooling, attic heat flow, control/fan energy and hot-water service must stay in the accounting boundary.
- **A hot attic does not guarantee dry collector surfaces.** Check dew point during flow before scaling exposed potable pipe above ceilings and electronics.
- **A calculated PoE pass is not measured operating margin.** Retain the chosen network and AWG10, but close the unknown load and internal-drop budget before claiming capacity.
- **Powerful room ventilation and eight terminals do not establish balanced, quiet delivery.** Validate the actual unit and one installation detail before committing the whole ceiling layout.

These recommendations preserve the owner's selected topology and exclude the superseded buffer/HX/pump and large paired HPWH attic-duct concepts. Their next useful output is a verified short pilot and coordinated as-built evidence, rather than another uncalibrated maximum-yield layout.
