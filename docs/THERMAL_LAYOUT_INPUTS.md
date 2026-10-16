# Explicit conceptual routing inputs

`scripts/render_thermal_layout.py` requires five private JSON inputs: architecture,
design endpoints, placement assignments, a reference inventory, and routing context.
The manifest explicitly names each absolute file path and its SHA256. Supply the
manifest's separately reviewed SHA256; a hash computed from an unreviewed replacement
does not establish approval.

```sh
.venv-atlas/bin/python scripts/render_thermal_layout.py \
  --inputs /absolute/private/layout-inputs.json \
  --inputs-sha256 "$APPROVED_LAYOUT_INPUTS_SHA256" \
  --output /absolute/private/new-layout-bundle
```

The output directory must not exist. It is created outside this source checkout
with mode 0700 and files with mode 0600. On supported POSIX systems, input and output
ancestors are opened without following symlinks. Input bytes are read once, pinned,
bounded and validated before importing the plotting stack. Matplotlib uses a
temporary private configuration directory. The operation performs no deployment,
network retrieval or automatic copying to another report or Canvas location.

The fixed output layout is:

- `data/thermal-layout.json`
- `exports/thermal-route-vertices.csv`
- `thermal-figures/24-thermal-routing.svg`
- `thermal-figures/24-thermal-routing.png`
- `thermal-layout-execution.json`

The execution receipt binds the manifest, all five consumed files, four source
modules and generated output bytes. The report retains the input context's
historical source labels and records the actual consumed hashes plus the context
digest. These labels are descriptive and are never resolved as paths. The receipt
attests this rendering operation, not old stored artifacts or field measurements.

The existing equations, two 50 m branch requirement, cut allowances, candidate
partition tests and drawing operations are retained. Private context supplies the
previously embedded route vertices, location assumptions, object selectors,
viewport and related descriptive text. A permitted route is still an unmeasured
concept, not a verified pipe cavity or installation design.

`examples/thermal-layout/` contains independently fictional rectangular rooms,
two simple 50 m loops and a reference marker. It is not derived by translating an
actual property. Copy `inputs.example.json` to private storage, replace the five
absolute example paths with the resolved locations of these fictional files, and
review the manifest before calculating its digest for a test run. For actual use,
provision and review all five real files privately; the example is not a fallback.
The context and manifest schemas reject additional fields. Other input documents
may retain bounded fields used by their own tools, while this renderer validates
every field and cross-reference it consumes.

Historical reports, geometry and source hashes remain unchanged in the private archive. Some historical source hashes fail verification; do not rewrite them or weaken checks. Other [figure generators](THERMAL_FIGURE_INPUTS.md) and [report builders](THERMAL_REPORT_INPUTS.md) now select explicit inputs. Adopting a new layout requires a reviewed dependency binding and does not qualify a whole pipeline.
## Context version 2

The renderer requires `house-fiber-atlas.thermal-layout-context.v2`. Preserve old
contexts and receipts; an old context is not a fallback for a new source version.
The additional required fields are `common_route_mode`,
`partition_route_description`, `inlet_mixing_description`, `partition_label`,
`partition_cavity_description`, `inlet_mixing_label`, `source_reference`,
`heater_inlet_label`, `heater_inlet_detail` and `relief_device_description`. They
supply selected installation labels and observations, not executable templates.
The route metadata label is a lowercase slug of at most 128 characters. Other
fields are bounded plain text using the existing context validator. Geometry,
object selectors and model constraints remain separate and unchanged.

Prepare a new private context and manifest, independently review their contents
and pin, and retain the original inputs. Generic uncertainty, temperature,
pressure-relief, inspection and penetration warnings remain in the renderer.
Do not turn these descriptive inputs into an installation approval.
