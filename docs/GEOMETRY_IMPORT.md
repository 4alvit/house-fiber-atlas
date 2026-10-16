# Explicit geometry import

`extract_source.py` no longer searches a neighboring checkout or embeds an
installation's room names, traced outline, ceiling height or source identity.
Every import names its model, configuration and a **new output directory outside
the source checkout**. An existing output directory is never overwritten.

This tool selects architectural fields. It does not anonymize geometry: the
result remains private unless its source was independently authored for public
use. Do not publish a real floorplan merely because runtime entities and account
fields were omitted.

```sh
python3 scripts/extract_source.py \
  --model /private/path/model-data.json \
  --config /private/path/import-config.json \
  --output /private/path/new-geometry-snapshot
```

An image is copied only when explicitly selected with
`--plan-image /private/path/plan.png`. The importer never looks up Git history,
opens a browser, contacts a service, or infers a source project. The operator
supplies any desired historical provenance in the external configuration.

The configuration schema `atlas.geometry-import.v1` requires explicit
`room_names`, `outline_px`, `frame`, `ceiling_m`, `attic_footprint_status` and
`provenance`. Room IDs must match the model exactly. Both calibration axes must
increase strictly; polygons and coordinates must be bounded and finite. Duplicate
JSON keys are rejected. If provenance specifies `source_model_sha256`, it must
match the selected model bytes.

Imports use non-following directory descriptors on macOS/Linux, reject symbolic
links and special files, and check file identity metadata around the read. Model,
configuration and optional image limits are 64 MiB, 1 MiB and 32 MiB respectively.
All input validation happens before output creation. The new output is private
(mode 0700, files 0600), and `import-receipt.json` records the exact model,
configuration and output hashes. It contains no inferred local source paths.

## Independently fictional example

The two laboratory rooms in `examples/geometry-model.json` and their explicit
configuration in `examples/geometry-import.json` were authored as simple
rectangles. They were not scaled, rotated or relabeled from an installation.
Choose a fresh output path outside this checkout:

```sh
python3 scripts/extract_source.py \
  --model examples/geometry-model.json \
  --config examples/geometry-import.json \
  --output /private/path/new-fictional-example
python3 -B -m unittest discover -s tests -v
```

The remaining analysis drivers still use their existing stored snapshots.
Refreshing an actual installation requires reviewing the external import and
its receipt before integrating it into that installation's private workspace.
This import boundary alone does not sanitize the rest of the repository or its
history. Existing source plans, geometry, reports and scenario-specific scripts
remain subject to the separate publication review.
