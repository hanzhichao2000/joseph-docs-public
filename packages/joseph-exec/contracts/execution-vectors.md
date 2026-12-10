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
| market | `140e9db02228891d85146630a1aa67df60f9de2b90a262bf57feaa85efedb1be` |
| dependent | `3284c0fbfd7600e01f6a774d8d341fa6bc0c588e1d8548125ed882fe0ec0faa9` |
| limit | `83c53b7e1fddb0705b6b2ed25458c538eee1893bd90fc2d2e475406bb1f7ac07` |
| close | `ceb38a5b897871676a3ea896dd44cd18fa69347d6ea1b89ecb407a11ee1bed29` |
| roll-close | `714cd72454e38bc38c759a9ba071740ec935f6c782c2cb1c08e4a1e9fd75e7fa` |
| roll-open | `77b44d8a947f6b50ce13a5832a9889c83200c005a922f605a97c657309824b4e` |
