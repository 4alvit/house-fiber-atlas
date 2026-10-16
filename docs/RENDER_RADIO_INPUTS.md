# Private render and radio inputs

The six render/radio commands require explicitly selected private input files and a
separately approved manifest. They no longer read the checkout's stored model or
write its figures, CSV files or research reports. Existing stored reports remain
historical material, including their dated reproduction text.

Use `--inputs /private/inputs.json --inputs-sha256 APPROVED_INPUT_SHA256
--approval /private/approval.json --approval-sha256 APPROVED_APPROVAL_SHA256
--output /private/new-result` with one of:

- `scripts/render_figures.py`
- `scripts/render_power_figures.py`
- `scripts/render_dual_figures.py`
- `scripts/render_deep_review.py`
- `scripts/analyze_mist_placement.py`
- `scripts/build_mist_radio_review.py`

The input manifest has schema `house-fiber-atlas.render-radio-inputs.v1`, a
`command` matching the script name without `.py`, an `inputs` object mapping the
exact logical file roles to `{ "path": "/absolute/private/file", "sha256": "..." }`,
and one `context` entry in that same form. The allowed roles, output names and
context types are listed in `scripts/render_radio_contracts.json`.

A context document has schema `house-fiber-atlas.render-radio-context.v1`, the
same `command`, and its `values`. These contain the approved plot annotations,
site selectors, frame bounds and scenario-specific labels. They are private
inputs, not new measured results. Keep narrative facts consistent with the
chosen scenario; the drawing code cannot establish their physical truth.

The separate approval document has schema
`house-fiber-atlas.render-radio-approval.v1`, the same `command`, an
`inputs_sha256` map, `context_sha256`, and `expected`. An operator or reviewer must
approve these bytes independently; do not generate approval from an unreviewed
candidate merely to make it pass. For the two radio commands `expected` also
specifies `radio_names`, `endpoint_ids`, `cochannel_pairs`, and
`overlapping_pairs`. Other commands use an empty `expected` object.

The radio model deliberately keeps its original five-radio, five-endpoint,
20/80 MHz and two-pair assumptions, its 120 permutations and independent 15
geometric partitions. Other radio inventories require a separately reviewed
model change. Both bands must be enabled on all five radios. The three DFS and
two non-DFS identities in the analyzer context, and in an input placement
summary and schedule, must match the explicit capture flags. These checks do
not infer regulatory validity from channel numbers. Observed radios must not
claim a measured room assignment. The
proposed assignment remains a model result, not a live configuration change or
an RF coverage guarantee.

All bytes are read and hashed once through the existing no-symlink private
reader before computation. Output uses the existing exclusive bundle writer:
new directories have mode 0700, files 0600, and existing output is not replaced.
Use a parent directory protected from other writers. Each command adds
`render-radio-execution.json` with the input, approval, actual executing source
and output digests. No network acquisition, deployment or global Canvas write
is performed. Matplotlib's local font queries and cache generation may occur.

For a fresh radio chain, first run `analyze_mist_placement.py`, then explicitly
select its produced `data/mist-placement-analysis.json` as the report input and
obtain approval for that new manifest. The report verifies the placement's
source digests. Do not mix a new source snapshot with an old derived report, or
rewrite an old digest to conceal that mismatch.
Only the three declared data-source roles are accepted in that attestation;
their digests must match the separately approved input bytes. It cannot name
arbitrary filesystem paths or authorize its own replacement source. Staged
source files are hashed as provenance, never executed as input-provided code.

The [HTML/Canvas builders](LEGACY_ATLAS_INPUTS.md) and [snapshot verifiers](LEGACY_ATLAS_VERIFICATION.md) also select explicit private inputs. A stored report with a mismatched source attestation must still fail verification. Preserve its historical producer bytes separately; these commands do not establish a fresh end-to-end qualification.

## Fictional example

`examples/render-radio/make_fictional_inputs.py --output /private/example-inputs`
creates a synthetic straight-line room and five radios with an explicit example
approval. It is not a site approval template or a copy of any actual capture.
Use the printed paths and digests with `scripts/analyze_mist_placement.py` and a
new private output directory. The fixture's labels and axes are intentionally
generic; its geometry exercises the actual independent distance calculation.
