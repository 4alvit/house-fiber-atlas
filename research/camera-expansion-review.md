# v6: nine PoE cameras and 24 house lines

Checked on October 14, 2026. The user confirmed Ethernet/PoE for the six new cameras **C01–C06**. Together with **E02, E03 and G04**, the project has **9 cameras** and a total of **24 house Ethernet lines**. Exact camera models and power requirements have not yet been specified.

## Ports

The actual **MikroTik netPower 16P (CRS318-16P-2S+OUT)** has **16 RJ45 1GbE ports and 2 SFP+ ports**. With 24 copper lines, the shortfall is **8 RJ45 ports**; optical ports do not replace the missing copper ports. A target configuration with 24 RJ45 ports would accommodate the current schedule **without a single spare copper port**, assuming no other local connections are added and the inter-switch uplink remains optical. An additional switch in the shed does not increase the port count at the house cable convergence point. [MikroTik: current specifications](https://mikrotik.com/product/netpower_16p).

## PoE and direct DC

The house already has **5 AP63 units + 9 cameras = 14 specified PoE loads**. The hallway devices' need for PoE and their power requirements are unconfirmed; they cannot automatically be included in or excluded from the final budget.

The baseline remains **direct DC from the battery, with a 56.1 V charge ceiling**. This is within the netPower high-voltage input range of 48–57 V. The minimum voltage at the switch, feeder voltage drop, startup and line protection still require verification. The new cameras increase the load, so the earlier check with fewer devices does not replace a v6 check.

The netPower limits remain **0.6 A per port, 1.4 A per group of eight ports, and 2.8 A total**. At 56.1 V directly at the switch input, the calculated upper bounds are **78.54 W per group / 157.08 W total**; they are lower at lower voltage. This is not guaranteed power available at remote devices after Ethernet cable losses. The 316 W total in the product listing must not be treated as the high-voltage PoE budget. [MikroTik: official datasheet](https://cdn.mikrotik.com/web-assets/product_files/netPower16P_201113.pdf).

Each group must be checked separately. For example, just three APs with a design allowance of **30 W PSE each** require 90 W in one group—more than is available even at 57 V. The number of free PoE ports alone therefore does not establish that the load is acceptable.

## Scenarios for adding six cameras

These are only sensitivity cases for unknown power demand, **not camera specifications**:

- **5 W per camera** adds **30 W at the PD side**.
- **10 W per camera** adds **60 W at the PD side**.
- **15 W per camera** adds **90 W at the PD side**.

None of these figures means that the existing switch permits that load. Add cable losses at the PSE side, and equipment own power and feeder losses at the battery side. Separately account for specified camera maxima with IR illumination, heaters or motors, if present, their PoE standard and startup behavior. **The final budget is unknown until the models and port/group assignments are available.** Do not enter 10 W in the schedule as actual consumption.

## Cameras beside windows and the exhaust outlet

Before fixing a location, check the view, glass/IR reflections, window opening and maintenance access. Near an exhaust outlet, do not obstruct airflow or place the lens in a stream of steam, grease or hot air. Select fasteners for the mounting substrate; protect outdoor connectors and entries according to the specific camera's instructions. No clearance dimensions are assigned without the exhaust and camera models and a site inspection.

This stage records requirements and shortfalls. No new device models were selected, and the operating network's configuration and power were not changed.
