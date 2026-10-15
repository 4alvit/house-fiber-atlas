# Integrated decision: direct potable preheat and ventilation

Current scope, 15 October 2026. The network layout remains unchanged. The owner explicitly selects **cold mains water through attic PEX directly into the original Rheem cold inlet**, without a separate storage buffer, heat exchanger or circulation pump. Large HPWH air ducts through the second floor are outside the primary scope.

## Current water design

The incoming water is preheated as it passes through the attic during household use. Mains pressure supplies the flow. Two 50 m parallel branches and a 19.755 m common pipe pair are the geometric reference, not a proven potable-water optimum. The riser follows a proposed living/dining partition near the clock, with its cavity and penetrations still unverified.

At 45°C effective attic temperature, 20°C inlet and 8 L/min, the steady model gives about 21.65°C outlet and 1.75 psi of pipe/local loss. For a 150 L steady draw, the heat is 0.285 kWh and avoided heater electricity at COP 3 is 0.095 kWh. Warm first-draw water, nighttime cooling and actual heater behavior are not represented by that steady point. The owner reports roughly 50 m of existing piping and frequent use. The 27.38 L added inventory does not establish a stagnation problem: use actual Rheem-branch turnover and temperature for the normal-service assessment, and address extended absence/bypass separately.

The exact Rheem is XE50T10HM00U0, with HydroBoost drawing its mixing water from the same cold inlet. Accepted inlet temperature and the operating/protection details remain to be established; no direct recirculation through tank drains or safety fittings is proposed. A pressure expansion device, if required, is not a heat-storage buffer.

See the [current direct-preheat report](direct-inlet-preheat.md) for the equations, 108-case comparison, bypass constraints and complete work sequence. [Owner constraints](../source/thermal-design-constraints.json) govern the project. Earlier buffer and indirect-loop reports are retained only as historical calculations.

## Independent ventilation decisions

Use eight room terminals as the starting layout: one supply and one extract for each of the four rooms. The five-terminal alternative needs verified transfer paths with doors closed. The large AliExpress unit remains unidentified beyond its order variant “1000, Ordinary type”; its size does not establish flow, duct diameter or an acceptable attic ambient temperature.

Improve and verify passive attic ventilation separately. The paired attic-to-Rheem air path is a technical comparison only; the Rheem needs an approved local air arrangement. Keep the room ventilation system independent of attic and garage air.

## Air ducts and ceiling work

The two-room-layout comparison contains about **51.02 m** of modeled branches for eight terminals and **31.83 m** for four supplies plus one central extract. These exclude outdoor ducts, manifolds/unit tails, actual fittings, insulation space and alternative-layout transfer ducts. Their service-zone reference is near the studio/corridor end; it is not evidence that the large unit fits or tolerates attic heat.

At an illustrative 40 m³/h to each room, total fresh supply and extract are each **160 m³/h (94.2 CFM)**. A synthetic 125 mm branch / 160 mm common-duct path loses approximately 51.7 Pa before any additional filter allowance. The actual unit must deliver its duty at that pressure, and both speeds need verification. A free-air flow label is insufficient. A much larger real flow would require a new duct and acoustic design, not simply the same 125/160 mm example. [Full airflow and pressure study](room-ventilation-design.md).

The owner identifies lath-and-plaster ceilings in all these rooms; corridor and kitchen ceilings differ. Prefer supported, layered cutting: inspect from above, stabilize the retained ceiling, mark the real boot template, score/cut mineral plaster with a compatible blade, then cut wood lath separately. A few registration/starter holes can help; a dense perforated ring is not the preferred method. Fasten the boot to structural backing rather than the brittle ceiling. Keep the duct seal, ceiling air-barrier seal and insulation vapor-jacket seal distinct. [Detailed sequence, tools, material assessment and primary sources](lath-plaster-duct-installation.md).

## Procurement worksheet and release conditions

- **Room ventilation:** existing unit; four supply and four extract boots/diffusers; supply/extract distribution fittings, accessible balancing dampers and acoustic treatment; two outdoor terminals; sealed insulated ducts and independent supports; the model's required electrical supply, drain and controls. Quantities/types of fittings and actual diameters follow the surveyed route and fan duty. Cutout sizes follow the chosen boot, not nominal duct diameter.
- **Rheem process air:** retain a suitable approved local garage air arrangement and accessible condensate service. Do not procure attic air ducts for the primary design. The illustrative 8-inch/12 m comparison is not a construction instruction or a room-ventilation specification.
- **Primary potable preheater:** two potable-rated branches, common risers, accessible manifolds and the designed service bypass, inlet-temperature control, observation points and pressure/expansion provisions. No additional storage tank, heat exchanger or circulation pump. Choose collector length against actual branch demand, temperature, useful heat and pressure loss.
- **Before ceiling openings:** identify the AliExpress model/manual; establish material/hidden-service conditions; approve support and rated-penetration details; choose boots and measure unobstructed openings; settle the air duty and unit location.
- **Before potable integration:** establish the accepted HydroBoost inlet arrangement, assess temperature and branch turnover under frequent use, and define bypass/absence procedures; select potable-rated components, verify temperatures/pressures and expansion/protection, then update actual route volume and pressure loss.

This is a concrete decision and design package with identified release conditions, not a claim that the missing equipment ratings or site measurements have been verified.
