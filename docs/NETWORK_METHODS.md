# Network, optical and radio methods

Use these checks to review an explicitly supplied topology and inventory. Port counts, module families, captured radio settings and proposed placements represent different kinds of evidence. None alone establishes commissioned network or sensing performance.

## Interfaces and physical capacity

Count copper and optical interfaces at the actual convergence points, including uplinks and reserve capacity. An optical slot does not replace a missing copper port, and a remote switch does not add ports where cables physically terminate. Check PoE capacity separately using [power methods](POWER_METHODS.md).

Distinguish switch-fabric forwarding, routed/inter-VLAN traffic, storage performance and endpoint link speed. A faster backbone can carry aggregate traffic but cannot increase an endpoint's negotiated port rate. A switch-CPU test is not a measurement of the hardware forwarding fabric.

Identify exact hardware revisions and interfaces before specifying adapters. Supplying power to a Wi-Fi-only camera does not create an Ethernet interface. A controller with a separate supply may still depend on network services; record those dependencies explicitly.

## Optical compatibility and cable construction

Separate a service provider's PON path from an Ethernet LAN path. A compatible connector or SFP-shaped package does not make the protocols interchangeable. For a single-fibre BiDi pair, each transmitter wavelength must match the other receiver; also verify rate, fibre type, connector, optical budget, temperature and host support. [Cisco optical module reference](https://www.cisco.com/c/en/us/products/collateral/interfaces-modules/transceiver-modules/data_sheet_c78-455693.html).

At each mating pair, connector form and polish must both agree. A hybrid cable can have different correctly terminated ends, but an adapter does not convert APC polish to UPC or a PON protocol to Ethernet. [Connector polish](https://www.flukenetworks.com/blog/cabling-chronicles/101-series-what-apc-connector-and-how-do-i-test-it).

Close the loss budget in both directions using the actual cable, connectors, splices, minimum launch power and receiver sensitivity; also check receiver overload at minimum loss. A reach label alone neither establishes the required attenuation nor proves a short link works. Inspect endfaces and measure loss and errors; a link indicator is insufficient. [Optical loss budget](https://www.flukenetworks.com/blog/cabling-chronicles/cable-testing-101-what-s-my-loss-budget).

Fibre glass does not imply an all-dielectric assembly: metallic armour or strength members can connect buildings electrically. Verify entry, bonding and environmental ratings for the actual construction. Outdoor, wet-conduit, direct-burial, UV, indoor-entry and pulling/bend conditions are distinct. A factory connector removed by cutting requires a planned new termination and testing. [Optical cable bonding guidance](https://www.corning.com/catalog/coc/documents/application-engineering-notes/AEN140.pdf), [Indoor/outdoor cable guidance](https://www.corning.com/catalog/coc/documents/selection-guides/LAN-1032-AEN.pdf).

For copper, verify conductor material and the complete cable specification. Higher resistance, imbalance and bundle heating affect powered links; a speed test alone does not establish PoE suitability. [Copper-clad aluminium limitations](https://www.flukenetworks.com/content/application-note-copper-clad-aluminum-cables?document=6002212). Route surveys, entry details and surge/bonding assessment remain separate from the numerical model.

## Radio evidence and proposed placement

Preserve capture time, configured values, observed statistics, units and source identity separately. File order, a filename or a switch port does not prove a room assignment. A small client-count sample cannot establish usual usage or justify disabling a radio. GUI power per transmit chain is not automatically EIRP or electrical input power. [Radio power notation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html).

Channel overlap must account for bonded width, not just primary channel numbers. A geometrical placement score does not model every wall, antenna pattern, client position, airtime demand or neighbour. DFS and radio-resource-management changes can invalidate a previously disjoint channel plan. Review actual regulatory configuration and client behaviour; do not infer regulatory correctness from a channel number. [Radio resource management](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html).

The retained radio solver deliberately supports a finite inventory and explicit enabled/DFS assumptions. Its fictional example demonstrates that model, not a universal deployment optimiser. After a separate installation, measure coverage, roaming, losses and throughput in representative conditions before interpreting a proposed assignment as validated.

## Sensing experiments and commissioning

A new transmitter is not a new receiver or a new independently identified CSI stream. Receiver capabilities and actual association determine which traffic can contribute measurements. Changing transmitter hardware, placement, orientation, channel or receiver association changes the experiment.

Record position, height, orientation and antenna configuration explicitly. Turning a multi-antenna enclosure does not establish a pure polarisation mode. Keep physical mounting and source-link attribution reproducible; do not infer an old BSSID or calibration from sample values that do not encode them.

Separate an interference test with unchanged associations from a transmitter-link comparison. Before scoring recognition, assess cadence, gaps, dimensions, sequence continuity, restarts, collection freshness and unavailable periods. Signal strength alone is insufficient. Preserve failed intervals and confounders instead of selecting only favourable windows. Raw captures and reference video belong in an explicitly authorised private workflow.
