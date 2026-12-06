# L2 snapshot simulator semantics

## 5. Contract semantics

Execution context. One context is one replay session with a fixed configuration: contract set,
participation, latency, `max_staleness`, horizon; for the bar kind also `bar_fill` and `slippage`.
Every order submitted into the context shares it.

Step protocol. For each step, the maximal run of equal `recv_ts` in the merged stream:

0. Validate the whole step for global receive-time regression, partial `source_row` presence,
   and any file-local continuity violation reported by the pre-filter check (LE5), before any
   state mutation or matching; reject the entire step on error.
1. Apply every snapshot of the step, in `seq` order: replace the contract's book and re-derive
   its budget. For one contract with several snapshots, the last one wins.
2. Advance the context clock to that `recv_ts`.
3. Activate the orders whose effective time (`as_of + latency`) has been reached, in submission
   order.
4. Match each active order against its contract's book under the remaining budget; emit fills and
   decrement the budget.
5. Leave resting orders pending until cancelled or the horizon ends.

Orders in: `{order_id, symbol, side, type, quantity, limit_price, as_of, submit_step,
time_in_force}`. `as_of` is the `recv_ts` of the latest snapshot the submitter had seen.
`submit_step` is the step at which the harness hands the order to the context (after that step's
snapshots are applied, before its matching phase); it removes harness-scheduling ambiguity from
determinism. `time_in_force` is `IOC` for market orders and `IOC` or `DAY` for limit orders.

Fills out: one fill record per (order, level): `{order_id, symbol, side, quantity, price, step,
recv_ts, snapshot_seq}`; every field is part of the canonical encoding and the digest. Rejections
carry `{order_id, quantity, reason}` with reasons `PRICE_LIMIT`, `NO_LIQUIDITY`, `UNKNOWN_SYMBOL`,
`IOC_UNFILLED`. Input errors carry `{code, seq, symbol}` with codes `RECV_REGRESSION` and
`ORDER_INVALID`. No commission or margin: the fill record is the matching output only.

Book-kind matching rule (the public reference rule):

- A buy takes ask levels priced at or below its limit (a market order has no limit), in level
  order, until the order or the budget is exhausted. A sell mirrors on bids.
- Quantity at a level is `min(order remaining, budget at level)`; the budget decreases by the fill.
- Price is the level's displayed price. A buy never fills at or above `upper_limit` and a sell
  never at or below `lower_limit`; such an order is rejected.
- The unfilled remainder of an `IOC` order is cancelled; a `DAY` remainder rests. When a resting
  order fills is the queue model's decision. The public contract only bounds it:
  price at or better than the limit, quantity within the budget.

Bar-kind matching rule:

- A bar is one price level with size `volume`. The price and the fill step follow the context's
  `bar_fill` policy: `close` fills at the activation step at that bar's close; `next_open` and
  `typical` fill at the step after activation, at that bar's open or at
  `(high + low + close) / 3` rounded half-up to six decimals. If that later step does not exist
  there is no fill and an `IOC` remainder is cancelled.
- The budget is `floor(volume × participation)` of the bar filled against, shared across the
  context like any other budget.
- A limit order's marketable part fills immediately (buy: policy price at or below the limit); the
  remainder rests. A resting limit fills at its limit price at the first later bar whose close
  crosses the limit (buy: close at or below the limit), within the shared budget.
- Proportional `slippage` applies to bar fills only: buy price × (1 + s), sell price × (1 − s),
  rounded half-up to six decimals. Both exchange price-limit and order-limit checks run on the slipped price; a resting limit uses
  its limit as the base price before slippage and must not fill beyond its order limit.

Liquidity budget:

- B1 Unit: remaining contracts per (contract, side, level).
- B2 Initial value at each snapshot or bar: `floor(size × participation)`. The integer floor is
  mandatory for determinism; small sizes with low participation can yield zero.
- B3 One ledger per execution context; every order in the context draws from it.
- B4 Each fill decrements the level it touched.
- B5 A new snapshot or bar for a contract replaces that contract's budget (baseline, D-2).
- B6 Budgets are per contract; one ledger is not one pool.
- B7 Upper bound. No implementation fills more than this rule allows. Private models may only
  reduce fills, and only outside public-vector runs.

Determinism:

- D1 The output is a pure function of (context configuration, delivered stream bytes, orders).
  No wall clock, environment, unseeded randomness, hash-order or binary-float dependence.
- D2 Exact arithmetic: integer quantities, decimal prices as scaled integers.
- D3 A canonical fill encoding and a SHA-256 digest over it ([vectors](l2-snapshot-simulator-vectors.md),
  section 7); expected vectors carry the same digest.
- D4 Two runs on the same input produce the same digest.

Public-vector runs use the public profile: the matching rules, budget and determinism rules above
with no private model active. Private models are opt-in extensions outside the public profile and
are never required to pass the vectors.

## 7. Fidelity statement

The public fidelity tiers define the `tick` tier as the tick kernel running via `joseph-mini`'s contract with the simulator invariants (shared liquidity budget, determinism), claim label claim-grade with private evidence only, and the `day` tier as `joseph-mini`'s day-engine at bar fidelity ([fidelity tiers](../../../contracts/fidelity-tiers.md)). This contract fixes simulator invariants at snapshot and bar fidelity. It does not qualify any source for the `tick` tier, produces no claim-grade evidence, and does not establish 500 ms replay capability. The test vectors are engineering conformance checks (diagnostic), not performance evidence. The source qualification is engineering and diagnostic level and is not upgraded here. Whether a run is tick-tier is decided by the tiers contract (engine, qualified source, private evidence), not by this document.

## 8. Invariants, failure modes, verification

Invariants:

- I1 Conservation: a fill never exceeds the order remainder or the level budget; budgets never go
  negative.
- I2 Shared budget: a later order in the same step fills only what earlier orders left.
- I3 Causality: no fill before the order's activation time; no snapshot visible before its `recv_ts`.
- I4 Determinism: same input bytes, same digest.
- I5 Fail-closed: a regression or order-key violation stops at that step with no fills, rejections
  or resting changes for it; earlier steps' fills and rejections stand.

Failure modes: regression or order-key violation (input error, run stops at that step), unknown
symbol (order rejected), empty book (no fill), price limit (rejected), budget exhaustion (partial
fill; remainder cancelled or resting), no next bar for `next_open` or `typical` (no fill; `IOC`
remainder cancelled).

Verification: the public vectors (Part 2) for exactness, a twice-run digest check for determinism,
and cross-implementation equivalence on the bar-class vectors between the bar gateway and
the tick kernel. This proves conformance to the contract. It does not prove fill realism, tier
qualification or any trading result.
