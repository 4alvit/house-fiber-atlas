# Private radio snapshot import

Saved portal pages are private input. The importer parses MHTML locally without
executing HTML or contacting the network. Extracted AP names, locations, switch
descriptions and archive names can still identify an installation: the output
is private evidence, not a sanitized public example.

Create a private manifest outside the source checkout. This example uses a
fictional AP; supply the actual independently reviewed identity for your input:

```json
{
  "review_date": "2026-10-15",
  "archives": [
    {"path": "snapshot.mhtml", "expected_ap_name": "fictional-ap"}
  ]
}
```

Paths are relative to the manifest directory unless absolute. The list fixes
both the expected identity and output order. Duplicate paths or identities,
symlinks, unsupported/inconsistent radio widths and malformed inputs fail before
writing output. Limits are 32 archives, 16 MiB per archive and 64 MiB in total.
This parser retains its existing 20 MHz/80 MHz radio snapshot scope.

```sh
python scripts/import_mist_radios.py \
  --manifest /private/radio/import.json \
  --output /private/radio/new-snapshot
```

The output directory must be new, outside the current source checkout, with an
existing parent. It is created with mode 0700 and its two files with mode 0600:
`mist-radio-snapshot.json` retains the evidence schema and separate configured
and observed radio fields; `import-receipt.json` records the input manifest and
output hashes. Each AP record retains its original archive SHA256 and capture
timestamp. CLI output contains only the imported count.

The old `--input-dir` interface selected a fixed household inventory and wrote
into `source/`. It is intentionally replaced by this explicit manifest and output
directory. Existing stored reports and downstream readers are unchanged. Do not
copy new private output into Git; migrating those stored analyses and their
readers is a separate step.
