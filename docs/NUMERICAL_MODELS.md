# Reusable numerical models

The `scripts/numerical` package contains calculations that accept numerical
parameters and return values. Importing it does not read a project, start a
process, contact a service, or write output. Existing analysis scripts retain
their previous import names and continue to supply their own scenario data.

Installation inputs and historical outputs are preserved outside the public tree. Study commands now select explicit scenarios, while retaining their documented model assumptions and limits. See [private reproduction](PRIVATE_REPRODUCTION.md); parameterisation does not turn a private result into a public example.

## DC supply

`numerical.dc` provides:

- `loop_resistance`: one-way cable length in metres, conductor temperature in
  degrees Celsius, and explicit resistance parameters.
- `operating_point`: source voltage in volts, constant load in watts, total loop
  resistance in ohms, and receiving-voltage limits. It selects the high-voltage
  static solution and reports when no real solution exists.
- `inclusive_values`: an inclusive, evenly spaced scenario grid.

These are static screening equations. A voltage result does not establish
startup behavior, protection coordination, dynamic stability, or PoE capacity.

## Heat transfer and pipe flow

`numerical.hydronics` provides `capacity_rate`, `volume_l`, `collector`,
`section_head`, and `hx_draw`. Length is in metres, flow in litres per minute,
heat in watts, and temperatures in degrees Celsius. The returned dictionaries
retain explicit units in their keys.

The unchanged material assumptions are visible constants in the module: water properties, representative PEX properties, and two illustrative tube sizes. The collector retains its conservative laminar internal-film assumption. Neither the material catalogue nor an output constitutes product approval or an installation design. Site-specific branch arrangements, equipment allowances and draw schedules are supplied through the study input contract.

## Independent example and checks

Run the small numerical example from any directory:

```sh
python3 /path/to/checkout/scripts/numerical_demo.py
```

It reads `examples/numerical-demo.json` and prints JSON to standard output.
This fixture was authored independently as an arithmetic example. It contains
no floorplan, personal device inventory, captured image, or copied installation
parameters. Its 24 V source, 22 W load and 2 ohm loop give a 1 A current,
22 V receiving voltage and 2 W cable loss.

```sh
python3 -B -m unittest discover -s tests -v
```

Tests include independent electrical results, collapse/no-solution cases,
laminar pressure loss, heat balance, temperature bounds, import side effects,
and execution outside the checkout. The private replay procedure separately
compares the original analysis inputs before and after extraction; private
inputs and resulting reports are not part of these reusable fixtures.

When a producer records source hashes, its receipt includes the numerical
module as well as the analysis driver. Regenerate that producer's outputs when
code changes; a stale receipt must not be used as evidence for a new model.
