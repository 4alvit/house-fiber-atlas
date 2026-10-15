# Independent floor-plan geometry and placement review

This review reads the existing private `home-floorplan-3d` sources without changing them. It supplies geometry and uncertainty checks for the network study; it is not a measured installation drawing. `geometry-proposal.json` contains machine-readable room polygons, centroids, candidate points, device points, and provenance.

## Coordinates and precision

The source uses metres, upper-floor finished floor Y=0, +Y up, +X right on the drawing, and +Z toward the front/street (down the drawing). There is no verified geographic north. The image is calibrated with piecewise interpolation against printed dimension chains, not a single metres-per-pixel scale. Use `floor_upper.create()['geometry'].X/Z` or the exported metric polygons, not coordinates measured from a screenshot.

The principal printed reference span is 25 ft = 7.620 m. The rear exterior wall to front exterior return chain is 66 ft 5 in = 20.2438 m; the front bay projects farther, with interior south edge Z=20.6161 m. Interior room footprints are not rectangular everywhere. The outer roof/attic envelope is not in the source: even a shortest path constrained by the traced footprint remains a proposed route. There are no truss, brace, duct, blocking, insulation-depth or access-opening measurements.

The requested modeled ceiling height is 2.70 m. A cable plane or AP centre at Y=2.90 m is a project assumption, not a measured attic elevation. Television locations are photo estimates; their inventory Y is the **bottom of the object**, so a centre-height endpoint adds half the TV height.

## Reliable room identities

- B1 is the rear/far bedroom, at the end of the corridor. Interior bounds X=1.5575–4.5639, Z=0.1349–3.8100 m. Its windows are on two perpendicular walls. Their solid shared northeast corner, beside the tall chest, is the plausible interpretation of the requested Ethernet outlet “between two windows.”
- B2 is the middle/second bedroom, opposite the kitchen. Interior bounds X=0.1479–3.3140, Z=3.9351–8.9879 m, with a southwest storage niche. The TV is on the east wall north of D02.
- B3 is the studio/office, called a front bedroom on the original plan. Interior bounds X=0.1479–3.3140, Z=9.1007–13.9223 m. The shower room BA1 opens directly into it; the northwest niche holds the black wardrobe. Its TV is on the west wall.
- K is the kitchen, X=4.4963–7.4728, Z=5.1388–9.4502 m.
- D is the dining room, X=3.4379–7.4728, Z=11.1633–15.3593 m.
- L is the front living room with bay and fireplace recess, X=1.6814–6.3293, Z=15.4940–20.6161 m. The TV is above the fireplace on its east recess wall.
- P is the **front entrance porch**, X=0.1479–1.5463, Z=14.0574–15.7196 m. DK is the separate rear deck outside the kitchen, X=4.6990–6.3973, Z=3.0233–5.0038 m. The user subsequently confirmed that the requested porch camera is at P.

Bounding rectangles are useful dimensions, but do not replace the polygons for routes or area calculations. Area centroids for the confirmed five AP rooms are B1=(3.0607,1.9724), B2=(1.6699,6.2632), B3=(1.6271,11.8002), K=(5.9846,7.2945), L=(3.9119,18.0087), expressed as X,Z metres. The user confirmed these five rooms; dining is served from K/L, rather than receiving a sixth AP.

## Candidate 1: studio wardrobe, dry north partition

Recommended geometric refinement of the original idea: centre the switch enclosure around X=0.81, Z=9.0443 m on the **north wall of the studio niche, shared with B2**. Access is from inside the studio wardrobe. This uses the original intended location while avoiding deliberate placement in the small bathroom wall.

The source wardrobe is centred at X=0.81, Z=9.68 m, 1.18 m wide × 0.70 m deep × 2.16 m high. These are photo estimates. Its north/back edge is Z=9.33 m and the studio-facing north wall is Z=9.1007 m, leaving about 0.23 m in the modeled arrangement. This apparent gap is not evidence of an actual service cavity. The wardrobe backing and interior must be inspected and possibly changed to give clear front access and room air circulation.

The north partition has a **modeled total thickness of only 0.1128 m**, derived from raster linework. It does not establish stud depth, clear cavity dimensions, structural function or absence of utilities. A normal network switch and plugs may require an enclosure projecting into the wardrobe. The plan does not establish that a wholly flush installation is possible. Do not bury the unit behind clothing or make its service face accessible only by dismantling the wardrobe.

A more literal “behind the small bath” option is the **east side of the same niche**, around X=1.5407, Z=9.68 m, shared with BA1. Its traced thickness is 0.1239 m. The shower-room vanity is farther north, and the toilet is on the other side of the bathroom, but that does not establish where pipes, wiring or vents run. This wet-wall alternative should not silently replace the preferred dry north wall in the final diagram.

## Candidate 2: studio east wall, toward dining

Candidate centre X=3.3760, Z=11.45 m. This is the **studio–dining partition**, not the studio–corridor wall. The hall ends at Z=11.1633 m. The studio door opening D03 ends around Z=11.0144 m, leaving only about 0.15 m of solid wall directly facing the hall; it cannot accommodate an ordinary wide enclosure there.

The proposed Z=11.45 point is less obstructed than Z=11.70. The modeled bed starts around Z=11.67 and reaches X=3.22, only about 0.094 m from the studio wall face X=3.314. A low cabinet at Z=11.70 would therefore be difficult to service beside the bed. At Z=11.45 the armchair near X=2.50, Z=11.14 still constrains access. A 0.60 m-wide cabinet spans Z=11.15–11.75, slightly into the bed-foot zone; higher mounting and/or moving the armchair may be needed. These furniture clearances are only photo estimates.

This location meets the wish to keep the corridor visually clean, but is less naturally hidden than the wardrobe. A flush panel remains visible from the studio. It also moves fan noise and equipment heat toward the bed. The wall is traced as 0.1239 m total thickness, with no verified cavity or framing.

## Candidate 3: middle bedroom east wall, north of its doorway

Candidate centre X=3.3760, Z=6.90 m, accessed from B2. This is a dry partition shared with the corridor, central toward the rear of the house. It is not hidden by the existing television: the TV is centred at Z=5.95 m and its projected wall span is approximately Z=5.175–6.725 m. The cabinet can be a discreet flush panel within the bedroom, but should not be described as invisible.

D02 begins at Z=7.3663 m. A cabinet 0.60 m wide along the wall, centred at Z=6.90, spans Z=6.60–7.20 and retains a modeled 0.166 m gap to the door opening. The earlier Z=7.20 idea would overlap the doorway for that cabinet width. A 0.80 m-wide cabinet at Z=6.90 leaves only 0.066 m before the opening, too little to assume clearance for studs and trim. Existing wall controls near the door and a grille around Z=6.42 must be checked. Again, traced wall thickness is 0.1239 m, not verified available depth.

This point deserves numerical comparison because it shortens rear and corridor runs and can shorten the fiber route. Its principal disadvantages are bedroom noise, a visible service panel and proximity to existing doorway controls. Cable-length minimization alone should not override those considerations if the wardrobe costs only a modest amount of extra cable.

## Endpoint interpretation and cable lengths

The three televisions have these photo-estimated reference locations (X,Z; TV bottom Y and height): living=(5.69,17.82;1.29,1.10), B2=(3.254,5.95;1.45,0.89), studio=(0.235,12.93;1.59,0.68). A wall outlet behind the TV is a separate proposed point, and the final route must account for the wall face and any horizontal offset. In the living room, the TV is over the fireplace projection; a clear vertical route through that feature is not established by the source.

For B1 Ethernet, a proposed east-wall point around X=4.55, Z=0.555 lies at the solid corner between W01 and W02 next to the tall chest. It is not the existing east-wall power outlet, which is below the east window at Z=1.93. Outlet height and clearance behind the chest should be a stated design assumption.

For the living camera, the existing owner-confirmed street-camera location is **on the centre of the middle window W07**, X=4.0065, Z=20.595; its inventory bottom is Y=1.37 m and height 0.11 m. If “between the windows” means a pier between glazed openings, there are instead two distinct candidates around X=3.3197 or X=4.6938 at Z=20.6161. A camera shown above a pier must not be represented as the existing confirmed device position. This ambiguity has little effect on the switch ranking but matters for the final drop.

The existing front-porch camera-shaped accessory is at approximately X=1.411, Z=14.147, Y=2.35 m. It comes from photo-informed static geometry, not a measured installation point. The main study's alternative X=1.30, Z=14.65 is an explicit proposed camera position. A route through the entry wall around X=1.67 is reasonable to model, but porch roof continuity with the main attic is unverified. Do not draw a diagonal across an exterior void and call it an attic route.

The three corridor ceiling devices can share an approximate area in front of B2's entry, around X=3.90, Z=7.77 m, but remain three separate cable endpoints. Cable length to one anchor may be similar, while actual device separation, leads, service loops and PoE capabilities differ.

A shortest polyline at the assumed attic routing plane, plus cabinet rise and endpoint drop, is a useful geometric estimate. It is not the cut length until real obstacles, turn radii, entry positions, strain relief and service slack have been added. Preserve separate geometric, installation-allowance and purchase/cut-length columns. Display centimetres only for reproducibility; practical estimates should not imply centimetre survey accuracy.

## Shed and fiber path

`backyard.py` explicitly declares the 7 m yard depth, rectangular boundary, yard elevation, shed placement and all relevant heights as assumptions. The 7.62 m width aligns the plan reference span, not a surveyed backyard boundary. The source shed body occupies X=3.2004–5.8674, Z=-6.72 to -5.11 m, with a 2.38 m assumed body height. It faces the house, toward increasing Z. These dimensions must not be presented as field measurements.

Two source elevations coexist: the upper-floor yard scene is at Y=-1.80 m, based on an old estimated stair drop; the later ground-floor overlay uses Y=-2.86 m, assuming 2.70 m ceiling plus 0.16 m slab. The source explicitly says these are independent display assumptions. Neither establishes the real upper-floor-to-yard height. A fiber riser calculation should expose the actual height as a field-input parameter and show the assumed value openly.

A useful route concept is a protected descent from the rear of the house near Z=0, followed by a conduit route across the yard to the house-facing side of the shed at approximate Z=-5.11. The yard includes a playset on the left and three solar banks mostly in the centre/right. Their composition anchors are not collision bounds, and even their locations are unmeasured. A geometric straight crossing can be a lower bound; a proposed practical route should avoid the equipment and be verified on site before calling it optimal or selecting a final preterminated fiber length. Existing ducts, trenchable ground, fences, foundation penetration and services are absent from the model.

## Independent judgement

The wardrobe idea is well supported by the existing floor plan and photos. Its dry north partition is the strongest initial location for concealment and convenient access without a corridor panel, provided a ventilated enclosure fits and the wardrobe can give it a dedicated clear bay. The two alternatives are valid for length comparison, but each has a genuine furniture or visibility drawback. The available evidence supports ranking **design candidates**, not issuing a construction-ready instruction to cut a particular wall at a precise centimetre coordinate.

Sources inspected: `floor_upper.py`, `floor_ground.py`, `geometry.py`, `build.py`, `inventories/unit778.json`, `front_porch.py`, `backyard.py`, `backyard_structures.py`, the original `source-plan.png`, studio and middle-bedroom top-view previews, and the office/rear-bedroom/middle-bedroom/living-room/front-porch/rear-porch/backyard documentation. No source file was changed.
