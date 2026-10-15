# Independent review of networking, fiber and installation

Reviewed October 14, 2026. The baseline is the current V2/V3 pair, 24 runs, nine new/planned Ethernet/PoE cameras, two netPower16P switches in the house and one in the shed. Old Tapo Wi-Fi camera power figures do not apply to the new cameras. Hardware information was checked against manufacturer documentation; the live network was not changed. Machine-readable findings, input hashes, exact IDs and links are in `data/deep-network-review.json`.

## Decision: connect the shed to V3 first

Recommended order: **shed → V3 in the studio → V2 in the second bedroom**. There is still one LAN fiber cable from the shed and a separate cable between the house switches. This does not require moving copper runs or DC feeders.

Under the existing geometry, entry through V3 needs **39 m of shed–house fiber cut length instead of 34 m**; the internal link remains **15 m**. The added length is 5 m; the sum of the two separate cables is 54 m instead of 49 m. External-link geometric lengths are 28.550 m versus 24.039 m; calculated lengths with allowance are 38.833 m versus 33.645 m. This is a model, not a site measurement. The existing 282 m of Ethernet cut length and 30+35 m DC feeders remain unchanged.

The reason for the choice is the distribution of important devices:

- **V3: 13 runs, all four garage endpoints and six cameras.** E02,E03,E04,E06,A3,A5,G01,G02,G03,G04,C04,C05,C06. Garage devices are water level, Victron, Vue3 and the camera at the back; the other cameras cover the front porch, living room, studio, dining room and kitchen.
- **V2: 11 runs and three cameras.** E01,E05,E07,E08,E09,A1,A2,A4,C01,C02,C03. These include the far-bedroom outlet, second TV, hallway devices, three APs and cameras C01–C03.

If V2–V3 breaks, root V3 retains a path to the shed for 13 devices, including the garage and 6/9 cameras. Root V2 would retain 11 devices and 3/9 cameras, while the garage would lose that path. A complete V2 failure has the same outcome for the surviving V3. If V3 itself fails as root, its 13 connections are unavailable and V2's 11 remain isolated from the shed. **This prioritizes the failure domain; it does not provide redundancy.**

Failure of the LAN fiber or shed switch separates all 24 house endpoints from shed services. House switching may continue, but local DHCP/DNS, camera recording and HA operation depend on service placement. Failure of the PON strand alone removes Internet access while potentially preserving LAN/NAS operation. Cutting the shared two-fiber cable removes both PON and LAN. The shared battery/BMS remains a common failure cause for all three switches despite separate DC branches. The shared garage route and R1 entry remain a common cause of losing G01–G04 with either root.

Counts describe physical reachability with healthy power and correct VLANs. They do not promise uninterrupted recording or application operation. The full matrix is in `exports/deep-network-failure-domains.csv`.

## Where 10G will actually be available

netPower16P has 16 gigabit RJ45 ports and two 10G SFP+ ports. On the selected V3, both SFP+ ports are occupied by the shed and V2. V2 retains one spare SFP+, and the shed retains one for a possible 10G NAS. A future 10G house client therefore naturally connects to V2; V3 has no spare 10G port for it. The 32 house RJ45 ports provide eight spare ports, but do not guarantee spare PoE capacity. [MikroTik specifications](https://mikrotik.com/product/netpower_16p).

The two Ethernet fiber links require four verified modules. On the external single-fiber BiDi link, one side's transmit wavelength must match the other side's receive wavelength. The internal link can use its own BiDi pair or a conventional two-fiber 10G-LR pair. MikroTik documents a 1270/1330 nm example, but that particular model is discontinued: it is a compatibility example, not a ready purchase. The identified 1310/1550 nm purchase is **1.25G**; ownership of purchased 10G modules has not yet been established. [MikroTik BiDi](https://mikrotik.com/product/Splus2332LC10D), [compatibility table](https://help.mikrotik.com/docs/spaces/ROS/pages/13500447/Peripherals), [identified order](https://www.amazon.com/dp/B0DYSC8Y68).

ER-4 has three 1GbE RJ45 ports and one 1G SFP. Internet and inter-VLAN routing through it are constrained by these interfaces; OpenWrt does not make them 10G. Traffic between 10G devices within one VLAN can use hardware switching without passing through the router. NAS NIC/storage, bridge/VLAN hardware offload and traffic between actual 10G hosts must be checked separately: a test using the switch CPU does not measure its switching fabric. [ER-4](https://dl.ui.com/qsg/ER-4/ER-4_EN.html), [MikroTik hardware offload](https://help.mikrotik.com/docs/spaces/ROS/pages/328068/Bridging%2Band%2BSwitching).

The AP63 port supports 2.5G, but connects at 1G on netPower. A TV, camera or AP on a 1G connection does not gain 10G merely because the backbone exists. The backbone benefits aggregate device traffic and the NAS. [AP63 interfaces](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/reference/ap63-components.html).

## Fiber: feasible architecture, compatibility still unresolved

The two strands of the purchased OS2 can be considered separate paths: A for passive PON extension to the original AT&T gateway/ONT in the shed, B for 10G BiDi LAN. An Ethernet SFP+ does not replace the operator's PON module. AT&T documentation confirms the BGW320 optical-input architecture, but not the specific connector, permission to relocate it or this installation's budget. [AT&T](https://about.att.com/sites/broadband/performance).

The purchased assembly is 304.8 m, LC/UPC–SC/UPC, with two strands and helical steel armor. UPC adapters change connector form but **do not convert UPC to APC**. These polish types must not mate directly; where needed, use a correctly terminated hybrid assembly so that the polish matches at every mating pair. Before installation, photographs are needed of labels and endfaces at the actual operator entry, original module and cable. [Purchase](https://www.amazon.com/dp/B0CWL795YZ), [Fluke explanation](https://www.flukenetworks.com/blog/cabling-chronicles/101-series-what-apc-connector-and-how-do-i-test-it).

If the excess is not cut off, each strand remains an approximately 305 m optical path even with a 39 m route between buildings. Cutting requires retermination/splicing and new measurements. The entire PON extension path must be measured separately: the 39 m LAN figure is not a schedule of its full length.

Before declaring 10G operational, close the budget in both directions: minimum transmit power minus receiver sensitivity must cover measured loss and the selected reserve; maximum transmit power at minimum loss must not overload the receiver. A “20 km” label alone does not prove an attenuator is needed. PON also requires information about the existing operator line/splitters and permitted losses, including reflections. Check endface cleanliness, loss, module diagnostics and errors, not merely whether the link comes up.

An outdoor marketing label on the armored assembly does not establish suitability for wet conduit, direct burial, UV exposure, the required indoor entry, bend radius or pulling force. Steel conducts electricity, and DC copper also joins the buildings. “Full galvanic isolation between buildings” is therefore incorrect here. The metallic entry and bonding scheme must be checked for the specific cable. The Corning document provides useful physical guidance, but its references to an older NEC edition are not a local compliance determination. [Corning AEN140](https://www.corning.com/catalog/coc/documents/application-engineering-notes/AEN140.pdf).

## Installation: first verify the actual cavity and cable

The netPower body measures 303×212×78 mm. If the actual stud wall has a typical 2×4 cavity of 88.9 mm, only 10.9 mm remains beyond the body before allowing for mounting, wiring, bends, the lid and ventilation. **A fully recessed installation in a standard wall cannot be treated as resolved.** An accessible shallow projecting cabinet or furniture compartment, dimensioned by measurement, is more practical. The manufacturer has not published exact permitted clearances for such a cavity; they must not be invented. [netPower dimensions](https://mikrotik.com/product/netpower_16p).

A concealed cabinet must not reproduce the overheated attic. Measure air at the inlet and inside the closed cabinet, plus switch and SFP temperatures under working load. Local heat includes the switch, optics and conversion losses; the entire wattage of remote PoE devices does not become cabinet heat. The device's ambient-air rating alone does not establish that a closed recess is acceptable.

Practical manual findings: the supplied DC adapter is rated AWG14–20, so AWG12 needs a suitable transition; choose the input by its physical 48–57V label because jack numbers conflict in the text. Shielded peripheral cables are specified. Include these requirements in the termination, protection and shielding specification. [netPower manual](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2B16P).

AWG12 specifies size, not installation conditions. If the owned cable is NM-B, Southwire permits it in dry locations but not outdoors or in underground conduit. The full marking on the actual reel and a suitable cable construction for each section are needed. Outdoor conduit does not make a cable dry. [Southwire NM-B](https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028), [application table](https://www.southwire.com/building-wire-selector/technical-document).

For every DC branch, check protection at the source, DC interrupting capacity, the weakest wire/pigtail, connectors and startup voltage drop. Fuse rating cannot be derived solely from AWG12. The BMS does not replace protection design for each branch. A separate Orion5V→Pi3 branch keeps the controller independent of switch power, but not of the shared battery. [Victron DC wiring](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

The actual jurisdiction, adopted code edition and circuit classifications are unknown. OSHA1910.305 requires insulation and equipment to suit their environment, but it is a workplace rule, not an established requirement for this house. No installation compliance determination is therefore made here. Garage entry R1 is a separate sealed penetration beside the ventilation pipe, **not through the active ventilation passage**. [OSHA1910.305](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.305).

## AP63 and a sixth AP for RuView

AP63 is rated for ambient air up to 55°C with solar loading or 65°C without it. This does not authorize covering its heat dissipation surfaces with insulation. The manual documents wall or pole mounting; no support was found for placing it face-down on insulation or using an arbitrary ceiling suspension. Each 3.4 kg body needs support and verified mounting, unobstructed cooling and access; five bodies total 17 kg without brackets. The intended orientation and temperature at each attic location must be checked. [AP63 datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html), [mounting](https://www.juniper.net/documentation/us/en/hardware/ap63/topics/topic-map/ap63-mounting.html).

A sixth AP at the shed is a reasonable candidate for a separate radio path, but remains experimental. Local RuView takes CSI from associated-station traffic; promiscuous capture is disabled. ESP32-S3 operates at 2.4GHz, so the new AP's 5GHz channel does not provide CSI to it. Reassociating an existing receiver replaces its old link; an additional simultaneous spatial path needs another receiver or an explicitly different, verified arrangement. [Espressif ESP32-S3](https://www.espressif.com/products/socs/esp32-s3).

RuView sources record a failed move of three receivers to channel 1 and rollback to 11/20MHz, preferred-BSSID operation and LLTF normalization limits. Fall detection remains an unvalidated heuristic. Rotating a multi-antenna AP does not establish “pure horizontal polarization,” and adding an AP does not establish human-recognition quality. A controlled A/B test needs fixed BSSID, channel, power, geometry and CSI quality; the application must know which profile a stream belongs to. Local evidence is listed in the JSON and `research/ruview-shed-ap-review.md`.

## Verification order before finalizing installation

1. **Hardware and load:** exact models of the nine new PoE cameras, NAS, gateway and optics; actual cable markings and DC terminations.
2. **Buildability:** measure the V2/V3 cavities, service access and ventilation, then the external route, R1 roof entry and full PON path.
3. **Fiber and power:** closed loss budgets and compatible endfaces; voltages at both switches and loaded PoE ports at the battery's lower limit, including startup.
4. **Load validation:** thermal tests of the closed cabinet/attic, actual 10G hosts, NAS and camera operation, and failure-domain tests during an agreed maintenance window.
5. **RuView:** a separate reproducible experiment after a stable baseline connection; it must not become grounds to promise fall detection.

Exact tasks M01–M10 and verification conditions are available in the JSON. The result is a justified architecture and a list of unresolved measurements, not a substitute for inspection or an installation readiness certificate.
