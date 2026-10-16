# Direct potable-water preheat before the Rheem cold inlet

Current scope, 15 October 2026: **the actual incoming mains water passes through attic PEX and then into the original Rheem cold inlet. No separate storage tank, heat exchanger or circulation pump.** The owner explicitly selected this arrangement. The earlier buffer and indirect-loop studies are historical comparisons, not the construction recommendation.

## Flow path and operating mode

Cold mains → insulated upward pipe → supply manifold → two parallel potable-rated PEX branches → collection manifold → insulated preheated downward pipe → compatible temperature-limiting/connection arrangement → original Rheem cold inlet.

Water pressure drives the flow when hot water is drawn. There is no closed circulation circuit and no pump thermostat. The Rheem tank accepts replacement water as it supplies the household. When nobody draws water, the attic pipes remain full: their water can gain or lose heat, but it does not continuously charge the Rheem.

The geometric reference remains two 50 m active branches of nominal 3/4-inch tubing. The common upward/downward pair follows a proposed living/dining partition near the clock: approximately **19.755 m total**, with **26 m planning stock**. Field cavities and penetrations are unverified. The calculation rounds the common pair to 20 m. Both parallel branches must actually carry flow; do not leave one as an unused warm spur.

Select a tubing/fitting system listed for potable water at the real service temperature and pressure. An oxygen barrier alone does not establish suitability for drinking water. The reference dimensions are 22.225 mm outside and 17.0434 mm inside; nominal size is not a drilling diameter. Keep manufacturer bend/support/UV requirements, thermal movement and the garage separation in the installation detail. [Uponor installation guide](https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA).

For the subsequent transient comparison, including the warm initial volume and possible improvements, see the [improvement decision](preheat-improvement-decision.md). The original steady calculations below remain valid within their stated boundary conditions.

## What the flowing-water calculation shows

The reference assumes a constant 45°C effective attic environment, 20°C incoming water, 100 m active tube, two equal branches and an unmeasured external heat-transfer coefficient of 6 W/(m²·K). Representative 40°C water properties and the earlier conservative internal-film model are reused. This is a steady scenario, not a prediction of the first water leaving a sun-warmed pipe.

- At **4 L/min total**, predicted outlet is **23.20°C**, transferred heat approximately **883 W**, and pipe plus assumed local pressure loss **3.52 kPa / 0.51 psi**.
- At **8 L/min**, outlet is **21.65°C**, heat **913 W**, and loss **12.04 kPa / 1.75 psi**.
- At **12 L/min**, outlet is **21.11°C**, heat **924 W**, and loss **25.00 kPa / 3.63 psi**.

These losses include one 50 m branch at half total flow plus 20 m of common pipe at full flow, with assumed local-loss coefficients of 10 on each path. Parallel branch losses are not added in series. Actual manifolds, supply pressure, water meter, check/backflow devices, inlet-temperature controls and the heater are excluded. The previous model's generic pump/equipment allowance is deliberately not applied to this mains-driven path.

At 8 L/min, 150 L passes in 18.75 minutes. Sustaining the reference steady temperature rise throughout that draw transfers **0.285 kWh of heat**. At marginal heat-pump COP 3, that corresponds to **0.095 kWh of avoided heater electricity**. It is not a net daily or annual forecast: actual draw timing, standby water, controls, flushing and upstream pumping are not quantified. No circulation-pump energy is required. UEF is not the marginal COP of a particular draw.

The model tests 25/50/100/200 m, 35/45/55°C, coefficients 3/6/10 and flows 4/8/12 L/min: **108 scenarios**. Greater length increases thermal area, but also increases potable water volume, pressure loss and water age. Thus 100 m remains a geometric comparison, not a demonstrated optimum for useful heat, pressure loss and actual use.

## Normal-use turnover and standby temperature

The 100 m active collector holds approximately **22.81 L**, and the rounded common pair adds **4.56 L**: **27.38 L of additional potable water**. At 8 L/min, one nominal volume passes in about 3.42 minutes, assuming the branches share flow as intended. That arithmetic is not proof of complete flushing, disinfection or uniform water age.

If all water in the active collector had warmed from 20 to 45°C, its extra sensible energy would be about **0.657 kWh**. This is an ideal initial inventory, not guaranteed useful delivery. The first draw can therefore be warmer than the steady 21.65°C estimate, and its peak cannot be set from the steady calculation. Transport, mixing, pipe-wall heat and actual temperature history need measurement. At night or in cooler weather the same pipes can cool incoming water instead of preheating it.

The owner reports approximately **50 m of existing household piping** and frequent water use, with no expected prolonged stagnation during normal occupancy. This is relevant operating evidence. The study has not established a stagnation problem: pipe length or a 27.38 L inventory alone does not justify that conclusion. Existing pipe diameters, topology and temperatures are unknown, so 50 m cannot be treated as an equal-volume or equal-temperature comparison.

Count water actually passing through the **Rheem inlet branch**, including its factory mixing supply. Unrelated cold-water use, such as a toilet or garden supply, does not renew the proposed collector. For illustration only, 150 L/day through this branch is about **5.48 nominal pipe volumes per day**. That is throughput, not a measured residence-time distribution or a safety threshold; intermittent use and unequal branch flow affect water age. No numerical daily branch use has been supplied.

The material difference from ordinary plumbing is the collector's intended warm temperature. Frequent turnover reduces water age, but it does not by itself establish water quality. Temperature and disinfectant residual also matter. Treat these as proportionate commissioning/operating checks, with an explicit approach for extended absence or a bypassed wet branch, rather than asserting an existing problem or mandating an automatic flushing system solely because the pipe is long. [CDC water monitoring guidance](https://www.cdc.gov/control-legionella/php/guidance/monitor-water-guidance.html), [CDC potable-water factors](https://www.cdc.gov/control-legionella/php/toolkit/potable-water-systems-module.html).

## The specific Rheem interface

The purchased heater is **XE50T10HM00U0**, the 120 V shared-circuit HydroBoost model. Its factory mixer uses the same incoming cold supply as the tank. Some preheated inlet water can therefore reach the mixing outlet without first passing through the hot tank. The tank cannot be assumed to sanitize the entire incoming stream, and hotter incoming water changes the mixer's operating margin. If both the preheated inlet and tank water are hotter than the desired mixed outlet, this mixer cannot cool them to that target.

No accepted solar-preheat diagram or maximum preheated-inlet temperature was established in the exact manual. Confirm the permitted arrangement and inlet range for this model before connection. A compatible temperature limiter or bypass may be required; its product, setpoint and failure behavior are not selected here. Keep the factory mixer intact. The drain, T&P connection/discharge and condensate plumbing are not collector returns. [Rheem AP22654 Rev01, pages 4, 10–11 and 34](https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf).

## Bypass, protection and installation sequence

Provide a service route that can restore direct cold supply to the heater. A bypassed attic branch must not become an indefinitely stagnant warm dead leg; its isolation, draining or return-to-service procedure needs to be part of the potable-water design. Likewise, two closed valves must not trap heated water without the required expansion/pressure accommodation. A small expansion vessel, if required by the final hydraulic design, is a pressure-safety component and not a heat-storage buffer.

1. Verify the allowable Rheem inlet arrangement and actual supply pressure. Use actual inlet-branch consumption and temperature, including normal frequent use and longer absences, to choose the final collector length and operating procedure.
2. Inspect the proposed partition path from both ends. Identify framing, blocking and services; preserve rated separations. Use the selected pipe/insulation/sleeve detail to determine openings.
3. Mount accessible potable-rated manifolds and continuous branches, with smooth bends and support for expansion. Keep the active collector exposed to attic heat and insulate the common pipes. Coordinate with APs, wiring, ducts and service access.
4. Install the designed service bypass, pressure/temperature observation points, temperature control and expansion/relief provisions. Actual products and the valve arrangement require a coordinated specification; the schematic is not a complete valve schedule.
5. Pressure-test, clean and commission the potable system by the selected manufacturers' procedures and applicable requirements before connecting it for use. Verify both branches flow; document isolation, absence and return-to-service procedures.
6. Measure incoming and outgoing temperature versus draw volume, pressure drop, attic temperature and heater energy. Include the first draw after sun exposure, short draws and cooler periods. Compare equal hot-water service with and without preheat; do not use the warmest initial sample as the sustained result.

For the heat-pump energy comparison, preserve approved Rheem settings and normal hot-water service. The 108-case dataset quantifies the steady component only. It neither establishes a stagnation problem nor releases the loop for installation: inlet compatibility, temperature/pressure protection and actual operating conditions still need verification.

## Reproduction

Run `scripts/analyze_direct_preheat.py` with the [required private context, approved digest and new output directory](../docs/THERMAL_INPUTS.md). It writes `direct-potable-preheat.json` and `direct-potable-preheat.csv` there. The interactive thermal study still uses the tracked historical dataset; previous storage calculations are excluded from its primary decision.
