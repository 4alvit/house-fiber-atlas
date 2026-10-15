# Purchased cables and modules: suitability for the project

Checked on October 14, 2026. Purchase information was obtained by the primary agent through a read-only review of Amazon order history; it confirms the order and product description, not testing of the delivered item. The technical conclusions below rely on primary manufacturer sources.

## Purchases found

- **Banguptical, B0CWL795YZ**, November 27, 2025: 1000 ft / approximately 305 m, OS2 9/125, two fibers, LC/UPC–SC/UPC, 5 mm outer diameter, helical **steel armor**, PVC jacket. The listing claims outdoor use. [Product](https://www.amazon.com/dp/B0CWL795YZ).
- **CablesDirectOnline, B073HM5MDY**, January 26, 2024: 1000 ft, Cat5e UTP 24 AWG, gray, **CCA — copper-clad aluminum**. It has not been established that this purchase is the outdoor reel mentioned by the user; an outdoor rating is unconfirmed. [Product](https://www.amazon.com/dp/B073HM5MDY).
- **B0DYSC8Y68**, December 18, 2025: a **1.25G** BiDi SFP pair, 1310/1550 nm, 20 km. A 10G pair has not yet been found in the reviewed orders; this does not prove that no other pair exists. [Product](https://www.amazon.com/dp/B0DYSC8Y68).
- **B0967MD36X**, December 18, 2025: SC/UPC male → LC/UPC female; **B0F3CGR9GY**, November 27, 2025: LC/UPC male → SC/UPC female. Both are described as **UPC**, without APC. [First adapter](https://www.amazon.com/dp/B0967MD36X), [second adapter](https://www.amazon.com/dp/B0F3CGR9GY).

## Decision on the two fibers

**OS2 can remain a candidate for two independent optical paths**, subject to confirmation of the cable, connector and installed-link characteristics. Two fibers in one jacket do not have to operate as one dual-fiber Ethernet link:

- **A: passive extension of the existing AT&T PON** to the original optical module and gateway, relocated to the shed. No Ethernet SFP or switch is inserted into this path. AT&T describes direct BGW320 optical connectivity; the owner's exact model and optical interface still need to be checked. [AT&T: BGW320 FAQ](https://www.att.com/support/article/u-verse-high-speed-internet/KM1395833/).
- **B: LAN between the two switches**, over one fiber with a complementary **10G BiDi SFP+** pair. Each end's transmitter must match the other end's receiver in wavelength and all other parameters. For example, Cisco describes a BXD/BXU pair using 1330/1270 nm on one standard single-mode fiber. This illustrates the principle; it is not a requirement to buy Cisco or confirmation of the purchased SKU. [Cisco: 10G SFP+ and BiDi](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.pdf).

Both paths share one physical route and jacket: cable damage can interrupt Internet and LAN simultaneously. This allocation leaves no spare fiber. The OS2 label alone does not establish that the specific terminations are suitable for PON, that the cable withstands outdoor conditions, or that the finished assembly is sound.

## Steel armor between the house and shed

**This cable must not be described as all-dielectric.** Data travel through glass, but the steel armor adds a conductive metal element between buildings. PVC around the armor does not make it dielectric. Corning explicitly addresses the risk of current being carried by metallic fiber-cable components and the options for their building entry: bonding to the appropriate equipotential/grounding system or a designed interruption of the metallic element. [Corning AEN140: Indoor Fiber Optic Bonding & Grounding](https://www.corning.com/catalog/coc/documents/application-engineering-notes/AEN140.pdf).

This does not automatically make the purchase unsuitable. **Use is conditional:** the installer must determine the arrangement for this armor construction, both building entries and the existing electrical infrastructure. This report does not prescribe a separate grounding electrode, connection point, conductor size or a universal “bond at one/both ends” rule. AEN140 is a manufacturer document referencing NEC 2014, not a verification of the current local requirements for this property.

If the aim is to eliminate the metallic connection through the cable assembly itself, the simpler choice is an appropriately rated **all-dielectric** outdoor OS2 cable. Before installing the existing assembly, its documented conditions must also be established: wet locations/conduit/direct burial or aerial installation, UV exposure, temperature, pulling tension, bend radius and permitted indoor sections. The word outdoor and a PVC jacket do not establish all those ratings at once. [UL Solutions: Wire and Cable Application Guide](https://www.ul.com/thecodeauthority/knowledge/wire-cable-guide).

## UPC and APC: connector shape is only half of compatibility

**UPC and APC end faces must not be mated directly.** Their geometries differ; high loss and end-face damage can result. The purchased UPC adapters change the SC/LC form factor but do not create a proper APC mating surface. An SC/UPC male connector must not be inserted into an SC/APC optical socket merely because the housing fits. [Fluke Networks: APC connectors](https://www.flukenetworks.com/blog/cabling-chronicles/101-series-what-apc-connector-and-how-do-i-test-it).

A UPC cable should not automatically be discarded solely because the equipment uses APC. A **hybrid patch cord** can have UPC at one end and APC at the other, provided every actual mating pair uses matching polish. For PON, confirm the specific interfaces, reflections and total loss. Fluke describes hybrid patch cords in the same source; this explains mating compatibility, not AT&T approval of an arbitrary adapter chain. Minimize connections at both ends and check end-face cleanliness.

## A 305 m assembly and route length are different quantities

A planned house-to-shed route of approximately **36.9 m** does not turn a 305 m factory assembly into a 36.9 m assembly. If all the excess remains coiled, **each optical path through it will be approximately 305 m plus patch cords**. Two parallel fibers do not create a 610 m serial path: A and B each have their own length of approximately 305 m. For PON, the operator's existing path is additional; the distance to the local switch does not determine the complete PON budget.

Retaining the full 305 m is technically possible if loss, bend-radius and excess-cable storage conditions are satisfied, but it is a separate installation decision. Calculate loss from the actual glass length, every connector and splice, and the transmitter/receiver characteristics. Measure it after installation; a link coming up does not replace a measurement. [Fluke Networks: Optical Loss Budget](https://www.flukenetworks.com/blog/cabling-chronicles/cable-testing-101-what-s-my-loss-budget).

**Excess cable may be cut only with a planned new termination.** The cut end no longer has its factory SC/LC connector. It requires suitable fusion-spliced pigtails or a compatible professional field-termination method, splice protection, strain relief and repeat measurements. This is not a job for RJ45 crimping pliers. An alternative is a factory assembly of the required length with modest service slack. Corning distinguishes a factory-measured and tested assembly from field termination, whose quality depends on installation. [Corning: preterminated and field-terminated fiber](https://www.corning.com/in-building-networks/cala/en/home/applications/local-area-networks/knowledge-center/traditional-lan-knowledge-center/fiber-optic-cabling-in-strange-and-unusual-places.html).

Keep separate schedule entries for the physical route length, installed assembly length, patch-cord lengths, connection count and measured loss. The 36.9 m figure belongs to the earlier calculated LAN route; it is not a survey of the passive AT&T extension from the actual entry location.

## The identified 1.25G SFPs and CCA cable

**The identified 1.25G pair does not meet the 10GbE requirement.** For comparison, an official TP-Link module rated 1.25 Gbps, 1310/1550 nm and 20 km is explicitly described as **1000BASE-BX** — Gigabit Ethernet. This is a source for the speed class, not an identification of two manufacturers' products as the same item. Installing such a pair in SFP+ ports does not increase its speed; a temporary 1G link is possible only if both ports support 1G. [TP-Link SM321B datasheet](https://static.tp-link.com/upload/product-overview/2025/202509/20250907/SM321B%28UN%294.0_Datasheet.pdf).

The final LAN link requires confirmed **10G SFP+ BiDi** modules compatible with both switches and each other; check the model markings, speeds, Tx/Rx, temperature range and permitted received optical power. A 20 km designation does not replace those checks and does not mean an attenuator should be added without calculation.

**Do not use the confirmed CCA purchase for the project's permanent Ethernet/PoE lines**, including the four garage lines. CCA's higher resistance impairs power delivery and increases heating; all-copper cable with a suitable category and jacket is needed. If the user has another outdoor reel, evaluate it separately from its markings—the current finding does not automatically identify it. [Fluke Networks: Copper Clad Aluminum Cables](https://www.flukenetworks.com/content/application-note-copper-clad-aluminum-cables?document=6002212).
