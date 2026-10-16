# Explicit private ventilation inputs

The four ventilation commands use independently pinned private inputs and write
new private output bundles. They retain the original fixed numerical scenarios,
route geometry algorithms, plotting styles and verification assertions. Stored
household data, figures and historical receipts in this repository are separate;
these commands do not update them or establish their current validity.

Use a protected parent directory. The existing POSIX descriptor-based reader
refuses symlink input components; the bundle writer creates new directories with
mode 0700 and files with mode 0600. Existing destinations are refused. Review each
input and keep its approved digest separately from the file being checked.

## Manifest and commands

A manifest has exactly `schema`, `command` and `inputs` fields. Its schema is
`house-fiber-atlas.ventilation-inputs.v1`. Every entry in `inputs` has an absolute
`path` and its exact lowercase `sha256` digest. Each command requires `context`
and `expected`, plus these role files:

- `analysis`: `architecture`, `ventilator`.
- `layout`: `architecture`, `design`, `furniture`, `study`.
- `circuits`: `model`.
- `verification`: `model`, `architecture`, `ventilator`, `study`, `research`,
  `sensible`, `pressure`, `flow`, `transfer`.

`context` describes the site assumptions, placements, selectors and explanatory
text. `expected` independently binds the approved area, anchor, terminal geometry
and branch totals. The fictional files in `examples/ventilation/` demonstrate the
schemas without supplying the original installation. Their rectangular model
and terminal positions are independent test inputs, not installation advice.

The circuit drawing uses `analysis.ventilator_proposed_supply_rooms` for its four
room captions, capitalizing only each caption's first character. Its fixed
positions are schematic, not room coordinates. The `circuits` object requires
`placement_caption`, `intro_caption`, `air_recovery_title`,
`air_recovery_caption` and `room_ventilation_caption`; selection and purchase
status belong in these reviewed private captions.

Before upgrading an older context, preserve its original bytes and create a new
private copy with the four additional narrative fields. Review the text, then
approve the new context digest and each manifest that references it. All four
commands validate the complete context, so an older context missing these fields
is rejected before computation or output creation. There is no automatic fallback
to an installation's previous captions. Do not overwrite an existing operator
context or use fictional example text as evidence of a real installation.

```sh
python3 scripts/analyze_ventilation.py \
  --inputs /private/analysis-inputs.json --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --output /private/new-analysis
python3 scripts/render_room_ventilation_layout.py \
  --inputs /private/layout-inputs.json --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --output /private/new-layout
python3 scripts/render_air_circuits.py \
  --inputs /private/circuits-inputs.json --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --output /private/new-circuits
python3 scripts/verify_ventilation.py \
  --inputs /private/verification-inputs.json --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --output /private/new-verification
```

Approve the distinct digest for each manifest before running its command. The
four examples above use the same shell variable name for that command's approved
digest; they are not a ready-to-run batch.

The analysis writes its JSON model and four CSVs. Layout writes its JSON model,
route CSV and SVG/PNG. Circuits writes its SVG/PNG. Verification writes one
verification receipt. Each bundle also contains `ventilation-execution.json`,
binding the frozen input roles, current source bytes and resulting output bytes.
The internal temporary tree contains only explicitly selected inputs and current
trusted source copies used for provenance; input files are never executed.

## Deliberate promotion and interpretation

A new analysis is not automatically selected by another command. Review it, then
explicitly point the circuit and verification manifests at that JSON. The
verification manifest must select matching CSVs and source inputs. A stale source
digest, changed geometry or changed numerical CSV cell fails; an earlier passed
receipt is not accepted as evidence for new inputs.

The furniture file is an explicit operator input. No sibling project, global
Canvas directory, running service or network endpoint is consulted. Figures and
calculations retain the existing limitations: assumed dimensions and duct paths,
unidentified ventilator performance, no field airflow or product qualification,
and no permission to install equipment. Existing broader report builders remain
separate consumers; they must receive reviewed files through their own manifests.

Run the focused tests with:

```sh
python3 -m unittest discover -s tests -p test_ventilation_inputs.py -v
```
