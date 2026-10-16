# Private archives and reproducible snapshots

The public tree contains reusable code, contracts, methods and independently fictional examples. Actual source plans, captures, inventories, scenario models, reports, drawings, schedules and dated research records are preserved outside Git. They are not replaced by fictional files under the old historical names.

Keep a versioned private package containing the exact source bundle, data and report tree, all input manifests, separately approved expectation files, and a manifest of file hashes and original Git modes. Restrict the package directory to its operator and keep files private. Maintain an independently verified backup; an archive filename alone is not evidence of recoverability.

Restoration must preserve the relative attachment tree. Verify archive membership and each file hash before use, and confirm that the source bundle restores its advertised commit and tree offline. Do not follow archive symlinks, overwrite an existing workspace or run archived source merely to inspect it. A restored historical source is evidence with its original version, not the current executable by default.

## Selecting approved inputs

Use the command's existing documented input contract. The geometry, design, radio import and direct power commands take explicitly selected files; later study/report commands require pinned manifests, and some also require a separate pinned approval of expected values and membership. Do not imply that every API has the same approval schema.

To relocate an approved package, preserve data bytes and expectations. Change only the selected file paths in a new manifest, review that path map, and independently pin the new manifest. Keep the previous manifest and approval. Never generate expected values from a candidate output merely to make verification pass.

Logical names such as `data/results.json` identify roles within a supplied snapshot. They are not instructions to recreate private files in the public checkout. The same applies to source-attestation roles: hash the exact approved source bytes as data, without executing input-provided code or substituting a similar current file.

Write each run to a new external output directory using the existing command. Review the execution receipt and relative attachment closure there. Local HTML and Canvas source remain private; no command in this workflow installs a global Canvas or publishes the package.

## Historical evidence and new execution

Historical receipts retain their original source and output hashes, including failed or superseded studies. Do not rewrite those hashes to label an old output current. Where an exact historical producer is available, preserve it under its own version and select it explicitly for an approved historical snapshot.

The retained mixed-era baseline passes basic verification and fails deep verification on a stale producer digest. The separately approved snapshot containing the exact archived producer bytes passes its historical checks. These are distinct results. A missing exact source keeps the corresponding claim blocked.

The [legacy renderer](LEGACY_ATLAS_INPUTS.md) preserves old receipts under `historical/` and creates pending notices at normal verification links. The [snapshot verifier](LEGACY_ATLAS_VERIFICATION.md) writes a separate result directory; a successful run does not automatically replace pending notices or qualify a fresh producer chain. A new end-to-end claim requires actual ordered producer executions, their inputs and receipts, and explicit reviewed dependency bindings.

Public fictional fixtures exercise interfaces and independent arithmetic. They are neither transformed floorplans nor substitutes for real commissioning. This source extraction does not assert that repository history, hosting metadata or every external copy is public-ready.
