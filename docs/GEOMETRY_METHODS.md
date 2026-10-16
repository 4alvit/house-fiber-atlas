# Geometry and route verification

These methods support comparisons under explicitly supplied geometry. They do not turn a traced plan, a photograph or a calculated route into a survey. Use [geometry import](GEOMETRY_IMPORT.md), [design assembly](DESIGN_BUILD.md) and [routing inputs](ROUTING_INPUTS.md) with independently reviewed inputs.

## Frames, calibration and uncertainty

State the units, axis directions, vertical datum and calibration method. Do not infer geographic north from a drawing's orientation. When dimension chains imply piecewise calibration, a single scale read from a screenshot is insufficient. Preserve room polygons for areas and route constraints; bounding rectangles do not replace them.

Distinguish an object's base, centre, attachment point and proposed outlet. A change in storey height changes vertical route components. Independent visualisation elevations must not silently become measured building heights. Keep photo estimates, design assumptions and surveyed values separately identified.

A traced wall thickness does not establish a clear service cavity. Furniture outlines, equipment composition zones and candidate anchors are not verified collision volumes. Check framing, utilities, door trim, access, cable bends, ventilation and structural or fire-separation constraints before treating a geometric candidate as buildable.

## Route accounting and independent checks

Keep geometric length, installation allowance, service slack and rounded purchase length in separate columns. Sum the exported three-dimensional segments to reproduce the geometric total. Count each physical cable even where several share a shaft or conduit; shared containment is not one shared cable.

For a polygon-constrained horizontal route, check complete segments, not just endpoints. One independent check splits segments at polygon-edge intersections and tests the resulting intervals, then uses a separately implemented visibility graph and shortest-path solver. This is stronger than importing the same implementation under review.

A grid search is discrete. Compare it with a continuous lower bound where available, and state whether that bound is feasible within the footprint. A numerical minimum does not establish a usable wall position or justify omitting enclosure access and other physical constraints. For perimeter routes, compare both directions and retain alternatives whose feasibility depends on doors, equipment or obstructions.

Sensitivity studies should vary uncertain elevations, route tails and allowances explicitly. Do not spend apparent centimetre precision refining a path while its endpoints, clearances or floor levels remain unverified.

## Physical route release

Before release, record the actual cable construction, permitted environment, bend and pulling limits, supports, transitions, penetrations and surge/bonding design. A roof or outdoor route requires a suitable cable and a designed weatherproof entry. A pipe used as a landmark is not a cable conduit; do not obstruct an operating duct or flue.

These checks are separate from arithmetic verification. Preserve failed or superseded route comparisons in the private archive rather than presenting them as current installation approval. See [private reproduction](PRIVATE_REPRODUCTION.md) and [network methods](NETWORK_METHODS.md).
