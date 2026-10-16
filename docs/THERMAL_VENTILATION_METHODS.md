# Thermal and ventilation screening methods

These are reusable reasoning tools from prior private studies, not a selected plumbing or ventilation design. Use the [thermal inputs](THERMAL_INPUTS.md), [layout](THERMAL_LAYOUT_INPUTS.md), [figures](THERMAL_FIGURE_INPUTS.md), [reports](THERMAL_REPORT_INPUTS.md) and [ventilation inputs](VENTILATION_INPUTS.md) with explicit reviewed scenarios. Original site decisions and numerical results remain in the private archive.

## Heat, flow and energy accounting

Separate heat transferred to water from avoided electricity and net benefit. A comparison needs the marginal heater efficiency, pump/control electricity, standby losses and actual draw timing. A test-cycle efficiency label is not a constant instantaneous COP. Heat stored in warm air or water is finite; a high temperature alone does not establish sustained yield.

Keep the fluid heat-capacity rate, pipe area, wall/film resistances and surroundings explicit. Nominal pipe size is not its inner diameter. If an effective external coefficient includes radiation, do not add a second radiation term to the same model. Contact with insulation, shielding, airflow and surrounding-surface temperature can change transfer. [Heat-transfer reference](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_23_NA_Heat%20transfer%20in%20hydronic%20systems.pdf), [Heat-exchanger reference](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_29_NA_Heat%20exchangers%20in%20hydronic%20and%20plumbing%20systems.pdf).

The retained sensible-air calculation uses heat flow equal to density times specific heat times volume flow times temperature difference. Water calculations likewise conserve the energy carried by mass flow. Check units at conversions, sum exported series independently, and retain numerical-refinement limits.

Compute common piping at total flow and each parallel branch at its share. Parallel pressure drops are not added as series losses. Redistributing the same active pipe area into equal-flow branches can improve hydraulics without increasing modeled thermal area; added branch connections and balancing remain real costs. Use actual fitting and manifold curves when available. [Hydronic balancing](https://www.caleffi.com/sites/default/files/media/external-file/Idronics_8_NA_Hydronic%20balancing.pdf).

Steady output does not predict the first draw after a warm interval. Include water and pipe thermal storage, cooling between draws, reversed heat flow and variable use in a transient comparison. Increasing conductance can increase both useful warming and unwanted cooling. A hypothetical spreader coefficient without plate mass/contact geometry is not a prediction for a manufactured collector.

A prescribed source-temperature scenario does not account for cooling the source as extraction grows. More pipe therefore cannot be credited with unlimited heat from an unchanged environment. For parallel branches, compare full path length, fittings and restrictions; a symmetric tree or reverse return assists balance but does not prove equal measured flow.

## Distinct water-system concepts

Keep a direct potable inlet path, an indirect nonpotable buffer with a potable heat exchanger, and appliance recirculation as distinct circuits. Switching topology changes pumps, heat exchangers, storage, pressure losses, controls and water-quality assumptions; it is not merely a new label on the same calculation. A thermal expansion device is not a heat-storage buffer.

Use the exact appliance model and approved interfaces. A family name or purchase description is not a technical identification. Preheating an inlet can also change the cold reference used by a factory mixing arrangement. Check the credible first-draw maximum and the permitted connection before choosing a limiter or claiming compatibility. The absence of an approved diagram in a reviewed manual establishes an unresolved interface, not proof of either permission or prohibition.

Do not repurpose safety-discharge, drain or condensate connections as collector returns or modify a factory mixing branch without an approved design. A temperature limiter must be evaluated for its actual flow, pressure, minimum temperature difference, cold-reference availability and failure behaviour. A stopped pump or software automation alone does not establish an independent temperature limit.

Removing storage requires a different physical model; setting a buffer volume to zero in a stored-energy equation does not create a valid draw-only heat-exchanger model. A collector still has pipe and water thermal mass without a dedicated tank. Finite heat-exchanger performance and the timing of demand remain part of the comparison.

## Materials, water age and maintainability

Specify the tubing and fittings for the real fluid, pressure, temperature, UV exposure and support conditions. An oxygen barrier alone does not establish potable-water suitability. Nominal diameter is not a cutout or bend specification. Support water, pipe and any spreader mass independently of fragile ceilings; allow thermal movement and accessible joints. A radiant-floor spreader is evidence of a heat-transfer mechanism, not automatic approval for another application. [PEX installation reference](https://www.uponor.com/getmedia/b88822e9-e713-432b-a495-d54bab71a37c/pex-piping-installguide-1223pdf?sitename=USA).

Added pipe volume and nominal turnover are accounting quantities, not proof of complete flushing, uniform water age or water quality. Count use through the actual heated branch, not unrelated taps. Assess temperature, water age, disinfectant and absence/bypass conditions proportionately; do not diagnose a current hygiene problem from length alone. [Water-system monitoring guidance](https://www.cdc.gov/control-legionella/php/guidance/monitor-water-guidance.html).

Plan leakage consequences, access, drainage, bypass and isolation from both possible feed directions. Isolation must preserve the necessary pressure/expansion accommodation. Cold water in humid air can create condensation even in a hot space: compare surface temperature with dew point and preserve the building's insulation and air barrier. Do not conceal an unresolved leak or condensation path beneath a claimed energy benefit.

## Air circuits, pressure and indoor conditions

Keep attic ventilation, heat-pump process air and room ventilation separate. A sealed paired duct loop extracting heat from an attic is not net attic ventilation; two ducts also do not prove absence of leakage. Preserve garage/living-space separation, source-air suitability and appliance inlet limits. For a vented attic, evaluate air sealing, insulation and passive paths before assuming a powered fan saves energy. [Attic fan considerations](https://basc.pnnl.gov/information/attic-ventilation-fans), [Garage air separation](https://basc.pnnl.gov/resource-guides/air-sealing-attached-garage).

Trace outdoor intake, room supply, room extract and outdoor exhaust using the actual unit's labels. Filtration and fan-speed settings do not prove heat recovery or identify a fan curve. Distinguish sensible-only heat recovery from moisture transfer, and neither from deliberate mixing of stale and fresh air. Two equal supply/extract flows are not twice the fresh-air delivery.

Compare supply-and-extract room branches with supply plus designed transfer paths. Check closed doors, acoustic cross-talk, diffuser throw and short-circuiting. Kitchen hoods, garage openings and accidental envelope leaks are not designed return paths. A balanced ventilator does not automatically supply makeup air for other exhaust equipment. [Whole-house ventilation methods](https://basc.pnnl.gov/resource-guides/whole-house-ventilation-strategies-existing-homes), [Transfer paths](https://basc.pnnl.gov/resource-guides/transfer-grilles).

For pressure screening, compute velocity from flow and area; combine straight-duct friction with fitting and accessory losses along the controlling path. Use total flow in common sections and branch flow in parallel sections. Compare system loss with available external static pressure on the same basis; do not double-count an internal filter already included in a unit curve. Include clean/dirty filter and balancing states. [Duct design reference](https://handbook.ashrae.org/Handbooks/F25/IP/F25_Ch21/F25_Ch21_ip.aspx).

Occupancy and outdoor concentration matter in a CO2 balance. Perfect mixing and a fixed emission rate are stated assumptions, not measurements of occupants. Room volume sets the transient timescale; a short sensor observation after a speed change may not represent steady operation. [CO2 analysis reference](https://www.nist.gov/publications/indoor-carbon-dioxide-metric-analysis-tool).

## Construction and acceptance evidence

Survey services, structure, materials and hazardous coatings before making penetrations. The selected boot or fitting determines the opening, support and sealing detail; nominal duct size alone does not. Preserve air, moisture and fire-separation functions, and do not assume lath or plaster supports equipment. Hazardous-material assessment and the applicable renovation controls precede cutting. [Lead-safe renovation information](https://www.epa.gov/lead/lead-safe-renovations-diyers), [Asbestos renovation information](https://www.epa.gov/asbestos/im-remodeling-my-home-do-i-need-be-concerned-about-asbestos-building-materials), [Duct-boot sealing](https://basc.pnnl.gov/resource-guides/sealing-duct-boots-floor-or-drywall).

Release a concept only after the actual equipment interface, supporting structure, routes, service access, control limits and commissioning measurements are resolved. Measure flow, temperature and electrical energy at compatible boundaries; record sensor uncertainty and acceptance conditions. Compare benefits with added complexity, failure modes and maintainability. Preserve limitations and failed trials rather than turning a favorable scenario into a construction instruction.

For small thermal gains, pair-check temperature sensors across the operating range, account for differential error and transport delay, and align flow and temperature samples. Integrate delivered heat with negative intervals retained. Compare equivalent hot-water service and starting/ending stored energy; count incremental controls and other system effects once. A short favourable trial is not an annual savings measurement.
