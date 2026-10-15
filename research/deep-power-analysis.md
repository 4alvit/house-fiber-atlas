# Independent review of direct DC and PoE

**Direct DC remains a justified approach, but the previous 13.493 W per camera is an ideal mathematical limit, not a verified operating margin.** In the original V2 + V3 arrangement with 30/35 m AWG12 feeders and a 51.8 V battery, an internal PSE drop of 0.5 V leaves V3 only **0.0247 V** above the Type 2 lower limit. A thicker conductor can improve this without conversion; the conclusion depends on actual loads and measured PSE drop.

Reviewed on October 14, 2026. `scripts/deep_power_analysis.py` independently solves the electrical model without importing the previous calculators. Results are in `data/deep-power-analysis.json` and eight `exports/deep-power-*.csv` files. The original calculations, run assignments and live devices were not changed.

## 1. What the manufacturers confirm

The netPower 16P HV limit is **0.6 A per port, 1.4 A per eight-port group and 2.8 A total**. The separate LV input has its own parameters; adding LV power does not double the available HV current. The manual describes selecting the appropriate voltage by port, but provides no basis for transferring LV capacity to HV. The advertised 316/325 W must therefore not be treated as the PoE budget available solely from the high-voltage input. HV accepts 48–57 V; there is no built-in boost converter. [MikroTik product](https://mikrotik.com/product/netpower_16p), [manual](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P).

IEEE Type 2 requires **50–57 V at the PSE output**, up to 30 W PSE / 25.5 W PD. Thus, “more than 48 V at the switch input” is insufficient for full PoE+ delivery. At 30 W and 0.6 A, the same 50 V limit follows directly from `P = VI`. [Texas Instruments: PoE parameters](https://www.ti.com/document-viewer/lit/html/SSZT530/GUID-C380D019-4CB4-409D-8526-06DF8E0F00BF).

AP63 documentation is inconsistent: the current table lists 25.2 W, a minimum of 802.3at and full functionality with 802.3bt; text on the same page says up to 25.5 W and mandatory 802.3at. The datasheet specifies 802.3at operation **without PoE-out**, while the deployment guide permits ETH1 PoE-out with an 802.3bt input. The 30 W PSE reserve per AP is retained; downstream powering through AP63 is not assumed. Full functionality of the actual AP must be confirmed from its Power Mode, hardware revision and firmware, not one wattage figure. [Juniper PoE requirements](https://www.juniper.net/documentation/us/en/software/mist/mist-wireless/topics/ref/ap-poe-requirements.html), [AP63 datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html), [deployment guide](https://www.juniper.net/documentation/us/en/hardware/ap63/ap63.pdf).

## 2. Physical model and provenance of the figures

User-confirmed: battery **51.8–56.1 V**, 36 kWh, up to 16 kWh PV/day; two house and one shed netPower. **The cameras will be new Ethernet/PoE units**; models and power are unknown. The old Tapo devices found in the registry are not assigned to these nine runs and do not require adding splitters to the design.

Assumptions: copper feeders of 30/35 m, conductor temperatures of 25/60/75°C, contacts of 0.02 Ω in the baseline case, 30 W PSE per AP, 5/10/15.4 W PSE per camera and 21 W of switch self-consumption. Lengths are designed, not measured. PSE output voltage is modeled as `Vo = Vi − Δ`, where Δ = 0 / 0.25 / 0.5 / 1 V is **a scenario, not a netPower measurement**.

Instead of subtracting Δ after the old calculation, the coupled system is solved:

```text
Rloop = 2 × L × r25 × [1 + α × (T − 25)] + Rcontacts
Iin   = Pown / Vi + PPSE / (Vi − Δ)
Vs    = Vi + Rloop × Iin
PPSE_loss = Δ × PPSE / (Vi − Δ)
Pbattery  = Pown + PPSE + PPSE_loss + Iin² × Rloop
```

The upper, voltage-stable static branch is used. `r25 = 1.662/304.8 Ω/m`, α = 0.00385/K is an approximate temperature model. Eight ports per group and the fixed arrangement designed for 10 W cameras are retained: **60 + 60 W PSE** at each house switch.

**Double counting is excluded:** 30 W PSE already includes a reserve for Ethernet losses to the PD. Those losses are not added again. The internal PSE delivery path is modeled separately; no arbitrary efficiency factor is applied on top. The 21 W self-consumption is a conservative estimate from the manual, whereas the product page specifies 16 W without attached devices. Both values were tested as scenarios. The actual boundary between self-consumption and load-dependent loss has not been measured, so the sum of 21 W and modeled heating is not presented as the rated maximum consumption.

## 3. Voltage and margin at low battery charge

At **51.8 V / 60°C / 10 W PSE per camera**, V2 / V3 output voltages are:

- Δ = 0: **50.712 / 50.536 V**, conditionally passes.
- Δ = 0.25 V: **50.457 / 50.280 V**, conditionally passes.
- Δ = 0.5 V: **50.203 / 50.025 V**, formally passes, with virtually no V3 margin.
- Δ = 1 V: **49.693 / 49.513 V**, fails Type 2 and the 30 W AP reserve at 0.6 A.

At Δ = 0.5 V, the source must remain above **51.602 V for V2 / 51.776 V for V3**. V3 allows only **0.0241 V** of additional sag relative to 51.8 V. The limiting Δ for this scenario is **0.699 V / 0.524 V**. These are model boundaries, not manufacturer-specified tolerances.

The common uniform camera ceiling with the original feeders is **13.493 W at Δ=0**, **13.376 W at Δ=0.25**, and **10.443 W at Δ=0.5**. At Δ=1 V, V2 cannot support even its three AP reserves without cameras. Requiring an additional 0.25 V above the PSE lower limit at Δ=0.5 reduces the theoretical common uniform camera ceiling to **5.941 W**. This illustrates a chosen margin; it is not a mandatory standard or a recommendation to buy cameras at that exact power.

The ten other runs remain `null`. Hallway E07/E08/E09 are on V2: E07 in the first group and E08/E09 in the second. If all three hypothetically need equal PoE power, with 10 W cameras and Δ=0.5 their uniform limit is **5.057 W PSE per device**; other unbudgeted devices must remain outside the sum. Their actual PoE support is unconfirmed. Independently derived camera, hallway and group limits cannot be added together: they consume the same margin.

## 4. Conductors, connections and route

At Δ=0.5 V for the 10 W camera scenario, maximum total loop resistance is **0.46167 Ω**. For 35 m of AWG12, this permits only **0.02855 Ω across all connections**, compared with the assumed baseline 0.02 Ω. The equivalent maximum length with baseline contacts is **35.691 m one way**.

V3 fails under any one of the following independent scenarios: 0.05 Ω contacts → **49.938 V PSE**; a 10% increase in length or copper resistance → **49.899 V**; 75°C conductor temperature → **49.961 V**. No probability is assigned to these deviations, and they are not permitted temperature ratings for the selected cable.

Larger conductors without conversion were tested using published 25°C resistances: AWG12 **1.662**, AWG10 **1.040**, AWG8 **0.653 Ω/1000 ft**. At the same 30/35 m, 60°C, 0.02 Ω contacts and 10 W cameras:

- **AWG10, Δ=0.5 V:** outputs **50.598 / 50.488 V** — a meaningful improvement over AWG12.
- **AWG10, Δ=1 V:** **50.092 / 49.981 V** — the farther switch still fails.
- **AWG8, Δ=1 V:** **50.337 / 50.268 V** — conditionally passes this scenario.

This compares resistance; it is not a completed cable or protection selection. The outdoor jacket, terminal transition, interruption rating and all connections require separate review. The reference page describes NM-B for dry locations; its resistance figures do not authorize outdoor NM-B installation. [Southwire: conductor table and applications](https://www.southwire.com/wire-cable/building-wire/romex-sup-sup-brand-simpull-sup-sup-copper-type-nm-b-cable/p/SPEC10028).

The two 275 m Ethernet layouts found by the geometry search were also tested. At the same AWG12 / 51.8 V / 60°C / 10 W / Δ=0.5 V:

- With the previous **11+13 assignment** but **30/36 m** feeders: **50.203 / 49.989 V**; the farther switch fails.
- With the camera moved and **12+12**, using **30/37 m** feeders: **50.123 / 50.051 V**; formally passes, but the 70 W group is close to 1.4 A.

Saving 7 m of Ethernet does not by itself make these options better than the original V2 + V3. They are separated from the main layout in the JSON and CSV files.

## 5. Conversion as a comparison

A central source at **exactly 48 V** makes matters worse: the feeder reduces switch input below 48 V, while the PSE is necessarily below the required 50 V. This does not solve full PoE+ delivery.

A hypothetical regulator with a **54 V** output and 95% efficiency, at a 51.8 V battery and Δ=0.5 V, would provide a minimum **52.280 V PSE**, but must boost voltage at low battery charge. The two house feeders would draw **305.682 W** from the battery versus **291.061 W** directly: approximately **0.351 kWh/day** of extra loss under constant load. Energy parity in this mode would require approximately **99.77%** efficiency. The 56 V / 95% option gives 305.118 W and also requires boosting at low charge.

Efficiencies and output voltages are hypothetical; no particular converter is selected. Conversion provides voltage stability at the cost of loss and another common point of failure. With direct DC as the priority, the reasonable sequence is therefore to confirm actual PoE loads and internal drop, check full-loop resistance, then enlarge conductors or shorten the power route if needed. A converter remains a fallback comparison, not the new main design. No change to the battery range is proposed.

## 6. Ethernet, heating and startup

At an AP PD load of 25.5 W and 50 V PSE, the Ethernet-channel model requires 26.332 W PSE at 3 Ω, 27.287 W at 6 Ω and 30 W at 12.5 Ω. Thus, 30 W per AP can be conservative for a short, high-quality channel, but must not be replaced with 25.5 W PSE: these are different ends of the link. This illustration is separate from the main calculation and is not added to it again.

Ethernet-bundle temperature depends on the environment, number of powered runs, current, copper diameter, installation and heat dissipation. It may exceed air temperature; heating raises resistance and insertion loss. No universal temperature rise is assigned to an unknown bundle. AP63 has separate limits of 55°C with solar loading / 65°C without it; these do not establish adequate cooling for a body resting on thermal insulation. [Belden: temperature and channel reach](https://www.belden.com/blog/how-cable-temperature-impacts-reach), [Juniper AP63 datasheet](https://www.juniper.net/us/en/products/access-points/ap63-access-point-datasheet.html).

AP startup, camera IR illumination, input-capacitor charging and shared battery-distribution sag are not described by static watts. Exact timing parameters are unknown; no invented inrush multiplier is used. Under overload, MikroTik may disable PoE ports according to priority within the affected group; priority does not increase that group's electrical budget. [MikroTik: PoE protection and monitoring](https://manual.mikrotik.com/docs/hardware/poe-out/).

## 7. What the review establishes

The checks cover 216 main points, 52 parameter deviations, 96 conductor-size comparisons, 72 additional-route points, 16 hallway scenarios and 36 conversion options. Internal checks confirm power balance, Ohm's law, agreement with the previous model at Δ=0, monotonic losses and camera limits. Input hashes are saved; reproduce with `python3 scripts/deep_power_analysis.py`.

**The full budget remains `incomplete`.** Required inputs include the new camera models, power for the ten other runs, actual AP PoE modes, route resistance and heating, and PSE voltages under simultaneous load and startup. Energy for the third switch, Pi/Orion, NAS, gateway and other battery loads is excluded. These gaps do not disprove direct DC; they identify the data separating a working installation from a calculated option.
