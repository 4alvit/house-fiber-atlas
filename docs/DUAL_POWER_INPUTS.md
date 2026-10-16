# Private inputs for the two-switch power studies

`calculate_dual_power.py` and `calculate_dual_balanced_power.py` require an explicit
input manifest, its independently approved SHA256, and a new external output
directory. They no longer read the checkout's stored site models implicitly.
The fixed PSE scenarios, resistance equations, exact group partitioning and
camera/headroom searches are unchanged. Unknown endpoint loads remain unknown;
these studies do not qualify equipment or approve an installation.

Each manifest has schema `house-fiber-atlas.dual-power-inputs.v1`, command
`regular` or `balanced`, and exactly five entries under `inputs`: `design`,
`geometry`, `power`, `context`, and `expected`. Each entry contains an absolute
`path` and its `sha256`. Regular geometry supplies `pairs`; balanced geometry
supplies `scenarios`. The calculation retains exactly 24 endpoints and two
independent switch feeders per plan. At most 32 plans are accepted.

The context uses schema `house-fiber-atlas.dual-power-context.v1`. It supplies the
four source voltages, upper battery voltage, network switch count, protected
branch inventory, balanced choices, and the associated scope/caveat text.
The expected file uses schema `house-fiber-atlas.dual-power-expected.v1`, the
same `command`, and `values`: independently reviewed endpoint geometry,
switch assignments, feeder routes and lengths, resistance, battery/energy
scalars, choices, and context. Approval must compare these values with the
intended source documents; automatically copying them from an unreviewed model
does not provide independent validation. Expected values and all other inputs
are hashed by the separately pinned manifest.

The [fictional inputs](../examples/dual-power/) exercise both commands with one
independent plan. They are not measurements or defaults for an existing site.
For an offline demonstration, create a manifest outside the checkout:

```sh
mkdir -m 700 /private/example-power
python3 - /absolute/checkout /private/example-power <<'PY'
import hashlib, json, pathlib, sys
source, destination = map(pathlib.Path, sys.argv[1:])
fixtures = source.resolve() / 'examples/dual-power'
for kind in ('regular', 'balanced'):
    names = {'design': 'design', 'power': 'power', 'context': 'context',
             'geometry': kind + '-geometry', 'expected': kind + '-expected'}
    entries = {}
    for role, name in names.items():
        path = fixtures / (name + '.json')
        entries[role] = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    manifest = {'schema': 'house-fiber-atlas.dual-power-inputs.v1',
                'command': kind, 'inputs': entries}
    path = destination / (kind + '.json')
    with path.open('x') as stream:
        json.dump(manifest, stream, indent=2)
    path.chmod(0o600)
    print(kind, hashlib.sha256(path.read_bytes()).hexdigest())
PY
```

Review the manifest and its inputs; retain its approved digest independently.
Then invoke the selected command with that digest, for example:

```sh
python3 scripts/calculate_dual_power.py \
  --inputs /private/example-power/regular.json \
  --inputs-sha256 "$APPROVED_REGULAR_SHA256" \
  --output /private/example-power/regular-output
python3 scripts/calculate_dual_balanced_power.py \
  --inputs /private/example-power/balanced.json \
  --inputs-sha256 "$APPROVED_BALANCED_SHA256" \
  --output /private/example-power/balanced-output
```

Each output contains one JSON model, seven CSV tables under their original
`data/` and `exports/` names, and `dual-power-execution.json` with source/input
and output digests. Inputs are bounded, non-symlink regular-file snapshots;
duplicate JSON keys and nonfinite numbers fail. Numerical assertions must be
enabled. The POSIX reader/writer requires descriptor-relative no-follow support.
The output's existing parent must be private and controlled by the caller.
The output directory is exclusive (0700), with 0600 files; an existing directory
is never overwritten. The shared bundle writer caps the complete output at
32 MiB. No model, figure, stored receipt, or other checkout file is updated.

`verify_dual_power.py` retains the original independent equations and checks,
with site expectations now supplied by a separate pinned approval under the
[routing input contract](ROUTING_INPUTS.md). Its `solve_dc` and `exact_partition`
imports remain valid. It does not automatically consume or approve these new
bundles. Other routing/decision commands use that same explicit contract;
historical checkout data remain separate. A fresh execution receipt is not historical provenance or
evidence of live operating conditions.
