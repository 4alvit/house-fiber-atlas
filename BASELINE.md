> Historical comparison from before the deep review. For the current placement, V3 entry and power model, see the [README](README.md) and [final atlas](atlas.html).

# House Fiber Atlas

**Decision: two MikroTik netPower 16P switches in the house — V2 in the second bedroom by the TV and V3 in the studio by the entrance. A third identical switch is in the shed.** House equipment is located in serviceable compartments with access and airflow from the rooms. Cables run through the attic; no switches are placed there.

**Final allocation: 24 Ethernet runs, 11 on V2 and 13 on V3, with 282 m of cut cable.** Kitchen camera C06 connects to V3. PoE devices are distributed between each switch's two eight-port groups; V2 has five spare RJ45 ports and V3 has three. One optical cable runs between the shed and V2; a different, independent cable runs between V2 and V3 through the attic. Each house switch has an independent DC feeder from the shed battery.

- **Shed → V2 fiber: 34 m** calculated LAN cut length.
- Separate **V2 → V3 fiber: 15 m**.
- Battery power: **30 m of AWG12 to V2** and **35 m of AWG12 to V3**; these are cable lengths, not the sum of the conductors.
- Battery: **51.8–56.1 V**, 36 kWh; up to 16 kWh of solar generation per sunny day. The 51.8 V lower limit is the owner's latest correction, replacing 51.2 V.

These are design lengths from the private HA 3d plan, not site measurements. **PoE still requires confirmation of camera and other device models and peak loads.** Spare port count does not guarantee an adequate power budget.

Open the **[interactive atlas](atlas.html)** for the final allocation, three practical options, all 28 original pairs, separate optical and power routes, fixed PoE groups, loss calculations and all 16 figures. It runs locally without external requests. The [single-switch comparison](single-switch-comparison.html) is preserved separately.

![Recommended layout](figures/14-dual-layout.png)

## Why V2 and V3 were selected

**8 positions and 28 pairs** were checked, assigning all 24 runs to each pair with a limit of 16 RJ45 ports per switch. V2+V3 wins on both full geometry and the sum of rounded cuts. The shortest assignment gives **11+13 ports**. At the final battery minimum of 51.8 V, it also provides better PoE headroom if devices are correctly distributed between the eight-port groups. Moving C06 to V2 does give 12+12 without increasing the 282 m cut total, but lowers the permitted camera power. It is therefore retained as an investigated option, while the main design uses the original assignment and corrected port grouping.

1. **Main option V2+V3:** 282 m Ethernet, 11+13 occupied ports, fiber 34 and 15 m, DC 30 and 35 m. V2: X=3.376; Z=6.90; Y=1.40 m — east partition of the second bedroom before the door, accessed from the bedroom. V3: X=3.376; Z=11.45; Y=1.40 m — east studio partition shared with the dining room, accessed from the studio. Check the TV, grilles, studs, furniture and depth of both cavities.
2. **Preserve the original cupboard, V1+V3:** 308 m Ethernet, 10+14 ports, fiber 37 and 14 m, DC 33 and 35 m. V1: X=0.81; Z=9.044; Y=1.40 m — dry back wall of the studio cupboard shared with the second bedroom. This is not the small bathroom wall. +26 m Ethernet compared with the main option. To reduce V3's load, kitchen AP A4 can move to V1, producing 309 m and 11+13 ports; this option is calculated separately.
3. **New niche in the far bedroom, V3+V4:** 285 m Ethernet, 16+8 ports, fiber 31 and 19 m, DC 35 and 27 m. V4: X=2.40; Z=3.873; Y=1.40 m — dry partition between bedrooms B1/B2, accessed from B1. An existing cupboard here is unconfirmed. +3 m Ethernet, −3 m DC, but V3 has no spare RJ45 ports. Moving camera C01 to V4 produces 287 m and 15+9 ports with a different PoE load; this is also retained separately.

The second and third options have less favorable power distribution than the main option. At 30 W per AP and 15.4 W per camera, these pairs' original allocations exceed group limits even at 57 V at the switch. Geometric ranking does not constitute electrical approval; every original and modified allocation has a separate calculation.

![Option comparison](figures/15-dual-comparison.png)

A single switch for the same 24 runs requires: V1 — 346 m, V2 — 337 m, V3 — 325 m. The main option therefore saves **64 m relative to the original V1 cupboard** or **43 m relative to the best single-switch V3**. It also resolves the eight-port RJ45 deficit. The cost is another switch, its continuous consumption, an internal fiber link and another power feeder. Monetary prices are not invented; meters of different materials are not summed into a fictitious cost.

Exterior-wall options V5/V6/V8 are retained, but are less favorable than internal partitions because of insulation-disruption risk and installation convenience. All eight positions are candidates to inspect, not verified building cavities. No continuous global minimum across every possible wall is claimed.

## The 24 endpoints and their assignment

- E01 — far-bedroom outlet between windows on adjacent walls; E02 — **front porch** camera; E03 — camera by the living-room windows.
- E04/E05/E06 — TVs in the living room, second bedroom and studio.
- E07/E08/E09 — Zigbee, Samsung and the reserve AP on the hallway ceiling before the second bedroom. Their Ethernet/PoE capabilities and loads are not yet confirmed; cables are provided.
- A1–A5 — AP63 units above the centers of the far bedroom, second bedroom, studio, kitchen and living/dining room.
- G01/G02/G03 — water level, Victron and Vue 3 at the shared panel near the garage entrance; G04 — camera at the back facing the garage doors. Four cables, without a garage switch.
- C01 — studio camera on the wall opposite the window by the cupboard; C02 — by the far-bedroom window facing the yard toward the shed; C03 — in the corner by the second-bedroom window; C04 — studio by the window; C05 — dining room by the window; C06 — kitchen by the range hood. All six are confirmed as Ethernet/PoE. The 2.30 m height and exact wall sections are design assumptions.

In the main allocation, **V2 serves E01, E05, E07–E09, A1, A2, A4, C01–C03**. **V3 serves E02–E04, E06, A3, A5, G01–G04, C04–C06.** Totals: V2 has 3 APs, 3 cameras and 5 other runs; V3 has 2 APs, 6 cameras and 5 other runs. Take physical port numbers from the atlas's fixed PoE allocation rather than connecting all APs consecutively within one eight-port group.

## How lengths were calculated

Coordinates were recovered from the original metric calibration: 1 ft = 0.3048 m; the PL width dimension chain is 7.620 m; the main depth chain is 20.2438 m; the overall traced extent including the bay is approximately 20.740 m. These are model references, not measured interior dimensions. X points right on the plan, Z toward the front facade, and Y upward from the upper-floor level; geographic north is unknown.

The shortest polyline stays inside the assumed shared attic outline. A visibility graph and Dijkstra's algorithm route around concave exterior corners. Internal walls are not treated as obstacles above the ceiling. Rafters, fire separations, ducts and closed eaves are unknown. Assumed heights are 2.70 m for the ceiling, 3.00 m for the cable plane and 1.40 m for switch connections.

- Ethernet: full geometry including verticals, roof and garage tails × 1.15 + 2 m of slack loops; each cut is rounded up individually.
- Each optical link: full geometry × 1.15 + 6 m of slack loops (3 m at each end), then rounded up.
- Each DC feeder: its own path from the battery to its switch × 1.15 + 2 m, then rounded up. There is no shared return conductor; placement in the same conduit as the fiber is not assumed.

The main allocation's 282 m includes **190 m of upper-floor runs and 92 m for the four garage runs**. A 304.8 m reel is nominally sufficient with 22.8 m remaining, but only if its construction suits every section and the full remainder is available. The identified CCA reel is not included in this allowance. Patch cords, local shed cables and future expansion are counted separately. Measure the route before cutting; 15% does not guarantee a path around an unknown obstruction.

## Garage routing over the roof

All four garage runs go to V3: **G01/G02/G03 are 21 m each, G04 is 29 m**. From the shared facade exit they rise to the eave, cross the roof to R1, pass through a separate sealed penetration beside the ventilation pipe, then continue through the attic to V3. The active ventilation pipe is not used as a cable duct.

R1: X≈3.90; Z≈11.10 m, near the hallway entrance from the living room; roof elevation Y=4.20 m and eave height 3.20 m are assumptions. The modeled outdoor section is 11.66 m per cable, with another 1.20 m for the roof-to-attic transition. Roof slopes, the vent stack itself, external exit and floor-level difference require measurement. Each extra meter of shared outdoor route adds 4 m of geometry or 4.6 m before rounding with allowance.

Roof runs need **solid-copper** cable with suitable UV/moisture/temperature ratings, supports and a sealed penetration. Entries and surge protection require on-site review. [Outdoor-route research](research/garage-roof-route-review.md). The old internal risers remain only as a historical [version 4](data/snapshots/garage-wall-risers-v4.json) comparison.

## One fiber from the shed, a separate link between switches

**LAN chain: shed switch → V2 → V3.** Both V2 SFP+ ports are occupied; V3 has one spare SFP+. The shed's second SFP+ can serve a suitable NAS. A shed-link break or V2 failure disconnects V3 from the shed; an independent DC feeder does not create a redundant network path. V3's local ports can continue switching if it remains powered.

In the existing two-fiber shed cable, strand A is assigned to **passive AT&T PON extension**, strand B to **10G BiDi Ethernet**. The AT&T gateway moves with its original optical termination; an Ethernet SFP is not inserted into PON. APC and UPC must not mate directly. [AT&T BGW320](https://www.att.com/support/article/u-verse-high-speed-internet/KM1395833/), [connector polish](https://www.flukenetworks.com/blog/cabling-chronicles/101-series-what-apc-connector-and-how-do-i-test-it).

The 34 m figure is the calculated LAN route to V2, **not a verified full AT&T length**: the operator entry location has not yet been plotted. One strand of the shared cable must have the required tail to that entry. There are no spare strands in the shed cable. The internal 15 m cable is an independent assembly: either one OS2 strand with a new complementary 10G BiDi pair, or two OS2 strands with a compatible 10GBASE-LR pair. Two additional SFP+ modules are needed for the internal link; exact SKUs have not been selected.

The modeled outdoor route is attic → rear wall → external descent → yard → shed. The 7 m yard distance, 2.86 m elevation difference and 0.30 m depth are sketch parameters, not installation instructions. The purchased 305 m assembly is already terminated: cutting it requires new terminations; without cutting, its optical length stays around 305 m. Calculated cuts do not mean the finished assembly can simply be cut up and joined with adapters.

## Power and PoE

![Power and limits](figures/16-dual-power.png)

Four protected branches from the battery: **30 m to V2**, **35 m to V3**, a local branch to the shed switch, and a separate **Orion 5 V → Raspberry Pi 3 / Venus OS** branch. The exact Orion part number, input range and current are unknown. The official Pi 3 supply guideline is 5.1 V / 2.5 A, connected through the appropriate POWER IN. No intermediate 12 V stage is assumed. [Controller and sources](research/controller-power-review.md).

netPower 16P has separate 18–30 V and **48–57 V** inputs; the battery connects only to the compatible high-voltage input. They are not interchangeable as two identical redundant supplies. High-voltage PoE is limited to **0.6 A per port, 1.4 A per eight-port group and 2.8 A total**. There is no internal PoE voltage boost. [MikroTik netPower](https://mikrotik.com/product/netpower_16p), [manual](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2B16P).

The electrical calculation uses a 21 W self-consumption reserve per switch, 30 W PSE for each AP63 and 5/10/15.4 W scenarios **at the PSE output** for each camera. These are not measured loads. For the ten other runs, unknown power is preserved as `null`, not declared zero. The conductor thermal scenarios are 25/60 °C; conductor temperature is not room temperature.

AWG12: 1.662 Ω/1000 ft at 25 °C, converted to Ω/m; a temperature coefficient of 0.00385/K and 0.02 Ω for connections are explicit assumptions. Loop resistance includes supply and return. The two feeders total 65 m of cable / 130 m of working conductors. The stable constant-power branch is calculated as `Vload = (Vs + sqrt(Vs² − 4RP))/2`. Internal PSE losses and actual termination resistances have not yet been measured; calculation from input voltage gives an optimistic boundary for available PoE.

At **51.8 V / 60 °C conductor / 10 W per camera**, the main option gives **50.712 V at V2 and 50.536 V at V3**, with losses of **3.025 and 3.527 W**. Each of the four PoE groups has 60 W of modeled reserve. Battery draw for the two house branches is **288.55 W / 6.93 kWh per day** under continuous operation in this mode. This is a power-reserve scenario, not a prediction of the actual energy bill.

With port groups fixed for this scenario, the modeled uniform-camera limit is **approximately 13.49 W PSE per camera**, before unbudgeted loads and internal PSE losses are included. This limit cannot be treated as an allowed operating power without verification. Moving C06 to V2 reduces the corresponding limit to **10.85 W**, so the original 11+13 distribution is retained at the final 51.8 V minimum.

**At the 51.8 V minimum, the two-switch layout does not guarantee 30 W for every AP and 15.4 W for every camera simultaneously.** Even four 1.4 A groups at an ideal 51.8 V provide only 290.08 W; the required AP+camera reserve is already 288.6 W before losses, and wiring and group distribution exhaust that margin. Actual camera peaks, AP Power Mode, other PoE loads and startup must be checked. Changing battery charge settings for the switches is not proposed.

Ordinary indoor **NM-B is for dry locations only**, not continuation into wet outdoor/underground conduit. The external section requires suitable cable construction. AWG12 does not fit directly into the supplied AWG14–20 adapter: an engineered transition protecting the thinner tail is required. A bare protective conductor is not a DC return. Battery-side fuses and disconnects need appropriate DC voltage and interrupting capacity; the rating is not simply specified as 20 A. [Southwire NM-B](https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028).

The atlas's daily figures cover **only the two house branches**. The shed switch, Pi/Orion, AT&T, h3, NAS, other house loads and unknown PoE consumers are additional. Thus, a 36 kWh battery and up to 16 kWh of solar generation do not by themselves prove complete autonomy. The shared battery/BMS remains a common failure point; copper power wiring between buildings creates a conductive connection even though data travels over fiber.

HA contains `mikrotik_router` 2.3, entry `Mikrotik1`, netPower 16P. These are registry data: the owner reports that the switch is off. The unit of `psu_1/2_power_consumption` is mA; calculating power requires the corresponding V × mA / 1000 and verification of how PSU identifiers map to physical inputs. Live settings were not changed.

## Wall compartments

The netPower body is **303 × 212 × 78 mm**, without allowance for connectors, fiber bend radii or ventilation. The drawn wall thickness of approximately 11–12 cm is not usable depth. Both locations may require a compartment projecting partly into the room/cupboard. Flush installation is not promised before inspecting studs, pipes, wiring and body orientation.

The access door is removable, cables are labeled, fiber is secured without kinks, and air enters and exits into the room. Do not use the attic as a source of cooling air. Clothing, the TV and furniture must not block grilles. Check temperatures under load in the normal closed condition. Remote PoE load power is not the heat generated inside the compartment.

## What was found in Amazon purchases

The search was read-only, performed October 14, 2026. Only relevant SKUs, dates and specifications were retained; order numbers, addresses and payment details were not copied. [Machine-readable inventory](data/inventory.json).

- **[Banguptical B0CWL795YZ](https://www.amazon.com/dp/B0CWL795YZ), November 27, 2025:** 1000 ft (304.8 m, sold as 305 m), OS2 9/125, two fibers, LC/UPC–SC/UPC, 5 mm diameter, helical steel armor and PVC. This is a finished connectorized assembly. Remaining reel length and actual markings need on-site verification.
- **[CablesDirectOnline B073HM5MDY](https://www.amazon.com/dp/B073HM5MDY), January 26, 2024:** 1000 ft, Cat5e UTP 24 AWG, gray, **CCA — copper-clad aluminum**. It is unconfirmed whether this is the outdoor reel mentioned by the owner; its outdoor rating is also unconfirmed. This identified CCA reel is excluded from permanent and PoE runs.
- **[BiDi B0DYSC8Y68](https://www.amazon.com/dp/B0DYSC8Y68), December 18, 2025:** **1.25G** pair, 1310/1550 nm, 20 km. This is 1GbE class, not 10G. Searches for SFP and 10G did not confirm another suitable pair; that is not proof that none exists. The 10G target requires identifying the actual owned modules or selecting a suitable new SFP+ pair.
- [SC/UPC → LC/UPC](https://www.amazon.com/dp/B0967MD36X) and [LC/UPC → SC/UPC](https://www.amazon.com/dp/B0F3CGR9GY) adapters were also found. They change connector form, but do not convert UPC to APC.

The OS2 fibers can be considered for two separate services, but the current connectors must be matched to each. **Do not mate APC and UPC directly.** The AT&T branch may use correctly selected hybrid patch cords with matching polish at every mating pair, or new termination; account for loss and the optical budget.

**Steel armor conducts electricity:** this is not an all-dielectric interbuilding cable. It needs suitable entries, treatment of metallic components and protection appropriate to the site; suitably rated dielectric cable remains an alternative. An “outdoor” listing does not automatically establish suitability for continuously wet conduit, direct burial or every indoor section. [Corning/Fluke/UL and review of purchased materials](research/purchased-cabling-review.md).

If the **entire factory assembly** is installed, the optical path remains approximately **305 m plus patch cords**, regardless of the distance between buildings. Cutting out a shorter section requires professional termination or pigtail splicing and loss measurement. The calculated 33.65 m / 34 m cut therefore describes the required LAN route to V2 with allowance, not the actual length of the existing fiber.

## Shed equipment and speeds

AT&T LAN → h3 WAN with OpenWrt → h3 LAN → shed switch. [AT&T IP Passthrough](https://www.att.com/support/article/u-verse-high-speed-internet/KM1322413/) is provided for a separate router; the selected mode depends on the gateway model. Synology and A6 connect directly to the LAN switch. Four local copper connections S01–S04 are listed in the [shed schedule](exports/shed-connections.csv); their lengths depend on equipment layout and are excluded from the 282 m of house and garage runs.

**EdgeRouter 4 has 3×1GbE RJ45 and 1×1Gbps SFP.** OpenWrt does not turn them into 10G. The 10G path therefore runs directly between switches; a NAS and client in the same VLAN can communicate without h3 in the path. Internet and inter-VLAN routing through ER-4 are limited by its gigabit ports, while useful throughput also depends on configuration. Synology and the wired client need suitable 10G interfaces and switch ports; the NAS model is not yet specified. [Ubiquiti ER-4](https://dl.ui.com/qsg/ER-4/ER-4_EN.html).

**Relocation to the shed is acceptable only after checking its temperature.** Mist's tolerance does not imply the same tolerance for other equipment. For example, Nokia BGW320-505 has a +41.7 °C limit, requires vertical installation and 100 mm of clearance above; ER-4 allows up to +50 °C. The exact AT&T model and Synology specifications remain unknown. Ventilation reduces temperature rise relative to outdoor air but cannot cool below that air temperature. If summer shed air exceeds the gateway/NAS limit, cooled placement or reconsidering the move is necessary. [Nokia Product Guide, pages 30 and 36](https://fccid.io/2ADZRBGW321/User-Manual/User-Manual-6215013.pdf), [detailed hardware review](research/bidi-att-shed-review.md).

## AP63 and radio planning

Juniper specifies **+65 °C without solar loading and +55 °C with solar loading**, not unlimited heat resistance. At 3.4 kg per AP, the five bodies must not be supported by drywall. Face-down placement directly on basalt insulation is not documented as a standard installation. Structural brackets and an unobstructed body/heatsink are required; downward orientation and signal passage through the ceiling need a temporary test. [Juniper AP63](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html), [AP63 mounting](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html).

**The following radio plan is only a proposal for the new deployment. Do not apply it to operating RuView receivers without separate qualification:** their saved records include a failed channel-change attempt and rollback. Initial plan, not measurement results: all channels are 20 MHz. Enable 2.4 GHz on A1=1, A3=6, A5=11; initially disable that band on A2/A4. For 5 GHz: A1=36, A2=149, A3=44, A4=157, A5=161, if permitted by the country and hardware. Five different channel numbers at 80 MHz would not provide five independent channels. Keep the reserve AP's radios disabled. Include Samsung in the same plan; Zigbee follows its coordinator's channel rather than assigning a separate channel to every router. [Mist RRM](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html).

Do not draw invented coverage circles. Check the ceiling, closed doors, dining room, kitchen, IoT and actual work locations. Then retain the required number of radios and configure power/RRM. All five cables remain useful even with some radios disabled.

## Sixth Mist AP and RuView

![Additional transmitter geometry](figures/09-shed-sensing.png)

**A6 is proposed on the shed wall facing the house**, outside any metal cladding. Its design height of 1.8 m above the yard and point X=4.53; Z=−5.11 m serve geometric comparison, not installation marking. It connects to a separate PoE port on the shed switch. This adds no runs to a house switch and does not affect the V1/V2/V3 comparison; its cable is local to the shed.

Current RuView gets CSI from **ESP32-S3 at 2.4 GHz**, not from Mist. The local firmware uses traffic from the AP to which the receiver is actually associated; it does not collect every neighboring AP as a separate stream. Enabling A6 without associating a receiver does not automatically produce a new measured link. For simultaneous additional information, an **additional CSI receiver** is proposed, bound to A6's actual 2.4 GHz BSSID; its location is selected by testing. Switching an existing ESP32 replaces its old path for the duration of the test. A6's 5 GHz radio can serve ordinary clients, but these ESP32-S3 devices do not measure it. [Espressif ESP32-S3](https://www.espressif.com/products/socs/esp32-s3).

AP63 has integrated antenna systems, but the reviewed documents contain no guaranteed pure “horizontal polarization” mode. If this means rotating the body, record height, face direction and angles, then compare two reproducible orientations. One rotation changes several radio-link properties at once; it does not establish better posture or fall recognition. [Juniper AP63](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

Test sequence: first A6 off/on and existing-network stability; then a separately verified 2.4 GHz / 20 MHz link; then compare orientations with channel, power, BSSID, receiver and traffic held constant. Give each configuration its own calibration and profile. Measure missing CSI, false presence in an empty room, missed people, sitting/standing errors and latency using independent labeled sessions, including movement in the yard/adjacent room. An additional observation channel requires compatible model input and new validation. Falls are a separate event-detection task, not a synonym for lying down.

The [current RuView review and comparison plan](research/ruview-shed-ap-review.md) is based on local source code and saved records; the operating network, RuView and parallel chat were not changed. Dashed lines in the figure and [geometric distances](exports/sensing-link-geometry.csv) do not predict coverage, represent active associations or prove recognition accuracy.

## What must be checked before installation

1. Measure V2/V3 cavities and service access, R1 and the garage exterior exit, the shed route and internal optical path. Confirm camera mounting heights.
2. Read the labels on the two purchased 10G modules, cable and connectors; check complementary Tx/Rx, optical budget and SFP+ compatibility. Select a separate pair for the internal link.
3. Confirm consumption and PoE class for all nine cameras and other devices, measure voltage directly at the PSE with a 51.8 V battery, and test full simultaneous startup and thermal conditions.
4. Select DC protection, outdoor cable construction and terminations; separately verify power and temperature for AT&T, h3, Synology and Pi in the shed.
5. Terminate and test every permanent cable; test PON and each LAN optical link separately. The full chain test includes both house port groups and both optical sections.

## Files and reproduction

- [All 16 PNG/SVG figures](figures/). Figures 14–16 show the current design; single-switch figures are labeled as comparisons. RF and cabinet diagrams retain independent value.
- [Geometry and dimensions](source/architecture.json), [room dimensions](exports/room-dimensions.csv), [provenance](source/provenance.json), [source plan](source/source-plan.png).
- [28 original pairs](data/dual-results.json), [three adjusted assignments](data/dual-balanced-alternatives.json), [original lengths and ranking](exports/dual-pair-summary.csv), [candidate positions](exports/dual-candidate-placements.csv).
- [All original cables](exports/dual-cable-schedule.csv), [internal and shed fiber](exports/dual-fiber-schedule.csv), [DC](exports/dual-dc-schedule.csv), [XYZ](exports/dual-route-vertices.csv), [CAD DXF](exports/dual-routes-3d.dxf). Adjusted assignments have separate `dual-balanced-*` files.
- [Power calculations](data/dual-power-results.json), [power review](research/dual-switch-power-review.md), [camera review](research/camera-expansion-review.md).
- [Terraform and private GitHub](infrastructure/README.md). Keys, Terraform state, address and payment details are excluded.

```sh
python3 -m venv .venv-atlas
.venv-atlas/bin/pip install -r requirements.txt
.venv-atlas/bin/python scripts/calculate.py
.venv-atlas/bin/python scripts/calculate_power.py
.venv-atlas/bin/python scripts/calculate_dual.py
.venv-atlas/bin/python scripts/calculate_dual_power.py
.venv-atlas/bin/python scripts/calculate_dual_balanced.py
.venv-atlas/bin/python scripts/calculate_dual_balanced_power.py
.venv-atlas/bin/python scripts/export_schedules.py
.venv-atlas/bin/python scripts/render_figures.py
.venv-atlas/bin/python scripts/render_power_figures.py
.venv-atlas/bin/python scripts/render_dual_figures.py
.venv-atlas/bin/python scripts/build_atlas.py
.venv-atlas/bin/python scripts/verify.py
.venv-atlas/bin/python scripts/verify_power.py
.venv-atlas/bin/python scripts/verify_dual.py
.venv-atlas/bin/python scripts/verify_dual_power.py
```

`source/architecture.json` is a stored private snapshot. Refreshing it now requires the [explicit external geometry import](docs/GEOMETRY_IMPORT.md); the importer does not discover a neighboring project or overwrite this checkout. `create_design.py` now requires [explicit external design inputs](docs/DESIGN_BUILD.md) and is not needed for ordinary generation. The additional balanced scripts should run after the original dual calculation. DXF uses meters, with CAD X/Y/Z = model X/Z/Y; CSV/JSON retain Y as height. Calculations and the interface are verified independently of the operating home network.
