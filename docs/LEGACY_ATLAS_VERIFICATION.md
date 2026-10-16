# Explicit verification of a private snapshot

`verify.py` and `verify_deep_review.py` now read only explicitly supplied private
files. They require a pinned input manifest and a separate pinned approval of
those bytes, expected values, logical source bindings and directory membership.
The input manifest is not its own approval. Keep both files outside Git.

```sh
python scripts/verify.py \
  --inputs /private/verification/inputs.json \
  --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --approval /private/verification/approval.json \
  --approval-sha256 "$APPROVED_EXPECTATIONS_SHA256" \
  --output /private/results/basic-verification

python scripts/verify_deep_review.py \
  --inputs /private/verification/inputs.json \
  --inputs-sha256 "$APPROVED_INPUTS_SHA256" \
  --approval /private/verification/approval.json \
  --approval-sha256 "$APPROVED_EXPECTATIONS_SHA256" \
  --output /private/results/deep-verification
```

Each output directory must be new and outside the checkout. A successful run
writes the original numerical verification result plus
`verification-execution.json`, binding the actual verifier sources, input bytes,
expectations and mode. Directories use mode 0700 and files 0600. The parent
location remains the caller's responsibility. Failed checks do not publish a
passed result or a partial output directory; an existing directory is preserved.
The CLI reports a generic failure rather than printing private assertion values.
Python optimization (`-O`) is rejected because the checks use assertions.

## Manifest and approval

The manifest schema is `house-fiber-atlas.legacy-verifier-inputs.v1`:

- `mode`: `current-baseline` or `historical-source-variant`.
- `files`: normalized relative logical names mapped to absolute private `path`
  and `sha256` bindings. No file is discovered from the checkout or a sibling.
- `context`: absolute private path and digest for the expected-value object.
  Required keys and types are in `scripts/legacy_verifier_contracts.json`.
- `directories`: exact membership of `figures`, `review-figures` and
  `thermal-figures`, including empty lists where appropriate.
- `attestation_roles`: exact report source-reference names mapped to a logical
  file role. The old implicit `data/` fallback is an explicit reviewed mapping.

The separate `house-fiber-atlas.legacy-verifier-approval.v1` object contains
`mode`, `file_sha256`, `context_sha256`, `directories` and `attestation_roles`.
All must agree with the manifest. Expected identities, counts and reference
values come from independent review; do not infer them from an output merely to
make its checks pass. Examples generate an approval only for their fictional
fixture, not for private inputs.

The deep verifier compares its Canvas input to the explicitly approved
`explicit-companion.canvas.tsx` role. It never reads or writes a global Canvas.
It does not execute that file or any supplied source file. Source files used in
attestations are hashed as data.

## Historical results and current evidence

The preserved mixed-era baseline passes the basic verifier and fails the deep
verifier on a stale producer-source digest. That remains a required failure.
Its reports and digests are not edited. The separate historical variant uses
exact archived bytes for the two producer-source roles; all other input bytes
and original expected values remain identical. Passing that supplied historical
snapshot does not qualify a newly generated pipeline or a live installation.

The modes select the declared evidence scope, not different assertion strength.
Both execute the same numerical, consistency and source-attestation checks.
Unknown or mismatched source references fail. If an exact historical source is
unavailable, keep verification blocked rather than selecting a similar file.

The [renderer](LEGACY_ATLAS_INPUTS.md) still preserves old passed receipts under
`historical/` and writes pending notices at their normal links. This verifier
writes a separate result directory; it does not automatically replace those
notices. A fresh end-to-end qualification requires separately reviewed actual
producer executions and their dependency chain. This adapter does not interpret
producer execution receipts, regenerate dependencies or certify their freshness.
Neither mode claims field measurements, installation safety, RF coverage or
commissioning.

The original route solver, geometry tolerances, voltage references, conservation checks and all 162 assertions are retained. Bounds reject excessive file sizes, JSON expansion, geometry work and image dimensions before expensive verification. Private source/model/output files remain in the versioned archive; [private reproduction](PRIVATE_REPRODUCTION.md) preserves their exact bytes and separate historical identities.

For independent small route and electrical examples, see
[the fictional fixture](../examples/legacy-verification/README.md).
