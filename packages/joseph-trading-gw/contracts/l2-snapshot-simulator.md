# L2 snapshot simulator contract

This contract defines snapshot and bar simulator conformance and is publicly housed in `joseph-trading-gw`. The bar gateway passes the bar class; the tick kernel passes all vectors.

## Status

The current `joseph-trading-gw` release implements `close` and `next_open` and passes bar-004. The other bar policies (`typical` and resting limits) are added as their vector files are completed. Slippage uses binary floats in the current bar gateway; the rules’ six-decimal rounding is not yet implemented. The tick kernel has not run any vector.

## 4. Decision: ordering adjudication

**Verdict: adopt the intent, modify the mechanism.**

Ordering:

- `recv_ts` is the ordering and information clock.
- `event_ts` is never used to reorder.
- Raw row order (`source_row`) is the tie-break.
- Each replay filters to the configured contract set.

Modified:

- The simulator does not sort. It consumes the stream in the order the reader delivers it.
- Across the delivered stream, `recv_ts` must be non-decreasing, within a contract and across the
  merge. A regression is a hard input error.
- Within each step, `source_row` must be present on all snapshots or absent on all. File-local
  raw rows must have contiguous `source_row` ordinals (+1); gaps or repeats reject the affected
  step. No `source_row` ordering constraint applies across files, including equal values.
- For one file the reader preserves original row order; for multiple files it replays by
  `(recv_ts, source_row, filename)`. This is not a source guarantee.

Reasons:

- R1 One order per stream. The converter already fixes per-symbol `(event_ts, source_row)` order,
  rejects backward event time and restores `source_row` order after format-group normalization
  (streaming conversion). A simulator-side `recv_ts` sort would impose a
  second order on the same bytes whenever `recv_ts` regresses.
- R2 The guarantee does not cover the sort key. The source guarantees per-contract row order only.
  `recv_ts` monotonicity is an observation, not a commitment. A rule whose safety depends on an unguaranteed
  property is a latent silent rewrite. Fail-closed turns the same observation into a checked
  precondition at zero cost on current data.
- R3 `recv_ts` is the information clock by definition: the capture host's receipt time is the
  only time a replay can act on. `event_ts` is the exchange's stamp of what happened. Event-time
  ordering may place an event that was received later before events received earlier, which would
  expose it before it was receivable; that risk does not depend on the clocks' offset (R4).
- R4 The clocks are uncalibrated relative to each other. On both full file-days checked, `recv_ts`
  precedes `event_ts` on every row, so `recv_ts − event_ts` is not a latency
  measure and nothing may rely on it until a clock-offset authority is declared. Two days do not
  establish the cause or stability of the offset; the no-reorder rule rests on R3, not on this.
- R5 Row order is the committed tie-break. `source_row` is the file-level row offset, so
  `(recv_ts, source_row)` is a total order per file-day. Ties never occurred in the sampled days,
  so the tie-break is a robustness rule, not an active mechanism.

Late events:

- LE1 Event-time regression within a contract (`event_ts` earlier than the previous row). It never
  reaches the simulator: the converter rejects it. If a future source path does not, the reader
  must. The simulator itself ignores `event_ts` (A8), so a vector with such a regression produces
  the same output as one without. No buffering window: a window adds flush timing, nondeterminism
  and possible lookahead.
- LE2 Receive-time regression anywhere in the delivered stream (`recv_ts` earlier than the
  previous row, within a contract or across contracts). Hard input error: the context stops at
  that step, keeps the fills and rejections of earlier steps and emits nothing for the rejected
  step (no fills, no rejections, no resting changes). The merged stream must be globally
  non-decreasing, not only per contract, because a step is defined as a maximal run of equal
  `recv_ts`; a globally non-monotone delivery fails admission and is surfaced, not absorbed.
  The reader warns on intra-file receive regressions and delivers rows unchanged
  for a single file; the simulator rejects a regression rather than sorting it.
- LE3 Stale contract. A contract with no new snapshot keeps its last book. `max_staleness` is an
  explicit context parameter; once exceeded, the contract offers no liquidity until a new
  snapshot arrives.
- LE4 Cross-contract event-time lateness is not defined; this does not exempt cross-contract
  receive-time regressions from the global LE2 check.
- LE5 Order-key violation. Partial `source_row` presence in a step, or a gap, repeat or
  descending ordinal in the original rows of one file raises `ORDER_INVALID` with the same stop
  semantics as LE2. Equal ordinals from different files are valid. Validate continuity in original
  file order before filtering or multi-file sorting; delivered projected rows may have gaps. The
  adapter must provide file provenance and pre-filter continuity evidence to associate any
  violation with its affected step; the delivered schema alone does not establish that evidence.
  Absence of such evidence is not proof of continuity.

Cross-contract merge:

- M1 The reader preserves original row order for one file; for multiple files it replays by
  `(recv_ts, source_row, filename)`. Global non-decreasing `recv_ts` is an admission precondition,
  not a source guarantee; a delivered regression triggers LE2.

- M2 Snapshots sharing a `recv_ts` form one step, a maximal run of equal `recv_ts` in the merged
  stream. The context applies all of them first in `seq` order, then matches pending orders in
  submission order. Several snapshots of one contract in one step are applied in `seq` order: the
  last one defines the book and the budget, and fills carry its `seq` as `snapshot_seq`. Budgets
  are per contract.
- M3 Simultaneity across contracts and the order within a step are modeling assumptions; the
  source promises no global order.
- M4 Filtering to the configured contract set is a reader-side projection. It preserves relative
  order and never changes a timestamp.


## 6. Assumption set

| ID | Assumption | Consequence | Knob |
|---|---|---|---|
| A1 | Snapshot fidelity (book kind): five displayed levels, roughly 500 ms median cadence (observed, no SLA), no tick trades, no hidden or iceberg liquidity | Fills are bounded by displayed size; intra-interval dynamics are invisible | none |
| A2 | No queue position (book kind); bar-kind resting fills follow the public close-cross rule | Book resting-order timing is private; public book vectors do not exercise it | none |
| A3 | Fill price is the displayed level price (book walk); bar fills use the policy price and a resting bar limit fills at its limit price | No price improvement in book fills beyond the walk; no fee in the fill record | none |
| A4 | Budget is `floor(size × participation)` | Participation is the only throttle on size | `participation` (required) |
| A5 | The budget is replaced at every new snapshot or bar (baseline, D-2) | A strategy can refill each step; no cross-snapshot consumption algorithm is specified | none |
| A6 | Latency is a required context parameter with no default, non-negative; 0 means an order based on step k may fill at step k (D-3) | Exchange round-trip latency is ignored at 0, never by accident | `latency` (required) |
| A7 | The last snapshot persists until replaced; beyond `max_staleness` the contract offers no liquidity | Long gaps (illiquid contracts, lunch) create no fills from a stale book when the limit is set | `max_staleness` (required) |
| A8 | Dual clocks, uncalibrated: `recv_ts` is the sole ordering and admission clock; `event_ts` is informational; the clocks are not compared until a clock-offset authority is declared | No latency estimate from `recv_ts − event_ts`; the no-reorder rule rests on information availability, not on the offset | none |
| A9 | Delivered order: globally non-decreasing `recv_ts`; `source_row` all present or all absent per step; file-local raw ordinals contiguous before projection | A violation stops the run; simultaneity across contracts is a modeling assumption | none |
| A10 | A missing, zero, negative or empty level has zero size; an empty top of book on a side means no liquidity on that side | Sentinels never become prices or sizes | none |
| A11 | Exchange price limits from the snapshot or bar apply | Orders that would fill beyond the limit are rejected | none |
| A12 | Cumulative volume and turnover are not inputs to the public fill rule | Their interpretation is admitted for one format and product only and is as-of gated | none |
| A13 | Integer quantities, scaled-decimal prices, floor and half-up rounding, canonical encoding | Byte-level reproducibility | none |
| A14 | Bar fills follow the context's `bar_fill` policy and `slippage` (D-5) | The bar models are part of the public contract | `bar_fill`, `slippage` (required for bar kind) |
