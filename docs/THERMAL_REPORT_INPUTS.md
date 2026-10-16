# Private thermal report packages

The two HTML/Canvas builders and two report verifiers read an explicit, pinned
input manifest. They do not discover repository files, import sibling projects,
fetch URLs, execute attachments, or write into a global Canvas directory. Keep
both the inputs and generated reports private: drawings, documents and model
outputs can still identify an installation. This interface does not sanitize
those datasets or qualify an engineering installation.

## Prepare and review inputs

Use schema `house-fiber-atlas.thermal-report-inputs.v1` with these fields:

- `files`: logical relative filename to `{ "path": "/private/absolute/file", "sha256": "..." }`.
  Supply both studies' JSON models, CSV exports, referenced documents and the
  selected report files. Each file is a regular file reached without symlinks.
- `attachments`: explicit list of `files` to include in the report package.
  Supply the complete local-link closure and selected directory members. There
  is no automatic recursive copy. All relative links in HTML, Markdown and SVG
  attachments must resolve within the enumerated package.
- `directories`: exact member lists for `figures`, `review-figures` and
  `thermal-figures`. Empty lists are allowed when no report links to that folder.
- `source_files`: provenance identifier to the same absolute-path/digest pair.
  Every `source_sha256` reference in the report models must have a binding.
  Identifiers are opaque; even a historical `../...` reference is never followed
  as a path. These bytes are checked, not executed or automatically attached.
- `context`: path/digest pair for the narrative JSON. Its `thermal` fields are
  `owner_use`, `winter_observation`, `existing_pipe_html`, `existing_pipe_canvas`,
  `partition_location` and `purchase_record`. Its `improvement` fields are
  `owner_use_html`, `owner_use_canvas`, `stock_html`, `stock_comparison`,
  `stock_canvas`, `stock_heading` and `network_note`. All are bounded plain text,
  escaped for their HTML/JSX position. They cannot supply executable templates.
- `expected`: independently reviewed geometry/count expectations, also pinned.
  Fields are `heater_floor_point_xyz_m` (three numbers), `loop_geometry_m`,
  `loop_planning_cut_m`, `collector_planning_cut_total_m`,
  `common_pair_planning_cut_m`, `room_routes`, `rooms`, and `forbidden_text`
  (a list of private strings that must not occur in the report). Do not derive
  these expectations from the output being tested.

The manifest is limited to 512 KiB. There are at most 256 logical input files
(32 MiB each) and 128 provenance bindings (64 MiB each); total frozen input bytes,
including the two 128 KiB context files, cannot exceed 128 MiB. JSON has bounded
nesting and expansion. The separate report writer permits at most 256 files and
directories combined, depth eight and 128 MiB. These limits do not change the
smaller figure-bundle interface.

Record the manifest digest independently after review. Preserve original inputs
and their provenance. A stale historical `source_sha256` is a verification
failure; do not replace it merely to make a new verifier pass. Current builder
and verifier hashes are recorded separately from historical model provenance.
The already stored reports and verification JSON in the repository are historical
records, not evidence that a current command passed.

## Build into a new private directory

```sh
python3 scripts/build_thermal_study.py \
  --inputs /private/reviewed/report-inputs.json \
  --inputs-sha256 "$APPROVED_REPORT_INPUTS_SHA256" \
  --output /private/results/new-thermal-package

python3 scripts/build_improvement_study.py \
  --inputs /private/reviewed/report-inputs.json \
  --inputs-sha256 "$APPROVED_REPORT_INPUTS_SHA256" \
  --output /private/results/new-improvement-package
```

Each command freshly renders only its own HTML and Canvas pair. Other attachments
are copied as historical inputs, with their exact hashes in
`historical/attachment-provenance.json`. In particular, an attached other study
is not freshly rebuilt by this command. The old two verification receipts are
preserved under `historical/exports/`; their original output names contain an
explicit pending record. The new improvement page's current-verification link
remains disabled. Fresh rendering alone cannot change pending into passed.

The output directory must not exist. The writer creates private directories
(0700) and files (0600), refuses symlink parents, and removes only its own
unchanged entries if writing fails. Unexpected replacement files are preserved.
Use a POSIX system with directory-relative, non-following file operations. The
caller supplies the new directory's existing parent; protect that parent from
untrusted concurrent writers.

## Verify a selected generated pair

Prepare a separate reviewed manifest that binds the generated study's HTML and
Canvas under the same logical names, while retaining its reviewed model,
attachment, context and provenance inputs. Bind the actual generated bytes,
not an older report. Then use a new output directory:

```sh
python3 scripts/verify_thermal_study.py \
  --inputs /private/reviewed/generated-thermal-inputs.json \
  --inputs-sha256 "$APPROVED_GENERATED_INPUTS_SHA256" \
  --report-root /private/results/new-thermal-package \
  --output /private/results/new-thermal-verification
```

Use `verify_improvement_study.py` for the other pair. `--report-root` supplies only
the original presentation-link base for the in-memory rebuild comparison; it
does not cause filesystem reads. Verification first reproduces the HTML and
Canvas with the current builder, then runs the model, geometry, conservation,
CSV, source-digest and link assertions. Python optimized mode is rejected.
Failure produces no success receipt and does not change the report package.
Success writes a separate receipt binding the current code, all selected inputs
and generated report bytes. Importing or displaying the Canvas, physical
commissioning and any later promotion remain separate operations.

## Additional installation observations

The `thermal` context also requires `footprint_observation`, `heater_placement`
and `heater_air_arrangement`. These are bounded plain text, escaped by the same
HTML/JSX interpolation as the other narrative fields. They record the selected
private observation; the renderer does not infer an area or validate an installed
air arrangement. Existing engineering limits and uncertainty warnings remain.

Preserve the old context, manifest, attachments and receipts. Review a separate
updated context and manifest before using the new source; missing fields fail
before report generation. When using a freshly generated layout, explicitly
bind its actual files in a separate report manifest and retain the historical
provenance. An isolated replay of old attachments is not a fresh pipeline proof.
