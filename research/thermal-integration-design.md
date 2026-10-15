# Integrated decision: attic heat, water heating and four-room ventilation

Revision 15 October 2026. This extends the network atlas; the V2/V3 locations, fiber chain, 24 Ethernet runs and independent AWG10 feeders are unchanged. All new mechanical routes are preliminary and unmeasured.

## The decision

1. **Install and measure the purchased Rheem first, using its approved original configuration.** The purchase is XE50T10HM00U0, 50-gallon 120 V plug-in, shared-circuit HydroBoost. Use supported scheduling to favor solar production while preserving hot-water service and the manufacturer's operating requirements. Do not repeatedly interrupt compressor power with a generic smart plug.
2. **For attic heat recovery, evaluate two sealed process-air ducts to that heater before installing a hydronic collector.** Its exact linked manual allows inlet/outlet ducting and illustrates attic terminations. A paired attic supply/return avoids intentional net exhaust from the attic, but still requires suitable inlet and housing temperatures, low resistance, proper condensate disposal and sealed garage penetrations. This is heat harvesting, not outdoor-air ventilation of the attic.
3. **Keep the proposed PEX system as a conditional alternative.** It needs a separate nonpotable buffer, a listed potable isolation heat exchanger, protection and independent controls. A long potable loop through the attic is not the selected design. The relatively small modeled electrical saving does not yet justify the extra apparatus.
4. **For the four-room ventilator, start with eight terminals: one supply and one extract per room.** This is the more direct solution for closed-bedroom/studio doors and acoustic privacy. The five-terminal alternative saves approximately 19.18 m of modeled branches, but needs real, quiet transfer paths; their ducts/openings are not included in that saving. Unit capability and mounting remain unverified.
5. **Treat attic ventilation separately.** Air-seal the ceiling boundary, inspect low/high passive vent paths and maintain baffles before selecting any powered attic exhaust. Do not use room ventilation or the water heater as an uncontrolled replacement for an attic pressure/ventilation design.

The [interactive study](../thermal-study.html) contains the scenario selectors and five mechanical figures. The [network atlas](../atlas.html#radio) contains the selected Mist mapping.

## What the purchase evidence establishes

The Rheem purchase was ordered December 2, 2024 and delivered December 13. Private mail product ID 317100789 matches the public retailer listing for **XE50T10HM00U0**. The physical plate and supplied manual still need to be matched. [Identification and sources](water-heater-identification.md).

The AliExpress order of September 16, 2024 contains **“Household Whole House Purific...”**, variant **“1000, Ordinary type.”** The related shopping-reminder title describes a whole-house two-way air system. These facts identify the purchase, but do not establish a manufacturer model, recovery efficiency, voltage, flow, external pressure, dimensions or temperature rating. The owner reports two speeds, filters and a powerful, bulky unit, but cannot currently provide its nameplate or public listing. **Do not interpret “1000” as a verified flow rate.** The browser's site-safety policy blocked the orders page; no workaround was used. [Redacted evidence](../source/room-ventilator.json).

The water heater is planned in the garage under the living room, in front of the upstairs clock. The clock is photo-estimated at X5.83/Z15.53 m in the original model. For drawing only, the heater anchor is X5.83/Z16.10, with an assumed 0.57 m forward offset and garage floor Y−2.86. The owner reports no winter freezing; the drawings do not infer a measured minimum temperature from that statement.

## Thermal sizing and its practical meaning

The reference collector is **100 m of nominal ¾-inch oxygen-barrier PEX in two parallel 50 m branches**, with **2 L/min total**, about 1 L/min per branch. It has about 6.98 m² of exterior tube area and contains about 22.81 L in the active pipe. Including 20 m of common pipe gives about 27.38 L. With the 200 L buffer, the model shares roughly 227 L of the same nonpotable fluid.

At assumed effective air/radiation heat transfer of 6 W/(m²·K), 45°C surroundings and 20°C return, initial collection is about **827 W**. At a 35°C return it is **331 W**. These are not measured collector ratings. A constant hot-air reservoir is optimistic unless the roof keeps supplying the extracted heat; attic air alone has little thermal storage.

In the defined six-hour charge, two-hour hold and 150 L draw example, **3.517 kWh is collected**, but only **1.132 kWh reaches that draw**. Another **1.752 kWh remains in the buffer**. At marginal heat-pump COP 3, avoided electricity minus a 20 W pump and 2 W controls is only **0.209 kWh**. This is one water-use scenario, not a daily forecast or annual return. The report varies transfer coefficient, tube length, flow, storage and heat-exchanger performance. [Equations, assumptions, limits and primary sources](attic-hydronic-review.md).

The drawing provides two 50 m angular route templates. Sweep radii, obstacle avoidance and actual supports will alter them. Planning material is **57 m per branch**, plus **26 m for the common supply/return pair**, about **140 m of stock**. Active geometry is 100 m plus approximately 19.67 m common pipe. Spare/cut allowances are not counted as active collection; installed extra tails must be added to volume and loss calculations. No field-cut authorization is implied by these numbers.

## Conditional hydronic connection and control

The selected *study topology* is a downstairs, pressure-rated **nonpotable buffer with an immersed listed double-wall potable coil**. The collector pump circulates the buffer fluid through the attic and back. Potable water passes once through the coil on demand and then to the original Rheem cold inlet. A service bypass allows the original cold-water path to be restored. The figure repeats the same immersed coil in a functional flow view; it does not add a second exchanger.

**No matching buffer/coil product has been selected.** The assumed 600 W/K coil conductance is a calculation input. An external plate exchanger and second pump, or a separate glycol coil, would be a different system and needs revised modeling. With the owner's no-freeze report, water is the reference fluid; establish the local design minimum and an outage-safe strategy before accepting any exposed water circuit. Do not rely on powered circulation as the only freeze protection. Any necessary glycol changes heat transfer, viscosity, expansion and fluid compatibility.

HydroBoost uses the heater's incoming cold water for its outlet mixer. Preheating that inlet also changes the mixer supply. The manufacturer-linked manual gives no accepted solar-preheat arrangement or permissible preheated-inlet maximum. **Obtain a compatible arrangement and limits before connecting the coil.** Keep the factory mixing assembly intact. The T&P connection, its discharge and the condensate drain remain separate; neither is a collector connection.

The final piping package needs a correctly sized expansion vessel connected without accidental isolation, suitable relief and safe discharge, pressure/temperature indication, fill/purge and service valves, a flow indication/proof device, compatible check/balancing valves and leak detection. The relief setting, vessel size, fill pressure and pump are not specified until actual ratings and static elevation are known. Approximately 0.094 m of calculated pipe/local head plus a hypothetical 1 m equipment allowance is not a certified pump duty.

Use a dedicated local differential controller with a collector temperature sensor and lower-buffer sensor. A trial 8 K start / 4 K stop differential is a commissioning starting point, not a proven optimum. Confirm flow after starting; a no-flow timeout, invalid sensor, leak or high-temperature condition stops and latches the pump for inspection. Set maximum temperatures below the lowest applicable component and accepted potable-inlet limits. Minimum run-time logic must never override a protective stop. Solar-surplus permission and HA logging are supervisory; internet or HA availability is not required for protection.

The pump's supply must match its selected nameplate. A 12/24 V pump needs a suitable converter from the **51.8–56.1 V** battery range and branch protection; a mains pump uses a rated AC source. **The Rheem is a 120 V AC appliance, not a direct-battery DC load.** The AliExpress unit's voltage and frequency remain unknown. None of these loads is silently added to the existing netPower or Orion 5 V wiring. Account for their measured continuous and startup demand in the shed/inverter energy budget.

## Air ducts and ceiling work

The two-room-layout comparison contains about **51.02 m** of modeled branches for eight terminals and **31.83 m** for four supplies plus one central extract. These exclude outdoor ducts, manifolds/unit tails, actual fittings, insulation space and alternative-layout transfer ducts. Their service-zone reference is near the studio/corridor end; it is not evidence that the large unit fits or tolerates attic heat.

At an illustrative 40 m³/h to each room, total fresh supply and extract are each **160 m³/h (94.2 CFM)**. A synthetic 125 mm branch / 160 mm common-duct path loses approximately 51.7 Pa before any additional filter allowance. The actual unit must deliver its duty at that pressure, and both speeds need verification. A free-air flow label is insufficient. A much larger real flow would require a new duct and acoustic design, not simply the same 125/160 mm example. [Full airflow and pressure study](room-ventilation-design.md).

The owner identifies lath-and-plaster ceilings in all these rooms; corridor and kitchen ceilings differ. Prefer supported, layered cutting: inspect from above, stabilize the retained ceiling, mark the real boot template, score/cut mineral plaster with a compatible blade, then cut wood lath separately. A few registration/starter holes can help; a dense perforated ring is not the preferred method. Fasten the boot to structural backing rather than the brittle ceiling. Keep the duct seal, ceiling air-barrier seal and insulation vapor-jacket seal distinct. [Detailed sequence, tools, material assessment and primary sources](lath-plaster-duct-installation.md).

## Procurement worksheet and release conditions

- **Room ventilation:** existing unit; four supply and four extract boots/diffusers; supply/extract distribution fittings, accessible balancing dampers and acoustic treatment; two outdoor terminals; sealed insulated ducts and independent supports; the model's required electrical supply, drain and controls. Quantities/types of fittings and actual diameters follow the surveyed route and fan duty. Cutout sizes follow the chosen boot, not nominal duct diameter.
- **Rheem process air:** manufacturer-compatible inlet/outlet adapters, two insulated low-resistance ducts and permitted terminal fittings; temperature measurement, verified safe operating logic and accessible condensate service. The illustrative 8-inch/12 m comparison does not release a purchase length or diameter for the room system.
- **Optional water collector:** approximately 140 m planning stock as above; two-branch manifolds, one rated pump, the hypothetical 200 L pressure-rated buffer/immersed potable coil assembly, expansion/relief/fill/purge/balancing and isolation components; local controller, sensors, flow proof and leak detection. Equipment sizes and product compatibility are unresolved.
- **Before ceiling openings:** identify the AliExpress model/manual; establish material/hidden-service conditions; approve support and rated-penetration details; choose boots and measure unobstructed openings; settle the air duty and unit location.
- **Before potable integration:** obtain the acceptable HydroBoost preheat arrangement; select the listed buffer/coil, verify all temperatures/pressures and floor support, calculate expansion and protection, and update actual route/volume/head.

This is a concrete decision and design package with identified release conditions, not a claim that the missing equipment ratings or site measurements have been verified.
