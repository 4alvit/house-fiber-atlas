# Two fiber strands: AT&T to the shed and a separate 10G LAN

Checked on October 14, 2026. The user's clarification replaces the initial dual-fiber LR link: the purchased single-fiber 10G modules are to be used for the LAN after their markings are checked. **The user confirmed that AT&T currently enters the gateway directly over fiber.** The design below therefore selects a passive extension of the optical path to the shed. The exact AT&T gateway model, SFP models, Synology model and meaning of the name `h3` remain unconfirmed.

## Recommended topology

**Strand A — passive extension of the AT&T service entry:** existing AT&T optical entry in the house → one single-mode fiber strand to the shed → original compatible AT&T PON module → original gateway in the shed.

**Strand B — 10G Ethernet:** house switch SFP+ → BiDi module A → one single-mode fiber strand → complementary BiDi module B → shed switch SFP+.

**In the shed:** AT&T gateway LAN port → OpenWrt router WAN port; its LAN port → shed switch. Synology and the additional Mist AP connect to the shed LAN switch. The house and shed switches carry the house LAN/VLANs over strand B. NAS-to-house traffic within one VLAN passes through the switches, without the router in the path.

This is the selected architecture for the confirmed direct AT&T fiber entry; installation still requires verifying that the passive extension fits the optical budget. Strand A does not require ordinary Ethernet SFPs. The two strands serve different functions and do not provide redundancy. A break in the shared cable will interrupt both connections.

## AT&T: extending PON, not Ethernet

AT&T documents two BGW320 connections: fiber with green ends to the optical module, and an Ethernet cable from a separate ONT. **The first option is confirmed in this house; the separate-ONT option is not used in the design.** AT&T offers a technician visit when moving beyond the existing cable's reach. [AT&T: BGW320 FAQ](https://www.att.com/support/article/u-verse-high-speed-internet/KM1395833/).

The **Nokia BGW320-505** manual shows GPON/alternate GPON/XGS-PON modules with an **SC/APC** connector, as well as a separate **1GbE ONT WAN port** and **5GbE LAN port**. This is a primary manufacturer document available through an FCC document archive; the data apply specifically to the -505. [Nokia, Product Guide, pp. 20–21](https://fccid.io/2ADZRBGW321/User-Manual/User-Manual-6215013.pdf).

An ordinary 10G Ethernet BiDi module **does not replace the AT&T PON module**, even if its form factor is also called SFP/SFP+. Strand A retains the original PON signal and terminal. For a direct BGW320 optical connection, AT&T separately describes the fiber jack → SFP ONT → gateway chain. [AT&T: Performance Characteristics](https://about.att.com/sites/broadband/performance).

The existing gateway moves to the shed **together with its original optical PON module**; the separate strand A runs to that module. There is no Ethernet switch, media converter or purchased LAN BiDi optic between the house entry and this module. Label strand A “passive AT&T PON extension” and strand B “10G Ethernet BiDi LAN” on the final diagram.

For a personal router downstream of the gateway, use AT&T's supported **IP Passthrough**; this does not physically replace the PON terminal. AT&T describes DHCPS-fixed using the device's WAN-interface MAC address. Show this function on the diagram, but this research did not change the operating network's settings. [AT&T: BGW210/BGW320 IP Passthrough](https://www.att.com/support/article/u-verse-high-speed-internet/KM1322413/), [AT&T: IP Passthrough principle](https://www.att.com/support/smallbusiness/article-modal/smb-internet/KM1188700/).

## Checks for the purchased BiDi modules

Strand B requires **two complementary 10G modules**, not any two single-fiber SFPs. A manufacturer example has one transmitting at 1330 nm and receiving at 1270 nm, with the other doing the reverse. This is an example, not a claim about the purchased modules: 1270/1330, 1310/1490 and other pairs cannot be mixed merely because they are called BiDi. Check SKU, speed, Tx/Rx, single-mode fiber type, connector, distance/optical budget, temperature range and support in each switch. [Cisco: 10GBASE-BX pair](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.html).

**APC and UPC must not be mated directly.** PON commonly terminates in SC/APC; LAN BiDi often uses LC/UPC, but the purchased equipment's markings must be read. A hybrid cable with SC/APC at one end and LC/UPC at the other is possible, provided each end mates with a connector of the same polish type. It is not a PON ↔ Ethernet protocol adapter. For strand A, prefer a minimum number of connections and matched APC terminations in the operator's path. [Fluke Networks: APC and UPC](https://www.flukenetworks.com/blog/cabling-chronicles/101-series-what-apc-connector-and-how-do-i-test-it).

## EdgeRouter 4 and actual speeds

The **Ubiquiti ER-4** has three 10/100/1000 RJ45 ports and one **1Gbps SFP** port. Do not design a 10G SFP+ link into that port. OpenWrt does not change the physical port limits. The official ambient-temperature range is **−10…+50°C**, maximum consumption is 13 W, and at least 20 mm of clearance is required at the ventilation openings. [Ubiquiti: ER-4 Quick Start and specifications](https://dl.ui.com/qsg/ER-4/ER-4_EN.html).

If `h3` is the ER-4 running OpenWrt, retain it for Internet routing and connect 10G **directly between the switches**. Internet and inter-VLAN traffic passing through one ER-4 gigabit port are limited by that port; actual firewall/VPN performance also depends on configuration. Internet faster than 1 Gbps requires another path with suitable ports. AT&T estimates useful throughput over gigabit Ethernet at approximately 940 Mbps. [AT&T: Ethernet port limitations](https://about.att.com/sites/broadband/performance).

10G between switches does not automatically make the Synology a 10-gigabit endpoint: the NAS model, installed network adapter, switch port and storage subsystem must suit the task. If `h3` and the ER-4 are different devices, the diagram must identify separately which routes WAN and VLAN traffic.

## Shed: Mist does not set the temperature limit

For the **BGW320-505**, Nokia specifies **0…+41.7°C** ambient temperature, vertical installation, at least 100 mm clearance above, and no closed unventilated enclosure. The stated maximum consumption is 41.73 W. These figures must not automatically be applied to the BGW320-500 or another gateway. [Nokia Product Guide, pp. 30 and 36](https://fccid.io/2ADZRBGW321/User-Manual/User-Manual-6215013.pdf).

AT&T also explicitly links overtemperature indications to insufficient space around, below and above the gateway. Before a permanent move, therefore, measure summer temperatures at the equipment, check shed ventilation and review the NAS specifications. [AT&T: BGW320 LED status](https://www.att.com/idpassets/images/support/pdf/BGW320-light-status.pdf).

Include the additional shed Mist AP in the overall radio plan. Rotating the enclosure and using “horizontal polarization” do not guarantee suppression of interference from the house APs: enclosure orientation is not an independent radio channel. The actual model/antennas, non-overlapping channels accounting for channel width, and yard-coverage verification are needed. The AP63 has integrated antennas and 4×4 MIMO. [Juniper AP63 Datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

## Minimum information for final diagram release

- AT&T gateway model and photo/markings of its current optical PON module; current service-plan speed. Direct fiber entry is already confirmed.
- SKU and Tx/Rx of both purchased single-fiber 10G optics. The switch models were clarified later: two netPower16P units; see direct-dc-hardware-review.md.
- Connector/polish type at each end of both strands, permitted bend radius and the cable's outdoor temperature rating.
- Whether `h3` is the ER-4's name; Synology model and network adapter; shed Mist model/antennas.
- Peak shed temperature. Acceptance after relocation: PON optical levels and AT&T service; separately, DOM on both BiDi optics and a local bidirectional 10GbE test between suitably equipped wired endpoints.
