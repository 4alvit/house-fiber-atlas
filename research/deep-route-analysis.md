# Independent review of the two house-switch locations

The current V2/V3 locations remain a reasonable installation choice, but **282 m cannot be claimed as the minimum across all walls**. Among the original eight positions, they are best for both full geometry and total cut length. A denser search on dry internal walls found **275 m**; the benefit is only **2.15–2.43 m of actual route length**, with the remaining difference arising from rounding each cable. The new positions complicate access, lengthen the power feeders and require a new PoE check.

All coordinates, roof elevations and furniture in this analysis come from the HA 3d model and photo-based estimates. This review does not turn them into site measurements. The original design/results, calculation scripts and operating network were not changed.

## What was calculated independently

`scripts/deep_route_analysis.py` builds a separate visibility graph of attic corners and solves it using Floyd–Warshall. The lower garage perimeter and fixed tails were recalculated separately. All 192 original candidate routes matched the saved model within less than 10⁻⁷ m.

Assigning 24 runs to two switches is solved exactly by sorting cost differences for each permitted port count. Results for the original 28 pairs and selected new solutions were additionally checked with dynamic programming. The cut-length objective minimizes `Σ ceil(1.15 × geometry + 2)`; the geometric objective minimizes the sum of the full paths themselves. These objectives differ.

In six secondary pairs, directly minimizing cut length saves 1–2 m compared with the geometric assignment: V1/V4, V1/V6, V2/V7, V4/V5, V4/V6 and V6/V8. The winner of the original list, **V2/V3, 282 m**, does not change. Thus, the previous calculation is valid as geometric optimization followed by ranking on cut lengths, but not as direct cut-length optimization for every pair.

## Dense wall search

Seven sections were examined, supported by `floor_upper.py: WALLS` and room geometry: `wall_B1_S_left` between B1/B2, `wall_B2_E` before D02, the dry niche back wall `wall_B2_B3`, `wall_B3_E` on the dining-room side after D03, the internal part of `wall_B3_S_right` on the entrance side, `wall_living_N_mid`, and the internal part of `wall_living_N_right`.

Exterior walls, wet partitions and the kitchen side were excluded. A 0.20 m margin was left at each end of every wall section; this is a geometry filter, not a verified installation-compartment dimension. Only W3 lies in the existing cupboard; no new “existing cupboards” are assumed.

The first pass, with spacing ≤0.10 m, produced 112 points and 6,216 pairs. Refining all seven wall sections to spacing ≤0.01 m produced 1018 points and 517,653 pairs. At Y=1.40 m, the following were found:

- **Free assignment, 275 m:** B2 X=3.375974; Z=6.438377; B3 X=3.375974; Z=13.232528. 12 ports each; C06 moves to B2. Geometry: 190.819 m. Fiber with entry through B2: 34+18 m. DC: 30+37 m. Relative to the original: −7 m Ethernet, +3 m internal fiber, +2 m DC.
- **Retain the current assignment, 275 m:** B2 X=3.375974; Z=6.438377; B3 X=3.375974; Z=12.402871. The 11+13 allocation and C06→B3 remain. Geometry: 191.102 m. Fiber through B2: 34+17 m. DC: 30+36 m. Relative to the original: −7 m Ethernet, +2 m internal fiber, +1 m DC.
- **Minimum actual geometry on the grid:** 190.678 m near B2 Z=6.129275/B3 Z=12.992627, but cut length is 281 m. This clearly demonstrates why the two objectives must not be conflated.

A lower bound was constructed for continuous positions on this restricted collection of walls: every section is covered by nearby grid points with radius ≤0.004998 m; that radius is subtracted from each assignment cost, and the assignment problem is then solved exactly. The **275 m** cut-length lower bound matched the 275 m solution. Within these specific seven sections, at a height of 1.40 m and under the current route model, a shorter cut total is impossible. This is not proof of the house's global buildable optimum.

A less constrained Euclidean model allows installation anywhere in a rectangle above the floor and ignores attic corners. Coverage by 533 cells yielded only a lower bound of **266 m** / 182.081 m of geometry. This is a mathematical reference, not an achievable design proposal or the exact minimum of the unrestricted model.

## Why 275 m does not automatically replace the installation choice

In the inventory, `office_bed` is centered at (2.40;12.73), with a width of 1.64 m and depth of 2.12 m. Its east edge is approximately X3.22, against an internal wall at X3.314: the model leaves about 9 cm. Both new southern positions lie alongside the bed. Door access, a projecting enclosure and ventilation are worse than at the original V3 near the entrance; actual rearrangement or an access check is needed. This is an assessment from the original furniture model, not a measured clearance.

The new B2 position at Z6.438 almost coincides longitudinally with the low `bedroom_wall_vent` grille at Z6.42. The concealed duct direction is unknown. This compartment cannot be assumed empty from a wall drawing.

Just nine tested ±10 cm perturbations of the two freely assigned 275 m positions already produce **275–278 m** of cut length with little change in geometry. The nominal 275 m result should not become centimeter-precise installation marks before site measurements.

## Port reserve and height

Requiring at least 0, 1, 2 or 3 spare RJ45 ports per switch preserves the original 11+13 allocation and 282 m. Requiring at least 4 spare ports forces 12+12: moving C06 gives the same 282 m, but changes the PoE load. At least 5 spares is impossible: two 16-port devices would leave only 22 usable ports for 24 runs.

At the original X/Z coordinates, common heights of 1.0–1.8 m in 0.1 m steps and 81 combinations of separate heights were tested. With both at 1.0 m: 291 m of cut length; 1.4 m: 282 m; 1.8 m: 268 m. V2/V3 remain the winners among the eight original positions at all nine common heights. Raising both connections by 0.40 m reduces actual route length by exactly 24×0.40=9.60 m; the 14 m cut-length jump is caused by individual rounding. Entry fiber through V2 remains 34 m, internal fiber drops from 15→14 m, and rounded DC lengths remain 30+35 m.

On the dense grid at 1.8 m, a 264 m solution was found (B2 Z≈5.970; B3 Z≈12.583), but furniture, access and power-allocation concerns remain. The cable objective always prefers the maximum height because all runs first rise into the attic. It does not optimize serviceability, heat or the interior.

## Roof and garage uncertainty

All four garage runs still use separate cables along the outdoor route and through R1; the active ventilation pipe is not used as a cable duct. A shared addition δ to the outdoor path adds **4δ m of geometry** and **4.6δ m before rounding**. This is the same constant for every assignment, so it does not affect the geometric choice of switch or position.

Rounding makes cut length change in steps: with +1 m of outdoor path, the original 282 m becomes 289 m; with +3 m, 297 m; with +5 m, 305 m. V2/V3 remain the best original pair for tested δ values from −3 to +10 m. A separate set of 25 tests moving R1 within ±0.4 m along X/Z and recalculating the roof leg yielded 278–289 m and the same winner. These tests do not recover the unknown roof shape; measuring the actual outdoor route matters more than saving a few rounded meters indoors.

## Where the single fiber from the shed should enter

For the original positions, entry through V2 minimizes the shed fiber cut: 34 m. Entry through V3 requires 39 m, or **5 m more fiber**; the internal link stays at 15 m and the independent DC feeders remain 30+35 m. Minimizing fiber alone does not optimize endpoint criticality.

If root V3 remains powered, a V2 failure leaves V3 with shed access for its 13 local runs, including all four garage runs, the two southern APs and six cameras. With root V2, its failure disconnects all 24 runs from the shed, including an operating V3. Symmetrically, failure of root V3 when it is the entry switch disconnects all 24 from the shed; this is not redundancy. The second optical cable remains solely between the house switches. Prioritizing the garage can justify the additional 5 m, but failure rates and critical services have not been specified, so no probabilistic advantage is calculated.

## Practical conclusion

Retaining the original V2/V3 areas is justified: they are the best locations in the original list, offer easier access and use shorter power feeders than the 275 m alternatives. The exact compartment and height should be selected after inspecting studs, the duct, bed and access doors. Routes can be refined within a confirmed clear area, but equipment should not move alongside the bed merely to save 7 m of rounded copper. If the garage matters more than minimum fiber usage, V3 entry has a clear cost of 39 rather than 34 m and clearly defined failure behavior.

Any relocation requires the electrical model to be checked again with the new DC lengths and PoE assignment. These lengths do not approve the electrical installation, PoE operation or thermal conditions.

## Reproduction and data

Run: `.venv-atlas/bin/python scripts/deep_route_analysis.py`. It writes only `data/deep-route-analysis.json`, this note and `exports/deep-route-*.csv`. Hashes of the four input files are checked before and after calculation. The JSON contains separate results for objectives, port reserve, height, walls, materials, roof and entry; the CSV files contain values for reanalysis. Full XYZ routes for the freely assigned 275 m option were checked against the independent length matrix; the fixed 11+13 assignment has a separate schedule.
