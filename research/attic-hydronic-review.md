# Attic heat recovery with PEX: independent hydronic review

**Historical comparison, superseded for the current design:** the owner selected actual mains water through attic PEX directly to the Rheem cold inlet, with no buffer, heat exchanger or circulation pump. See [the current design](direct-inlet-preheat.md). None of the storage recommendations below is selected.

Date: 15 October 2026. This is a conditional engineering concept and reproducible screening calculation, not a commissioned plumbing design.

## Decision

The water loop is the primary attic heat-recovery concept because the owner considers large air ducts through the second floor impractical. Bare PEX in attic air remains a modest collector; changing the construction priority does not change the calculated heat yield. Install the Rheem in an approved local air arrangement, use its supported controls, and develop two small insulated hydronic risers. The paired attic-air option is only a comparison. Measure useful heat and auxiliary energy when commissioning the water system; the 200 L buffer below is a benchmark, not an approved purchase.

For a concrete hydronic trial, use **100 m of exposed 3/4-inch oxygen-barrier PEX, divided into two balanced 50 m parallel circuits, at approximately 2 L/min total**. Keep the common supply and return insulated. A preliminary 200 L nonpotable buffer belongs downstairs, with its floor support and access checked. A listed potable heat exchanger must separate that fluid from domestic water. These are calculation inputs, not selected products or final cutting instructions.

The reference calculation gives **827 W initially**, with a 45°C effective attic environment and 20°C collector inlet. It falls to **331 W at a 35°C inlet**. A six-hour constant-temperature scenario collects 3.52 kWh, but a later 150 L draw receives only 1.13 kWh through the assumed heat exchanger. At marginal HPWH COP 3, after a 20 W collection pump and 2 W controller, the corresponding electricity saving is approximately **0.21 kWh for that scenario**, not 3.52 kWh. Remaining stored heat can serve later draws; it cannot be counted as already delivered.

## A more compact storage candidate

A new 50 / 100 / 200 / 300 L comparison makes **100 L the working compact candidate**, not a selected or purchased tank. With the same 100 m collector, 45°C source, six-hour charge, two-hour hold and 150 L evening draw, it delivers **1.220 kWh** and nets **0.239 kWh** of avoided electricity at COP 3 after pump/controls, compared with 1.132 / 0.209 kWh for 200 L. The larger tank retains more heat for later use. Equal hypothetical coil UA and heat-loss coefficients are held across all sizes; real products and draw patterns can change the ordering. The original 200 L benchmark is retained below, explicitly labeled.

A no-buffer double-wall heat exchanger is smaller, but only preheats during a draw while a useful temperature difference is available. It cannot charge the existing Rheem between draws through its single cold inlet. Sending hot tank water through an attic cooler than that water would reject heat, not collect it. No approved external tank-charging connection has been established. See the [constructability comparison](hydronic-constructability-review.md).

## The actual water heater changes the connection decision

The purchase investigation identified **Rheem XE50T10HM00U0**, Performance Platinum ProTerra, nominal 50 gal, 120 V shared-circuit plug-in with HydroBoost. It is not an assumed 240 V hybrid. The official product page gives UEF 3 and scheduling capability. UEF is a test-cycle efficiency, not the instantaneous or marginal COP used in this model. [Rheem product page](https://www.rheem.com/product/rheem-performance-platinum-plug-in-heat-pump-water-heater-with-hydroboost-shared-circuit-xe50t10hm00u0/)

The owner plans to install this heater in the garage below the living room, in front of the upstairs clock region. The owner also reports that winters never freeze. The water-based calculation is therefore a plausible local starting point; it does not assume that a glycol conversion is needed. Precise pipe routing and the minimum temperature at its most exposed point are still unmeasured.

The matching **AP22654 Rev01 (2022)** manual says that HydroBoost blends cold inlet water with the hot tank outlet. Its drawings on pages 11 and 34 show that the same inlet supplies this mixing arrangement. The review found no solar-preheat arrangement or permitted maximum preheated-inlet temperature in that manual. The original tank connections and HydroBoost remain intact; the T&P outlet remains dedicated to its discharge, with no intervening isolating valve or connection to condensate plumbing. [Rheem manual, pages 4, 10–11 and 34](https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf)

Consequently, putting a preheater in series changes the temperature of the mixer's nominally cold supply as well as the tank feed. This is an engineering compatibility gate, not proof that all preheating is forbidden. Rheem must confirm the acceptable inlet range and arrangement for this exact model before that connection is made. A mixing valve cannot produce an outlet colder than both of its incoming streams. A 55°C collector scenario therefore does **not** authorize a 55°C HPWH inlet, nor does it authorize separating or replumbing a factory mixing branch.

## One coherent hydronic architecture

The model represents the following arrangement:

1. A **closed nonpotable circuit** connects an indoor buffer, a small circulator, a supply riser, two parallel attic circuits and a return riser. The buffer and collector contain the same fluid. There is no charging heat exchanger in this calculation.
2. A **listed immersed double-wall potable coil** transfers heat from the buffer to domestic water during a draw. The model assumes its finite UA, not an actual selected product. Its leakage indication or vent path remains observable and unobstructed. Domestic water then reaches the water heater's original cold connection only after the compatibility gate above is resolved.
3. A bypass/service arrangement on the potable side permits normal cold supply to the HPWH when the preheater is unavailable. Its detailed valve configuration must not create an unrelieved heated pocket, isolate required expansion accommodation, or connect the two fluids. Bypass is a service function, not permission to bypass the HPWH's safety devices.
4. The nonpotable circuit needs a compatible expansion vessel, pressure indication, filling/purging/draining provisions, air management, suitable pressure relief, isolation for service and protection against unwanted reverse circulation. Filling from potable supply requires the applicable backflow separation; the heat exchanger alone does not protect a separate fill connection.

A double-wall arrangement provides a leakage path between the fluids, at the cost of additional thermal resistance. Exact requirements depend on fluid classification, listings and the local authority; this report does not declare a universally applicable code exemption for single-wall equipment. [Caleffi idronics 29, heat-exchanger separation and double-wall arrangements](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf)

There are two alternatives, each requiring different calculations. A purpose-built solar potable preheat store with a collector coil can be simpler to procure, but stores a large volume of tepid potable water and adds a charging heat-exchanger approach temperature. A nonpotable buffer with an **external** plate heat exchanger usually needs another buffer-side pump and its controls. Neither is the one-pump immersed-coil model above. Do not draw either additional exchanger or pump and silently retain these numerical results.

## Why the collector output is limited

Nominal diameter is not internal diameter. The calculation uses 1/2-inch CTS PEX with OD 15.875 mm and ID 12.065 mm, and 3/4-inch CTS PEX with OD 22.225 mm and ID 17.0434 mm. Thus 100 m of 3/4-inch tube has 6.98 m² of external area and contains 22.81 L. With a further 20 m total of common risers, loop volume becomes 27.38 L. These dimensions are from the manufacturer's dimensional table; the field product must be checked. [Uponor installation guide, Appendix A](https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA)

For one metre of exposed tube, the model adds external-film, wall and internal-film thermal resistances:

```text
R' = 1/(h_ext π D_o) + ln(D_o/D_i)/(2 π k_PEX) + 1/(h_i π D_i)
UA = L / R'
C = mass_flow × c_p
G = C × [1 − exp(−UA/C)]
Q_collector = G × (T_environment − T_inlet)
T_outlet = T_inlet + Q_collector/C
```

This is an engineering reduction of a distributed tube exchanging with a large, fixed-temperature environment. Conduction and film resistances, finite temperature differences and heat-transfer area are the relevant physical mechanisms. [Caleffi idronics 23, heat-transfer fundamentals](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_23_NA_Heat%20transfer%20in%20hydronic%20systems.pdf)

The assumed PEX conductivity is 0.35 W/(m·K) and roughness is 0.007 mm, representative manufacturer values, not a claim that the unknown purchased tube has those exact properties. [REHAU underfloor-heating guide, RAUTHERM technical data](https://www.rehau.com/downloads/594742/floor-heating-installation-guide.pdf)

The **3, 6 and 10 W/(m²·K)** external coefficients are unmeasured sensitivity cases. They combine air convection and long-wave radiation with surroundings assumed to have the same effective temperature as the air. No extra radiation term is added. Actual hot roof sheathing can increase radiant input; insulation contact, shielding, tightly packed coils and poor air movement can reduce exposed transfer. Air temperature alone does not establish mean radiant temperature. The internal film uses fully developed laminar Nu 3.66; entrance effects and turbulent enhancement are not credited.

At 45°C environment, 20°C inlet and 2 L/min total flow, the calculated outputs are:

- **50 m of 3/4-inch PEX:** 240 / 442 / 665 W at external coefficients 3 / 6 / 10.
- **100 m:** 463 / 827 / 1,203 W.
- **200 m:** 863 / 1,456 / 1,987 W.

Those are initial outputs into relatively cold fluid. At a 40°C inlet, each output falls to one fifth because only 5 K of driving temperature remains. Doubling length does not double output at the same flow: water approaches the environmental temperature along the tube. Likewise, increasing flow cannot make output exceed the available UA and temperature difference.

For the 100 m reference at coefficient 6, UA is 37.80 W/K and 90.2% of the thermal resistance is outside the pipe. Replacing PEX with bare metal of the same external diameter would remove only a minority of resistance. Fins or a purpose-built air-to-water coil change the available surface and air motion much more substantially, but are a different collector requiring their own pressure, condensate, cleaning and fan-energy assessment.

A 100–150 mm tube-centre spacing would occupy approximately 10–15 m² for 100 m of flat serpentine tubing, before bends, access and support zones. This is a planning assumption, not a support-spacing specification. The tube needs air exposure, manufacturer-compliant bend radii and supports that permit expansion; a dense coil buried in insulation does not match the exposed-tube model. Keep it clear of hot flues, electrical equipment, service paths and required fire separations. Structural attachments and penetrations need a site plan.

Finally, the attic's air is not an unlimited battery. An illustrative 100 m³ of air, density 1.1 kg/m³, cooling by 20 K contains only **0.615 kWh** of sensible heat. Sustained collection must be replenished by the roof and surrounding surfaces. Six hours at a fixed 45°C is a prescribed boundary condition, not a prediction that the attic will stay at 45°C while heat is removed. No annual yield or attic-cooling benefit is established here.

## Flow, head and pump selection

The model calculates Darcy–Weisbach pipe loss and local losses:

```text
Re = ρ v D_i / μ
H = (f L/D_i + ΣK) × v²/(2g)
P_hydraulic = ρ g volume_flow H
```

It uses representative 40°C water properties: density 992 kg/m³, heat capacity 4,179 J/(kg·K), viscosity 0.653 mPa·s. Laminar friction is 64/Re; turbulent friction uses Swamee–Jain. Transitional results are flagged and use the larger laminar/turbulent estimate. These are fluid assumptions, not freeze-protection specifications.

The common supply plus return totals 20 m of 3/4-inch tube. Each circuit has an assumed local-loss coefficient of 10, and common fittings add another 10. For balanced parallel circuits, the pump sees the loss of one branch plus common losses; it does not see both branch lengths in series. At 2 L/min total:

- Two 50 m **3/4-inch** branches need about **0.094 m** of head for the modeled pipes and local fittings. Branch flow is 1 L/min and branch velocity is 0.073 m/s; branch flow is laminar.
- One 100 m **1/2-inch** branch needs about **1.47 m** for the same common-riser assumptions.
- One 200 m **1/2-inch** branch at 4 L/min needs about **9.43 m**. That illustrates why long small-bore circuits should not simply be put in series.

An additional hypothetical equipment allowance of 1 m at 2 L/min, scaling with flow squared, brings the reference duty to approximately **2 L/min at 1.09 m head**. It is explicitly not a measured manifold, valve or exchanger curve. Its hydraulic power is only 0.355 W. Dividing by an assumed 20% overall efficiency gives 1.77 W, which is **not** a promise that an available circulator consumes 1.77 W at this duty. The energy scenarios instead use 10/20/40 W electrical draw. Select an actual pump from its curve, minimum operating range and electrical data after all components and the fluid are known.

The very low running branch velocity also means purging deserves a separate procedure and suitable valves; proving normal circulation does not prove that trapped air can be removed. In an already filled closed loop, elevation rise is balanced by the descending column and is not added to the continuous friction head. Elevation still determines static fill pressure, high-point pressure, expansion-vessel setup and initial filling. [Caleffi idronics 16, closed-loop circulation and system resistance](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_16_NA_Circulation%20in%20hydronic%20systems.pdf)

The CSV also shows viscosity multiplied by 2 and 4. Those are sensitivity tests only. A real glycol concentration needs manufacturer density, heat capacity, viscosity, material-compatibility and freeze/burst data across the operating range. Water-only head and thermal results cannot be relabeled as glycol performance.

## Storage and useful electricity: the full reference scenario

This reference uses a **separate 200 L buffer**, not the Rheem's existing nominal 50 gal tank. All buffer and 27.38 L loop fluid initially start at 20°C. The collector sees a constant 45°C effective environment for six hours at the coefficient-6 case. A combined buffer/active-pipe loss coefficient of 4 W/K rejects heat to a 20°C room during charging. The isolated buffer then waits two hours with loss coefficient 2 W/K. Finally, 150 L of 20°C potable water passes through the coil at 8 L/min, with assumed coil UA 600 W/K.

The time-step calculation includes loop warm-up mass, keeps the heat left in isolated attic pipes separate, and conserves energy. It is a lumped approximation: tank stratification, pipe temperature fronts, exact loop gradients and the HPWH's compressor/mixing behavior are unresolved.

- Collected heat: **3.517 kWh**.
- Heat lost during charging: **0.175 kWh**.
- Heat left in the isolated loop when pumping stops: **0.402 kWh**.
- Heat in the buffer above its initial temperature: **2.940 kWh**; buffer temperature **32.77°C**.
- After the two-hour wait: **32.55°C**.
- Heat delivered to the 150 L draw: **1.132 kWh**, with average preheated outlet **26.55°C**.
- Heat still remaining in the buffer after that draw: **1.752 kWh**; buffer temperature **27.61°C**.

The sum of delivered heat, remaining buffer heat, isolated-loop heat and losses equals collected heat. Later use could capture more of the residual; a night of standby or a lack of draws could waste it instead. Repeating a cold-start scenario every day while also crediting residual heat would double-count the benefit. The 150 L is volume through the preheater, not a prediction of mixed shower volume.

With the same assumptions and 100 m of collector, changing the fixed environment to **35 / 45 / 55°C** gives useful heat of **0.679 / 1.132 / 1.584 kWh** for the modeled draw. Doubling collector length to 200 m gives **0.904 / 1.506 / 2.109 kWh**. These deliberately simplified cases expose the scale and diminishing returns; they are not forecasts or allowed HPWH inlet settings.

The coil has a real bottleneck. For a well-mixed buffer at 40°C and 8 L/min of 20°C potable water, UA values 300 / 600 / 1,200 W/K give effectiveness approximately 0.419 / 0.662 / 0.886 and initial outlet temperatures approximately **28.4 / 33.2 / 37.7°C**. Actual product UA, potable pressure loss, fouling and minimum temperature approach are needed. An unselected coil is not a guaranteed 600 W/K component.

Electricity must be compared with the **heat pump**, not resistance heating:

```text
Net electricity saved = useful preheat / marginal HPWH COP
                       − collection pump electricity
                       − controller electricity
                       − any additional pump/fan electricity
```

At COP 3, the reference draw avoids 0.377 kWh of HPWH electricity. A 20 W pump for six hours uses 0.120 kWh and a 2 W controller for 24 hours uses 0.048 kWh, leaving **0.209 kWh net**. At these auxiliary loads, break-even useful heat is **0.336 / 0.504 / 0.672 kWh** for COP 2 / 3 / 4. Higher COP makes the same thermal preheat worth less electricity. There is no payback estimate because installed costs, tariffs, marginal COP, surplus PV and the draw profile are unknown.

PV output does not remove the comparison: daytime electricity also has value for the existing HPWH, batteries and other loads. Scheduling the HPWH can avoid using battery energy later without adding a second water circuit. If its existing heat source is conditioned space, any heating or cooling interaction belongs in the whole-house balance, rather than being declared automatically free.

## Water quality, materials and failure behavior

Do not use a long potable attic coil as the default collector. The reference collector alone retains 22.81 L; including risers, 27.38 L. During an idle warm period that is a substantial volume of stagnant domestic water. A downstream heater is not an automatically validated sanitation treatment for that upstream volume or its biofilm.

CDC identifies approximately 25–45°C as favorable to Legionella growth and addresses water temperature, stagnation and management. Its building-water guidance is evidence of the hazard, not a prescription to change this household's storage temperature without considering scald protection and appliance requirements. Separating the large buffer as nonpotable reduces warm **potable** storage, but the potable coil and connecting pipes still retain some water and still need a hygiene/turnover plan. [CDC water-monitoring guidance](https://www.cdc.gov/control-Legionella/php/guidance/monitor-water-guidance.html)

PEX is not a universal temperature/pressure label. Uponor publishes representative ratings of 160 psi at 73.4°F, 100 psi at 180°F and 80 psi at 200°F; it separately limits its domestic hot-water operation to 140°F and 80 psi. It also publishes product-dependent UV exposure limits, including one month for hePEX. These are product limits, not operating targets. Select the actual tube, fittings, oxygen barrier, fluid and system pressure together. Attic daylight through vents and storage before installation still count as UV exposure; a product's hydrostatic rating does not imply unlimited sunlight tolerance. [Uponor FAQ](https://www.uponor.com/en-us/customer-support/faq)

Given the owner's nonfreezing-winter report, a water-based loop may be appropriate. Its actual exposure should nevertheless be checked before filling: if protection is needed, it must survive a stopped pump and a power outage. PEX flexibility does not make fittings and coils freezeproof. Active circulation is not a passive safeguard. A closed nonfreezing-fluid loop is an alternative for climates that require it, not a mandatory change to this project. [ENERGY STAR solar-water-heater principles](https://www.energystar.gov/products/solar_water_heaters/how-it-works)

For the architecture modeled here, the entire approximately **227 L** buffer-plus-loop volume shares the collector fluid. If freeze protection requires glycol, it is not enough to dose just the 23 L of attic pipe. A separate small glycol circuit with a buffer charging coil can reduce glycol inventory, but adds another heat exchanger and changes the calculation. Proper drainback is a different architecture requiring continuous drainable slopes, suitable components and startup head; loose sagging PEX is not automatically a drainback system.

Use only a fluid accepted by the selected components and potable-separation arrangement; do not substitute automotive antifreeze. Fluid concentration, condition and inhibitor maintenance are part of ongoing operation. Maximum credible stagnation temperature must be checked from the actual location, including radiant exposure and any later absorber additions. A bare attic-air coil must not inherit an outdoor solar panel's performance claim, nor should outdoor solar-panel stagnation temperatures be asserted as measured attic conditions.

Both fluid systems require their own expansion analysis. A check valve or backflow device can make the domestic side closed, and relief discharge is not the normal means of absorbing expansion. The nonpotable side needs a vessel compatible with its fluid, volume, static pressure and hottest condition. Valve positions must be reviewed for every isolatable heated volume. [Watts expansion-tank installation guidance](https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/12108-source/639004275680000000/2915055-pdf.pdf) [Watts relief-valve instructions](https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/55927-source/tag-3l-rwh)

## Control sequence and evidence needed before connection

A single attic air thermostat is insufficient. It can call for pumping after the buffer is already warmer than the effective collector, or continue moving heat out of storage when conditions reverse. Differential control compares collector temperature with the cooler storage region; sensor position and thermal contact matter. [Caleffi idronics 3, differential solar control](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_3_NA_What's%20new%20under%20the%20sun.pdf)

A suitable preliminary sequence is:

1. Permit collection when PV surplus is available **and** storage can accept heat. A PV permission alone is not proof that heat transfer is positive.
2. Start when collector temperature exceeds buffer-bottom temperature by a validated differential; 6 K on / 3 K off are illustrative commissioning candidates, not manufacturer settings.
3. After transport delay, verify flow and positive supply/return heat transfer. Stop on negative transfer, exhausted storage capacity or loss of useful solar conditions, with anti-short-cycle logic chosen for actual circuit volume.
4. Stop and signal on sensor failure, no flow, leak detection, excessive temperature or pressure. Independent pressure relief and passive freeze protection remain effective when the controller is off. Avoid a control action that traps heating fluid without relief.
5. Retain a convenient safe bypass state for domestic service and measurable temperatures at the eventual HPWH inlet and mixed outlet. Any maximum inlet limit is set only after Rheem confirms it.

Before committing a full installation, measure attic air and collector-surface temperatures, loop inlet/outlet temperatures, actual flow and pump electricity on a small **nonpotable** pilot. Record hot-water draw timing and the HPWH's actual electrical use. Integrate `mass_flow × c_p × ΔT` over time; a hot pipe or high air temperature alone does not establish useful daily energy. Include sensor accuracy: small temperature differences amplify heat-meter error.

The remaining design gates are the actual pipe route and minimum exposure temperature, structural support for a full downstairs buffer, selected pipe/fittings/fluid, listed buffer and potable coil, pressure/temperature ratings, pump curve, expansion and relief sizing, water-side service/bypass/backflow arrangement, and Rheem acceptance of the modified inlet temperature. These are specific unresolved component and site facts, not approval already obtained from the schematic.

## Reproducibility

Run `scripts/analyze_attic_hydronics.py` with the [required private context, approved digest and new output directory](../docs/THERMAL_INPUTS.md). It writes `attic-hydronic-analysis.json` and six `attic-*.csv` files in that private directory. The tracked `data/` and `exports/` files remain historical snapshots. Known facts, assumptions and unknown values are separated. Energy conservation, zero-flow behavior, heat-flow direction, temperature bounds and the parallel-branch head relationship are checked during generation.

The model's 100 m active collector and 20 m common risers are reference lengths. Detailed geometry, bend allowances and additional installed tails must be reconciled separately; extra pipe adds volume and, unless insulated, changes heat exchange. No estimated route length is silently treated as a measured installation.
