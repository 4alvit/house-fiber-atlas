# Direct DC power from the shed and MikroTik netPower 16P

Checked on October 14, 2026. In a read-only Home Assistant registry review, the primary agent found a **MikroTik netPower 16P** device, integration `mikrotik_router` v2.3, integration name `Mikrotik1`. The integration version is not a hardware revision or RouterOS version. The official model name corresponds to **CRS318-16P-2S+OUT**; check the actual device label before installation. No HA, switch, battery or charging-equipment configuration was changed.

**The user subsequently confirmed two identical netPower 16P switches in the project, one in the house and one in the shed, both powered directly by battery DC.** The limits below apply separately to each device. The two switches' PoE budgets do not combine into a single budget available to the house ports. The Raspberry Pi 3 energy controller has a separate branch: **an Orion with a user-confirmed 5 V output powers the Pi directly**, without a mandatory intermediate 12 V stage. Its part number, permitted input range up to 56.1 V and down through battery discharge, output current and cable still require documentary verification; see `controller-power-review.md` for details.

## Decision

**Direct DC power from the shed battery remains the baseline selected by the user.** The user confirmed a **56.1 V** charge ceiling, within the netPower 16P's 57 V maximum with **0.9 V** of static margin. Completing the check requires the minimum voltage at the switch under load, startup behavior, long-line protection and cable suitable for the actual route conditions. DC/DC is considered only as a fallback if direct power fails those checks. Regardless of its supply, a netPower 16P alone does not accommodate the 18-copper-line schedule or provide PoE headroom for five AP63 units when calculated at maximum consumption.

## What MikroTik confirms

- **16 × 10/100/1000 Ethernet with PoE-out**, **2 × 10G SFP+**. The two optical slots are not two additional RJ45 ports. There is a two-port shortfall for 18 house copper lines; AP63 uplinks on these RJ45 ports will be **1 Gbps**, not 2.5 Gbps.
- Enclosure **303 × 212 × 78 mm**, passive cooling, IP54, tested ambient temperature **−40…+70°C**. These dimensions exclude space for entries, connectors and cable bends.
- The product page and PDF specify up to **16 W** own power and **316 W** total consumption. This does not mean 300 W of PoE is available from one high-voltage input.

Source: [MikroTik: netPower 16P](https://mikrotik.com/product/netpower_16p).

**The two DC inputs have different ranges:** one is **18–30 V**, the other **48–57 V**. They are not two identical redundant 18–57 V inputs; the 30–48 V range is not specified. Numbering differs between the interface diagram and the Powering section, so use the voltage marking on the enclosure rather than relying only on the number in the text. Standard high-voltage PoE devices require the 48–57 V input; a 24 V supply does not itself produce 48 V PoE. With two supplies, the unit selects the appropriate range for the port. [MikroTik: manual, Expansion slots / Powering / Power output](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P).

The same manual differs from the product page: **21 W own power / 325 W with loads**. Until the revision is clarified, allow **21 W plus additional optical-module heat** in the preliminary thermal estimate; do not treat all remote PoE power as enclosure heat. The baseline direct-DC arrangement has no converter; converter heat losses are added only if that option is adopted. The temperature rating does not permit sealing the device into an unventilated wall. Follow the mounting orientation and preserve access to connections; 78 mm is not sufficient finished-recess depth.

The supplied DC-to-screw-terminal adapter is specified for **AWG14–20**. **AWG12 is outside that range.** A designed and protected transition to a suitable connector/terminal is required; do not simply assume the thicker wire will fit. [MikroTik: manual, Accessories](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P).

## PoE: current and port groups set the limits

The official high-voltage limits are **0.6 A per port**, **1.4 A per group of 8 ports**, and **2.8 A total**. At low voltage they are 1.1 A per port, 2.8 A per group, and 5.6 A total. The high- and low-voltage limits cannot be added to double the budget for the same 48 V APs. Supported standards are **802.3af/at**, with no stated 802.3bt support. [MikroTik: official datasheet](https://cdn.mikrotik.com/web-assets/product_files/netPower16P_201113.pdf).

Calculated upper bounds from high-voltage current, before additional source constraints:

- At **48 V**: 134.4 W total, 67.2 W per group.
- At **53 V**: 148.4 W total, 74.2 W per group.
- At **56.1 V at the switch input**: 157.08 W total, 78.54 W per group; with a long supply cable, the actual voltage under load will be below battery voltage.
- At **57 V**: 159.6 W total, 79.8 W per group.

These are voltage-current products, not guaranteed power at remote devices: Ethernet cables also dissipate power. MikroTik's current summary lists a **160 W** budget for the netPower 16P. For PoE+ Class 4, it distinguishes **30 W at the PSE side** from **25.5 W at the PD side**. [MikroTik: PoE, Power classes / device table](https://manual.mikrotik.com/docs/hardware/poe-out/).

**Five AP63 units at a 30 W allowance require 150 W PSE before cameras and other devices.** A 3+2 allocation would require one group to supply 90 W—above its limit even at 57 V. Five AP63 units at full design load therefore cannot be promised from this switch. Operation may be possible with measured lower consumption, but that is not a worst-case guarantee; actual AP63 power modes, group allocation, currents and simultaneous startup must be checked. Selection of a new house switch must account for **at least 18 copper ports, PoE headroom, required standards and desired 2.5GbE**, not just two SFP+ slots.

## Battery: the 56.1 V upper limit is confirmed

**The actual charge ceiling confirmed by the user is 56.1 V.** For this parameter, direct connection to the 48–57 V input passes: 57 − 56.1 = **0.9 V** of static margin. That margin is not a measurement of voltage overshoot or charging-equipment accuracy; startup and transient conditions still need checking. The lower discharge/cutoff limit is currently unknown.

The **58.4 V** figure is only a counterexample: a hypothetical 16S pack at 3.65 V per cell would exceed 57 V. **This is not the stated operating voltage of the user's battery** and is not grounds to reject direct DC with the confirmed 56.1 V ceiling.

The unresolved check is the lower boundary: discharged battery voltage minus the drop in a long AWG12 feeder may fall below 48 V. Check minimum voltage **at the switch under maximum load**, maximum voltage at full charge and light load, and simultaneous startup of PoE devices. Cable drop must not be relied on as an upper-voltage limiter: it decreases at light load.

**Retain direct connection through properly designed protection, disconnection and supply cable**, provided voltages, startup and all loads pass verification. If a condition fails, DC/DC may become a fallback for matching the ranges; its need and parameters must follow from the identified problem. No converter purchase is proposed here. Regulation alone does not solve port-count or PoE-group-budget limits.

## AWG12: conductor size and outdoor suitability are separate checks

AWG12 specifies conductor size. **If the “ordinary American indoor cable” is NM-B/Romex, it is intended for dry locations.** Southwire explicitly states that NM-B is not permitted in the ground or in underground conduit. Conduit on an outdoor/underground section does not make this cable suitable for wet conditions. Low DC voltage does not change insulation moisture resistance either. A wet section needs a suitable type—for example, THWN-2-marked conductors in appropriate conduit, or cable with the required outdoor/underground rating, selected for the installation method. [Southwire: NM-B specification](https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028), [Southwire: Building Wire Selector](https://www.southwire.com/building-wire-selector/technical-document).

Assess conductor adequacy using the full **supply-and-return** electrical path, temperature, actual current and permitted load voltage: `Rloop = 2 × one_way_length × resistance_per_meter`, `ΔV = I × Rloop`, `Ploss = I² × Rloop`. In the baseline direct arrangement, include switch own power and all PoE loads at minimum battery voltage. Supply-cable length cannot automatically be equated to the calculated 36.9 m fiber route: start and end points may differ. [Victron: Wiring Unlimited, cable resistance and voltage drop](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

## Supply-line protection

Protect the **branch at the energy source**, including the long cable, not just the switch input in the house. Protection near the load leaves the preceding cable unprotected from battery current if the cable is damaged. [Victron: DC cable protection near the battery](https://www.victronenergy.com/media/pg/Blue_Smart_IP67_Charger_230V_manual/en/installation---bsc---psc.html).

Fuse/breaker selection must account simultaneously for operating current, time-current characteristic, **the specific DC-voltage rating**, and **interrupting capacity at the expected battery-bank short-circuit current**. The latter can be decisive with a lithium battery. A BMS alone does not establish protection of a long branch. The disconnect must also be rated for the DC conditions and intended switching under load. [Victron: Wiring Unlimited, §§4.6–4.7](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

**No ampere rating is assigned here:** maximum load current, minimum conductor size across all sections and leads, routing conditions, battery model, existing protection and available fault current are unknown. Do not automatically transfer the familiar 20 A value for household AWG12 wiring to this DC branch. A coordinated protection, connection and disconnection design is required. The copper DC line creates an electrical path between buildings; an optical LAN does not eliminate isolation, bonding and protection questions for this new path.

## Energy and continued operation

The user confirmed **36 kWh of battery capacity** and **up to 16 kWh of solar generation per day**. These units are no longer assumptions. Usable capacity available to the network depends on discharge boundaries and other loads, and remains to be determined. Capacity and daily generation do not establish permissible switch voltage, fault current or guaranteed runtime. For example, a hypothetical house branch drawing a constant 200 W would consume 4.8 kWh/day. **This example excludes the second switch in the shed, its PoE loads, the controller with Orion, the server and other equipment**, and is not measured project consumption.

The full energy balance must separately include both switches, all their PoE loads and line losses, the independent controller branch, and the other backed-up equipment. The preliminary thermal allowance for the electronics of the two switches alone is 21 W each, or 42 W total before optics and loads; this is a design allowance from documentation, not a stated constant consumption.

DC power to the house switch will help PoE devices survive an AC outage while the battery branch remains operational. To retain recording/automation, the relevant shed switch and server must also operate; Internet access additionally requires the AT&T gateway and necessary router. Vue 3 and the meter do not become backed up merely through a network cable: their supplies are considered separately in `garage-hardware-review.md`.
