# Fictional legacy atlas inputs

This fixture is built from a small rectangle, six fictional endpoints, two switch
groups, and five fictional radios. It does not read tracked household geometry,
private profiles, or sibling repositories. Placeholder attachments and captions
exercise packaging; they are not measured data or a commissioned design.

```sh
python3 examples/legacy-atlas/make_fictional_inputs.py \
  --output /private/atlas/fictional-inputs
```

The command prints the two manifest paths and digests. Pass them explicitly to
any of the three legacy page entry points, using a different new output path:

```sh
python3 scripts/build_atlas.py \
  --inputs /private/atlas/fictional-inputs/inputs.json \
  --inputs-sha256 "$FICTIONAL_INPUTS_SHA256" \
  --approval /private/atlas/fictional-inputs/approval.json \
  --approval-sha256 "$FICTIONAL_APPROVAL_SHA256" \
  --output /private/atlas/fictional-render
```

The generated approval is deliberately tied to the fictional fixture. Production
approval must be independently reviewed; never use this generator to approve a
candidate's private output. All three entry points render the complete six-page
bundle. No global Canvas is written. The fixture tests report generation and
private packaging, not browser execution or a full recalculation pipeline.

See [the input and historical-evidence contract](../../docs/LEGACY_ATLAS_INPUTS.md).
