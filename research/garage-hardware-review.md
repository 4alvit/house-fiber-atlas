# Garage: four direct lines, equipment readiness and operation during power outages

Primary sources checked on October 14, 2026. Project addition: a water-level sensor, Victron meter, Emporia Vue 3 with ESPHome, and a camera connect through four independent lines to the house switch; there is no garage switch. The exact sensor, Victron and camera models are unconfirmed. A CCA reel was found in the purchase history, but whether it is the outdoor reel mentioned by the user has not been established. No device or electrical-wiring changes were made.

## Cable decision

**Do not use the identified CCA reel for permanent lines or PoE.** In a read-only review of Amazon history, the primary agent confirmed a purchase on January 26, 2024: CablesDirectOnline **B073HM5MDY**, 1000 ft, Cat5e UTP 24 AWG, gray, **CCA — copper-clad aluminum**. This is not copper-clad brass. An outdoor rating is unconfirmed; it also remains unclear whether this is the reel the user described as outdoor cable. [Identified product](https://www.amazon.com/dp/B073HM5MDY), [full purchase review](purchased-cabling-review.md).

If another outdoor reel is available, check it separately using the jacket markings and datasheet. Aluminum shield foil does not mean the eight conductors are aluminum.

If the datasheet confirms **CCA, CCS or another non-copper core**, exclude that reel from the four garage lines and the project's other permanent Ethernet/PoE routes. Select all-copper conductors with the appropriate category, environmental, temperature and jacket fire ratings. The labels “outdoor,” “Cat6” and “solid” do not individually confirm copper composition: CCA can also be solid.

Fluke describes CCA's higher resistance, additional heating, greater PoE voltage drop and resistance-unbalance problems. The example of approximately 55% higher resistance compares aluminum with copper of the same diameter, not an arbitrary unknown alloy. A working link indicator or a single speed test does not establish suitability for a camera running around the clock or for powering a remote sensor. [Fluke Networks: Copper Clad Aluminum Cables](https://www.flukenetworks.com/content/application-note-copper-clad-aluminum-cables?document=6002212).

Check the complete cable's markings and permitted applications, not just a UL logo in a store listing. Outdoor/wet sections require the corresponding documented rating; an outdoor rating alone does not establish suitability for every indoor section. This is material selection for the project, not a determination of an unknown reel's legal status. [UL Solutions: Wire and Cable Application Guide](https://www.ul.com/thecodeauthority/knowledge/wire-cable-guide).

## Ethernet readiness of the four devices

**Water-level sensor.** This is currently a reserved line for a future Ethernet controller, not a confirmed connection to the existing sensor. The model, signal type and power supply must be identified: GPIO, analog output, UART, RS485 and Ethernet are not interchangeable. To survive a garage power outage, a compatible PoE controller or purpose-built PoE splitter providing the required voltage, supplied by the backed-up house switch, is a reasonable implementation. Select the specific supply and connection only from the sensor/controller documentation; do not apply passive voltage to arbitrary wire pairs.

**Victron.** The brand name is insufficient. The official catalog distinguishes the VM-3P75CT with Ethernet/VE.Can, EM24 Ethernet, and ET112/ET340/EM540 with RS485. The latter cannot simply be fitted with an RJ45 plug and connected to an Ethernet switch: they require an appropriate interface/gateway compatible with the GX/software in use. [Victron: Energy Meter Selection Guide](https://www.victronenergy.com/upload/documents/Datasheet-Energy-Meters-Selection-Guide-EN.pdf).

The VM-3P75CT does have a dedicated Ethernet port for the local network. **VE.Can also uses RJ45 but is not Ethernet**; label the function at the patch panel and instrument. The Ethernet connection lets the GX communicate over the LAN. [Victron: VM-3P75CT Introduction](https://www.victronenergy.com/media/pg/Energy_Meter_VM-3P75CT_Manual/en/introduction.html).

**Emporia Vue 3.** The third generation **has native RJ45 Ethernet**: the manufacturer's instructions explicitly call for Cat5e or better from the networking equipment. A separate Ethernet hardware adapter should therefore not be assumed necessary for Vue 3. [Emporia: Vue Gen 3 Installation Guide, step 4(a)](https://www.emporiaenergy.com/wp-content/uploads/2024/03/Emporia-Vue-Gen-3-Installation-Guide-v1.20.pdf).

The emporia-vue-local firmware authors' project includes a Vue 3 configuration using the built-in **RTL8201** PHY. ESPHome being installed does not by itself confirm that Ethernet is enabled in the installed build: check the specific YAML, version and currently operating network interface. The configuration on the project website is an example to adapt; do not copy old parameters without checking the current ESPHome schema. No reflashing or work inside the electrical panel was performed for this report. [emporia-vue-local: Configuration, Vue Gen 3](https://emporia-vue-local.github.io/docs/tutorial/configuration/), [ESPHome: Ethernet Component](https://esphome.io/components/ethernet/).

**Camera.** Reserve an independent line. Confirm Ethernet, PoE standard and power from the model, including IR illumination/heating if present. If the camera receives PoE from a house switch on UPS, loss of power only to the garage should not itself turn the camera off. This depends on the actual model and the complete recording chain.

## What actually preserves operation during a fault

Direct lines remove the shared garage switch and its power supply from the chain. **They do not automatically back up the devices' power.**

- The house switch and the required PoE budget must remain available on UPS/backup power.
- The water-level sensor with its Ethernet controller and the camera must receive power that also survives the specified outage.
- **Vue 3 is powered through its wiring harness inside the electrical panel**, not simply through Ethernet. If its supply voltage disappears, it shuts down even if the network port is on UPS. A Victron battery in the house does not prove that the particular circuit powering Vue is backed up. [Emporia: Vue power source](https://help.emporiaenergy.com/en/articles/14809139-will-a-vue-work-for-my-home).
- The **VM-3P75CT** specifies its own supply from **L1–N**. If that voltage disappears, a UPS for the network switch does not replace the meter's supply. Check this dependency separately for another Victron model. [Victron: VM-3P75CT Technical Data](https://www.victronenergy.com/media/pg/Energy_Meter_VM-3P75CT_Manual/en/technical-data.html).
- If Home Assistant, the database or NVR runs on the Synology in the shed, **the shed switch and that server** also need backup power; the optical path between switches must remain operational. If data collection runs in the house on the same VLAN, the shed may not be involved in the local path—the actual service location determines this.
- h3/ER-4 is needed where traffic crosses VLANs or requires one of its network services. The AT&T gateway and provider access are needed for external notifications/remote access; local communication within one VLAN does not require a working Internet connection.

Do not promise that “Vue and the meter will continue measuring through any outage” until their supplies and the measured side of the circuit are established. This network project does not propose changing the instruments' mains connections or voltage-reference wiring. The monitoring interface should distinguish an unavailable device from confirmed zero consumption; a stale last value is not a new measurement.

## Schedule changes and acceptance

Four new home runs increase the house line count from **14 to 18**; a 24-port RJ45 switch would leave six spare ports. The actual netPower16P was identified in HA later: 16 RJ45 ports and a shortfall of two ports; see direct-dc-hardware-review.md. Add four complete routes to the garage endpoints to the earlier cable total. They may share a bundle/route, but each remains a separate cable, without a passive Ethernet splitter. Recalculate the PoE budget for the camera and water-level controller actually selected; do not classify Vue and Victron as PoE devices merely because they have RJ45 connectors.

Before approving the lines, establish the exact models of the four devices and cable reel, garage termination locations, maximum length including vertical drops, and actual backup-power arrangement. Acceptance consists of cable measurements, Ethernet link and local data checks, followed by a controlled interruption of only the network/household supply that the design is meant to survive, using normal safe procedures. Verify fresh readings, video recording, notifications and recovery—without work on exposed live parts.
