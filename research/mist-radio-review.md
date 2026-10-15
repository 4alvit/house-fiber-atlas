# Mist radio evidence: five AP63 access points

The saved pages show **five non-overlapping 80 MHz blocks on 5 GHz**. On 2.4 GHz, all five radios are enabled at 20 MHz: AP0/AP4 share channel 6, AP2/AP3 share channel 1, and AP1 uses channel 11. Reuse is not automatically a fault; its effect depends on AP placement, mutual signal levels, clients and airtime.

## Evidence and time

Source: owner-supplied `Heaven50.mhtml` through `Heaven54.mhtml`, saved on **2026-05-06, 15:24:54–15:26:40 PDT**; reviewed 2026-10-15. These are sequential historical snapshots, not simultaneous measurements or a current live query. Archive hashes and extracted fields are in [source JSON](../source/mist-radio-snapshot.json); all ten radios are in the [CSV schedule](../exports/mist-radio-schedule.csv).

The page names are **AP0–AP4**, not Heaven50–54. The latter are file names. All five report model AP63 and firmware 0.12.27458. The portal says `not on floorplan`; mapping to design endpoints A1–A5 and the five rooms remains unconfirmed. Neither file order nor existing Ethernet port numbers establishes room placement.

Raw MHTML archives remain outside the repository. Only allowlisted radio, hardware and power fields are recorded; source session URLs, addresses, serial numbers and WLAN names are excluded.

## Configuration versus statistics

| AP / file | 2.4 GHz channel / MHz | 2.4 GHz statistics, dBm | 5 GHz primary / MHz | Bonded 20 MHz channels | DFS label | 5 GHz configured / statistics, dBm |
| --- | --- | --- | --- | --- | --- | --- |
| AP0 / Heaven50 | 6 / 20 | 17 | 104 / 80 | 100 / 104 / 108 / 112 | Yes | 22 / 18 |
| AP1 / Heaven51 | 11 / 20 | 8 | 120 / 80 | 116 / 120 / 124 / 128 | Yes | 22 / 18 |
| AP2 / Heaven52 | 1 / 20 | 18 | 136 / 80 | 132 / 136 / 140 / 144 | Yes | 22 / 18 |
| AP3 / Heaven53 | 1 / 20 | 8 | 149 / 80 | 149 / 153 / 157 / 161 | No | 21 / 18 |
| AP4 / Heaven54 | 6 / 20 | 8 | 36 / 80 | 36 / 40 / 44 / 48 | No | 23 / 18 |

2.4 GHz configuration says **Use site setting** for power on all five. Statistics show 17, 8, 18, 8 and 8 dBm respectively; site minimum/maximum or automatic-power settings are not included in these pages. All five 5 GHz statistics show 18 dBm, while configuration fields show 22, 22, 22, 21 and 23 dBm. The archives do not establish why these differ. Do not subtract MIMO gain from one column to reconcile them: Juniper specifies transmit power in the GUI/API **per Tx chain**, not as EIRP. [Juniper power notation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/mist-power-notation.html).

![Frequency allocation](../radio-figures/22-mist-radio-snapshot.png)

Intervals are nominal channel allocations: primary centers use 2407 + 5 × channel MHz for the observed 2.4 GHz channels, and 5000 + 5 × channel MHz for 5 GHz. The 80 MHz block spans its four 20 MHz subchannels. This is not an emission-mask or received-signal measurement.

## What changes in the project

- Preserve this allocation as the observed baseline. The earlier generic recommendation to start with only three active 2.4 GHz radios is **not a command to disable two of these APs**. Determine their room mapping and coverage first.
- The five 5 GHz blocks are separate, so there is no demonstrated need to shrink all of them merely because there are five APs. Retain them as the starting configuration for validation; assess neighboring networks and client support before a final width decision.
- AP0, AP1 and AP2 are marked DFS. Radar detection can cause a channel change and interrupt clients, so the saved separation is not a permanent guarantee. Review radar/channel-change events and the channels reached afterward. [Juniper RRM and DFS behavior](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/concept/mist-radio-resource-management.html).
- Give AP0/AP4 and AP2/AP3 particular attention when assigning rooms: maximize useful physical separation, then verify actual mutual RSSI and airtime. A room map alone cannot quantify attenuation through the attic and walls.
- The Samsung, reserve AP and sixth shed Mist are not represented. Include their channels before claiming the complete site has no overlapping blocks. RuView receiver/association and CSI requirements remain unchanged.

At capture time, the pages show 6/4/0/0/2 clients on 2.4 GHz and zero on 5 GHz. These small sequential samples do not prove that 5 GHz is unused in normal operation, that a radio is broken, or that removing a 2.4 GHz radio would preserve coverage.

## Useful power evidence without changing the DC model

All five pages show a MikroTik CRS318-16P-2S+ neighbor, LLDP power source, **25.5 W requested / required / allocated**, and **Full Power**. Observed ports are AP0 ether7, AP1 ether16, AP2 ether13, AP3 ether8 and AP4 ether15. These are the captured installation's ports, not the proposed final port schedule. Juniper identifies the Power Mode section as the place to inspect requested, required and allocated power. [Juniper Power Mode documentation](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html).

This supports successful negotiation in that captured setup. It does not measure actual watts, prove startup behavior on the future 30/35 m DC feeders, or establish input/PSE voltage margin. Keep the project's 30 W PSE allowance per AP and existing AWG10 calculations unchanged.

## Reproduce

```sh
.venv-atlas/bin/python scripts/import_mist_radios.py --input-dir /path/to/local/archives
.venv-atlas/bin/python scripts/build_mist_radio_review.py
.venv-atlas/bin/python scripts/build_deep_review.py
```

The importer parses local MIME/HTML as data and does not execute page scripts or access the live Mist service.
