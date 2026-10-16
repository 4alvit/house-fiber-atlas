# Water-loop constructability: a large second tank is not mandatory

**Historical comparison, superseded for the current design:** the owner selected actual mains water through attic PEX directly to the Rheem cold inlet, with no buffer, heat exchanger or circulation pump. See [the current design](direct-inlet-preheat.md). None of the storage recommendations below is selected.

15 October 2026. This note follows the owner's decision to prioritize water-based attic heat recovery because two large air ducts through the second floor are impractical. The air arrangement is now a comparison only. No additional tank, heat exchanger or plumbing alteration has been selected or approved for purchase.

## Recommendation

Retain the closed nonpotable attic collector as the main concept. Do **not** carry the earlier 200 L buffer into the construction plan as a mandatory component. It was a numerical reference, not a requirement and not an item the owner had agreed to add.

There are two coherent versions:

- **Compact, draw-only version:** attic loop → small circulator → listed double-wall potable heat exchanger → attic loop. Domestic cold water passes through the other side of that exchanger before the original Rheem inlet, subject to the manufacturer's acceptance. This avoids a second storage tank and has one pump, but transfers useful heat mainly when domestic water is actually flowing and the attic source is warm enough.
- **Stored-heat version:** the closed collector charges a separate nonpotable buffer. An immersed potable coil transfers heat during later draws. Use **100 L as the next working comparison**, rather than assuming 200 L. Final volume remains undecided until actual draw timing, available space and a suitable listed tank/coil assembly are known. An external potable exchanger attached to a buffer generally needs a separate buffer-side draw pump; that is a different, more complex arrangement.

The compact version is the least intrusive way to establish whether useful daytime collection matches household demand. If the requirement is specifically to collect heat for hours with **no water use**, then supply it to an evening draw, some dedicated storage or an explicitly approved external charging arrangement is necessary. A pump and a compact exchanger alone do not provide that time shift.

Manufacturer literature distinguishes internal coils from compact external plate heat exchangers, including double-wall plate versions with a leakage path. It does not establish that a suitable immersed double-wall coil with the assumed capacity will fit a 50 or 100 L tank. Double-wall selection remains subject to fluid classification, listing and applicable requirements. [Caleffi idronics 29, pages 10–12 and 18–20](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf)

## Why the existing hot Rheem tank is not automatically the buffer

The original cold connection admits replacement water during a draw. Without a separate return path, an upstream exchanger cannot circulate water through the entire existing tank to charge it beforehand. Do not reinterpret the drain or T&P opening as a convenient return connection, and do not reconfigure HydroBoost as an improvised charging circuit.

There is also a physical temperature constraint, not just a missing approval. The collector must be hotter than the returning water, with enough extra temperature difference for exchanger approach and pipe losses. The existing collector equation is `Q = G × (T_attic_effective − T_return)`, where the reference `G` is approximately 33.07 W/K. For example, a **hypothetical** 50°C return in a 45°C effective attic would reject about **165 W toward the attic**, before the rest of the circuit is included. Those are illustrative temperatures, not assumed Rheem settings. A differential controller would have to prevent this reverse transfer.

Cold-water preheating works because the incoming water can be much colder than the attic. It does not require the collector to exceed the final hot-water temperature. A low-temperature buffer preserves that useful difference; directly circulating already hot tank water can eliminate it.

The factory manual identifies the common cold inlet as the source for HydroBoost's cold mixing branch. No approved external charging circuit or maximum preheated-inlet temperature was established in the review. Both compact and buffered preheat versions therefore retain the same unresolved manufacturer gate. The original mixer, tank protections and dedicated T&P discharge remain intact. [Rheem AP22654 Rev01, pages 4, 10–11 and 34](https://files.myrheem.com/webpartners/ProductDocuments/36BBC57C-1B19-46DE-BB8A-386BB40BE2F4.pdf)

## What the existing model says about buffer size

The new sensitivity calculation reuses the earlier simulation without changing its assumptions: 100 m of active 3/4-inch PEX in two circuits, 20 m total common risers, 2 L/min primary flow, six hours at a constant effective attic temperature of 45°C, then a two-hour wait and a 150 L draw at 8 L/min. Initial water and room temperature are 20°C. The potable coil UA is assumed to remain 600 W/K. Pump electricity is 20 W for six hours, controls 2 W for 24 hours, and marginal HPWH COP is 3.

Results for the **same one-draw scenario**:

- **50 L buffer:** ends charging at **40.47°C**; collects **2.162 kWh**; supplies **0.948 kWh** to the draw; average preheated water **25.49°C**; retains **0.146 kWh** in the buffer afterward. Calculated net electricity saving: **0.148 kWh**.
- **100 L buffer:** ends charging at **37.41°C**; collects **2.813 kWh**; supplies **1.220 kWh**; average preheated water **27.06°C**; retains **0.710 kWh**. Net electricity saving: **0.239 kWh**.
- **200 L buffer:** ends charging at **32.77°C**; collects **3.517 kWh**; supplies **1.132 kWh**; average preheated water **26.55°C**; retains **1.752 kWh**. Net electricity saving: **0.209 kWh**.
- **300 L buffer:** ends charging at **29.94°C**; collects **3.878 kWh**; supplies **0.957 kWh**; average preheated water **25.54°C**; retains **2.432 kWh**. Net electricity saving: **0.151 kWh**.

The 100 L case delivers approximately **7.8% more useful heat** than the 200 L case in this scenario, despite collecting less total energy. Its smaller thermal mass becomes warmer; the finite exchanger can transfer more heat during the specified draw. The 50 L case becomes hotter still but runs out of useful stored energy sooner. The 300 L case holds more unused heat at a lower temperature. A second large draw would change the ranking.

This does not prove that 100 L is a universal optimum. The sampled sizes are only 50/100/200/300 L. The model deliberately holds coil UA and tank/pipe loss coefficients constant to isolate volume; actual small tanks may not accommodate the same coil, and actual insulation losses differ. All cases assume a mixed tank. Stratification, weather, transport delays, actual household draws and component pressure drops remain unresolved.

The collector and risers themselves contain **27.38 L**. Thus the four total connected nonpotable volumes are **77.38 / 127.38 / 227.38 / 327.38 L**. Support loads include that fluid plus the vessels and hardware. The owner reports nonfreezing winters, so water remains the reference fluid; adding glycol is not a selected project requirement.

## Zero dedicated buffer is a different calculation

It is physically incorrect to set `buffer_l=0` in the stored-heat simulation. With no buffer, the draw-through immersed coil no longer has a tank surrounding it, and the discharge equations would have no buffer heat capacity. The new JSON instead marks the no-buffer case as a **separate steady-flow topology**.

For a compact counterflow exchanger, the calculation uses the two fluid heat-capacity rates, a hypothetical UA of 600 W/K, and the standard counterflow effectiveness relation. At 2 L/min on the collector side and 8 L/min on the domestic side, calculated effectiveness is approximately 0.971 relative to the smaller heat-capacity stream. This is a mathematical scenario, not a selected exchanger rating. [Caleffi idronics 29, pages 42–43, effectiveness method](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf)

For the same 45°C source and 20°C cold inlet, the coupled collector-plus-exchanger steady output is about **821 W**, raising the flowing domestic water to approximately **21.48°C**. Sustaining that operating point through a 150 L draw lasting 18.75 minutes transfers **0.256 kWh**. This is a steady component, not a prediction of the complete first draw and not directly equivalent to the earlier evening-storage cases. The warm source must be available during the draw.

Zero dedicated buffer also does not mean zero thermal storage. If all 22.81 L in the exposed collector had reached 45°C before the draw, its sensible energy above 20°C would be at most **0.657 kWh**. That is a conditional starting energy inventory, not guaranteed useful delivery. The indoor risers may be cooler, transport takes time, the exchanger has finite capacity, and pipe temperatures fall during extraction. This review does not add that inventory to the steady result and claim a validated transient yield.

When no domestic water flows, the compact exchanger soon has no continuing useful load. Running the pump all sunny day would not secretly heat the entire Rheem tank; it would mainly equalize the collector circuit and consume electricity. Control needs actual draw/flow detection, a positive source-to-cold-water temperature difference, and independent temperature/fault limits. A collector air thermostat alone is insufficient.

## Exact changes to the project concept

1. Put the water loop first. Keep the two large HPWH air ducts as a comparison; the owner's construction constraint rules them out as the default route.
2. Label the original 200 L analysis as a reference case. Do not show a second 200 L tank as already accepted, existing or required.
3. Draw a compact **draw-only** version with a listed double-wall exchanger near the existing heater, one closed-loop pump and a service bypass on the potable side. Keep the original Rheem inlet and HydroBoost untouched. Its acceptance remains unresolved.
4. If time-shifted collection is required, use 100 L as the working storage comparison, with 50 and 200 L alternatives visible. Select no tank until a suitable listed assembly, real draw profile, space and support are established.
5. Match the thermal model to the selected architecture. An immersed potable coil supports the existing one-pump storage model. An external exchanger on a buffer needs its own circulation and revised parasitic energy. A direct charging connection to the Rheem requires an approved return path and a new temperature analysis.
6. Keep expansion, pressure relief, air purge, isolation, fluid compatibility and leak provisions even when the large buffer is removed. A small closed circuit still expands and can trap heated water. No-buffer status does not remove the potable-separation requirement or the HydroBoost inlet gate.

The practical next engineering decision is therefore **draw-only versus time-shifted heat use**, not whether a 200 L tank can be made to fit. Both versions keep the intended small water pipes between attic and garage.

## Reproduction

Run `scripts/analyze_hydronic_constructability.py` with the [required private context, approved digest and new output directory](../docs/THERMAL_INPUTS.md). Outputs are `hydronic-constructability.json` and `hydronic-buffer-comparison.csv` in that private directory; tracked reports remain historical snapshots. The JSON preserves the source-script hash, unchanged assumptions, four buffer cases, the separate no-buffer calculation, unknown manufacturer acceptance and validation results. The earlier hydronic reference files are not modified.
