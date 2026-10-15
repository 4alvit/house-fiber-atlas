# Garage wiring geometry review

The garage requires **four independent Ethernet cables from the house switch**, with no garage switch. The user confirmed that the water-level device, Victron meter and Vue3 ESPHome monitoring are together at one panel near the garage entrance; the camera belongs deep in the garage, looking toward the vehicle gates. These grouping and direction requirements supersede the earlier sensitivity layouts with spaced service outlets.

Machine-readable geometry is in `source/garage-context.json`. Its selected scenario is `confirmed_grouped_panel_and_deep_camera`. `research/garage-route-comparison.json` independently compares shared and separate wall downfeeds for the provisional coordinates.

## Source and precision

Read-only sources were `home-floorplan-3d/floor_ground.py`, `floor_upper.py`, `build.py`, `ground/inventory-template.json`, the existing floor previews and model documentation. The ground inventory contains no placed objects. The architectural model does not locate the requested water sensor, meter, Vue3 controller or camera. Their grouping is now user-confirmed; exact panel and camera coordinates remain proposed.

The floor models share X/Z plan datums. The source renderer places the lower storey at upper-frame Y=-2.86 m, explicitly an assumed 2.70 m ceiling plus 0.16 m slab. The user's confirmation that the garage is directly below the living room supports the overlap, not the numerical floor height. Use the actual measured floor difference when available.

The garage/lobby polygon has overall bounds X=1.7413–7.4090 m, Z=13.4874–20.0560 m. The main vehicle bay narrows to X=1.7413–6.2761 m south of Z=15.3178 m. The front door recess extends northward to Z=19.5810 m between approximately X=2.6429 and5.3432 m. The rear lobby extends below part of the upper dining/entry area; most of the vehicle bay is directly under the living room.

No source framing, wall-cavity, utility or garage-door-track survey exists. Decimals reproduce plan-derived geometry; they are not field accuracy.

## Selected provisional handoff points

Interpret “near the entrance” provisionally as the **west pedestrian garage entrance A02**, whose opening ends at approximately Z=16.3225 m. Place three distinct RJ45 handoffs together just south of it, at **X=1.80, Z=16.50 m**, 1.50 m above the garage floor. Their upper-floor-frame height is **Y=-1.36 m** under the 2.86 m storey assumption. These are three cables and three ports at one panel, not a shared Ethernet trunk.

This interpretation needs no claim about the actual electrical panel location. If the user means the vehicle gates or the rear lobby doorway instead, the common anchor should move there. The ports' last connection to existing hardware, water-level probe or any conversion interface is not established by the architectural model.

Place the camera provisionally at **X=6.00, Z=13.65 m**, 2.40 m above the garage floor, or **Y=-0.46 m** in the upper-floor frame. Aim conceptually toward X=4.00, Z=19.65 m, i.e. toward increasing plan Z and the vehicle gates. This is deep in the garage at its north/rear area, not the earlier front-corner suggestion. Its inset from the east rear-lobby wing provides a possible view into the narrower vehicle bay. Lens coverage, vehicle occlusion and the final mounting surface still need inspection.

## Wall downfeeds

The wires must first reach a valid upper-storey wall at the attic level. Do not draw vertical drops from arbitrary garage endpoints through the middle of the living-room floor.

The selected two-downfeed concept is:

- **GW: X=1.62, Z=16.65 m**, through the west living-room/garage wall. Feed the three common-panel cables here. The upper/lower wall traces overlap in X=1.5543–1.6814 m and Z=16.3225–20.2438 m. The chosen point is south of the pedestrian opening.
- **GNE: X=7.54, Z=14.00 m**, through the east dining/rear-garage-lobby wall. Feed the deep camera cable here. The upper/lower traces overlap in X=7.4728–7.5978 m and Z=13.4874–15.3178 m. This prevents an arbitrary camera drop through the dining-room floor.

Both attic anchors are strictly inside the existing assumed attic polygon. Their exact common wall centres do not guarantee continuous free cavities; they identify plausible wall routes to inspect. In the garage, a short horizontal transition leads from the wall centre to a surface pathway on its inner side.

Two alternatives remain in the JSON for comparison:

- **GE-N: X=6.38, Z=16.00 m**, through the northern east living/garage wall, before the upper fireplace recess. Nearby HVAC/heater equipment makes its cavity and working clearance less certain.
- **GE: X=6.38, Z=19.00 m**, through the southern solid east living/garage wall. This was useful for the superseded front-camera scenario and is retained as an alternative, not the selected deep-camera route.

Do not interpolate an east downfeed at X=6.38 through Z≈16.84–18.78: the living room's east wall is recessed there to X≈5.81–5.94. The apparent east garage wall does not align with an upper-room wall in that interval. The fireplace/flue is also an unverified physical obstacle.

## Garage ceiling route

The common service plane is provisionally 2.45 m above the garage floor, giving **Y=-0.41 m** in the upper frame. Each wall downfeed therefore descends **3.41 m from attic Y=3.00** to the garage pathway. The three panel drops then descend 0.95 m; the camera drop is only0.05 m.

The JSON includes a conceptual perimeter lane inset 0.08 m from the garage polygon. Select the shorter clockwise/counterclockwise arc, then add the short endpoint tail. This keeps horizontal routes at the garage ceiling and leaves the occupied upper rooms out of the horizontal distribution path. The lane was checked to remain inside the garage polygon. It is not an assertion that a raceway already exists.

The front arc follows the garage-door header and recess. Garage doors, tracks, openers and service clearances may require using the longer rear arc. The preferred three-panel/GNE-camera split avoids needing a long cross-garage run through that front area. Keep appropriate protection and detailing at penetrations of garage separation; the model contains no verified fire-resistance assembly.

Each cable remains continuous from its own house-switch port to its endpoint. A shared conduit or wall route does not reduce four cable lengths to a single trunk length. Count the house-switch-to-shaft segment four times when four cables use it.

## Shared versus separate downfeeds

The following figures cover **only the four new garage cables**, using the current2.86 m storey assumption, attic plane3.00 m, service plane2.45 m above garage floor, 15% routing allowance and2.00 m slack per cable. They are scenario calculations, not cut lengths measured on site.

For **V1, studio wardrobe**, sending all four via GW gives 62.24 m geometric, 79.58 m with allowance/slack, or83 m after rounding each cable upward. Sending the three panel cables via GW and the camera via GNE gives **57.45 m geometric, 74.07 m with allowance/slack, or77 m rounded**. A second downfeed saves approximately5.51 m at design allowance for these assumed positions.

For **V2, middle-bedroom wall**, shared GW gives71.23 m geometric and89.91 m with allowance/slack; the GW/GNE split gives **64.06 m geometric and81.67 m with allowance/slack**, or83 m rounded.

For **V3, studio entry wall**, shared GW gives53.56 m geometric and69.59 m with allowance/slack; the split gives **47.46 m geometric and62.58 m with allowance/slack**, or64 m rounded.

Among the supplied wall routes, the independent minimum is GW for all three panel runs and GNE for the camera for every switch candidate. This is a comparison among selected feasible-looking downfeeds, not a global optimum over every possible wall cavity.

Four garage destinations toward the front of the building increase the importance of the studio-entry candidate relative to the earlier upstairs-only ranking. The main calculation must add these real four cable demands before reporting the updated switch tradeoff. The preferred wardrobe can remain a practical choice for concealment, but its additional cable cost should be assessed against the expanded endpoint set.

Changing the real floor difference changes every garage cable's vertical component. The common panel coordinate and actual entrance interpretation can have a larger effect on routing than centimetre refinement of a wall centre; confirming those is the useful next field input.

## Files and retained alternatives

`source/garage-context.json` contains safe room polygons, shared-wall overlap bounds, four shaft options, the garage ceiling lane, selected endpoints and explicitly superseded optional west/east service layouts. It contains no credentials, live device IDs or private telemetry. `research/garage-route-comparison.json` now refers only to the selected grouped-panel/deep-camera scenario. No source floor plan, live system, main design file or primary calculation script was edited by this review.
