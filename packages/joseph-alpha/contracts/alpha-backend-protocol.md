# Alpha backend protocol

## Compute and validation

A `Backend` offers `compute(table, kernel, *, expected_identity=None)` for one kernel and one
Arrow table. Parameters belong to the kernel and cannot be overridden. A stateful kernel starts
from its initial state and processes the whole table in each call; no state carries between calls.

Before invoking the kernel, the backend compares the capability identity against the expected
identity only if one is supplied. It validates the existence, declared Arrow type and nullability
of each declared source column and requires a non-null timestamp `end`. Extra input columns are
allowed. Any failed input or identity validation prevents invocation.

After invocation, the backend validates output names and declared order, row count and each
column's type and nullability. Nulls in nullable outputs are replaced with their declared default;
nulls in non-nullable outputs are errors. NaN is a value, not a null, and is never default-filled.
Output consists of input `end` first, followed by the declared factor columns, in the same row
order and count as the input. Each fixed-width numeric factor column is combined to one chunk.
`to_numpy(table)` exposes numeric views sharing the Arrow buffers and preserves NaN.

## Errors and order

Validation raises `AlphaError` carrying a stable matchable code. Codes and applicable suffixes are:

- `kernel_identity_mismatch` for an identity mismatch.
- `source_column_missing:<name>`, `source_type_mismatch:<name>` and
  `source_nullability_mismatch:<name>` for source validation.
- `output_schema_mismatch:<factor_id>`, `output_row_count_mismatch:<factor_id>`,
  `output_type_mismatch:<name>` and `output_nullability_mismatch:<name>` for output validation.
- `source_order_violation:end` when enabled order validation finds duplicate or decreasing ends.
- `output_name_invalid:<name>` when a capability declares a duplicate output name or the reserved
  coordinate name `end`; raised at construction.

`ReferenceExecutor(strict_order=False)` is the reference backend. Order checking is opt-in and
precedes kernel invocation; with checking off, strictly increasing `end` remains the host's
precondition. A backend may substitute a same-identity implementation only if it passes the same
public equivalence vectors. A kernel's computation is pure in its input table and parameters.

## Equivalence vectors

At least one frozen public vector is published; a backend is admitted only after passing every
published vector. `run_vectors(vectors_dir, backend, kernels)` accepts public or independently
held vector directories and a mapping from identity triples to kernels. Each JSON vector records
identity, parameters, input schema and arrays, expected output, capability fingerprint and a tier
per output column. The runner resolves the identity, checks parameters and fingerprint, then calls
`backend.compute(table, kernel, expected_identity=identity)`.

Before each backend call the runner itself checks that `end` is strictly increasing, failing with
`source_order_violation:end` on duplicate or decreasing ends without invoking the backend. It
does not rely on a backend order setting or add an interface to `Backend`.

The `exact` tier compares values and NaN positions exactly, distinguishing null from NaN;
`abs:<tol>` compares using the stated absolute tolerance. The runner reports results and raises
`VectorMismatch` for vector failures. A missing vectors directory fails with `vectors_dir_missing:<path>` and a directory without vectors
fails with `vectors_dir_empty:<path>`; zero vectors never admit a backend. The public vectors ship
inside the package, so an installed wheel runs them with `vectors_dir=None`. Private vectors need not enter the public package.
