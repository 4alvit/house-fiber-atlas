# Independent calculation review

> Historical review of the original 14-upper-floor-line model. It does not describe the current 18-line garage roof-route model. Current checks are in `exports/verification.json` and `scripts/verify.py`.

Reviewed `data/design.json`, `source/architecture.json`, `scripts/calculate.py`, and generated `data/results.json`. This pass was read-only with respect to the main data and calculation. Independent check results are saved in `research/independent-calculation-check.json`.

## Result

No blocking arithmetic, path-containment, or shortest-path error was found for the current inputs. The design consistently distinguishes the shortest-cable bedroom alternative from the preferred concealed studio-wardrobe location. The extracted room polygons exactly match the original calibrated source.

I independently implemented polygon containment by ray casting, split each candidate line at intersections with polygon edges to check every interval, and solved a separate visibility graph using Dijkstra. This avoids simply importing and reusing the implementation under review.

- All **42 copper routes** have their attic portions inside the assumed footprint and match the independent shortest-path length exactly.
- All **three indoor fiber routes** similarly match independent shortest paths.
- Summing actual exported XYZ segments reproduces all copper geometric lengths with maximum floating-point discrepancy below 1e-15 m, and all fiber lengths below 4e-15 m.
- Every candidate's total geometric copper, 15% allowance plus 2 m slack per cable, individually rounded integer cut length, and maximum cut length recomputes correctly.
- The copied room polygons have zero deviation from the calibrated source. Candidate centres differ from the intended traced partition centres by at most 0.000005 m due to rounding, immaterial to this estimate.

The current results are V1=114.434 m geometric copper, 159.599 m with allowance/slack, 168 m sum of integer cuts; V2=106.968 /151.013 /158 m; V3=110.650 /155.248 /162 m. Fiber geometric/design lengths are respectively V1=26.827 /36.851 m, V2=24.039 /33.645 m, V3=28.550 /38.833 m.

V1's preference therefore costs about 8.59 m more copper at design allowance than V2, or 10 m more in individually rounded cuts, and about 3.21 m more design fiber. This is a modest difference in exchange for better concealment, provided access, heat, noise and enclosure fit are resolved.

## Independent global lower-bound check

The unconstrained Euclidean geometric median of the 14 terminal anchors is X=3.709849777, Z=7.795980626 m. Every straight ray from this point to the anchors lies within the assumed footprint. Its total, including the same fixed vertical and endpoint offsets, is **103.175415409 m** geometric copper. Thus it is also the continuous minimum of the current footprint-constrained model.

The reported 0.20 m grid minimum is 103.217450855 m at X=3.8, Z=7.8. Its difference from the continuous minimum is just **0.042 m**. The report properly identifies it as a grid result and does not imply a feasible wall-cavity location. No refinement is necessary for installation decisions.

## Geometry and interpretation checks

The three main candidates retain the refined geometry from the first review:

- V1 is the dry north wall of the studio wardrobe niche, shared with B2. It is not the east bathroom wall. Clearance for the enclosure and ventilation remains unmeasured.
- V2 at Z=6.90 m remains north of D02. A 0.60 m-wide cabinet leaves approximately 0.166 m before the traced doorway; actual framing, trim, switches and the nearby vent still require inspection.
- V3 at Z=11.45 m is on the studio–dining partition, rather than the corridor wall. The armchair and bed foot make service clearance less comfortable than the plan point alone suggests.

The five AP rooms match the user's clarified set B1/B2/B3/K/L. The camera is correctly assigned to the front porch. Its short outboard tail is included in both length and XYZ export. The chosen routing plane at Y=3.0 m, proposed camera/TV outlet heights and straight drop paths are design assumptions. In particular, the living-room TV's path must not be interpreted as a verified clear chase through the fireplace area.

## Minor labeling and future-edit concerns

1. **Resolved and rechecked:** `fiber()` now exports the underground polyline length as `duct_m` and the final horizontal segment at shed-switch height separately as `shed_tail_m`. For the base scenario these are 6.88 m and 0.50 m respectively. The geometric total adds each exactly once and still agrees with the exported XYZ route. This clarification does not change any candidate length or ranking.
2. `fiber.house_drop_xz` is currently redundant: calculation reads `waypoints_xz[0]` instead. They agree at `[4.55,-0.2]` in this design, so there is no current error. A future editor should keep one source of truth or validate equality.
3. The grid's fixed vertical component uses `parameters.switch_y_m`, whereas candidate calculations use each candidate's `y`. They are all 1.4 m now. If future candidates use different heights, `extra_copper_vs_best_grid_m` should explicitly compare against the grid's fixed mounting height rather than silently suggesting a like-for-like alternative.

## Fiber geometry limits that must remain visible

The center route at X=3.50 m passes between coarse play and solar **composition zones**, not surveyed collision bounds. The nominal distances are only 0.2234 m from the play-zone edge at X=3.2766 and 0.2338 m from the solar-zone edge at X=3.7338. This is not enough information to assert a buildable, obstruction-free or safely excavatable corridor. The existing label calling for a utility/site survey is appropriate.

The underground depth of 0.30 m, 7 m yard depth, 2.86 m upper-floor-to-yard drop, shed location and shed height remain assumptions, with provenance explicitly recorded. The source model's independent -1.80 m yard visualization is not used as a false measurement. Sensitivity analysis appropriately exposes how fiber allowance changes with yard depth and floor height.

The visibility solver treats the assumed attic as a continuous, zero-obstacle polygon and permits paths on its exact boundary. Real routes need support, clearance from eaves and structural framing, bend radii and penetrations. The 15% allowance helps procurement but does not verify those physical details. These practical limits do not invalidate the relative cable comparison; they mean the deliverable is a preliminary routing design rather than a surveyed installation drawing.
