# House Fiber Atlas

**Decision after independent review: V2 in the second bedroom by the TV and V3 by the studio entrance; the single optical cable from the shed terminates at V3. A separate fiber cable connects V3 and V2. Each house switch has an independent DC feeder from the shed battery.** A third identical MikroTik netPower 16P is located in the shed.

Open the **[final interactive atlas](atlas.html)** for the selected layout, 24 routes, power scenarios, conductor-size comparisons and failure matrix. It is self-contained and makes no network requests. The [Canvas](house-fiber-atlas.canvas.tsx) presents the same analysis inside Codex. The private repository was created through Terraform under `4alvit`.

The **[heat and ventilation study](thermal-study.html)** adds the identified Rheem water heater, direct potable-water preheat through attic PEX, separate attic ventilation, two four-room duct layouts and the lath-and-plaster installation sequence. Its [Canvas](thermal-study.canvas.tsx) compares useful heat, electricity savings and duct-pressure scenarios. All text and figures in this repository are in English.

![Final layout](review-figures/17-final-layout-and-topology.png)

## The specific decision

- **V2:** X=3.376; Z=6.90; Y=1.40 m. East partition of the second bedroom, accessible from the room, by the TV. 11 runs, five spare RJ45 ports.
- **V3:** X=3.376; Z=11.45; Y=1.40 m. Studio partition by the entrance, accessible from the studio. 13 runs, three spare RJ45 ports.
- **Ethernet:** 282 m of cut cable for 24 runs; modeled geometry 193.25 m. The longest cut is 29 m.
- **Fiber:** shed → V3 **39 m**; separate V3 ↔ V2 **15 m**. These are two physical cables, not two cables from the shed.
- **DC:** **30 m** to V2 and **35 m** to V3, one way. **Copper AWG10 is selected**, with one active conductor pair to each switch. An additional cable is a possible disconnected spare; parallel 2×AWG10 has not been adopted for installation.
- **Battery:** owner-confirmed 51.8–56.1 V, 36 kWh; up to 16 kWh of solar generation per sunny day. Raspberry Pi 3 has a separate branch through the owner-reported 5 V Orion; the exact part number is unknown.

Entry at V3 adds **5 m of fiber** compared with entry at V2. If V2 or the internal fiber fails, V3 retains a path to the shed for the four garage endpoints and six of the nine cameras. This prioritizes availability; there is no redundant route. Application operation, DHCP/VLAN behavior and recording have not yet been verified.

Lengths were calculated from HA 3d, not measured on site. X points right on the plan, Z toward the front facade, and Y upward from the upper-floor level. The 1.40 m cabinet height is an assumption. Ethernet cuts = `ceil(geometry × 1.15 + 2 m)`, fiber = `ceil(geometry × 1.15 + 6 m)`, DC = `ceil(geometry × 1.15 + 2 m)`. The 39 m figure describes the LAN route; the complete AT&T PON path has not been measured. If the 305 m assembly remains intact, its optical length remains 305 m.

## Three options and the search results

1. **The original V2/V3 positions are selected, 282 m.** They are best for both actual path length and cut length among the eight original positions and 28 pairs. Kitchen camera C06 stays on V3.
2. **Geometric alternative, 275 m.** A search of 1018 points on seven dry wall sections retained the same 11+13 assignments at B2 Z≈6.44 and studio Z≈12.40. Both have X≈3.376; Y=1.40 m. Internal fiber is 17 m, DC is 30+36 m; with entry at the studio, the LAN fiber from the shed is 40 m. The actual path saving is only 2.15 m. In the original furniture layout, the studio position lies alongside the bed and B2 is almost above a vent grille. It therefore does not replace the main choice. The 275 m minimum is proved only within the specified restricted mathematical domain, not across every physical location in the house.
3. **If preserving the cupboard matters more than cable length: V1/V3, 309 m**, with kitchen AP A4 on V1 and 11+13 ports. V1 is the dry wall of the studio cupboard shared with the second bedroom, not the bathroom wall. This option has no independent electrical guarantee.

Raising the original V2/V3 positions from 1.4 to 1.8 m reduces cut length to 268 m, but changes visibility and access. An additional meter of the shared outdoor garage route increases the main layout's cut length from 282 to 289 m: measuring that section matters more than optimizing wall positions by centimeters.

![Geometry](review-figures/18-geometry-and-sensitivity.png)

## Power: AWG10, revision 15.10.2026

**A single copper AWG10 conductor per polarity is selected, with an independent run to V2 and V3.** Two cables, 30 + 35 = **65 m**, or 130 m of current-carrying conductors excluding protective conductors. Adding one spare cable alongside each would bring the total to 130 m of cable. Leave the spares disconnected, insulated and labeled; there is no automatic switchover.

At a battery voltage of 51.8 V, conductor temperature of 60°C, 0.02 Ω of contacts in each loop, 21 W per switch, 30 W PSE per AP and 10 W PSE per camera:

- **AWG10, internal PSE drop 0.5 V:** V2/V3 = **50.598 / 50.488 V**. Loss in both feeders is 4.217 W; battery draw is 288.591 W, or 6.926 kWh/day under continuous operation in this mode.
- **Ideal 2×AWG10 per polarity:** **50.924 / 50.870 V**; feeder loss is 2.232 W. Battery-side saving is approximately **2.00 W / 0.048 kWh per day**. The main benefit is voltage margin.
- At an internal drop of **1 V**, the farther switch has **49.981 V** on single AWG10 and **50.366 V** in the doubled-conductor model. The actual internal drop has not been measured.

**Doubled copper is a comparison, not an adopted parallel-wiring scheme.** Whether the NEC 310.10(G) exception applies to this power feeder has not been established. An additional disconnected cable does not reduce resistance. See the [AWG10 decision and primary sources](research/awg10-feeders.md).

netPower HV limits: 48–57 V input, 0.6 A per port, 1.4 A per eight-port group, 2.8 A total. Full Type 2 operation is assessed at 50–57 V PSE. The LV input is not a second HV input; there is no boost converter. Doubled copper does not increase the PoE limits. In this scenario, uniform camera power is limited to approximately 13.50 W PSE on AWG10 and 13.71 W in the doubled-conductor model; this does not qualify future camera models. [MikroTik](https://mikrotik.com/product/netpower_16p), [Type 2](https://www.ti.com/document-viewer/lit/html/SSZT530/GUID-C380D019-4CB4-409D-8526-06DF8E0F00BF).

**The cameras will be new units with native Ethernet/PoE.** Their models and peaks are unknown; the ten other runs also lack a complete power budget. The energy figures exclude the shed switch, NAS, routers, Pi3 and other loads. Startup and actual losses, suitable terminations and DC protection must be checked. Direct battery power is retained.

![AWG10 comparison](review-figures/21-awg10-feeders.png)

## Network and installation

One shed–house cable: strand A for AT&T PON, B for LAN BiDi. A purchased steel-armored OS2 LC/UPC–SC/UPC assembly was identified; its jacket suitability for the route has not been confirmed. APC and UPC must not mate directly. The original PON termination is retained; a generic Ethernet SFP does not replace PON.

The SFP pair found on Amazon is **1.25G**. The reported purchased **10G** modules have not yet been identified; two BiDi links require two compatible complementary pairs. netPower RJ45 and EdgeRouter 4 interfaces are 1G; a 10G backbone does not mean 10G through the router or to every AP. The NAS model/NIC needs confirmation.

The netPower body is 303×212×78 mm. An assumed 2×4 wall cavity 88.9 mm deep leaves only 10.9 mm beyond the body, excluding connectors, mounting and airflow. An accessible compartment ventilated to the room is needed; it may project into furniture. Flush installation has not been established. The supplied DC adapter accepts AWG14–20: a thicker feeder requires an engineered transition. DC protection ratings are not specified here.

NM-B is for dry indoor sections only. CCA is excluded from permanent PoE runs. Shielding/grounding and entry protection must be checked for the actual products. AP63 must be secured to the structure, not rest on insulation; its temperature rating does not replace a summer test. A sixth Mist AP for RuView needs a separate receiving path and CSI validation; one additional AP does not establish fall detection.

![Failure domains](review-figures/20-failure-domains.png)

The [five saved Mist pages](research/mist-radio-review.md), captured May 6, 2026, show **five separate 80 MHz blocks on 5 GHz**, with three marked DFS. All five 2.4 GHz radios use 20 MHz: AP0/AP4 share channel 6, AP2/AP3 share channel 1, and AP1 uses channel 11. All 120 assignments were compared. **Proposed placement: rear bedroom AP4; second bedroom AP2; studio AP0; kitchen AP1; living room AP3.** Reused-channel separations are 9.93 m and 11.96 m. This keeps the non-DFS radios at opposite ends. The assignment is a geometry-based starting point, not verified RF coverage or a live configuration. Samsung, the reserve AP and the sixth Mist still need inclusion. See the [placement analysis and alternatives](research/mist-placement-analysis.md).

All five AP63 pages report **Full Power and 25.5 W requested/required/allocated via LLDP**. These are negotiation values, not measured consumption; the 30 W PSE allowance per AP remains unchanged. See the [ten-radio schedule](exports/mist-radio-schedule.csv) and [source evidence](source/mist-radio-snapshot.json).

![Observed Mist channels](radio-figures/22-mist-radio-snapshot.png)

## Heat recovery and room ventilation

The purchased water heater is **Rheem XE50T10HM00U0**, 50 gallons, 120 V plug-in, shared-circuit HydroBoost. The order and delivery emails identify a public product ID that matches the retailer's model listing. The owner plans to install it in the garage below the living room near the upstairs clock and reports no winter freezing. Customer details and raw mail are excluded; [redacted provenance](source/heat-pump-water-heater.json) records the evidence.

**Current selection: direct potable cold-inlet preheat, with no separate buffer, heat exchanger or circulation pump.** Mains water passes through the attic PEX and then into the original Rheem cold inlet. Household water pressure drives it during a draw. The owner also excludes large paired attic-to-HPWH air ducts through the second floor. [Current constraints](source/thermal-design-constraints.json).

The 100 m reference uses two parallel 50 m potable-rated PEX branches and roughly 20 m of common upward/downward pipe. At a hypothetical 45°C effective attic temperature, 20°C cold inlet and 8 L/min total, steady outlet is **21.65°C** and pipe/local loss **1.75 psi**, before real fittings and controls. A 150 L steady draw receives **0.285 kWh heat**, equivalent to **0.095 kWh avoided HPWH electricity at marginal COP 3**. First-draw warm water is a separate transient; this is not a net daily forecast.

The added pipe holds approximately **27.38 L of potable water**. The owner reports roughly 50 m of existing house piping and frequent use; length and volume alone do not establish a stagnation problem. Evaluate turnover through the actual Rheem inlet branch and the collector temperature, with a separate procedure for extended absence/bypass. Accepted preheated-inlet limits for HydroBoost remain unresolved. The factory cold mixing branch means the downstream hot tank cannot be assumed to treat all incoming water. [Direct-preheat design, limitations and sequence](research/direct-inlet-preheat.md). Earlier buffer and indirect-loop studies are historical comparisons only.

The AliExpress ventilator purchase was matched to **“Household Whole House Purific...”**, variant **“1000, Ordinary type”**, ordered September 16, 2024. The technical model and fan curves remain unknown; “1000” is not treated as verified airflow. The recommended starting layout has supply and extract in each of the four rooms: **8 terminals, 51.02 m of hypothetical branches**. Four supplies plus one central extract reduce this to **31.83 m**, but need verified closed-door transfer paths. Both exclude outdoor ducts, unit connections and actual fitting allowances.

- [Combined decision and procurement worksheet](research/thermal-integration-design.md)
- [Current potable preheat calculations and work sequence](research/direct-inlet-preheat.md)
- [Rheem ducts and attic ventilation](research/ventilation-heat-recovery.md)
- [Room ventilation, pressure, transfer and commissioning](research/room-ventilation-design.md)
- [Lath-and-plaster ceiling opening and installation sequence](research/lath-plaster-duct-installation.md)
- [Mechanical PNG/SVG figures](thermal-figures/), [108 direct-preheat scenarios](exports/direct-potable-preheat.csv), [water-loop XYZ vertices](exports/thermal-route-vertices.csv), [room-duct routes](exports/room-ventilation-routes.csv)

The drawings are coordinated concepts; unit dimensions/ratings, supports, penetrations, ceiling material conditions and field routes must be verified before cutting or installation.

## Improvement review

**[Interactive improvement study](improvement-study.html)** compares seven collector designs and four draw schedules using a transient water/PEX-wall model: **21 steady and 84 transient cases**. **The owner selected existing 3/4-inch PEX for the collector and common supply/return.** The recommended next step is a measured, accessible 2 × 25 m module after the Rheem inlet arrangement is resolved; retain 2 × 50 m as the expansion reference. Four 25 m branches of the same diameter remain an option for pressure margin or routing; 1/2-inch cases are historical comparisons only. [Current material selection](source/preheat-design-selection.json). Faster surface heat transfer can also accelerate cooling, so daily delivered heat governs the choice. These are synthetic comparisons, not measured household savings.

See the [integrated decision](research/preheat-improvement-decision.md), [component review](research/direct-preheat-component-improvements.md), [collector/placement review](research/attic-collector-improvements.md), [whole-house review](research/integrated-improvement-review.md), and [historical verification receipt](exports/improvement-study-verification.json). Figures 31–32 and full CSV/JSON data are included.

## Files and reproduction

Refreshing geometry uses the [explicit external import](docs/GEOMETRY_IMPORT.md),
with an operator-selected model/configuration and private output receipt. No
source project or image is selected implicitly.
Installation-specific endpoint assembly likewise uses [explicit design inputs](docs/DESIGN_BUILD.md),
with a separate private output and hash receipt.
The DC model also uses [explicit power inputs](docs/POWER_INPUTS.md), preserving
its equations and CSV tables in a new private snapshot rather than changing
the repository's stored analysis.
The two-switch and balanced-alternative studies now require their own
[pinned private power-study inputs](docs/DUAL_POWER_INPUTS.md). Each produces
a new JSON/CSV bundle; the site-specific verifier and other stored analyses
do not automatically consume or approve it.

The [reusable numerical models](docs/NUMERICAL_MODELS.md) can be exercised with
an independent fictional fixture, without reading the original geometry or
installation inputs. The remaining atlas data and scripts still describe the
original analysis; this extraction does not make those files public examples.

New saved portal captures use the [private radio importer](docs/RADIO_IMPORT.md):
an explicit manifest supplies archive paths and expected AP identities, and a new
private output directory receives the result. Importing does not overwrite the
stored analysis or make its extracted installation identities public-safe.

- **[Final decision JSON](data/final-decision.json)**; [24 cables](exports/final-cable-schedule.csv), [ports](exports/final-port-schedule.csv), [fiber](exports/final-fiber-schedule.csv), [DC](exports/final-dc-schedule.csv), [28 XYZ routes](exports/final-route-vertices.csv), [DXF](exports/final-routes-3d.dxf). DXF units are meters; CAD X/Y/Z = model X/Z/Y.
- [Geometry report](research/deep-route-analysis.md), [JSON](data/deep-route-analysis.json), 13 `deep-route-*` CSV files.
- [AWG10 decision](research/awg10-feeders.md), [JSON](data/feeder-options.json), [864-scenario CSV](exports/feeder-scenarios.csv), single/doubled-copper comparison and complete parallel-branch failure.
- [Original AWG12 power report](research/deep-power-analysis.md), [JSON](data/deep-power-analysis.json), eight `deep-power-*` CSV files: 452 electrical scenarios and 36 conversion options.
- [Network/installation report](research/deep-network-review.md), [JSON](data/deep-network-review.json), 16 failure scenarios and primary sources.
- [Five new PNG/SVG figures](review-figures/); [previous 16 figures](figures/), [house geometry](source/architecture.json), [room dimensions](exports/room-dimensions.csv), [source plan](source/source-plan.png).
- The [previous option atlas](route-explorer.html), [baseline document](BASELINE.md) and [single-switch comparison](single-switch-comparison.html) **do not override the final V3 entry or the new power model**.
- [Terraform and private repository](infrastructure/README.md). State, secrets and payment details are excluded.

```sh
.venv-atlas/bin/python scripts/deep_route_analysis.py
.venv-atlas/bin/python scripts/deep_power_analysis.py
.venv-atlas/bin/python scripts/calculate_feeder_options.py
.venv-atlas/bin/python scripts/calculate_decision.py
.venv-atlas/bin/python scripts/render_deep_review.py
.venv-atlas/bin/python scripts/analyze_mist_placement.py
.venv-atlas/bin/python scripts/build_mist_radio_review.py
.venv-atlas/bin/python scripts/build_atlas.py
# Verification now requires the explicit manifest and approval described below.
```

The two legacy verification commands now require [explicit private snapshot inputs and separate approval](docs/LEGACY_ATLAS_VERIFICATION.md). They write separate private results, preserve stale-attestation failures, and do not qualify a freshly regenerated pipeline or compare against a globally installed Canvas. The bare commands above are historical reproduction context, not an automatic current pipeline.

The four ventilation calculation, layout, schematic and verification commands now use [explicit private ventilation inputs](docs/VENTILATION_INPUTS.md). Each needs its own pinned manifest, independent expected geometry and a new private output directory. They do not automatically consume newly generated outputs or update the stored household analysis.

The five thermal calculation drivers now require a reviewed private context, its independent digest, and a new output directory. See [thermal inputs and execution provenance](docs/THERMAL_INPUTS.md). Their fixed synthetic scenarios and numerical APIs are preserved. The remaining commands above consume historical checkout data; they are not a pipeline for the new private outputs.

The conceptual routing renderer also requires an explicit pinned input manifest and a new private output bundle; see [thermal layout inputs](docs/THERMAL_LAYOUT_INPUTS.md). It no longer reads a sibling inventory or writes into the checkout. Other commands do not automatically consume this new bundle.

The six thermal illustration commands for figures 25, 26 and 29–34 now use the same explicit private-bundle approach. See [thermal figure inputs](docs/THERMAL_FIGURE_INPUTS.md) for each command's required roles. The two report builders and two strict verifiers also require explicit pinned private inputs: see [thermal report packages](docs/THERMAL_REPORT_INPUTS.md). They create a new private package or verification receipt, without writing into the checkout or a global Canvas directory. No generated bundle is automatically promoted into their inputs, and historical verification receipts are not current acceptance.

Baseline calculations are described in `BASELINE.md`. An installation specification requires cavity/route measurements, datasheets for new loads, DC/PSE measurements and identification of the optics. The operating network was not changed.

## Additional 3/4-inch parallel branches

The owner proposed extra tees and branches. The next expansion candidate is **4 × 50 m of 3/4-inch PEX**, using a symmetric split/merge tree. This doubles the active pipe and water inventory compared with 2 × 50 m; simply dividing the original 100 m into four branches does not. [Analysis and connection concept](research/parallel-preheat-expansion.md), [Figure 33](thermal-figures/33-parallel-preheat-expansion.svg), [process and result diagram](thermal-figures/34-parallel-preheat-process.svg), [45 transient cases](data/parallel-preheat-expansion.json), and [15 steady comparisons](exports/parallel-preheat-expansion.csv). These use prescribed source temperatures and equal flow, not measured attic performance. Run the calculation with the [explicit private thermal input/output contract](docs/THERMAL_INPUTS.md). The separate figure renderer and improvement-study builder require their own reviewed input manifests; they are not refreshed by that invocation.
