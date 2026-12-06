# L2 snapshot simulator vector classes and coverage

## 6. Classes and what each implementation must pass

| Class | Kind | Expected | Who must pass |
|---|---|---|---|
| exact | book | exact fills, rejections, error, digest | tick kernel only |
| exact | bar (daily and minute) | exact fills, rejections, error, digest | bar gateway first, then tick kernel |
| invariant | book or bar | named properties | tick kernel (all); bar gateway (bar) |

Book vectors are tick-kernel-only: the bar gateway has no tick scope.

Bar vectors are the bar-gateway-first class and cover all bar models:

- `close`: one level at the bar's close with size `volume`, filled at step A.
- `next_open`: one level at the next bar's open with that bar's `volume`, filled at A + 1.
- `typical`: one level at the next bar's `(high + low + close) / 3`, rounded half-up to six
  decimals, with that bar's `volume`, filled at A + 1.
- Budget in every policy: `floor(volume × participation)` of the bar filled against, shared across
  the orders of the context.
- Marketable limit: a buy fills immediately while the policy price is at or below its limit; the
  remainder rests.
- Resting limit: fills at its limit price at the first later bar whose close crosses the limit
  (buy: close at or below the limit), within the shared budget; checked at every step, in `orders`
  order.
- `slippage`: proportional on bar fills only (buy × (1 + s), sell × (1 − s)), rounded half-up to
  six decimals; both exchange price limits and order limits are checked on the slipped price. A resting limit
  uses its limit as the base price before slippage and may not fill beyond its order limit.

These rules make the bar models part of the public contract: changing one is a contract change.

## 7. Canonical encoding and digest

The fill stream is UTF-8 JSON Lines, one record per line, in matching order, fixed key order
`order_id, symbol, side, quantity, price, step, recv_ts, snapshot_seq`, no spaces, prices exactly
as the six-decimal strings of the snapshot, bar policy or limit price, `recv_ts` exactly as the
snapshot's string, quantities as integers, LF line endings. Rejections follow in the same stream
with key order `order_id, quantity, reason`. An input error is not encoded; after an error the
stream holds exactly the retained fills and rejections (section 5). `digest` is the lowercase hex
SHA-256 of that byte sequence, prefixed `sha256:`. Any implementation in any language reproduces
it without floating point. Each record, including the last, ends in one LF byte; an empty stream
contains no LF. Escape JSON strings with `\"` for quotation mark, `\\` for backslash,
`\b`, `\f`, `\n`, `\r`, `\t` for those controls, and lowercase `\u00xx` for other
U+0000–U+001F characters; encode all other Unicode scalar values directly in UTF-8, without
normalization or escaping `/`. Reject invalid Unicode scalar values.

## 8. Invariant checks (class `invariant`)

| Name | Params | Checks |
|---|---|---|
| `determinism_rerun` | `runs` | all runs produce the same digest |
| `budget_conservation` | none | no level budget below zero; fills per level never exceed the initial budget |
| `shared_budget` | none | for orders in one step, each fill is at most what earlier orders left |
| `no_fill_before_activation` | none | every fill's step is at or after its activation step |
| `byte_identity` | `reference` | output bytes equal the reference file's bytes |

## 9. Coverage plan

Legacy appendix fixtures are projected streams: omitted unselected raw rows account for gaps in
file-local ordinals. Fixture provenance assigns the rows in book-018 to the same file, making its
descending rows invalid; its earlier completed step remains intact. Other appendix fixtures must
have provenance and omitted rows compatible with their expected result. This interpretation does
not assert that the reader currently supplies continuity evidence or file identity in every delivered row.

Coverage plan. Full vector objects are provided in the vector files for book-003, bar-004,
book-014, book-015, book-016, book-017 (including its monotone-event-time control) and book-018.
All other rows remain planned. The bar gateway passes bar-004; the tick kernel has not run any vector.

| Complete vector | Appendix | Execution status |
|---|---|---|
| book-003 | A | Not executed |
| bar-004 | B | Passed by the bar gateway |
| book-015 | C | Not executed |
| book-014 | D | Not executed |
| book-016 | E | Not executed |
| book-017 and monotone-event-time control | F | Not executed |
| book-018 | G | Not executed |

For an independent digest check, save a complete vector object as `vector.json`, then run the
following command. `jq -c` emits compact JSON with one final LF per record; the object literals
select fields in the order specified in section 7. These examples contain ASCII strings only;
general string-escaping rules are specified in section 7.

```sh
jq -c '(.expected.fills[] | {order_id,symbol,side,quantity,price,step,recv_ts,snapshot_seq}), (.expected.rejections[] | {order_id,quantity,reason})' vector.json | sha256sum
```

| ID | Class | Kind | Proves | Assumptions |
|---|---|---|---|---|
| book-001 | exact | book | a market buy fills at the best ask | A1, A3 |
| book-002 | exact | book | a market buy walks levels; the remainder is cancelled | A1, A3 |
| book-003 | exact | book | two buys share one budget; the second walks deeper | A4, A5 |
| book-004 | exact | book | a new snapshot replaces the budget | A5 |
| book-005 | exact | book | a limit buy inside the spread fills at the displayed ask, not at its limit | A3 |
| book-006 | exact | book | an unmarketable limit rests; no fill now | A2 |
| book-007 | exact | book | a buy at or beyond the upper limit is rejected | A11 |
| book-008 | exact | book | missing levels are zero size; an empty side has no liquidity | A10 |
| book-009 | exact | book | two symbols in one step (equal `recv_ts`, ascending `source_row`); budgets independent; order within the step is deterministic | A9 |
| book-010 | exact | book | a stale symbol keeps its book; beyond `max_staleness` no fill | A7 |
| book-011 | exact | book | latency delays the fill to the later step | A6 |
| book-012 | invariant | book | determinism over two runs | A13 |
| book-013 | invariant | book | budget conservation and shared budget | A4 |
| book-014 | exact | book | same `recv_ts`, one contract, two snapshots: the last defines the book, the budget and `snapshot_seq` | A9 |
| book-015 | exact | book | a `recv_ts` regression inside one contract: `RECV_REGRESSION` at that step; earlier fills stand | A9 |
| book-016 | exact | book | a global regression across two contracts that are each monotone: `RECV_REGRESSION` | A9 |
| book-017 | exact | book | an `event_ts` regression inside one contract: no error, output identical to the normal case | A8 |
| book-018 | exact | book | equal `recv_ts` with descending same-file `source_row`: `ORDER_INVALID` | A9 |
| bar-001 | exact | bar | `close`: a buy fills at the close; the volume cap binds; the remainder is cancelled | A4, A14 |
| bar-002 | exact | bar | two orders in one bar share the budget | A4 |
| bar-003 | exact | bar | bar gateway and tick kernel produce identical bytes | A13 |
| bar-004 | exact | bar | `next_open`: the fill moves to the next bar's open under that bar's budget | A14 |
| bar-005 | exact | bar | `typical`: the (high + low + close) / 3 price with six-decimal rounding | A13, A14 |
| bar-006 | exact | bar | a resting limit fills at its limit price when a later close crosses | A14 |
| bar-007 | exact | bar | a marketable limit fills immediately at the policy price; the remainder rests | A14 |
| bar-008 | exact | bar | `slippage` moves the fill price; the price limit still rejects | A11, A14 |
| bar-009 | exact | bar | minute bars over several steps; `next_open` with no next bar is no fill | A14 |

## 10. Authoring rules and limits

- Synthetic data only: `SYN` symbols, invented prices and sizes, dates not tied to a source event,
  no source format names, no host paths, no issue links in the final public files.
- Expected outputs come from the reference implementation and are reviewed line by line. Changing
  an expected value needs a written rationale in the pull request, not just a regeneration.
- Every vector runs offline in milliseconds; no network, no clock.
- Passing the vectors proves conformance to the contract. It does not prove fill realism, tier
  qualification or any trading result (Part 1, section 7).
