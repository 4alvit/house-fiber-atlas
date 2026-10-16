# Explicit power calculations

`calculate_power.py` accepts an operator-selected design and route-results file.
It no longer reads or overwrites repository data implicitly. The existing
`calculate(design, routes)` API, equations, reference assumptions and CSV formats
remain unchanged.

```sh
python3 scripts/calculate_power.py \
  --design /private/path/power-design.json \
  --routes /private/path/results.json \
  --output /private/path/new-power-snapshot
```

Both inputs must be regular files without symbolic-link path components, each
at most 8 MiB. Scenario arrays must be nonempty. Curve bounds must be finite and
increasing, with a positive step; the total result tables are limited to 100,000
rows before allocation. Duplicate JSON keys, nonfinite values and excessively
nested inputs are rejected.

The output must be a new directory outside this checkout. All JSON and five CSV
tables are prepared before that directory is created with mode 0700 and files
mode 0600. `power-receipt.json` records the exact input and output hashes and row
counts. Existing output is never overwritten. The command prints only row
counts; the full geometry and parameters stay in the selected private output.

For the independently authored laboratory-bench example:

```sh
python3 scripts/calculate_power.py \
  --design examples/power-design.json \
  --routes examples/power-routes.json \
  --output /private/path/new-fictional-power
```

The fixture's eight-metre line and small 24 V scenarios are invented, not a
transformation of the original installation. They demonstrate the calculation
interface; the model's retained reference caveats do not validate equipment or
installation safety for this example.

To feed a renderer, explicitly select the produced power result and CSV files in that command's new private input manifest, and review the receipt and required approval. Preserve historical inputs instead of overwriting them. Real route geometry, equipment parameters and calculated results remain private; see [private reproduction](PRIVATE_REPRODUCTION.md).