# Improvement decision: useful heat with a simple, serviceable system

15 October 2026. Three independent reviews and a new transient calculation extend the existing project. Owner constraints remain unchanged: actual potable water passes through attic tubing before the complete original Rheem inlet; no buffer, fluid heat exchanger or circulation pump. Frequent household use is accepted as owner-provided operating context, not treated as evidence of a stagnation problem.

## Latest extension: additional equal branches

The owner proposed adding 3/4-inch branches using tees. **The new expansion candidate is four equal 50 m branches (200 m active pipe)** in a symmetric split/merge tree. Two 50 m branches remain the baseline; the smaller trial below remains optional. Unlike splitting the same 100 m into four pieces, the added 100 m increases exposed area and warm-water inventory. See the [parallel-expansion analysis](parallel-preheat-expansion.md) for warm-draw duration, connection layout and size limits.

## Recommended direction

**Selected material: 3/4-inch PEX, using the owner's existing stock for collector branches and common supply/return. Resolve the Rheem inlet assembly and measure the real operating conditions first; then develop an accessible two-by-25 m module with optional contact plates as a trial. Keep two-by-50 m as the expansion/reference layout.** This is a development recommendation, not a claim that 50 m is already the best final length or that the plates deliver a known improvement. The [owner's material selection](../source/preheat-design-selection.json) supersedes the earlier 1/2-inch alternative; those calculations remain reference comparisons only. Verify the existing tubing's markings and potable-water/temperature/pressure suitability before installation.

The useful choice is between three build concepts:

1. **Simple reference: two 50 m branches of 3/4-inch.** Few branches, approximately 27.38 L of added water including the common pair. Keep continuous pipe through inaccessible portions. Fit serviceable headers, a coordinated inlet assembly and local leak protection. This remains the reference if the actual heat gain justifies 100 m of tubing.
2. **Modular surface trial: two 25 m branches of 3/4-inch.** Approximately 15.97 L total water; less tubing to install before the heat source and draw timing are understood. Compare bare exposed pipe with well-contacted heat-spreading/absorbing plates on accessible independent supports. Extend both branches symmetrically if measured results justify it. Plate dimensions, finishes and thermal contact need a real test; reflective foil, loose plates or paint on PEX cannot be assumed beneficial or compatible.
3. **Pressure-margin alternative: four 25 m branches of 3/4-inch.** Same 100 m of active tube, approximately 27.38 L total water and the same modeled thermal output as the reference; modeled pipe/local pressure loss falls from 1.92 to 1.29 psi at 8 L/min. More branches add connections and balancing requirements. Use this option if measured pressure margin or the physical layout justifies it.

Splitting the same tube length into four branches is not a heat-output upgrade by itself. Joining all 100 m in series worsens pressure loss without adding area. The earlier four-by-35 m, 1/2-inch concept remains in the comparison dataset, but is not an active build option after the owner's 3/4-inch selection.

## What the new calculation changes

The earlier 0.285 kWh-per-150 L figure describes a **steady continuous draw** at fixed 45°C surroundings. It deliberately excluded the hot initial water. The new model tracks water and PEX-wall temperatures through a repeating synthetic day, and integrates the initial warm volume and later flowing water together. It does not add a separate stored-energy allowance to the result.

At a synthetic peak of 45°C, baseline two-by-50 m yields:

- Four draws, 30/30/60/30 L at 07:00/12:00/18:00/21:00: **1.087 kWh** signed heat at the proposed inlet; heat divided by COP 3 is **0.362 kWh**.
- One 150 L draw at 14:00: **1.051 kWh**.
- One 150 L draw at 20:00: **0.244 kWh**.
- One 150 L draw at 07:00: **-0.041 kWh**, including the modeled cooling penalty.

These are not measured household daily yields. The source is assumed to be 18°C overnight, rising smoothly to its peak at 14:00 and returning to 18°C at 22:00. All cases have 150 L of actual inlet-path flow at 8 L/min. Common pipes exchange heat with assumed 23°C surroundings; not all calculated input heat is exclusively attic heat. Actual hot attic duration, incoming water temperature and draw timing can materially change both magnitude and ranking.

The new calculation therefore does **not** show the earlier result was arithmetically wrong; it shows why a steady test alone is insufficient for choosing a draw-through collector. Timing can matter more than a moderate hardware improvement. Where household routines permit, use during the warm period deserves a measured comparison; no automatic water dumping or circulation is proposed.

## Surface area and pipe size: gains and tradeoffs

The baseline resistance model puts about 90% of thermal resistance outside the water/PEX wall, in heat exchange with the surroundings. That is why improving exposed collection area and contact is a promising test. It does not prove that a particular plate doubles heat transfer. Metal conductivity alone cannot establish the complete air/radiation/contact path. The heat-transfer direction reverses whenever water is warmer than its surroundings. [Caleffi heat-transfer fundamentals](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_23_NA_Heat%20transfer%20in%20hydronic%20systems.pdf).

At 8 L/min and fixed 45°C surroundings:

- Baseline two-by-50 m, 3/4-inch: **913 W**, **1.92 psi** modeled pipe/local pressure loss.
- Bare two-by-25 m: **464 W**, **1.57 psi**.
- Two-by-25 m with a hypothetical doubled external coefficient, h=12: **834 W**, same modeled hydraulic loss. This reaches about 91% of baseline steady heat with half the active pipe length; it is an experimental target, not a product rating.
- Historical comparison only, four-by-35 m, 1/2-inch: **938 W**, **1.99 psi**, with about 25% less added water; not selected for construction.

The h=12 target has a useful counterexample: in the four-draw synthetic day it delivers **0.637 kWh**, compared with **0.640 kWh** for the bare 50 m trial. Faster warming is offset by faster cooling between draws. A blanket recommendation to add fins for better daily output would be premature. The 100 m reference also has more intrinsic pipe/water heat capacity, even though there is no separate storage tank.

No chart includes a chosen mixing valve, real manifold curve, tank simulation or the actual source pressure. Pressure uses 20°C viscosity with the prior model's reference density. The 20 m common pipe allowance is unchanged. Narrow tubing is evaluated in parallel, not as a long restrictive coil intended to force a bigger temperature rise.

## The service assembly is a higher priority than clever automation

Preserve the factory HydroBoost. An external passive inlet-temperature cap is physically attractive if supplied from a truly cold tee **before** the attic diversion. That cold reference can stay in the garage; a third attic riser is not implied. The actual product must tolerate cool collector water, warm first water and small draws, with acceptable pressure loss and documented cold-failure behavior.

The independent component review found material limitations in two ordinary mixing-valve examples: Caleffi 2521 needs about 5 L/min for its stated stable operation; Watts LFMMV's specified hot-inlet temperature starts at 49°C, above ordinary collector output. Neither has been selected as a solution. The complete inlet range and approved arrangement for Rheem XE50T10HM00U0 remain unverified. See the [component review](direct-preheat-component-improvements.md) for primary documents, flow calculations and explicit unsupported modifications.

Start with observation and a designed manual service bypass. An automatic cool-period selector may eventually help, but the modeled morning penalty is small enough that actuator/controller electricity can erase it. One incremental watt continuously is 0.024 kWh/day; two watts are 0.048 kWh/day. Count only new project-attributable consumption, not the whole existing Home Assistant system. No temperature-based automation should replace a verified physical inlet limit.

A leak shutdown must consider feed from both ends, including the bypass and heater. A downstream heater shutoff cannot automatically protect upstream attic tubing. Isolation must also retain the required expansion/pressure accommodation; an isolated heated pipe cannot simply be trapped between check valves. Automatic recovery after a leak alarm is not proposed.

## Coordinate the whole house

- **Locate by useful heat, access and consequences together.** Supports must carry water, PEX and plates without loading plaster ceilings or blocking service. Keep plates clear of roof ventilation channels and pipe within its temperature/UV/movement ratings. Moving the header alone may add long branch tails rather than save total pipe; the geometry review quantifies this trap.
- **Check condensation during cold draws.** A hot attic can still have a dew point above the cold pipe surface. Measure air/RH and the surface; do not route possible drips over APs, electrical connections or vulnerable ceiling finishes. Fully insulating the active collector changes its intended heat collection, so collector surface, containment and placement need to be coordinated. No condensation problem is asserted without those measurements.
- **Keep attic ventilation effective.** Do not throttle required roof ventilation to hold collector temperature high. Choose the combination by house heat gain, moisture control, equipment temperature and useful water heat. Room ventilation remains a separate balanced supply/extract network with real fan curves and measured terminal flows.
- **Preserve the chosen network topology.** There is no new evidence requiring another switch relocation. Prioritize actual AWG10 end voltage, PoE startup loads, cabinet/attic temperature and local loss-of-power behavior. Keep water joints and service/drain routes apart from cabinets and powered APs.
- **Judge whole-system energy.** Preheat reduces the HPWH's required heat and may reduce its cooling/dehumidification of the garage. At an unchanged marginal COP, every unit of heat supplied upstream also removes some evaporator load. The garage-to-house effect is unknown. Compare similar delivered hot-water service, tank start/end energy, ambient conditions and incremental auxiliary power, rather than treating collected heat as net household savings. [Integrated review](integrated-improvement-review.md).

## Verification and limits

The dataset has 21 steady geometry/flow cases and 84 transient cases (seven layouts, four draw schedules, three attic peaks). A conservative upwind transport step is coupled with exact local two-temperature exchange. Identical total pipe geometries with different equal-branch counts now use the same aggregate grid and yield identical thermal results. Water/PEX energy, environmental exchange and signed inlet delivery close numerically. A finer baseline grid and half time steps change daily input heat by **0.0035 kWh** (0.32%). Numerical convergence does not validate assumed material properties, weather or perfect branch balance.

The PEX heat capacity/density, effective h, riser environment and insulation properties are declared screening assumptions. The h=12 case changes conductance only; it adds no plate thermal mass and does not model fin efficiency or contact geometry, so it is not a transient prediction for an actual metal assembly. The model excludes bypass/limiting behavior and the Rheem tank. Equal inlet litres are not necessarily equal useful mixed hot water because HydroBoost draws from that same inlet. Heat divided by COP is therefore an electricity equivalent, not a confirmed saving. No new approved temperature setting, device configuration, purchase or installation is implied.

See [interactive comparison](../improvement-study.html), [collector concepts](attic-collector-improvements.md), [steady CSV](../exports/preheat-design-comparison.csv), [transient CSV](../exports/preheat-transient-comparison.csv), and [full assumptions/data](../data/preheat-improvements.json).
