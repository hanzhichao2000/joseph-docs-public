# Execution equivalence vectors

The [immediate record](immediate-001.md) is a versioned JSON record with `schema: 1`, an
`algorithm` id, a non-empty `cases` array and a `digests` mapping keyed by case name. Each unique
case has `name`, `input` and `expect`. The input has `order` (an order command), `decision_id`,
`leg` and `view` (null or an object with `as_of` and capability-keyed `rows`). The expectation
has either `child_orders` (submitted order commands, including their identifiers) or a `refusal`
substring. Each digest is the lowercase SHA-256 hex digest of the RFC 8785 canonical JSON
encoding of that case's `input`, not the entire case.

First save the JSON content of the published Markdown record byte for byte as
`immediate-001.json` (without the Markdown fence). Then call
`joseph_exec.vectors.run_vectors(Path("immediate-001.json"), "immediate")`, importing `Path`
from `pathlib`. The runner verifies the schema, algorithm id, nonempty cases, unique names and
input digests. Digests are computed from canonicalized parsed inputs, so equivalent JSON formatting
does not change them. For each case it constructs the planned order and view, opens the
named algorithm and runs it through the host. It compares submitted commands to `child_orders`, or
requires an `ExecutionRefused` message containing the expected substring. Other execution errors
fail the case. It returns the passing case names as `VectorResult` objects.

## Immediate cases

| Case | SHA-256 of input |
| --- | --- |
| market | `ed34965b578bf67b12c90e0fe3b1808ea4670da9b23abc9342c02648c8101191` |
| dependent | `bae73785bcc6c98964c82427a3ea7238e404be233e8b91c469984ce4ddde0615` |
| limit | `cf9e029c5759d2b03d6880bc984795adbfa9ad1f6869f3520d16fe495403f636` |
| close | `c2b7cb29c6fcda3752955385a835369c708c9fd51d976b5b3c883bd5f89d3f39` |
| roll-close | `f927e1167d040fd4a6e8be7412afa572c33f5a5868297621dea11046ab3091cf` |
| roll-open | `e5cdaf12097fa9577b73dfe91f680fcb6b8f9adc662f9fe2fd1daaff57db90f0` |
