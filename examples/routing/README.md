# Fictional routing fixture

These four JSON files were constructed independently for the routing boundary
tests: a 4 × 4 rectangle, two endpoints, one candidate and a simple lower-level
route. They do not describe a real building. The old wall-comparison values are
explicitly zero placeholders used only by the historical comparison fields.

`tests/test_routing_inputs.py` creates the temporary manifest and the separately
chosen fixture approval. This is a test harness, not an approval generator for
operator data. For actual private runs, follow [the input and independent review
contract](../../docs/ROUTING_INPUTS.md).
