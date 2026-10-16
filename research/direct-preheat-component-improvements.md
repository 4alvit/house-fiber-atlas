# Improvements to the direct potable attic preheater

Review date: 15 October 2026. Selected scope is unchanged: actual potable mains water passes through attic PEX before the original inlet of the Rheem XE50T10HM00U0. There is no additional storage tank, heat exchanger or circulation pump. This review does not select hardware for purchase or approve construction.

The owner reports frequent household water use. No stagnation problem has been established. Pipe length alone is not evidence of one. The relevant operating quantities are flow through this particular inlet branch, its temperature history, and what happens during extended absence or bypass.

**Recommendation:** retain the two-branch reference while resolving the appliance interface; make the installation measurable, accessible and isolatable; evaluate an external passive inlet-temperature limiter with a separate unheated cold reference. Do not alter the factory HydroBoost cold branch. A four-branch, smaller-bore collector is a credible alternative if reduced water inventory is worth more tubing and additional manifold connections. Automatic temperature-based bypass is a later option, not a prerequisite for collecting heat.

Status labels below distinguish **verified** manufacturer information, **calculated** results under stated assumptions, **conditional** design proposals, and **unsupported** modifications or claims.

## 1. Resolve the complete appliance interface before selecting a limiter

**Verified:** AP22654 Rev01 describes HydroBoost as mixing incoming cold water with the hot tank outlet. Its factory mixed-outlet setting is 120°F/49°C. The manual's pages 4 and 34 retain a common cold inlet and the factory mixing assembly. Page 10 describes expansion control in a closed supply system; page 11 preserves the tank T&P valve and its independent discharge. [Rheem manual](https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf).

**Not established:** the permitted preheated-inlet range, response to an unusually hot first draw, and an approved external inlet-limiting arrangement for this exact model. The local copy of the manual was inspected, including its plumbing illustrations, and searched for solar/preheat provisions. No such approval was found. An absence in this manual does not establish that Rheem prohibits preheat; it means the interface remains unverified.

**Unsupported:** disconnecting the factory cold branch from HydroBoost and feeding that mixer separately. There is no reviewed OEM instruction authorizing this modification. The manual's discussion of additional downstream mixing valves is not authorization to re-plumb the factory assembly.

**Conditional improvement:** reserve an accessible service assembly immediately before the complete, unchanged Rheem inlet. It can contain the approved temperature-limiting arrangement, temperature/pressure observation points and service bypass. Any genuinely cold reference for an external mixer comes from the mains **before** the attic diversion. Because the heater and the original supply are downstairs, this reference need not become a third pipe through the attic.

Engineering consequence: the first water after a warm interval can be much hotter than the 21–23°C steady-flow estimate. If both the factory mixer's incoming streams exceed the desired outlet temperature, mixing cannot achieve that lower temperature. Compatibility must therefore cover the highest credible first-draw temperature, not just the long-draw average or the heat pump's permitted ambient-air range.

The useful unresolved specification is precise: allowed minimum/maximum inlet water temperature and its rate of change; permitted upstream mixer/bypass arrangement; required pressure and flow envelope; and any effect on HydroBoost performance or warranty. No new tank setpoint is prescribed here.

## 2. A passive external temperature cap is promising, but common valves are not automatically suitable

**Conditional topology:** collector return → external mixer's nominal hot port; unheated mains tee → its cold port; mixed port → complete original Rheem inlet. A mechanical element can limit warm first-draw water without consuming continuous electrical power. It does not warm water when the collector is cool, sterilize water, or remove the need to inspect its function.

For an ideal mixer,

`collector_fraction = (T_limit − T_cold) / (T_collector − T_cold)`

when `T_cold < T_limit < T_collector`. For illustration only, 55°C collector water and 20°C mains mixed to 40°C require 57.1% collector water. An 8 L/min appliance-inlet flow then consists of 4.57 L/min through the collector and 3.43 L/min through the cold reference. **40°C is not an approved setting.** This illustrates why inlet-flow metering alone would overstate collector turnover while limiting is active. When the collector is below the limit, a suitable assembly should admit the useful collector stream without requiring an already-hot supply, but that behavior must be confirmed for the chosen product.

Two manufacturer examples show why a generic “solar mixer” label is insufficient:

- **Caleffi 2521:** the North American sheet gives 1.3 gpm, approximately 5 L/min, as the minimum stable flow; 15°C hot-to-mixed differential for optimum performance; and Cv 3.0. Thus the 4 L/min benchmark and smaller real draws are outside its stated stable-flow envelope. This review does not select it. [Caleffi 01127/22 NA](https://www.caleffi.com/sites/default/files/media/external-file/01127_NA_0.pdf).
- **Watts LFMMV:** the sheet lists a 49–82°C hot-inlet range, 27–49°C adjustable output, 3°C approach, and a 0.5 gpm minimum **ASSE 1070** flow. It includes inlet checks and filters, and explicitly warns that mechanical valves are not fail-safe. A normal collector outlet around 22°C is outside that specified hot-inlet range. The low ASSE 1070 flow figure must not be silently treated as guaranteed performance for every source-temperature and application condition. This review does not select it. [Watts ES-LFMMV](https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/20414-source/es-lfmmv-pdf.pdf).

A candidate must document all of the following: potable-water suitability; full cool-to-hot collector inlet range; low-flow behavior during small draws; useful hot-water throughput below the limiting setting; pressure imbalance tolerance; crossflow prevention; response time and overshoot; cold-supply failure behavior; and accessible maintenance. The cap must be coordinated with the allowable Rheem inlet and the selected tube, including tolerances. A named valve with an attractive upper temperature rating is not enough.

An order-of-magnitude hydraulic target can be set without choosing a product: allowing 10 kPa across a mixer at 12 L/min requires roughly Cv ≥ 2.63 from `Δp_psi = (Q_gpm/Cv)^2`. That is an illustrative pressure allocation, not an installed assembly guarantee; actual mixing ratio and integral checks/screens matter. Cold-reference pressure can exceed collector-return pressure because only the latter crosses the long pipe path. Verify the valve's envelope under simultaneous household draws.

Crossflow protection is useful, but adding checks changes expansion paths. Caleffi explains that checks can prevent migration between hot and cold connections and thermosiphoning. This supports evaluating checks as part of the complete assembly, not scattering extra check valves through the circuit. [Caleffi application guidance](https://www.caleffi.com/en-us/comment/2031).

## 3. Keep parallel flow; compare smaller bores using heat, pressure and inventory together

**Calculated, not measured:** the following use the existing project model, 45°C effective surroundings, 20°C inlet, external coefficient 6 W/(m²·K), representative 40°C water, and 20 m of common 3/4-inch pipe. Each parallel branch has assumed local-loss coefficient K=10 and the common path K=10. No heater, mixer, meter or actual manifold curve is included. Heat-transfer calculations retain the same conservative internal-film assumption for comparison. Real low-flow branch regimes, bends and manifold balance need verification.

- **Reference — two 50 m branches of 3/4-inch:** 100 m active; 27.38 L total added water. At 8 L/min: 913 W and 21.65°C outlet. Pressure losses at 4/8/12 L/min: **3.52 / 12.04 / 25.00 kPa**.
- **One 100 m branch of 3/4-inch:** same modeled heat and inventory, but **11.02 / 37.49 / 77.60 kPa**. Joining the two existing branches in series gives no modeled thermal advantage and materially worsens pressure loss.
- **Three approximately 33.3 m branches of 3/4-inch:** same total area/inventory; **2.60 / 8.98 / 18.72 kPa**. It adds a branch for a relatively small gain because the common pipes still carry the complete flow.
- **Two 50 m branches of 1/2-inch:** 16.00 L, but only 676 W at 8 L/min and **9.16 / 31.04 / 64.18 kPa**. Simply substituting thinner tubing is a poor hydraulic trade.
- **Four 25 m branches of 1/2-inch:** 16.00 L and 676 W, with **3.25 / 11.11 / 23.08 kPa**. This reduces inventory by about 42% while sacrificing about 26% of modeled steady heat. It also doubles branch connections.
- **Four 34 m branches of 1/2-inch:** 136 m active; **20.11 L**, 912 W and approximately 21.65°C at 8 L/min; **3.62 / 12.30 / 25.47 kPa**. This approximately preserves reference heat and pressure loss while reducing inventory by 27%, at the cost of 36% more exposed tubing and twice as many branches. It is the most useful alternative to evaluate, not a demonstrated installed optimum.
- **Rounded layout candidate — four 35 m branches of 1/2-inch:** 140 m active; **20.57 L**, 938 W at 8 L/min; **3.66 / 12.43 / 25.74 kPa** with the 40°C properties used in this review. The project's newer comparison uses 20°C viscosity and consequently reports approximately **1.99 psi at 8 L/min**, versus **1.92 psi** for the original two-by-50 m reference. These are different declared viscosity cases, not conflicting measurements. The rounded 140 m candidate is easier to carry into a conceptual layout than the near-equivalent-heat 136 m calculation.

Tube dimensions follow the same Uponor reference used by the project: nominal 3/4-inch ID 17.0434 mm, OD 22.225 mm; nominal 1/2-inch ID 12.065 mm, OD 15.875 mm. [Uponor installation guide, Appendix A](https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA).

The four-branch alternative requires a new route, actual fittings and balancing verification. These calculations do not re-use a 100 m drawing and call it a 136 m installation. More tubes cannot be closely bundled while retaining the same assumed exposed heat-transfer coefficient. Use equal branch geometry and comparable fitting counts; verify outlet temperature response and branch flow during commissioning. A reverse-return manifold arrangement can reduce header-induced imbalance where the layout permits, but is not proof that every branch receives equal flow.

Do not install a pressure-reducing valve merely to make the model look stable, or a restrictive valve to increase temperature rise. Less flow raises degrees of preheat per litre but is not automatically more useful heat or better household service. First measure dynamic pressure at the relevant total demand, then allocate the available loss among collector, control assembly and appliance. At 20°C viscosity, the reference losses rise to approximately 3.93 / 13.23 / 27.22 kPa; the 40°C table is a screening reference.

## 4. Measure a small temperature gain accurately before automating it

**High-value improvement:** provide matched observations of unheated mains temperature, collector return before any limiting mixer, and actual Rheem inlet after that mixer. Measure collector-branch flow, or measure both total and cold-reference flows when a mixer is active. A sensor on one representative attic tube and a nearby air sensor help interpret standby heating. A separate roof-surface observation can distinguish radiation from air heating; air temperature alone does not fully define the model's effective surroundings.

The reference long-draw rise is only 1.65°C. The genuine DS18B20 chip is specified at ±0.5°C from −10 to 85°C; two unmatched devices can differ by 1°C within those limits, approximately 61% of that reference rise. Resolution is not accuracy. This does not make inexpensive sensors unusable, but it makes matching, calibration and installation errors important. [Analog Devices DS18B20](https://www.analog.com/en/products/DS18B20.html).

Use matched, checked sensors over the actual temperature range and record their differential error. A project target of ±0.2°C total differential uncertainty would still represent about 12% of the 1.65°C signal before flow error. Surface sensors on PEX avoid wetted penetrations but have lag and ambient bias; they are good for trends and require validation before acting as an inlet safety limit or calorimeter. A generic stainless “waterproof” sensor is not automatically approved for contact with drinking water. Any immersed pocket, tee or flow meter must be suitable for potable service and contribute its real pressure drop.

Thermal input is obtained from `integral[rho × cp × flow × (T_Rheem_inlet − T_unheated_mains) dt]`, with negative periods retained. At the external mixer this measures useful mixed inlet heat, not necessarily collector throughput. Startup transients, pipe-water displacement and sample alignment need to be treated explicitly. Same-time inlet temperatures are appropriate for the appliance-energy boundary; locating sensors far apart and assuming they measure the same parcel is not.

Divide thermal input by a stated marginal COP only as a scenario. Equal-service electricity savings need comparable delivered hot-water demand, tank starting/ending energy, operating mode and ambient conditions. Count only incremental sensor/controller/actuator electricity. There is no circulation-pump deduction. A new 2 W controller running all day consumes 0.048 kWh/day, about half the reference 0.095 kWh electricity equivalent for a 150 L steady draw. Existing shared automation is not automatically an additional 2 W load attributable to this project.

## 5. Make bypass and fault behavior explicit before adding automatic valves

**Recommended first:** an accessible manual service bypass which restores ordinary mains supply to the unchanged heater, with labelled operating states. Its pressure, backflow and expansion behavior must be designed as one assembly. “Three valves” is not a sufficient hydraulic specification.

**Conditional later:** a slow-acting, potable-rated automatic selector may avoid net cooling during cool periods. Its default state on power loss, invalid sensors or a control fault should be evaluated as ordinary cold supply to the heater, not an uncontrolled overheated collector path. No specific actuator or fail position is selected here. A powered valve is not necessarily spring-return, and a stated valve position is not proof of flow or tight isolation. Retain manual operation and local protection if network or Home Assistant service is lost.

A temperature-only bypass has a subtle limitation: with the collector bypassed, a sensor on the downstream water may read stationary pipe water and cannot prove what the entire collector will deliver after a switch. An attic tube sensor estimates availability, but warm first water can be followed by a cooler steady stream. If automation is introduced, use its measured draw response, hysteresis and a minimum dwell time; do not chatter between paths or create repeated water-hammer events. Do not circulate or dump water merely to refresh a measurement without separately accounting for water, heat and the new operating implications.

The fault review needs distinct cases:

- **No draw:** no commanded circulation. The filled collector changes temperature; neither an open mixer nor a software graph makes continuous useful heat reach the tank.
- **High measured inlet temperature:** the approved independent limiting/protective arrangement must handle it. A phone notification alone is not a temperature limit. A failed cold reference must be included in the selected mixer's verified behavior.
- **Cool season or planned absence:** bypass may be appropriate, but the isolated/wet branch needs an explicit return-to-service procedure. Frequent normal use is not a substitute for defining this different operating state.
- **Sensor or power failure:** establish the physical valve state and remaining protections, including whether the collector stays pressurized. Do not assume a generic smart valve closes or selects cold automatically.
- **Leak:** stopping an inlet alone may not isolate the collector if its return remains connected to the cold bypass, mixer, expansion volume or heater. Trace every possible feed and backfeed. The recovery state should not automatically reconnect a branch after a leak alarm clears.

Any portion trapped between shutoffs or checks must retain appropriate expansion/pressure accommodation in that state. The existing heater expansion vessel only helps if the trapped portion actually communicates with it. A properly designed pressure-safety vessel is not the additional heat-storage tank excluded by the owner.

## 6. Reduce leak consequences and make real drainage possible

Use continuous tube through inaccessible portions and place manifold joints, unions and service valves where they can be inspected. Protect tubing at penetrations and from abrasion, screws and service traffic. Leak sensing should cover likely release points and the riser route; a sensor beside the garage heater cannot establish that water has not escaped above a ceiling. A containment detail should not bury the active tube in insulation and silently remove its heat collection.

**Verified product limitation:** Watts WDS/LFWDS-SI is an example of a heater leak shutoff, not a ready-made distributed attic solution. Its instructions place the valve near the heater and say supplied sensor/control cables should not be cut or extended; remote installation is not recommended. An ordinary heater-mounted kit downstream of the collector must not be credited with protecting that upstream collector. No WDS product is selected. [Watts installation instructions](https://www.watts.com/dfsmedia/0533dbba17714b1ab581ab07a4cbb521/12096-source/638818147380000000/2915023-pdf.pdf).

A collector leak can release more than the 27 L initially inside the tube while mains pressure continues to feed it. Conversely, closing the mains does not instantly remove stored pressure or guarantee the tank cannot backfeed. Choose a local leak-detection and isolation system rated for the actual detector locations, ambient temperatures and potable hydraulic duty, then verify the complete shutdown state. No generic cloud-operated relay is assigned this protective role here.

For gravity drainage, every intended draining segment needs a real fall and an appropriate air-admission path; a drawn flat serpentine with sags does not become drainable merely because it has a low drain valve. If full drainage is impractical, label it honestly as a wet retained branch and specify return-to-service accordingly. Do not add an unlisted hydronic automatic air vent to drinking-water plumbing. The owner reports no winter freezing; no new freeze climate assumption is imposed.

Uponor publishes expansion of approximately 27.94 mm per 30.48 m per 5.56°C. A free 50 m branch changing from 20 to 55°C would therefore lengthen by about **0.29 m**. That movement must be accommodated rather than restrained at two hard end fittings. The selected tubing's supports, bend radius, UV exposure and temperature/pressure limits still apply. Uponor's FAQ gives 60°C and 80 psi as its maximum domestic-hot-water operating conditions; do not substitute its higher short-list pressure/temperature ratings for that application limit. These are product-family references, not proof that an unspecified roll has those properties. [Uponor FAQ](https://www.uponor.com/en-us/customer-support/faq).

## 7. Proportionate commissioning and acceptance evidence

Frequent use is useful owner evidence. Measure the collector's actual volume throughput and temperature during representative occupancy, instead of diagnosing water quality from length. The cold-reference mixer, if used, changes how much of the total appliance flow renews the collector. Unrelated cold-only draws elsewhere do not renew it.

CDC identifies temperature, water age, disinfectant residual and biofilm/sediment as interacting factors; its design guidance favors eliminating unused branches. It does not supply a universal “safe number of daily turnovers” for this proposed preheater. Apply that guidance to the actual normal-use and absence conditions without inventing a fixed automatic flushing interval. [CDC potable-water guidance](https://www.cdc.gov/control-legionella/php/toolkit/potable-water-systems-module.html).

The most useful acceptance evidence is:

1. Exact Rheem inlet acceptance and a coordinated limiter/bypass specification, with the factory HydroBoost unchanged.
2. Selected potable tube/fittings, service pressure and highest credible pipe-water temperature.
3. Dynamic pressure and branch sharing during small, normal and simultaneous draws; actual control-assembly loss included.
4. Temperature versus draw volume after a sunny pause, during sustained use, and in cool conditions; maximum first-draw inlet recorded.
5. Observed protective states for high temperature, cold-reference loss, sensor/power loss and leak isolation; no isolated heated volume left without its designed pressure accommodation.
6. Manufacturer-required flushing/pressure testing, accessible service and an explicit absence/bypass return procedure.

Unsupported shortcuts remain: a solar label on a generic mixer, a nominal pipe diameter treated as internal diameter, a heater leak valve credited with protecting upstream piping, a software temperature sensor treated as an independently rated safety control, a gravity-drain claim without slope verification, or a COP quotient presented as measured household electricity savings.

The current two-by-50 m layout is a sensible reference for this work. The next design decision should be the verified inlet-control envelope and measured pressure/draw conditions. Only then can the rounded four-by-35 m alternative or automatic bypass be judged as an improvement for this house rather than added complexity. Improved instantaneous heat transfer also speeds cooling when the surroundings are cooler than the water. A larger coefficient or a warmer first sample alone is not proof of greater daily useful heat; the time history must be evaluated.
