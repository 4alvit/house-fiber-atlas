> Update, October 14, 2026: the former duplex LR option below is retained as research history. The current arrangement uses two strands: AT&T PON + 10G BiDi LAN; see the [new review](bidi-att-shed-review.md) and README.

# Equipment, thermal and radio-plan review

Checked against primary sources on October 14, 2026. These are engineering constraints for route planning, not confirmation of a site survey. The two switch models, cameras and hallway devices have not yet been specified.

## Implications for the house switch location

The studio wardrobe behind the small bathroom is a reasonable candidate **if the serviceable network compartment is on the dry side and exchanges air with the room**. It needs a separate door/panel and unobstructed access to ports, entries and power. Do not assume an ordinary closed drywall cavity is a suitable network enclosure: it can easily become a hot compartment inside a cool house. Do not place the compartment directly below plumbing joints or occupy an existing plumbing recess without inspection.

To choose among three locations, first exclude options without access and cooling, then compare cable lengths. If a central location saves only a few meters, the concealed, serviceable studio compartment is preferable to a visible hallway enclosure. Permitted depth, mounting orientation and clearances must come from the **selected** switch's instructions: there is no universal clearance for every switch. Manufacturers explicitly require unobstructed airflow and access to cable connections. This is an example of such requirements, not a specification for our as-yet-unselected device: [Cisco: Preparing for Installation](https://www.cisco.com/c/en/us/td/docs/switches/lan/cisco9350/hardware/preparing-for-installation_9350.html).

Initial compartment arrangement: a lower air intake from the room and an upper outlet back to the room; a quiet fan if needed, and a temperature sensor at the switch air intake. Do not use hot attic air for cooling. The outer enclosure, wardrobe door and clothing must not obstruct this airflow path.

Heat released inside the compartment consists of electronics own power, power-supply losses, optics and other devices located there. **The entire 150 W delivered over PoE does not become heat inside the enclosure**: most of it dissipates in the remote APs. For a measurement-based estimate: `P_enclosure ≈ P_switch_input − ΣP_PoE_outputs + P_other_devices`.

For a preliminary ventilation estimate, `Q ≈ 3 × P_enclosure / ΔT`, where Q is actual airflow in m³/h, P is watts, and ΔT is the temperature rise above the room in °C. Example, **not an equipment measurement**: 50 W and ΔT=10°C require approximately 15 m³/h of actual airflow. The fan's nominal free-air flow must be higher because of grilles and filters. [nVent HOFFMAN: thermal calculation and intake/exhaust placement](https://www.nvent.com/sites/default/files/acquiadam_assets/2021-02/Spec-00488.pdf).

## AP63 units in the attic

The AP63 ambient-air limit is **+65°C without solar loading and +55°C with solar loading**: high, but finite. AP63 dimensions are 285 × 285 × 86 mm, and weight is 3.4 kg without a mount. The AP63E with external antennas has a different weight and a separate antenna-placement requirement. The integrated AP63 antennas are described as omnidirectional; that does not mean equal performance in every direction. [Juniper AP63 Datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

**Do not specify “simply lying face-down on mineral wool” as a standard installation.** The available Juniper guide describes wall/pole mounts, flush mounts and articulating mounts. It does not describe placement directly on insulation or give a universal minimum air clearance. This is a limitation of the documentation found, not a quotation of an explicit manufacturer prohibition. My recommendation is to mount each AP to a structural member with the appropriate bracket, independently of the drywall and insulation; do not cover the enclosure, heatsink or entries with insulation. A downward-facing orientation may be considered a design hypothesis to verify, but must not be presented as a Juniper-confirmed arrangement. The guide also recommends connecting the protective grounding terminal. [Juniper: Mount the AP63](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html).

Retain five cable routes to the room centers, but finalize locations after testing one AP: ceiling construction, foil layers and building services can change the result more than a small displacement on the plan. In summer, measure air temperature directly around the AP and at the hottest location, not just at the attic hatch. Operation above +65°C is not supported by the specification; margin below the limit is preferable to operating exactly at it. The attic is potentially suitable; laying the units in insulation is unsupported.

## PoE, ports and copper cable

AP63 supports 802.3at; the datasheet specifies no PoE-out in that mode and also supports 802.3bt. The primary Ethernet port supports up to 2.5 Gbps. Therefore, 2.5GbE is preferable for new AP ports; 1GbE remains a wired-side bottleneck, although the network will operate. [Juniper AP63 Datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

There is an inconsistency in the current documentation: the PoE table lists AP63 at 25.2 W with “full functionality 802.3bt,” while text on the same page states a 25.5 W maximum and a required 802.3at minimum; a separate deployment guide also states 25.5 W. **Use 25.5 W per AP and a 30 W PSE budget per port for calculation; when buying a new switch, 802.3bt on the five AP ports is desirable.** If existing PoE+ ports are used, verify the negotiated Power Mode, 4×4 operation and required Ethernet speed under load in Mist; do not promise every feature in advance. Do not use Eth1 to power other devices in this design. [Juniper: PoE Requirements](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html), [Juniper: Wireless Network Deployment](https://www.juniper.net/documentation/us/en/software/nce/juniper-ai-driven-wired-wireless-network-deployment-guide/wireless_network_deployment_juniper_aps.html).

Five APs draw up to 127.5 W at the devices themselves; reserve at least 150 W at the switch for those APs alone. Add the specified/negotiated values for the two cameras and powered hallway devices, plus headroom. An initial total PoE-budget target of **250 W** is reasonable for screening options, but is not a final calculation: other device models are unknown, and static 802.3bt allocation may require more budget than actual consumption.

The user's list gives **14 independent house cable runs**: 5 APs, the far bedroom Ethernet outlet, 2 cameras, 3 TVs and 3 hallway devices. A 16-port switch therefore leaves very little headroom; **24 RJ45 ports + at least 2 SFP+ slots** is more practical, including at least five 2.5GbE PoE ports for the APs. If the “Zigbee router” is a conventional radio repeater without Ethernet, its cable will be a spare; if it is an Ethernet coordinator, the cable is needed. The Samsung device also cannot be assumed to be a PoE load without its exact model.

Specify all-copper Cat6A for permanent runs, with a temperature rating covering the attic; a practical reference is 23 AWG with a 75/90°C jacket rating according to the specific cable's datasheet, suitable for the installation environment. Do not use CCA. Check bend radii, supports and connectors separately: thick Cat6A needs space in the compartment.

The usual limits are 90 m for the permanent link and 100 m for the channel including patch cords. Do not automatically apply 100 m in a hot attic: losses increase with temperature, and PoE adds heating. Derate length according to the selected cabling system; short house runs usually have substantial margin, but the calculation should demonstrate it. [Fluke: Cable Testing Mistakes](https://www.flukenetworks.com/blog/cabling-chronicles/top-10-cable-testing-mistakes), [Fluke: Temperature and Cabling](https://www.flukenetworks.com/knowledge-base/applicationstandards-articles-copper/temperature-and-its-affect-cabling).

## Radio plan

At 2.4 GHz, five nearby APs cannot each receive an independent non-overlapping channel in the standard 1/6/11 plan. Initial configuration: **20 MHz; enable 2.4 GHz on three separated APs on 1/6/11 and disable it on two**, then refine IoT coverage. An AP need not remain enabled simply because its cable has been installed. [Mist: choosing 1/6/11](https://www.mist.com/documentation/vble-impact-2-4-ghz-wifi/).

At 5 GHz, start with **20 MHz on the five APs**. For a confirmed US region, an example set of five distinct non-DFS channels is 36, 44, 149, 157 and 161; this is an initial set, not a final room assignment. Check the specific model's capabilities, country code, neighbors and clients in Mist. Five different channel numbers do not by themselves mean no mutual interference: channel widths must also match the plan. Do not automatically configure 80 MHz everywhere. [Cisco: Wireless RF Reference Guide](https://www.cisco.com/c/en/us/td/docs/wireless/controller/9800/technical-reference/wireless-rf-reference-guide.html).

Mist RRM can change channels/power and disable unnecessary 2.4 GHz radios. AP63 supports auto-conversion to dual-5 GHz, but adding five more 5 GHz radios in a small house is unnecessary without measured demand. Juniper recommends 20 MHz for dual-5 GHz; the two radios use separate frequency ranges. DFS can provide additional channels, but radar detection triggers channel changes and affects clients. [Juniper: RRM](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html).

The “Samsung router” and spare hallway AP belong in the same radio plan if their Wi-Fi radios are enabled. It is reasonable to leave the spare AP's radios off until the main system fails. Zigbee channels 25/26 overlap less with Wi-Fi 1/6/11; choose one only after checking support in **all existing Zigbee devices**. A conventional Zigbee router follows its coordinator's network channel; it cannot be assigned a channel independently like a Wi-Fi AP. Separate the Zigbee device from Wi-Fi enclosures rather than packing them tightly together. [Juniper: Zigbee coexistence](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/zigbee-settings.html).

Radio acceptance: check actual work locations and IoT devices with doors closed, bidirectional connectivity, local throughput to a wired server and roaming between APs. A drawing alone cannot prove that all five transmitters are needed, but five installed cable runs preserve configuration flexibility.

## House-to-shed fiber

10 Gbps requires **SFP+ ports and compatible 10GBASE-LR transceivers**. An ordinary gigabit SFP does not provide 10 Gbps. Baseline specification: OS2 single-mode 9/125, two working strands, and LC/UPC duplex terminations; preferably install 4–6 strands to retain spares. LR operates at 1310 nm; choose a pair supported by the specific switches. Do not mix LR with SR or mate APC with UPC. Check the specific module's permitted received optical power and shed temperature; long-range ER/ZR modules are unnecessary here. [Cisco: 10GBASE SFP+ optics](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.html).

Between buildings, an **all-dielectric** cable without metallic armor or strength members is preferable: it creates no metallic connection between buildings. The outdoor section requires a jacket suited to the actual environment: wet conduit, outdoor routing and direct burial impose different requirements. An ordinary indoor patch cord does not become outdoor cable inside conduit. For entry into the building, choose suitable indoor/outdoor cable or provide a transition to an indoor type. [Corning: Indoor/Outdoor Cables](https://www.corning.com/catalog/coc/documents/selection-guides/LAN-1032-AEN.pdf), [Corning: all-dielectric construction](https://www.corning.com/catalog/coc/documents/product-family-specifications/pfss/c/en-US/central-tube-dielectric-armor-indoor-outdoor-cable-ct-3.0_CALA_AEN.pdf).

Size the conduit for the factory assembly's protective pulling head, bends and future replacement, not just cable diameter. Provide a pull cord, service slack at both ends, closed boxes and connector protection. Use the ordered cable's datasheet for exact bend radius and pulling force. Accept the link based on loss/polarity of both strands, DOM readings and a bidirectional 10GbE test; a green light alone is not a throughput test.

## What to confirm before drilling and purchasing

1. Actual studio-compartment dimensions and construction: available depth, studs, pipes, door and ventilation path.
2. House switch model: 24 ports, 10G SFP+, PoE budget, AP ports, dimensions, noise, operating temperature and permitted orientation.
3. Shed switch model and summer temperature; fiber does not carry power to it from the house.
4. AP63/AP63E SKUs, brackets, condition/Mist registration, required PoE mode and attic temperature.
5. Camera/Samsung/Zigbee/spare-AP models and whether each requires PoE.
6. Physical route obstacles. Geometrically shortest lines on the plan are calculated lower-bound estimates until passability is verified.
