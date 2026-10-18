# House Fiber Atlas

Tools for comparing cable routes, DC/PoE supply, thermal concepts and ventilation layouts from explicitly selected inputs. Numerical and drawing methods are retained; actual installation data and dated private studies are kept in a separately verified archive.

The repository contains independently fictional examples. A calculated route or a passing snapshot check is not a surveyed installation, equipment approval or commissioning result.

## Start with a public example

Create an environment from the pinned dependencies, then run the small arithmetic example:

```sh
python3 -m venv .venv-atlas
.venv-atlas/bin/python -m pip install -r requirements.lock.txt
.venv-atlas/bin/python scripts/numerical_demo.py
.venv-atlas/bin/python -B -m unittest discover -s tests
```

The numerical example uses invented inputs and has an independent expected result. The tests include fictional geometry, malformed inputs, explicit approval boundaries and private-output behaviour.

## Inputs, calculations and reports

- [Geometry import](docs/GEOMETRY_IMPORT.md) and [design assembly](docs/DESIGN_BUILD.md) select source files explicitly.
- [DC models](docs/NUMERICAL_MODELS.md), [direct power](docs/POWER_INPUTS.md), [dual feeders](docs/DUAL_POWER_INPUTS.md) and [routing studies](docs/ROUTING_INPUTS.md) document their assumptions and input roles.
- [Thermal analysis](docs/THERMAL_INPUTS.md), [layout](docs/THERMAL_LAYOUT_INPUTS.md), [figures](docs/THERMAL_FIGURE_INPUTS.md), [reports](docs/THERMAL_REPORT_INPUTS.md) and [ventilation](docs/VENTILATION_INPUTS.md) produce external result bundles.
- [Radio import](docs/RADIO_IMPORT.md) and [render/radio studies](docs/RENDER_RADIO_INPUTS.md) distinguish captured configuration, proposed placement and measured performance.
- [Legacy HTML/Canvas reports](docs/LEGACY_ATLAS_INPUTS.md) use explicit attachments; [snapshot verification](docs/LEGACY_ATLAS_VERIFICATION.md) requires separate approved expectations. Neither installs a global Canvas.

Use each command's documented CLI. Output directories must be new and external to the checkout. Keep real input manifests, approvals, source captures and outputs private; these tools select and check inputs, not anonymize them.

## Methods and limits

- [Geometry and independent route checks](docs/GEOMETRY_METHODS.md)
- [DC/PoE accounting, margins and protection boundaries](docs/POWER_METHODS.md)
- [Optical/network compatibility, radio evidence and sensing experiments](docs/NETWORK_METHODS.md)
- [Thermal, water and ventilation screening](docs/THERMAL_VENTILATION_METHODS.md)

These pages preserve reusable reasoning and original public references without carrying forward private room layouts, purchases, measurements or selected site decisions. Check current documentation for the exact equipment and applicable installation requirements before using a concept.

## Private reproduction and provenance

[Private reproduction](docs/PRIVATE_REPRODUCTION.md) explains the archive, manifest relocation and attachment rules. Historical evidence stays tied to its original source version. The retained mixed-era deep-verification failure is not repaired by rewriting old hashes; the separate approved historical-source variant is a different snapshot.

The [renderer fixture](examples/legacy-atlas/README.md), [verifier fixture](examples/legacy-verification/README.md) and [routing fixture](examples/routing/README.md) are independent interface examples. They do not claim a single freshly qualified end-to-end installation pipeline. Thermal figure/report fixtures are also exercised by the tests; see the individual guides for supported scenario limits.

## CI runner selection

See [RUNNERS.md](RUNNERS.md) for GitHub-hosted / ephemeral self-hosted switching, smoke verification and legacy runner retirement.
