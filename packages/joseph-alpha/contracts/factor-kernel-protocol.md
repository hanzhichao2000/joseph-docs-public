# Factor kernel protocol

A kernel declares its capability and computes factor columns from an Arrow table. A host supplies
one subject's rows to a backend; alpha does not own scheduling, data access or persistence.

## Capability and declarations

A frozen `Capability` declares `factor_id`, `algorithm_version`, `kernel_id`, parameters, source
columns, output columns and `context_mode`. The three non-empty identifiers form the dispatch
identity. A content-derived fingerprint identifies the complete capability. Parameters are fixed
on the kernel instance, sorted by name, and are scalar text, integer, finite float or boolean values.

`ColumnSpec` declares a name, canonical Arrow type string and nullability. `FactorOutputSpec`
declares a name, type, nullability and default (NaN or a constant). Output types are fixed-width numeric types; variable-width strings, lists and dictionaries are
rejected. Source column types in this version are limited to string, `timestamp[us]` and
fixed-width numeric types; composite types (list, struct, map) are rejected at construction.
Output names are unique and `end` is reserved for the coordinate column; a duplicate or
reserved output name is rejected at construction. A kernel exposes its
capability and `compute` over an Arrow table, returning an Arrow table of declared factor columns.

## Context and time

- `bounded` requires a `ContextWindow` of a non-negative integer number of leading bars before
  the current row. A row depends only on itself and that many preceding rows. Incomplete windows
  use the declared output default. Extra leading rows do not change overlapping results whose full
  windows are available in both runs. For a moving average of W bars including the current bar,
  the context is W − 1; the first W − 1 rows use the default.
- `incremental_state` has no context window. Within each call it advances from its initial state
  through the whole table in row order. No state carries across calls.

Rows are bar-close observations, identified by the mandatory `end` timestamp. A row's result may
use that row but never a future row. Input `end` values must be strictly increasing; backend order
verification is optional and off by default. With the same input and parameters on the same backend,
output is byte-identical across repeated calls and process boundaries.

## Recommended input

`BAR_SCHEMA` mirrors the market `Bar` fields in this order: `symbol`, `exchange`, `start`, `end`,
`open`, `high`, `low`, `close`, `adj_close`, `volume`, `open_interest`, `freq`, `extra`. Exchange
uses its enum's string value, timestamps use naive `timestamp[us]` with timezone convention owned by
the host, missing numeric values are NaN rather than null, and `extra` is a string-to-string map in
which a producer flattens any nested values. The schema is recommended, not required wholesale: a
kernel declares only the columns it needs, `end` remains mandatory, and extra input columns are
allowed and ignored unless declared. See [backend protocol](alpha-backend-protocol.md) for validation.

Incremental primitives, state carry and checkpointing are deferred; they are not part of this
protocol version.
