# Private inputs for the connected legacy atlas pages

The three legacy page builders now render one explicit bundle. They do not read
tracked household data, discover sibling repositories, update a managed Canvas,
or run the historical verifiers. The calculation code and historical attachments
remain available; their presence does not qualify them as current results.

All three entry points (`build_atlas.py`, `build_dual_atlas.py`, and
`build_deep_review.py`) use the same full-bundle command contract:

```sh
python3 scripts/build_atlas.py \
  --inputs /private/atlas/inputs.json \
  --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --approval /private/atlas/approval.json \
  --approval-sha256 "$INDEPENDENT_APPROVAL_SHA256" \
  --output /private/atlas/new-render
```

Use Python with assertions enabled. The destination must be a new directory
outside this checkout, under a parent directory controlled by the operator.
POSIX directory descriptors and no-follow support are required. New directories
are mode 0700 and files mode 0600; existing paths are never overwritten. Review a
completed private bundle before separately opening or installing any page.
The renderer never installs its generated `.canvas.tsx` files.

## Input and approval contract

The input manifest has schema `house-fiber-atlas.legacy-atlas-inputs.v1` and three
fields: `files`, `attachments`, and `context`. `files` maps each logical role to an
absolute `path` and its `sha256`; `context` supplies the same pair for the narrative
and selector document. `attachments` is the exact ordered list of input roles to
include with the pages. Every role is a normalized relative path. Inputs and
ancestors must not be symlinks. The renderer reads and hashes each file once,
then uses those frozen bytes.

The separately approved document has schema
`house-fiber-atlas.legacy-atlas-approval.v1`, `file_sha256`, `context_sha256`,
`attachments`, and `expected`. Its hash must come from independent review, not
from the candidate renderer or a newly generated output. `file_sha256` covers
every role, not just the directly embedded model data. The context includes
captions, dated statements, source descriptions, selected report fragments, and selector identities; an
operator must review that those statements still describe the approved inputs.
Text substitution does not establish the truth of a new narrative.

`expected` supplies the approved `endpoint_ids`, `candidate_ids`, `camera_ids`,
`radio_names`, `dual_pair_count`, and `balanced_scenario_count`. These are checked
against the frozen inputs. Existing internal model assertions are also retained.
The required roles, six product names, and context key/type inventory are in
[`legacy_atlas_contracts.json`](../scripts/legacy_atlas_contracts.json).
The limit is 256 input roles, 32 MiB per input, a 256 KiB context, and 128 MiB total
input bytes. The final package, including directories, is limited to 256 entries,
depth eight, and 128 MiB. A generated page is limited to 16 MiB.

No input source file is executed. These are trusted private report inputs:
attachments can contain HTML, SVG, links, and embedded data. The renderer is not
a sanitizer for untrusted active content. Review the whole package before viewing
it in a browser. Template text slots distinguish HTML/JSX text, quoted attributes, JavaScript strings,
and JavaScript template fragments;
they cannot introduce another template substitution pass. Ordinary Python data
fields, including gallery captions, remain part of the trusted reviewed input.

## Historical evidence and fresh rendering

The six fresh products are `atlas.html`, `house-fiber-atlas.canvas.tsx`,
`single-switch-comparison.html`, `single-switch-comparison.canvas.tsx`,
`route-explorer.html`, and `route-explorer.canvas.tsx`. Their bytes and the actual
local renderer source hashes are recorded in `legacy-atlas-execution.json`.
This receipt describes rendering, not recalculation, field measurements, browser
qualification, or a successful full historical pipeline.

The input copies of `exports/verification.json`, `exports/deep-verification.json`,
and `exports/improvement-study-verification.json` are preserved without edits
under `historical/exports/`. Their normal link destinations contain an explicit
`pending` notice: the renderer did not perform current verification. Other
attachments retain their original bytes. `historical/attachment-provenance.json`
records their input hashes and distinguishes them from the six fresh products.
No old source digest is replaced with a current digest to make an assertion pass.

In the preserved baseline, `verify.py` succeeded, while `verify_deep_review.py`
failed on stale source attestation. That failure remains unresolved by this
rendering change. The tracked model/output files remain unchanged. The two verifiers now use
[explicit private snapshot inputs](LEGACY_ATLAS_VERIFICATION.md); their separate
results do not automatically replace these pending notices. Historical
verification requires the matching archived source and inputs; fresh end-to-end
verification requires separately regenerated dependencies and truthful new
receipts. Snapshot verification alone does not establish that freshness.

For a small dataset assembled entirely from fictional constants, see
[the example instructions](../examples/legacy-atlas/README.md). Its generated
approval is only a test/example authority, never an approval of private inputs.
