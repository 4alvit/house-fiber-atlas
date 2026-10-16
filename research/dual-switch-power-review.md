# Two house netPower switches: independent DC feeders and PoE groups

**Current reproduction:** this dated report records the original checkout-based
calculation below. The current two power drivers require [explicit approved
private inputs and new external output directories](../docs/DUAL_POWER_INPUTS.md);
the historical bare commands are no longer sufficient. The original verifier
remains site-specific and does not automatically approve a new private bundle.

Calculation dated October 14, 2026. **The main option is V2 + V3, with the original 11 + 13 lines and no camera reassignment.** It uses a fixed port allocation that balances the groups in the hypothetical 10 W PSE-per-camera scenario. The user clarified the battery operating range as **51.8–56.1 V**. The previous 51.2 V statement is superseded; the minimum is no longer considered unknown. Startup and transient voltages have not been measured.

There are **three netPower 16P switches** in the project: two in the house and one in the shed. Each house switch receives an independent two-conductor AWG12 feeder from the shed battery. The network topology is linear: shed → one house switch → the second, over two separate fiber sections, without a redundant route.

## Inputs and model boundaries

`scripts/calculate_dual_power.py` reads the 24 line assignments and lengths from `data/dual-results.json`, devices from `data/design.json`, and resistance and battery data from `data/power-design.json`. Outputs are `data/dual-power-results.json` and seven `exports/dual-power-*.csv` files. The check covers **28 pairs, 56 feeders, 1344 operating cases and 672 combined energy scenarios**. Source voltages: 48 / **51.8** / 54 / 56.1 V; conductor temperatures: 25 / 60°C. The 48 V value is retained only as a check outside the confirmed operating range.

Each feeder includes both supply and return copper lengths, temperature and an assumed **0.02 ohm for connections**. AWG12 is assumed to be copper: **1.662 ohm/1000 ft at 25°C**, with a temperature coefficient of **0.00385/K**. Actual resistance, connections, cable markings and jacket are not yet verified. NM-B is not accepted for a wet outdoor section; conduit does not remove that restriction. [Southwire: NM-B](https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028), [Southwire: cable selection](https://www.southwire.com/building-wire-selector/technical-document).

Each switch's static load is **21 W own power + the sum of PSE allowances/scenarios**. The higher-voltage solution of `P = I × (Vs − I × Rloop)` is used. The shared battery voltage is assumed stiff; startup, transients, shared wiring upstream of the branches and protection operation are not modeled. The two separate return conductors are not combined. Source power equals load plus feeder losses.

## What the power total includes

- **Five AP63 units:** 30 W PSE each as a design allowance, not a measurement.
- **Nine cameras:** 5 / 10 / 15.4 W PSE each in hypothetical scenarios. Camera models and actual consumption are unspecified. These are switch-output powers; do not add another assumed PD→PSE adjustment on top of them.
- **Ten other lines:** three TVs, an Ethernet outlet, three hallway devices and three garage IoT devices. Their power is excluded from the sum and recorded as `null`, not as a known 0 W. This does not assert that all require PoE; their power arrangements are not yet established.

An exhaustive allocation search minimizes the larger group power **at 10 W per camera**, with a limit of eight ports per group. The allocation remains fixed when switching to other scenarios. Planned groups are ports 1–8 / 9–16; correspondence to the actual power groups must be confirmed during installation.

The checks cover **48–57 V input**, **0.6 A per port**, **1.4 A per group**, and **2.8 A total**. PoE current is calculated using the voltage arriving at the switch. The 21 W own-power allowance is included in feeder current, but not in output PoE current. [MikroTik: specifications](https://mikrotik.com/product/netpower_16p), [official datasheet](https://cdn.mikrotik.com/web-assets/product_files/netPower16P_201113.pdf).

**Internal PSE voltage drop is not modeled:** output voltage is assumed equal to input voltage. `known_scope_valid=true` means only that these static constraints pass for the listed subset of loads. The full budget is always **`incomplete`**.

## Main option V2 + V3

**11 + 13 RJ45 ports**, eight spare ports in total, with independent feeders of **30 and 35 m one way**. At the minimum battery voltage of **51.8 V**, conductor temperature **60°C** and **10 W PSE per camera**:

- **V2:** three APs and three cameras, 120 W PSE, 141 W at the switch input; **50.712 V**, **2.780 A**, feeder loss **3.025 W**.
- **V3:** two APs and six cameras, 120 W PSE, 141 W at the input; **50.536 V**, **2.790 A**, loss **3.527 W**.
- Each switch has **60 + 60 W across its groups**. V2 has two APs in one group and one AP plus three cameras in the other. Each V3 group has one AP and three cameras. Other lines appear in the port schedule without assigned power.

In this scenario, the 30 W AP allowance requires at least 50 V at the PSE output because of the 0.6 A limit. The model leaves approximately **0.712 and 0.536 V** to that boundary. This is not a measured output voltage or an operating guarantee: internal PSE drop, startup and actual cables require verification. The minimum source voltages under the static constraints are **51.103 and 51.278 V**, respectively.

With the published fixed allocation at the same 51.8 V / 60°C, the theoretical uniform power ceilings for all cameras are **13.626 W PSE per camera** at V2 and **13.493 W** at V3, making **13.493 W** the overall limit. There is no margin at the boundary itself. This is a mathematical limit for the included subset, not a recommended camera power or permission to add load.

With 10 W cameras, adding unknown power to **only one group**, while keeping other loads unchanged, is limited to approximately **10.877 W at V2** or **10.613 W at V3**. These bounds **cannot be added** across groups: increasing total load reduces voltage. Actual powers and port constraints of additional devices are unspecified. Results are stored as `unbudgeted_headroom_bounds`, separately from `uniform_camera_limits`.

At 56.1 V and 15.4 W per camera, the scenario passes the modeled constraints, but V3's 76.2 W groups draw approximately **1.394 A**, leaving only about **0.006 A** to the limit. It requires a minimum source voltage of approximately **55.872 V**. This maximum scenario therefore **does not pass throughout the 51.8–56.1 V operating range**. No change to battery charging or cutoff settings is proposed for this calculation.

## Energy and alternative assignments

The main 51.8 V / 60°C / 10 W-camera scenario requires **288.552 W** from the battery, including **6.552 W of losses** in the two house feeders. With a constant load, that is **6.925 kWh/day**. At 56.1 V, the 5 / 10 / 15.4 W-camera scenarios require approximately 240.871 / 287.547 / 338.358 W, or 5.781 / 6.901 / 8.121 kWh/day.

This covers only the two house branches. **The shed switch, Pi/Orion, NAS, gateway, router, ten unbudgeted house lines and other battery loads are excluded.** The confirmed 36 kWh battery and up to 16 kWh of daily solar production do not turn these figures into a runtime forecast for the whole system.

`scripts/calculate_dual_balanced_power.py` separately checks three single-device moves from `data/dual-balanced-alternatives.json`; outputs are `data/dual-balanced-power-results.json` and seven CSV files. This adds **144 operating cases / 72 energy scenarios**, without changing the original 28 assignments.

- **V2 + V3, C06 → V2:** 12 + 12 ports, the same 282 m cut length. The 10 W scenario passes at 51.8 V / 60°C, but the uniform camera ceiling drops to **10.849 W**. This move was therefore not selected as the main option.
- **V1 + V3, A4 → V1:** 11 + 13 ports, 309 m cut length; 10 W passes. The uniform limit is **13.493 W**. This is an option that retains the original wardrobe and has been verified for the modeled subset.
- **V3 + V4, C01 → V4:** 15 + 9 ports, 287 m cut length; 10 W passes, with a **13.493 W** limit.

The geometric V1 + V3 and V3 + V4 assignments **without moves** overload groups in the maximum 15.4 W scenario even with an ideal 57 V at the switch. Do not confuse them with the separate reassignment options. For lower-power scenarios, always use the published fixed port map and corresponding result row.

## Protection and verification

There are four separate protected battery branches: two house switches, the shed switch, and the Pi through the 5 V Orion. Protection ratings and interrupting capacity, disconnects, terminals and grounding are determined from the actual cable and battery. The BMS/battery remain a shared failure point. AWG12 must not be clamped into the supplied adapter, whose stated range is AWG14–20, without verification. [MikroTik: Accessories](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P), [Victron: DC protection](https://www.victronenergy.com/media/pg/The_Wiring_Unlimited_book/en/dc-wiring.html).

`scripts/verify_dual_power.py` independently verifies electrical identities, temperature, capacity and the fixed port map, the exact group minimum through an alternative exhaustive search, input limits, power and energy, camera limits and non-additive extra-load bounds. Both datasets passed. To reproduce: run `calculate_dual_power.py`, then `calculate_dual_balanced_power.py`, then `verify_dual_power.py`. Input-file hashes are saved. This calculation does not change live devices or historical single-switch results.
