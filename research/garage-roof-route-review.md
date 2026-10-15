# Four garage lines across the roof: route conditions

Checked on October 14, 2026. The user's clarified route is accepted: **four separate Ethernet lines from the garage to the outside → across the roof to the vent pipe near the living-room end of the hallway → attic entry → house switch**. There is no garage switch. The pipe is a landmark for the entry location, not a cable conduit. Actual lengths and the roof penetration construction have not yet been surveyed.

## Cable and outdoor section

- All four roof lines must have confirmed suitability for **UV exposure, outdoor wet conditions and the route's operating temperature**. An outdoor conduit or raceway provides mechanical protection but does not replace the cable's wet-location rating. Also verify that the same cable is suitable for the indoor sections, or provide a proper transition to an indoor cable type.
- **The identified CCA reel B073HM5MDY is excluded** from permanent lines and PoE. Use copper conductors; the other outdoor reel mentioned by the user has not been linked to this purchase. CCA's higher resistance impairs PoE delivery and increases heating. [Fluke Networks: Copper Clad Aluminum Cables](https://www.flukenetworks.com/content/application-note-copper-clad-aluminum-cables?document=6002212).
- Evaluate the temperature of the **cable/raceway in sunlight**, not just ambient air or attic temperature. Do not lay cables loose on the roofing: use roof-compatible supports and protection against abrasion, water, wind and crushing. Take the operating temperature, minimum bend radius and pulling tension from the specific product's datasheet; a storage-temperature limit does not replace an operating limit.

Manufacturers specify these properties separately. For example, Belden 2143A specifies copper, UV suitability, indoor/outdoor use, an operating range up to +75°C and separate mechanical limits. This illustrates the properties to verify; it is **not the selected cable, nor a claim that +75°C is sufficient for this roof**. [Belden 2143A](https://www.belden.com/products/cable/ethernet-cable/category-6-cable/2143a).

## Entry near the vent pipe

Provide a **separate protected roof entry beside the pipe**, compatible with the roofing type, properly integrated with the waterproofing, with a sealed cable passage, strain relief and drainage away from the entry. Filling an arbitrary hole with sealant is not a design for a durable waterproof junction. Specialized roof-entry boxes illustrate integrated flashing; the specific product must be selected for the roof and application, not merely for visual similarity. [SolaDeck: roof-entry construction](https://soladeck.com/).

**Do not route cable inside a chimney, vent pipe or operating exhaust duct**, obstruct ventilation or disturb the pipe's existing flashing. First establish the pipe's purpose: a plumbing vent and a hot flue have different conditions. Clearances from hot parts and the penetration construction depend on the actual assembly and manufacturer instructions; no universal distance is assigned here. Cable supports must not transfer force to the pipe or damage the roof. The entry design must separately check whether a fire-rated separation is affected and how its function will be maintained.

## Surges and PoE

The outdoor copper section can carry a surge indoors. Consider **protection for all four lines**, including the attic/house entry and the opposite boundary of the outdoor section, based on the site inspection. Axis describes PoE-compatible SPDs at the building cable entry and, when needed, near remote equipment; effectiveness depends on correct grounding, shielding and the entire connection path. This is engineering guidance, not a universal requirement for a particular number of SPDs in this house. [Axis: Power surges](https://whitepapers.axis.com/en-us/power-surges).

For the selected SPD, verify **Ethernet speed, protection of all eight conductors, PoE standard/mode, permitted voltage and current, losses, and temperature/outdoor rating**. Do not assume that every RJ45 surge protector is compatible: for example, the official AXIS T8061 is limited to 1 Gbps; other products may have different limits. Account for PoE voltage from the netPower supplied by the battery with a 56.1 V upper limit, and the actual powered-device models. An SPD adds connections and must not deprive the device of the required power. [Axis T8061 datasheet](https://www.axis.com/dam/public/29/44/95/datasheet-axis-t8061-ethernet-surge-protector-en-US-281690.pdf).

**SPD and shield bonding/grounding require a site-specific design** that accounts for the building's existing system. Do not treat the vent pipe as an assumed ground or invent a separate grounding electrode without a design. Direct battery power to the switch does not itself provide a surge-discharge path. A shield or SPD without the appropriate connection does not provide the claimed protection; even correct protection does not guarantee survival of every lightning strike.

## What to record on the plan and at acceptance

Show the garage outdoor exit, roof supports, entry point beside the pipe, attic section and switch separately. For each line, include rises/drops, detours, service slack and SPD connections in the length. After installation, check cable parameters, operating PoE power under load and entry watertightness. This file does not automatically change the device topology or materials; no live changes were made.
