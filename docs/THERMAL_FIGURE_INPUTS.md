# Pinned inputs for thermal illustrations

The six renderers below read explicit, independently pinned input manifests and
create new private bundles. They retain the original equations, selected model
scenarios, drawing geometry, scales, legends and uncertainty notes. This is an
input/output boundary, not a recalculation of historical analyses.

```sh
.venv-atlas/bin/python scripts/render_direct_preheat.py \
  --inputs /absolute/private/direct-figure-inputs.json \
  --inputs-sha256 "$APPROVED_FIGURE_INPUTS_SHA256" \
  --output /absolute/private/new-direct-figure-bundle
```

Each manifest has exactly `schema`, `figure` and `inputs`. Its schema is
`house-fiber-atlas.thermal-figure-inputs.v1`. Each role under `inputs` has exactly
`path` (an absolute path) and `sha256` (64 lowercase hexadecimal characters).
`figure` must match the command; manifests cannot select arbitrary executable
code or output names.

- `attic_hydronic_figures`: `model` is the hydronic analysis report and `context`
  has exactly `winter_caption`; outputs figures 25 and 26.
- `direct_preheat`: `layout` is the conceptual routing report and `context`
  has exactly `geometry_caption`; outputs figure 30.
- `preheat_improvements`: `model` is the preheat comparison report; outputs
  figure 32.
- `collector_improvements`: `model` is the preheat comparison report and `layout`
  is the conceptual routing report; outputs figure 31.
- `parallel_preheat`: `model` is the parallel expansion report; outputs
  figures 33 and 34.
- `water_options`: `model` is the constructability report; outputs figure 29.

For example, a direct-figure manifest has this shape; replace both paths and
digests with the reviewed private files before use:

```json
{
  "schema": "house-fiber-atlas.thermal-figure-inputs.v1",
  "figure": "direct_preheat",
  "inputs": {
    "layout": {"path": "/absolute/private/layout.json", "sha256": "REPLACE_WITH_REVIEWED_SHA256"},
    "context": {"path": "/absolute/private/direct-caption.json", "sha256": "REPLACE_WITH_REVIEWED_SHA256"}
  }
}
```

Preserve actual reports and the two deployment-specific captions privately.
No example, sibling checkout, global Canvas path or current working directory
acts as a fallback. Independently fictional model fixtures live in the tests;
they test the interface and are not engineering predictions for an actual site.

All input snapshots are read and checked before importing the plotting stack.
Duplicate JSON keys, nonfinite numbers, duplicate selected model identities,
missing required scenarios and excessive structures are rejected. Input paths
and ancestors use the existing POSIX non-following file-descriptor reader.
The renderer uses a temporary private Matplotlib configuration directory.

Each bundle contains its fixed `thermal-figures/*.svg` and `*.png` files plus
`thermal-figure-execution.json`. The existing private bundle writer creates a new
external directory with mode 0700 and files with mode 0600, refuses existing
destinations and rolls back only its own newly created entries on write failure.
The receipt binds the selected input bytes, current renderer/dependency source
and output hashes. SVG timestamps and renderer-generated IDs may vary between
executions; the preserved numerical and drawing content is compared separately.

The figures retain their fixed reference-scenario annotations. A different input
report must be reviewed for compatibility with those annotations and assumptions;
accepting its structure does not approve its physical interpretation. Model
hashes already recorded inside historical reports are not replaced or declared
fresh by this command. The seven previously identified stale source-hash entries
remain unchanged, and the old report verifiers are not weakened.

The report builders and their global output behavior are outside this stage.
They still use their existing historical paths. Moving a new illustration bundle
into their inputs requires the separately reviewed report-builder boundary.
No existing deployment or generated repository artifact is updated here.
