# Documentation

A reusable atlas of fibre, power and thermal methods for a private house
installation, where every calculation takes explicitly supplied inputs.

## Methods

- [Reusable numerical models](NUMERICAL_MODELS.md) — the `scripts/numerical` package and what it computes.
- [Geometry and route verification](GEOMETRY_METHODS.md) — comparing routes under explicitly supplied geometry.
- [Network, optical and radio methods](NETWORK_METHODS.md) — reviewing a supplied topology and inventory.
- [DC and PoE screening methods](POWER_METHODS.md) — keeping models, calculators and routing studies separate.
- [Thermal and ventilation screening methods](THERMAL_VENTILATION_METHODS.md) — reasoning tools from prior studies, not a design.

## Inputs and reproduction

- [Explicit design assembly](DESIGN_BUILD.md) — how `create_design.py` assembles endpoints from a selected architecture.
- [Private archives and reproducible snapshots](PRIVATE_REPRODUCTION.md) — what the public tree contains versus private input.
- [Explicit geometry import](GEOMETRY_IMPORT.md) — `extract_source.py` and the inputs it now requires.
- [Explicit power calculations](POWER_INPUTS.md) — the design and route-results files `calculate_power.py` needs.
- [Private inputs for the two-switch power studies](DUAL_POWER_INPUTS.md) — the inputs the dual-feeder calculators require.
- [Private routing calculations and independent verification](ROUTING_INPUTS.md) — the offline commands and the approval they expect.
- [Private radio snapshot import](RADIO_IMPORT.md) — parsing saved portal pages locally.
- [Private render and radio inputs](RENDER_RADIO_INPUTS.md) — the six commands and the inputs they select.
- [Explicit thermal analysis inputs](THERMAL_INPUTS.md) — the five `analyze_*` drivers and their reference scenarios.
- [Explicit conceptual routing inputs](THERMAL_LAYOUT_INPUTS.md) — the five private JSON inputs `render_thermal_layout.py` requires.
- [Pinned inputs for thermal illustrations](THERMAL_FIGURE_INPUTS.md) — the six renderers and their pinned manifests.
- [Private thermal report packages](THERMAL_REPORT_INPUTS.md) — the builders and verifiers and the inputs they read.
- [Explicit private ventilation inputs](VENTILATION_INPUTS.md) — the four ventilation commands and what they write.
- [Private inputs for the connected legacy atlas pages](LEGACY_ATLAS_INPUTS.md) — the single explicit bundle the page builders read.
- [Explicit verification of a private snapshot](LEGACY_ATLAS_VERIFICATION.md) — what `verify.py` and `verify_deep_review.py` read.

## Shared auto-merge workflow pin

`.github/workflows/auto-merge.yml` calls
`victron-venus/venus-os-ci-toolkit/.github/workflows/auto-merge.yml` at an
immutable commit. `.github/scripts/test_renovate_merge_base.py` reads that
revision from the caller's `uses:` line and refuses to run unless the commit has
a recorded SHA-256 in its `PINNED_SOURCE_HASHES` map, so the regression test can
never exercise a revision this repository does not run.

When bumping the pin, change the `uses:` line and, in the same commit, add the
new commit and the SHA-256 of the upstream workflow file at that commit to
`PINNED_SOURCE_HASHES`:

```sh
git -C "$TOOLKIT" show "$COMMIT:.github/workflows/auto-merge.yml" | shasum -a 256
```
