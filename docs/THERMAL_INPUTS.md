# Explicit thermal analysis inputs

The five `analyze_*` thermal drivers run the existing fixed reference scenarios.
They require an explicit JSON context, an independently approved SHA-256 digest,
and a new output directory outside the checkout. They no longer read household
constraints from `source/` or overwrite the tracked reports under `data/` and
`exports/`.

```sh
python scripts/analyze_attic_hydronics.py \
  --context /private/thermal-context.json \
  --context-sha256 "$APPROVED_THERMAL_CONTEXT_SHA256" \
  --output /private/new-attic-analysis
```

The same options apply to `analyze_hydronic_constructability.py`,
`analyze_direct_preheat.py`, `analyze_preheat_improvements.py` and
`analyze_parallel_preheat.py`. Give each invocation its own new output directory.
Use the project's NumPy environment for the two transient comparison drivers.
Do not use Python's `-O` option: the original numerical assertions are required.

Review the context separately and retain its approved digest independently of
later invocations. A digest calculated from an unreviewed replacement at run time
does not establish approval. Keep the private original context and generated
reports in protected storage; input file permissions remain the operator's
responsibility.

## Context and model scope

[`examples/thermal-context.example.json`](../examples/thermal-context.example.json)
is an independently fictional schema example, not a household configuration.
Copy it into private storage and replace its metadata only after review. No
example is selected automatically.

The exact schema is validated before any calculation: required keys, text bounds,
finite quantities, duplicate keys and a 64 KiB total limit. The context holds
purchase and location statements, reported conditions, route/use narratives and
unresolved questions. Numeric fields in this context are reported metadata;
they do not parameterize the numerical model. The fixed synthetic designs,
schedules, discretization and time steps remain in the drivers. Unknown keys,
including requested scenario or time-step overrides, are rejected. This avoids
unbounded expansion through the input file while preserving the original
numerical API for separate programmatic use.

The example's appliance description does not replace manufacturer references in
the fixed research model. Those references and compatibility questions still
concern the same documented equipment. No context or calculated result proves
potable compatibility, commissioning, hygiene control, freeze protection or
measured energy savings. The existing equal-flow assumptions, synthetic weather,
conservation checks and refinement limitations remain in the output.

## Outputs and provenance

On supported POSIX systems, the existing `private_io` helper opens every input
path component without following symlinks and reads a bounded snapshot. The
approved digest applies to those consumed bytes. A later replacement of the
source file does not change an already loaded context.

Each invocation creates an exclusive directory with mode `0700`; all flat JSON,
CSV and receipt files use mode `0600`. Existing paths are never overwritten.
The writer rejects checkout output paths and symlink parents. A failed write
removes the files created by that invocation. No deployment, network call,
sibling-project discovery or Canvas write is performed.

Each report records `context_sha256`. `thermal-execution.json` records that same
input digest, hashes of the eight relevant source modules at execution, and
hashes of each report/CSV. Source files are rechecked after computation. Existing
report source-hash fields refer to the current source; the old implicit
`source/thermal-design-constraints.json` hash is replaced by the explicit context
digest. These are execution records, not signatures or claims about historical
runs.

The previously tracked datasets and receipts are retained as historical artifacts.
Four stored datasets already contained seven stale source-hash entries before
this extraction: one in hydronic constructability, one in direct preheat, two in
preheat improvements, and three in parallel expansion. This change does not
repair or re-attest them. Exact comparison with the old drivers uses a fresh
private replay of their frozen source, with only declared provenance fields
allowed to differ.

The [figure renderers](THERMAL_FIGURE_INPUTS.md) and [report builders/verifiers](THERMAL_REPORT_INPUTS.md) also select explicit private inputs. Running a new analysis does not automatically refresh their reports. Review new dependency bindings and preserve the old evidence; do not copy private output into tracked paths.