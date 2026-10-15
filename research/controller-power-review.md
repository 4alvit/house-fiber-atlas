# Energy-system controller power: Raspberry Pi 3 and Orion

Checked on October 14, 2026. The user stated that the energy-system controller is a **Raspberry Pi 3**, referred to as “Cerbo” in the conversation, and separately clarified that the **Victron Orion is a model with a 5 V output**. The 5 V output is accepted as a user-confirmed fact; the exact part number and datasheet input range remain unconfirmed. The main arrangement for this branch is **a 5 V Orion powering the Pi directly**, without a mandatory intermediate 12 V stage. The baseline supply for both netPower 16P switches remains **direct DC from the battery**, with a confirmed upper limit of 56.1 V.

## Raspberry Pi 3 requirements

The official reference for Raspberry Pi 3 is a good-quality **5.1 V, 2.5 A supply through the micro-USB power input**. The owner's description of the Orion output as 5 V is not grounds to reject it: verify the actual voltage at the Pi, accounting for supply tolerance, cable and load. A thin or long USB cable can cause undervoltage even when the converter output voltage is normal. Peripherals, including USB interfaces, are part of the power budget. **2.5 A is the recommended supply capability, not a claim about this controller's continuous current draw.** [Raspberry Pi: hardware, Power supply](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply), [official micro-USB power supply](https://datasheets.raspberrypi.com/power-supply/micro-usb-power-supply-product-brief.pdf).

Use the designated **POWER IN / PWR IN** connector in the design, not a normal USB data port. Powering through GPIO is not proposed here: the owner's actual connection has not yet been established. Do not apply 12 V or battery voltage directly to the Pi. [Raspberry Pi: Connecting to power](https://www.raspberrypi.com/documentation/computers/getting-started.html#power-supply).

## What is known about the Orion

**The user confirmed the Orion's 5 V output.** The exact part number could not be identified in the official catalog reviewed earlier. This is a limitation of documentary verification, not a contradiction of the owner's statement. Neither the input range nor the permitted output current can be inferred from the Orion name and the 5 V value alone. [Victron: DC/DC catalog](https://www.victronenergy.com/dc-dc-converters).

Check the installed model's datasheet to establish whether **56.1 V at the input** is permitted, whether its range also covers the minimum operating battery voltage after wire losses, and whether the output current is sufficient for the Pi and its peripherals. Specifications of other Orion-Tr models do not transfer to this unit. The previously cited 48/12 example does not identify the owner's equipment and **is not part of the main arrangement**.

The main functional arrangement is **battery → separate protected branch → Orion with 5 V output [user-confirmed; part number unknown] → suitable micro-USB cable → Raspberry Pi 3**. No additional 12→5 V converter is assumed. The choice of circuit is confirmed, but documentary verification of its input range, current and connections is incomplete; this record is not a finished installation specification.

## Why the controller branch should remain independent

The Pi's power should not depend on PoE from the house or shed switch. A separate battery branch allows network maintenance or restart without simultaneously shutting down the energy controller. This is an availability recommendation consistent with the stated separate Orion; it does not imply a separate battery or automatic galvanic isolation of the entire system.

A running Pi does not guarantee that all data remain available during a LAN failure: local interfaces may continue operating, while MQTT/Ethernet-dependent sensors and remote services become unavailable. Whether specific control functions can operate without the switch depends on the actual connections and software. Battery-load calculations must include the input power of the **entire controller branch**, including converter losses and idle consumption, not just the board's 5 V consumption.

Coordinate branch protection and connections with the actual currents, cables and DC voltage. A fuse rating cannot be determined from the description “Pi 3 / Orion” alone. [Victron: Wiring Unlimited, DC wiring](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

## Evidence from the local repository

A read-only check of local materials found **Venus OS v3.75** and **armv7l** architecture in `dbus-virtual-battery/docs/evidence/runtime-hardening-2026-10-12.json`; the architecture alone does not distinguish a Raspberry Pi 3 from another ARM device. `mcp-venus-os/README.md` calls the remote Venus/GX node Cerbo, but does not establish the board model or its power supply. `dbus-tasmota-pv/README.md` includes Raspberry Pi running Venus OS among supported platforms; that is a compatibility list, not an inventory of installed equipment.

Therefore, **Raspberry Pi 3 and the Orion's 5 V output are user confirmations** for this project, not independent conclusions drawn from the configuration. The exact Orion part number and input range were not identified in the reviewed files. No connections to devices, D-Bus, MQTT or SSH were made for this check.

## Unresolved parameters

The Orion part number, input range, output current/tolerance, exact Pi power connection and USB peripheral inventory remain unconfirmed by documentation. Verification must cover the entire battery range up to 56.1 V, startup with peripherals, voltage at the Pi under load, and continued controller operation when each switch restarts. The 5 V output does not need reconfirmation. The branch remains **incompletely specified in its electrical limits**, without assigning new SKUs or changing the operating installation.
