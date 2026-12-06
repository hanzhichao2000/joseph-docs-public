# L2 snapshot simulator test vectors

## 1. Purpose and constraints

A vector is one executable case: input snapshots, orders and the expected outcome. Any
implementation must be able to read the files. the bar gateway (daily and minute bars) passes
the bar-class vectors first; the tick kernel passes all of them. Constraints: public content
only (synthetic data, no source details, no host paths, no issue links in the final files);
byte-level reproducibility; and reviewable in a pull request.

| Format | Verdict | Why |
|---|---|---|
| JSON, one object per file | chosen | Universal parsers; diffable; decimals as strings stay exact |
| Parquet | rejected | Binary; needs a library; not reviewable |
| CSV | rejected | Five-level books and per-order expectations are nested |
| YAML | rejected | Parser variance; ambiguous scalar types |

Layout: `vectors/<vector_id>.json` plus `vectors/manifest.json`, which lists every vector with its
class and kind. Files are UTF-8, LF, two-space indented, keys in schema order, no trailing space.

## 2. Envelope

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-003-shared-budget-walk",
  "title": "Two buys share one budget; the second walks deeper",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["market", "walk", "shared-budget", "ioc"],
  "assumptions": ["A3", "A4", "A5", "A10"],
  "context": {},
  "snapshots": [],
  "orders": [],
  "expected": {}
}
```

- `class`: `exact` (expected fills, rejections, errors and digest are fully determined; match
  them exactly) or `invariant` (no single expected output; `invariants` lists named checks,
  section 8).
- `snapshot_kind`: `book` (five-level snapshots; tick kernel only) or `bar` (daily or minute bars; bar gateway
  and tick kernel), told apart by the `daily-bar` or `minute-bar` tag.
- `assumptions`: the IDs from Part 1 section 6 that the vector depends on, so a failure points at
  the assumption it implicates.
- `context`: `participation` (decimal string), `latency_ns` (integer, required, no default),
  `max_staleness_ns` (integer or null) and `symbols` (list); for the bar kind also `bar_fill`
  (`close`, `next_open` or `typical`) and `slippage` (decimal string, `0` for the baseline). No
  defaults: every vector states every field of its kind.

## 3. Snapshots

Book snapshot:

```json
{
  "seq": 0,
  "source_row": 10,
  "symbol": "SYN2601",
  "event_ts": "2026-01-05T01:30:00.200Z",
  "recv_ts": "2026-01-05T01:30:00.200513000Z",
  "asks": [["6320.000000", 1000], ["6320.200000", 500], ["6320.400000", 300], null, null],
  "bids": [["6319.800000", 900], ["6319.600000", 400], null, null, null],
  "last_price": "6320.000000",
  "upper_limit": "6912.000000",
  "lower_limit": "5728.000000"
}
```

- `seq`: position in the delivered stream. The context processes snapshots in `seq` order
  (Part 1, M1).
- `source_row` (optional, integer): synthetic file-local raw ordinal. Within a step it is present
  on all snapshots or absent on all. Raw ordinals must be contiguous (+1) within each file before
  filtering; gaps, repeats or descending rows in that file, or partial presence in a step, cause
  `ORDER_INVALID` before state mutation. Across files, equal or differently ordered ordinals are
  valid (Part 1, LE5). File identity and pre-filter continuity evidence are fixture provenance,
  not fields in the existing snapshot payload.
- Timestamps: ISO 8601 UTC strings; `event_ts` at millisecond and `recv_ts` at nanosecond
  precision, as in the source boundary. `recv_ts` is the step time; `event_ts` is informational
  (A8) and must not change any outcome.
- `asks` and `bids`: up to five `[price, size]` pairs, best level first. `price` is a six-decimal
  string; `size` is an integer number of contracts. An absent level is `null` (A10). Mapping raw
  sentinels to `null` is the reader's job, not the vector's.
- `last_price`, `upper_limit`, `lower_limit`: six-decimal strings; the limits are mandatory.
- Deliberately absent: cumulative volume and turnover (A12), source format, product, raw tags.
  Symbols are synthetic (`SYN` prefix); no real contract identifier appears.

Bar snapshot (kind `bar`):

```json
{
  "seq": 0,
  "symbol": "SYN2601",
  "recv_ts": "2026-01-05T01:31:00Z",
  "open": "100.000000",
  "high": "100.500000",
  "low": "99.800000",
  "close": "100.200000",
  "volume": 10000,
  "upper_limit": "110.000000",
  "lower_limit": "90.000000"
}
```

`recv_ts` is the bar's close time, the moment the bar becomes knowable. Prices are six-decimal
strings, `volume` an integer. Daily and minute bars share the schema; `source_row` is optional on
bars as well.

## 4. Orders and steps

```json
{
  "order_id": "o1",
  "symbol": "SYN2601",
  "side": "buy",
  "type": "market",
  "quantity": 120,
  "limit_price": null,
  "as_of": "2026-01-05T01:30:00.200513000Z",
  "submit_step": 1,
  "time_in_force": "IOC"
}
```

- `side` is `buy` or `sell`. `type` is `market` (requires `IOC` and a null `limit_price`) or
  `limit` (`IOC` or `DAY`).
- `as_of`: the `recv_ts` of the latest snapshot or bar the submitter had seen.
- `submit_step`: the 0-based index into the vector's steps (maximal runs of equal `recv_ts`), in
  `seq` order, at which the harness hands the order to the context: after that step's snapshots
  are applied and before its matching phase. This removes harness-scheduling ambiguity from
  determinism.
- Activation step A: the first step that is at or after both `submit_step` and the first step with
  `recv_ts >= as_of + latency`. With `latency_ns = 0` and `as_of` equal to the previous step's
  time, A is `submit_step` itself (A6, same-step fill).
- Fill step: in the book kind and in the bar `close` policy, the fill happens at A. In the bar
  `next_open` and `typical` policies it happens at A + 1; if A + 1 does not exist there is no
  fill and an `IOC` remainder is cancelled.
- Within a step, orders match in the order they appear in `orders` (Part 1, M2).

## 5. Expected outcome

```json
"expected": {
  "fills": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 100, "price": "6320.000000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 20, "price": "6320.200000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1}
  ],
  "rejections": [{"order_id": "o2", "quantity": 60, "reason": "IOC_UNFILLED"}],
  "resting": [],
  "error": null,
  "digest": "sha256:<64 hex>"
}
```

- `fills`: one record per (order, level), in matching order. `step`, `recv_ts` and `snapshot_seq`
  tie the fill to the step and to the book or bar it consumed; with several snapshots of one
  contract in one step, `snapshot_seq` is the last one. `recv_ts` is the snapshot's string, exactly.
  Every field is part of the canonical encoding (section 7).
- `rejections`: `{order_id, quantity, reason}`. `PRICE_LIMIT` and `UNKNOWN_SYMBOL` apply to the
  whole order; `NO_LIQUIDITY` applies when an order matched nothing because its side had no budget;
  `IOC_UNFILLED` applies to the cancelled remainder of an `IOC` order, with or without earlier
  fills. `quantity` is the quantity the reason covers (the order quantity, or the remainder).
- `resting`: `{order_id, quantity}` for each `DAY` remainder still open at the end.
- `error`: null, or `{code, seq, symbol}` when the context rejects the input at a step.
  `RECV_REGRESSION` (a `recv_ts` earlier than the previous row, within a contract or across the
  merge) and `ORDER_INVALID` (partial `source_row` presence in a step or file-local raw ordinal continuity violation). The run stops at
  that step before any matching. The rejected step contributes nothing: no fills, no rejections,
  no resting changes. `fills` and `rejections` list only earlier steps' records; `resting` lists
  the `DAY` remainders open at the last completed step, and orders that would have been submitted
  at or after the rejected step are not listed. `digest` covers exactly those retained fills and
  rejections, in the section 7 order.
- `digest`: SHA-256 over the canonical fill stream (section 7); every implementation must reproduce
  it. An `exact` vector with no fills and no rejections has the digest of the empty byte sequence.
- For `class: invariant`, `expected.fills` is absent and `expected.invariants` lists
  `{name, params}` entries from section 8.


Continued in [vector classes and coverage](l2-snapshot-simulator-vectors-2.md).
