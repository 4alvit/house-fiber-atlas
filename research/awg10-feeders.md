# AWG10: selected feeder and the purpose of duplicate runs

Revision dated October 15, 2026. The owner confirmed that copper AWG10 is available and that duplicate runs are possible. The switch locations and routes remain unchanged: V2 beside the second bedroom TV, V3 at the studio entrance; fiber runs shed → V3 → V2.

**The selected arrangement is one independent working pair of AWG10 conductors from the shed to each house switch:** 30 m to V2 and 35 m to V3. The two conductors in each working pair are supply and return; the protective grounding conductor is not the return. This selects the conductor size for the project, but does not complete the installation specification: jacket markings, terminations, protection, startup and actual loads still require verification.

An additional identical cable can be laid alongside as a disconnected, insulated and labeled spare. The two working routes require **65 m of cable / 130 m of current-carrying conductors**. Including an additional set gives **130 m of cable / 260 m of current-carrying conductors**, excluding protective grounding conductors. A separate spare run does not reduce losses or provide automatic transfer. Damage to a shared route can affect both cables.

## What single and doubled AWG10 provide

Comparison conditions: battery at 51.8 V; conductor at 60°C; common contact resistance of 0.02 ohm per loop; 21 W of switch own power; 30 W PSE per AP; 10 W PSE per camera. Other loads are unknown and excluded from the sum, rather than assumed to be zero.

- **Single AWG10**, with 0.5 V internal PSE drop: V2 **50.598 V**, V3 **50.488 V** at the PSE output. Losses in the two feeders are **4.217 W**, with **288.591 W** drawn from the battery for the modeled subset.
- **Two ideal AWG10 conductors per polarity**, with the same drop: V2 **50.924 V**, V3 **50.870 V**; feeder losses **2.232 W**, battery draw **286.590 W**.
- The doubled copper gains **0.381 V** at the farther switch and saves **2.001 W** at the battery, or **0.0480 kWh/day** with a constant load around the clock. Feeder losses themselves decrease by 1.985 W; the remaining difference comes from changed current and heat in the PSE path.
- At an assumed internal drop of **1 V**, V3 delivers **49.981 V** with single AWG10 and **50.366 V** in the ideal doubled model. The first scenario fails the adopted Type 2 voltage and AP port-current limits. This is not a measured drop in the actual switch and does not prove that a device will disconnect in practice.

The main benefit of doubled copper is voltage margin. The netPower limits remain: 0.6 A per port, 1.4 A per group of eight ports, and 2.8 A total. In this allocation, with 0.5 V internal drop, equally loaded cameras reach the group limit at approximately **13.50 W PSE** with AWG10 and **13.71 W PSE** in the doubled model. Paralleling does not allow nine 15.4 W cameras in the unchanged allocation. These values are not approved nameplate ratings for future cameras: the peaks of the specific models and the remaining loads are still needed.

![AWG10 and doubled copper](../review-figures/21-awg10-feeders.png)

## Why the doubled model is not the installation design

In the official NEC 310.10(G) development records, the general permission to parallel power conductors starts at 1/0 AWG. The exception for smaller conductors applies to certain control circuits and requires additional conditions. Whether that exception applies to this feeder supplying a PoE switch, APs and cameras has **not been established**. A development record does not establish the locally adopted edition; the circuit classification and local requirements are also undetermined. Therefore, **2×AWG10 remains an electrical comparison, not the adopted installation design**. [Official NFPA records](https://docinfofiles.nfpa.org/files/AboutTheCodes/70/70_A2022_NEC_P06_SD_MeetingAgenda_10_21.pdf).

The standard netPower DC adapter is specified for **AWG14–20**. A properly designed transition from AWG10 to a compatible termination is required, accounting for resistance, current and protection of the thinner section; do not trim a conductor down to fit the terminal. Two conductors in one terminal require explicit manufacturer approval for their number and sizes. Protection for each branch must match the DC voltage, battery fault-interruption requirement and weakest section; its rating cannot be increased simply because there are two cables. [MikroTik manual](https://help.mikrotik.com/docs/spaces/UM/pages/28606548/netPower%2016P), [UL: terminal markings](https://www.ul.com/thecodeauthority/knowledge/panelboards-guide).

HV 48–57 V and LV 18–30 V are inputs for different voltage ranges; they cannot be tied together for duplicate supply from the 56.1 V battery. [MikroTik specifications](https://mikrotik.com/product/netpower_16p).

AWG10 describes conductor size, not jacket suitability for outdoor use, wet conduit or temperature. NM-B is intended for dry locations. The reference resistance used here does not establish that the owner has this particular cable type. [Southwire SPEC10028](https://cabletechsupport.southwire.com/en/tile/42/spec/10028/?country=US).

## Calculation and verification

The model uses AWG10 resistance of **1.040 ohm/1000 ft at 25°C**, a temperature coefficient of 0.00385/°C, and the full supply-and-return path. At 60°C, the two single-run loop resistances, including contacts, are **0.25231 / 0.29103 ohm**. In the ideal doubled model they are **0.13616 / 0.15551 ohm**: only the copper resistance is halved, not the common contacts. Parallel branches are assumed to have equal lengths and resistances; imbalance and additional connections must not be hidden behind a promise of ideal improvement.

The coupled circuit is solved as `Vs = Vi + R × (Pown/Vi + Ppse/(Vi − ΔPSE))`. Internal-path heat is included in feeder current; the 30 W PSE allocation per AP already includes an allowance for Ethernet losses. Unknown loads remain `null`. If an entire parallel pair opens, the load returns to one AWG10 pair; at ΔPSE=1 V, the farther switch again fails the modeled limits. Protective tripping, startup transients, short circuits and converter stability are not modeled by this static calculation.

Reproducible results: [JSON](../data/feeder-options.json), [864 operating cases](../exports/feeder-scenarios.csv), [16 reference rows](../exports/feeder-reference.csv), [load limits](../exports/feeder-capacities.csv), [sensitivity](../exports/feeder-sensitivity.csv), [an entire parallel pair opening](../exports/feeder-branch-open.csv). An independent agent checked 904 operating-case, reference, sensitivity and open-pair rows using a different solution of the equations; the discrepancy was no more than 6×10⁻¹⁴.

Decision: **single AWG10 to each switch; an additional cable is an optional spare.** Before completing the specification, measure losses and peak load at the minimum battery voltage, and select terminations and DC protection. Direct battery power is retained.
