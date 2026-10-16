# Fictional snapshot verification

This fixture contains a 3–4–5 horizontal route, a 2 m rise and a 1 m drop:
8 m geometry, 9.8 m after the independently specified allowance and slack,
rounded to 10 m. Its independent electrical case is 24 V across a 2 ohm feeder
at 1 A: 22 V at the load, 22 W delivered and 2 W lost. No household files or
calculation driver are read to construct these expectations.

```sh
python examples/legacy-verification/make_fictional_inputs.py \
  --output /private/new-fictional-verification-inputs
```

The command prints the input path, input digest, approval path and approval
digest. Supply them to either verifier using the CLI documented in
[explicit snapshot verification](../../docs/LEGACY_ATLAS_VERIFICATION.md), with
a different new output directory for each run.

The emitted approval is a test/example authority only. Its independent constants
are not approval for real private data. The fixture tests actual geometry,
source-attestation, electrical, HTML/Canvas consistency and file checks, but is
not a physical installation or a qualification of all production scenarios.
