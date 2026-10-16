# Explicit design assembly

`create_design.py` assembles endpoints from an explicitly selected architecture,
design configuration, garage scenario and additional-camera document. It no
longer embeds installation coordinates, equipment lists, survey notes or room
identities. It never discovers a neighboring checkout or overwrites `data/design.json`.

```sh
python3 scripts/create_design.py \
  --architecture /private/path/architecture.json \
  --config /private/path/design-config.json \
  --garage /private/path/garage-context.json \
  --cameras /private/path/additional-camera-placements.json \
  --output /private/path/new-design-snapshot
```

Every input must be a regular file reached without symbolic links and must fit
within 8 MiB. The output must be a new directory outside this checkout. All
inputs and generated content are validated before it is created, with mode 0700
and files mode 0600. `design-receipt.json` records the four input hashes and the
exact generated design hash. A partial write removes only files created by this
operation; existing output directories are never modified.

The `atlas.design-builder.v1` configuration contains:

- `design`: the explicit installation's metadata and parameters, with `endpoints`,
  `garage` and `additional_camera_placements` set to `null` for generated content.
- `fixed_endpoints`: explicit endpoints and coordinates.
- `centroid_endpoints`: room IDs, naming prefixes, height, kind, basis and rounding
  precision for endpoints calculated from room polygons.
- `garage`: explicit risk-text replacements, names/types for the selected
  scenario's endpoints, room, floor and routing description.
- `cameras`: explicit floor, power and placement-status metadata.

The original assembly order and room-centroid calculation are preserved. There
must be exactly one selected garage scenario and no duplicate endpoint IDs.
Conflicting risk-text replacements, invalid polygons and nonfinite endpoint
coordinates are rejected. The geometry library is loaded only when centroid
calculation is requested.

## Fictional example

The `examples/design-*.json` inputs describe the same independently authored
laboratory rectangles as the geometry-import example, plus a fictional service
bay and four illustrative endpoints. They are not a transformed real floorplan.
With the repository's geometry dependencies installed:

```sh
python3 scripts/create_design.py \
  --architecture examples/design-architecture.json \
  --config examples/design-config.json \
  --garage examples/design-garage.json \
  --cameras examples/design-cameras.json \
  --output /private/path/new-fictional-design
python3 -B -m unittest discover -s tests -v
```

This fixture demonstrates assembly, not a complete installation calculation.
The tool does not anonymize its inputs. Real geometry and installation choices
remain private even when credentials are absent. Existing stored data, reports,
and remaining scenario-specific analysis scripts are unchanged and still need
the separate publication review.
