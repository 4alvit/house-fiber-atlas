# House Fiber Atlas

[Private installation inventory or topology removed from this historical paragraph; originals remain in the private archive.]

Open the **[final interactive atlas](atlas.html)** for the selected layout, cable routes, power scenarios, conductor-size comparisons and failure matrix. It is self-contained and makes no network requests. The [Canvas](house-fiber-atlas.canvas.tsx) presents the same analysis inside Codex. The private repository was created through Terraform under `4alvit`.

The **[heat and ventilation study](thermal-study.html)** adds the identified Rheem water heater, direct potable-water preheat through attic PEX, separate attic ventilation, two room-duct layouts and the lath-and-plaster installation sequence. Its [Canvas](thermal-study.canvas.tsx) compares useful heat, electricity savings and duct-pressure scenarios. All text and figures in this repository are in English.

![Final layout](review-figures/17-final-layout-and-topology.png)

## The specific decision

[Private installation inventory or topology removed from this historical paragraph; originals remain in the private archive.]

Feeder lengths are one-way lengths. Any additional cable remains a disconnected spare; parallel conductors were not adopted for installation. The exact converter part number remained unconfirmed.

The private failure topology and route lengths remain in the archive. The chosen entry prioritizes continued access for part of the installation when another switch or internal fiber fails; there is no redundant route. Application operation, DHCP/VLAN behavior and recording have not yet been verified.

Lengths were calculated from a private model, not measured on site. Model axes are X right, Z along the plan depth and Y upward from the floor. Cabinet heights are assumptions whose private values remain in the archive. Ethernet cuts = `ceil(geometry × 1.15 + 2 m)`, fiber = `ceil(geometry × 1.15 + 6 m)`, DC = `ceil(geometry × 1.15 + 2 m)`. The calculated LAN route does not establish the complete PON path. An intact optical assembly retains its full optical length regardless of the installed route length.

## Three options and the search results

Private candidate locations, assignments, coordinates and lengths remain in the archive.

1. The main option was selected for practical routing and cut length among the original candidate pairs.
2. A geometric alternative reduced cut length but conflicted with furniture and service access; it did not replace the main choice. The minimum is proved only within the specified restricted mathematical domain, not across every physical location in the building.
3. A cupboard alternative trades extra cable for concealed placement. It has no independent electrical guarantee.

Private heights and sensitivity results remain in the archive. Raising equipment shortens vertical cable sections but changes visibility and access. Uncertainty in a shared outdoor route can matter more than centimeter-scale wall-position optimization.

![Geometry](review-figures/18-geometry-and-sensitivity.png)

## Power: AWG10, revision 15.10.2026

**A single copper AWG10 conductor per polarity is selected, with an independent feeder to each switch.** Private lengths and procurement quantities remain in the archive. Current-carrying conductor length is accounted for separately from cable length and protective conductors. Leave additional spare cables disconnected, insulated and labeled; there is no automatic switchover.

The private battery voltage remains in the archive. The scenario uses a conductor temperature of 60°C, 0.02 Ω of contacts in each loop, 21 W per switch, 30 W PSE per AP and 10 W PSE per camera:

Numerical results that depend on private feeder lengths and loads remain in the archive. Single AWG10 and ideal 2×AWG10 per polarity were compared at an internal PSE drop of 0.5 V, with sensitivity at 1 V. The main benefit of the doubled model is voltage margin; the actual internal drop has not been measured.

**Doubled copper is a comparison, not an adopted parallel-wiring scheme.** Whether the NEC 310.10(G) exception applies to this power feeder has not been established. An additional disconnected cable does not reduce resistance. See the [AWG10 decision and primary sources](research/awg10-feeders.md).

netPower HV limits: 48–57 V input, 0.6 A per port, 1.4 A per eight-port group, 2.8 A total. Full Type 2 operation is assessed at 50–57 V PSE. The LV input is not a second HV input; there is no boost converter. Doubled copper does not increase the PoE limits. Private calculated load limits remain in the archive; the scenario does not qualify future camera models. [MikroTik](https://mikrotik.com/product/netpower_16p), [Type 2](https://www.ti.com/document-viewer/lit/html/SSZT530/GUID-C380D019-4CB4-409D-8526-06DF8E0F00BF).

**The new Ethernet/PoE camera models and peak loads remain unknown.** Other runs also lack a complete power budget. The energy figures exclude additional infrastructure and server loads; their private inventory remains in the archive. Startup and actual losses, suitable terminations and DC protection must be checked. Direct battery power is retained.

![AWG10 comparison](review-figures/21-awg10-feeders.png)

## Network and installation

The private fiber allocation and purchase record remain in the archive. An optical assembly requires verification of jacket suitability and connector compatibility. APC and UPC must not mate directly. The original PON termination is retained; a generic Ethernet SFP does not replace PON.

Private purchase records remain in the archive; they did not confirm modules at the target link speed. Each BiDi link needs a compatible complementary pair. netPower RJ45 and EdgeRouter 4 interfaces are 1G; a 10G backbone does not mean 10G through the router or to every AP. The NAS model/NIC needs confirmation.

The netPower body is 303×212×78 mm. An assumed 2×4 wall cavity 88.9 mm deep leaves only 10.9 mm beyond the body, excluding connectors, mounting and airflow. An accessible compartment ventilated to the room is needed; it may project into furniture. Flush installation has not been established. The supplied DC adapter accepts AWG14–20: a thicker feeder requires an engineered transition. DC protection ratings are not specified here.

NM-B is for dry indoor sections only. CCA is excluded from permanent PoE runs. Shielding/grounding and entry protection must be checked for the actual products. AP63 must be secured to the structure, not rest on insulation; its temperature rating does not replace a summer test. An additional Mist AP for RuView needs a separate receiving path and CSI validation; one additional AP does not establish fall detection.

![Failure domains](review-figures/20-failure-domains.png)

The [saved Mist pages](research/mist-radio-review.md) contain a private radio inventory, capture timestamps, channel assignments and proposed room placement; those details remain in the archive. Assignments were compared geometrically, including reused-channel separation and DFS placement. The assignment is a starting point, not verified RF coverage or a live configuration. Other transmitters still need inclusion. See the [placement analysis and alternatives](research/mist-placement-analysis.md).

The private AP capture state remains in the archive. LLDP requested/required/allocated values describe negotiation, not measured consumption; the 30 W PSE allowance per AP remains unchanged. See the [radio schedule](exports/mist-radio-schedule.csv) and [source evidence](source/mist-radio-snapshot.json).

![Observed Mist channels](radio-figures/22-mist-radio-snapshot.png)

## Heat recovery and room ventilation

The study references **Rheem XE50T10HM00U0**, 50 gallons, 120 V plug-in, shared-circuit HydroBoost. Private order/delivery evidence, intended installation location and the owner’s climate observations remain in the archive. Customer details and raw mail are excluded; [provenance](source/heat-pump-water-heater.json) records the evidence.

**Current selection: direct potable cold-inlet preheat, with no separate buffer, heat exchanger or circulation pump.** Mains water passes through the attic PEX and then into the original Rheem cold inlet. Household water pressure drives it during a draw. Large paired attic-to-HPWH air ducts are outside this study’s scope. [Current constraints](source/thermal-design-constraints.json).

The 100 m reference uses two parallel 50 m potable-rated PEX branches and roughly 20 m of common upward/downward pipe. At a hypothetical 45°C effective attic temperature, 20°C cold inlet and 8 L/min total, steady outlet is **21.65°C** and pipe/local loss **1.75 psi**, before real fittings and controls. A 150 L steady draw receives **0.285 kWh heat**, equivalent to **0.095 kWh avoided HPWH electricity at marginal COP 3**. First-draw warm water is a separate transient; this is not a net daily forecast.

The added pipe holds approximately **27.38 L of potable water**. Private observations about existing piping and use remain in the archive; length and volume alone do not establish a stagnation problem. Evaluate turnover through the actual Rheem inlet branch and the collector temperature, with a separate procedure for extended absence/bypass. Accepted preheated-inlet limits for HydroBoost remain unresolved. The factory cold mixing branch means the downstream hot tank cannot be assumed to treat all incoming water. [Direct-preheat design, limitations and sequence](research/direct-inlet-preheat.md). Earlier buffer and indirect-loop studies are historical comparisons only.

Private ventilator purchase details and installation geometry remain in the archive. The technical model and fan curves remain unknown; a listing variant number is not treated as verified airflow. Supply and extract in each room were compared with room supplies plus a central extract. The latter needs verified closed-door transfer paths. Both exclude outdoor ducts, unit connections and actual fitting allowances.

- [Combined decision and procurement worksheet](research/thermal-integration-design.md)
- [Current potable preheat calculations and work sequence](research/direct-inlet-preheat.md)
- [Rheem ducts and attic ventilation](research/ventilation-heat-recovery.md)
- [Room ventilation, pressure, transfer and commissioning](research/room-ventilation-design.md)
- [Lath-and-plaster ceiling opening and installation sequence](research/lath-plaster-duct-installation.md)
- [Mechanical PNG/SVG figures](thermal-figures/), [108 direct-preheat scenarios](exports/direct-potable-preheat.csv), [water-loop XYZ vertices](exports/thermal-route-vertices.csv), [room-duct routes](exports/room-ventilation-routes.csv)

The drawings are coordinated concepts; unit dimensions/ratings, supports, penetrations, ceiling material conditions and field routes must be verified before cutting or installation.

## Improvement review

**[Interactive improvement study](improvement-study.html)** compares seven collector designs and four draw schedules using a transient water/PEX-wall model: **21 steady and 84 transient cases**. **The scenario uses 3/4-inch PEX for the collector and common supply/return; the owner’s existing material inventory remains private.** The recommended next step is a measured, accessible 2 × 25 m module after the Rheem inlet arrangement is resolved; retain 2 × 50 m as the expansion reference. Four 25 m branches of the same diameter remain an option for pressure margin or routing; 1/2-inch cases are historical comparisons only. [Current material selection](source/preheat-design-selection.json). Faster surface heat transfer can also accelerate cooling, so daily delivered heat governs the choice. These are synthetic comparisons, not measured household savings.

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

- **[Final decision JSON](data/final-decision.json)**; [Cable runs](exports/final-cable-schedule.csv), [ports](exports/final-port-schedule.csv), [fiber](exports/final-fiber-schedule.csv), [DC](exports/final-dc-schedule.csv), [XYZ routes](exports/final-route-vertices.csv), [DXF](exports/final-routes-3d.dxf). DXF units are meters; CAD X/Y/Z = model X/Z/Y.
- [Geometry report](research/deep-route-analysis.md), [JSON](data/deep-route-analysis.json), 13 `deep-route-*` CSV files.
- [AWG10 decision](research/awg10-feeders.md), [JSON](data/feeder-options.json), [864-scenario CSV](exports/feeder-scenarios.csv), single/doubled-copper comparison and complete parallel-branch failure.
- [Original AWG12 power report](research/deep-power-analysis.md), [JSON](data/deep-power-analysis.json), eight `deep-power-*` CSV files: 452 electrical scenarios and 36 conversion options.
- [Network/installation report](research/deep-network-review.md), [JSON](data/deep-network-review.json), 16 failure scenarios and primary sources.
- [Five new PNG/SVG figures](review-figures/); [previous 16 figures](figures/), [house geometry](source/architecture.json), [room dimensions](exports/room-dimensions.csv), [source plan](source/source-plan.png).
- The [previous option atlas](route-explorer.html), [baseline document](BASELINE.md) and [single-switch comparison](single-switch-comparison.html) **do not override the final entry arrangement or the new power model**.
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

The comparison considers extra tees and branches. The next expansion candidate is **4 × 50 m of 3/4-inch PEX**, using a symmetric split/merge tree. This doubles the active pipe and water inventory compared with 2 × 50 m; simply dividing the original 100 m into four branches does not. [Analysis and connection concept](research/parallel-preheat-expansion.md), [Figure 33](thermal-figures/33-parallel-preheat-expansion.svg), [process and result diagram](thermal-figures/34-parallel-preheat-process.svg), [45 transient cases](data/parallel-preheat-expansion.json), and [15 steady comparisons](exports/parallel-preheat-expansion.csv). These use prescribed source temperatures and equal flow, not measured attic performance. Run the calculation with the [explicit private thermal input/output contract](docs/THERMAL_INPUTS.md). The separate figure renderer and improvement-study builder require their own reviewed input manifests; they are not refreshed by that invocation.
