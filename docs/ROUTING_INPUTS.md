# Private routing calculations and independent verification

These offline commands require explicit inputs and an independently approved
selection: `calculate.py`, `calculate_dual.py`, `calculate_dual_balanced.py`,
`deep_route_analysis.py`, `deep_power_analysis.py`, `calculate_feeder_options.py`,
`calculate_decision.py`, `export_schedules.py`, `verify_dual.py`,
`verify_dual_power.py`, and `verify_power.py`.

They preserve the original shortest-path, allocation, electrical, schedule and
verification algorithms. They no longer read checkout data or execute a study
merely because another Python module imports them. The reusable electrical
functions remain importable. `deep_power_analysis.evaluate` requires an explicit
`source` voltage; the inventoried feeder caller supplies the approved reference.
No live network, equipment or installation is contacted or configured.

## Select inputs, then obtain a separate approval

Each command has an exact virtual input and output inventory in
[`scripts/routing_contracts.json`](../scripts/routing_contracts.json). A manifest
uses those virtual input paths as keys; each value supplies an absolute private
file path and the SHA256 of its exact bytes. `context` supplies the corresponding
operation's private context file and digest. The contract also lists the required
context and independent-check fields and their types. Context includes selected
locations, assumptions and preserved narrative. It is not executable Python.

The manifest has `schema: house-fiber-atlas.routing-inputs.v1`, a `command` matching
the script stem, `files`, and `context`. There are no default paths and no implicit
sibling checkout lookup. Preserve original JSON/CSV bytes, including their source
hashes; an unchanged snapshot is needed to replay historical calculations.

The reviewer separately provides an approval with
`schema: house-fiber-atlas.routing-approval.v1`, the same `command`,
`inputs_sha256` identifying that exact manifest, and `checks` containing the
independent expectations listed by the contract. Supply its SHA256 independently
of the candidate input package. The program neither generates this approval nor
accepts one referenced inside the candidate manifest. Do not derive expected
site counts from the data being checked: verify the inventory and expected values
against the preserved reference or another approved source first. Even a command
without fixed site-count checks requires a separately pinned selection approval.

For example, after reviewing the private files and their two independent pins:

```sh
.venv-atlas/bin/python scripts/calculate.py \
  --inputs /private/study/calculate-inputs.json \
  --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --approval /private/approvals/calculate.json \
  --approval-sha256 "$APPROVED_CHECKS_SHA256" \
  --output /private/results/new-calculate-run
```

Use a different approved manifest and new output directory for each command.
There is no command that silently promotes newly generated outputs into another
command's inputs. When intentionally changing an upstream dataset, review and
update all affected dependent source hashes and obtain new approvals. A series
of isolated historical replays is not proof of a fully regenerated pipeline.

## Output and failure boundaries

Inputs use the existing bounded, descriptor-relative, no-follow reader. JSON
with duplicate keys, nonfinite values, excessive expansion or unexpected fields
fails. Candidate references used as filesystem paths are limited to the declared
virtual inventory. Numerical assertions must remain enabled; `python -O` fails.
Files are read once into a frozen snapshot and their hashes are checked against
those bytes. The study executes in a temporary private workspace. The existing
private bundle writer creates an exclusive 0700 output directory and 0600 files;
its existing parent must be private and controlled by the caller. These POSIX
operations require descriptor-relative no-follow support. No existing result
directory is overwritten, and a failed study publishes no partial result bundle.

The bundle retains the declared `data/`, `exports/` and `research/` paths and adds
`routing-execution.json` with actual input, approval, executable-source and output
hashes. It does not claim historical execution. In particular, feeder reports
record the new code hashes when the new code runs. Preserved narrative can still
contain historical conclusions and old reproduction commands; these are not new
measurements, current installation approval or the current CLI contract.

Actual data, figures and historical studies are preserved in the private archive. Public consumers use explicit inputs; their logical role filenames remain unchanged. See [private reproduction](PRIVATE_REPRODUCTION.md) for reviewed path rebinding and provenance. Historical inputs do not become fictional when moved out of Git.

## Independent examples and tests

[`examples/routing`](../examples/routing) contains an independently invented
rectangle, two endpoints, a lower-level path and one candidate. It is not a
redacted version of the household geometry. Tests exercise it at two different
candidate positions and independently check lengths, allowance, rounding and
private output modes. They also cover separate approval binding, malformed
inputs, changed bytes, symlinks, unsafe references, bounded search, import-only
behavior and failure before publishing outputs.

```sh
.venv-atlas/bin/python -B -m unittest discover -s tests -p test_routing_inputs.py
```

## Service labels in schedule exports

The `export_schedules` context requires `service_entry_label` and
`service_termination_label` for the service-strand row's `from` and `to` cells.
These are plain text values written through the CSV writer; they cannot select
paths or alter routes. The strand identifier, medium, unknown-length marker and
passive-PON/no-Ethernet-switch qualification remain fixed.

Preserve the original context, manifest and approval. A changed context needs a
new reviewed manifest and a separately pinned approval for that exact manifest;
there is no fallback to an installation label embedded in source.
