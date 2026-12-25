# Order owner protocol (joseph_mini.oms)

## TL;DR
Scope: Order ownership, admission, reports and injected ports.
Not covered: Algorithm and gateway plugin implementation.
Dependencies: Shared execution types, planning port and gateway session.
Audience: Order owner and integration authors.
See [Glossary](glossary.md) for defined terms.

Companion contracts: [data model](data-model.md), [execution seam protocol](execution-seam-protocol.md),
[trading gateway protocol](trading-gateway-protocol.md), [package map](repo-map.md).

## Order levels

A `LogicalOrder` expresses decision intent and never reaches the gateway session. A
`PhysicalOrder` has its own deterministic `order_id`, an optional `logical_order_id`, and an
optional `deadline`. Its `as_command()` strips intent fields before gateway submission. A direct
physical order has `logical_order_id=None`.

## Owner and injected ports

One `OrderOwner` owns each run and is the sole caller of the checked session. Its surface is
`owner_id`, `features`, `admitted_gateways`, `submit_logical`, `submit_physical`, `cancel_order`,
`step`, `snapshot`, `logical_status`, `has_open_order`, `checkpoint`, and `restore`.

The injected `PlanningPort` exposes `algo_id`, `features`, `owner_needs`, and `plan`. Planning
receives only the `LogicalOrder`, `trigger`, `at`, scoped `PlanningState` (without account,
position, or margin), and optional `remainder`. The injected `CheckedSessionPort` exposes
`submit`, `cancel`, and `reports`.

## Quantities and margin

The six quantities are `current_long`, `estimated_long`, `current_short`, `estimated_short`,
`margin_current`, and `margin_max`. Missing values read as `float('nan')`. Current positions are
held positions; estimates include in-flight orders. Current margin covers held positions, while
maximum margin reserves for possible in-flight openings without relying on unfilled closes.

For 2 long and 1 short held at 144,000 per lot, with buy-open 3 and sell-open 2 in flight,
`current=(2, 1)` and `estimated=(5, 3)`. With larger-side margin, `margin_current=288,000` and
`margin_max=720,000`. An in-flight close of 1 keeps the maximum at 720,000; sell-open 1 needs
0 extra, while buy-open 1 needs 144,000 extra. With sum-both-sides margin for the original
orders, `margin_current=432,000` and `margin_max=1,152,000`.

## Admission and reports

Refuse unknown logical orders and repeated physical IDs. A batch exceeding its logical quantity
allowance is refused in full. Refuse an unfunded opening when margin plus opening fee exceeds
available funds. Available-to-close is eligible held quantity less in-flight closes; it never
borrows unfilled openings.

On a risk re-check, cancel the latest decision first, using reverse submission order to break
ties; hold the reservation until cancellation is confirmed. Apply each report exactly once:
duplicates are idempotent, while over-fill, fill-after-cancel, or unknown-order reports fail the day.
`StepResult.placed` carries `(order_id, placed_at)` records from fresh gateway placement reports so
the host can publish external order placement clocks without inferring them from fills.

Compatibility requires exactly one of `single-physical` and `split`. `split` needs `stepping`;
`gap-fill` needs both `split` and `deadline-cancel`. Refuse `split` under `same_close` and
refuse foreign gateways.

## Stepping, deadlines, and remainders

Each step processes reports, marks, window/risk stops, deadlines, eligible remainders, then
scheduled slices. Window end takes precedence over risk, which takes precedence over deadline.
A deadline cancellation publishes an action with its own distinct reason. The first confirmed
deadline cancellation triggers `delta` at most once for the released remainder; fills before
confirmation reduce it. Any unreplaced or risk-refused remainder is abandoned once and never
reused. A pending wakeup keeps a logical order active even with no physical orders in flight.

## Run clock and event queue

In backtest one host-owned `RunClockQueue` advances the run clock from the scheduled event
stream. Events are processed one at a time, without coarsening ticks into bars, in key order
`(clock, category_rank, source_sequence)` with `tick=0`, `bar-known-at=1`, and `timer=2`.
`source_sequence` is a deterministic stream or timer-schedule ordinal; insertion, hash, dict,
and set order never decide the trace. The owner step at a clock runs after every event at that
clock. The clock is monotonically non-decreasing: an event at or before a consumed position or
the stepped clock raises `RunClockError` and the clock stays put. A report delivered by a market
event carries that event's clock and belongs to an order placed at an earlier clock, so a new
order never fills against a consumed event. Algorithms hold no clock or timer and observe time
only through owner calls.

A queue created with `watermarked=True` lets the source declare when a clock is complete. It
takes an event only at or before the watermark set by `advance_watermark`, or after `close_input`
signals the end of input. The watermark never moves backwards. Pushing an event at or before it,
or after the input closes, raises `RunClockError`. Without a watermark the queue treats its
current contents as the whole input. An exception from an event or owner step stops the queue.
That event is already consumed, so every later operation raises instead of finishing the clock.

The `run_schedule` vector operation queues `schedule` entries (`category`, `clock`,
`source_sequence`, `id`, optional `marks`; market events may carry `reports`, timers may carry
`submit_logical` or `submit_physical`) and drains them up to an optional inclusive
`period_end`, whose step has `window_end`. Records are `schedule_trace`, `owner_calls`,
`submitted_commands`, `reports`, and `fills`; `VectorResult.records` exposes them.
Only a `bar-known-at` entry may carry `bar` (`symbol`, `open_time`, `open`, `close`, optional
`fill_at`). A report it delivers for that symbol must fill an order placed no later than
`open_time`. A signal at a bar's close therefore fills at the next bar's open at the earliest.
With `fill_at: open` the fill price equals the bar `open`.

## Timer subscriptions

Timers are an opt-in host path; existing bar callbacks do not use them. A strategy declares
`TimerSubscription` values with unique `subscription_id`s and holds no clock. A `once` timer fires
at a timezone-aware `at`. A `periodic` timer fires every `every` on a grid from the first window
open of each session. A `session_relative` timer fires at `offset` from the trading day's open or
close. Window edges, including those next to a break, follow `include_open` and `include_close`.
By default periodic timers exclude every window open, other kinds include it, and all kinds
include every window close. Boundaries inside a break are skipped unless `fire_in_breaks`, and
those after `expires_at` are cancelled.

The host derives boundaries from the admitted trading calendar and a `TradingSessions` template
of exchange-local windows. Gaps between windows of one session, such as lunch, are breaks. A
previous-evening night session belongs to the next trading day. It is held only when every day
since the previous trading day is a weekend, so it is not held across a holiday. Non-trading
days and unheld night sessions are recorded as skips with a reason. The calendar is not checked
point-in-time; each record keeps the row's `known_at` as provenance only.

An invocation is identified by `(subscription_id, boundary)`, and one boundary is planned once.
Timers enter the run clock queue as `timer` events with their declaration index as
`source_sequence`. A bar enters as `bar-known-at` at its `known_at`, or at its period end when
absent. Ingest time never decides visibility, and a bar known before its period end is refused.
The batch input is complete, so every clock's bucket closes before its timers run.

An `InputRequirement` names one symbol and interval. After the bucket closes, the bar for the
latest period end at or before the boundary must be visible; no other symbol or interval
substitutes. A missing bar fails the run by default. With `on_missing_input="skip"` the boundary
is skipped with the reason. The decision sees only bars visible at the boundary. It returns
targets and optional subscriptions to cancel, whose later boundaries are recorded as cancelled.
A decision that raises fails the run. Invalid targets or a cancel naming an unknown subscription
are recorded as failed before anything is recorded as fired. Restarting then fails again and
submits nothing.

Targets decided at one clock are submitted together at that owner step; two subscriptions targeting
one symbol at one clock fail the run. A persistable ledger keyed by invocation records times,
targets, and any skip, cancel, or failure reason. A restart from it never decides a boundary twice
and submits targets at most once. Batch bars reach replay when visible; one fire's targets become
next-open orders admitted together at the fire time against only those bars. Orders reach the
gateway after every earlier-opened bar, so each fills at the first open at or after the fire time,
even a late bar's. Without such a bar that day, the target is recorded as `not_placed`. A contract
with no visible bar by then follows `on_missing_input`: fail by default, or skip.

## Batch account binding

External owners declare the same duplicate-free `batch_features` tuple on factory and instance.
Use `direct-quantity` for explicit quantities and `weight-target` for signed position targets.
Combined owners declare both. The host checks every configured strategy before admitting data.
An unknown feature, inconsistent declaration, missing binding hook or missing weight method
fails configuration. Both paths require `bind_batch_account(view)` and `unbind_batch_account()`.
These capabilities are independent of order `features`. Neither enables tick batch replay,
which also requires host callback support.

The read-only view returns `snapshot(at)`, where `at` is the operation clock. The snapshot contains
`cash_balance`, a tuple of held `positions`, and an `economics` mapping keyed by contract symbol.
Each position carries `symbol`, `long_quantity`, and `short_quantity`. Each economics record carries
`multiplier`, `margin_rate`, `opening_fee_rate`, and `opening_fee_fixed_per_lot`. Cash and position
quantities are finite and nonnegative; multipliers are finite and positive; margin rates are in
`[0, 1]`; fee inputs are finite and nonnegative. Every held or submitted contract must have its
required economics. Missing or invalid values fail closed rather than selecting standalone defaults.

The owner refreshes this projection before logical or physical admission and before each step. Cash
and positions can change between calls, and different contracts retain their own margin and fee
inputs. The view exposes no mutable ledger, accounting, order, gateway, algorithm, or market-data
object. Mini remains authoritative for fill accounting, ledger entries, and settlement; the owner
remains authoritative for orders, reservations, available-to-close, and risk. Cleanup unbinds the
view even when binding or replay fails, and the existing checkpoint restores owner state after a
failed replay day. Unbinding restores the owner's standalone account policy for later standalone
operations.

## Weight target admission

After processing reports for the current Bar, the host applies session rules and portfolio sizing.
It calls `admit_weight_targets(targets, *, marks, at)` once per decision time with an ordered tuple
of `joseph_mini.oms.WeightTarget` values and current contract prices. Each request contains
`opportunity_index`, `symbol`, signed final position `quantity`, disjoint `managed_symbols` and
the session's `trading_day` for fee estimation. Refresh the account at `at`. Respect pending
orders, reserved funds, contract-specific fees and margin across the whole tuple. Recheck
available-to-close and opening risk on physical submission.

Return one `WeightAdmission(opportunity_index, admitted_quantity, reason)` per request in order.
Keep the signed quantity within the interval between zero and the request. Zero targets a flat
position. Use `None` to skip an opportunity. A resize or refusal requires a nonempty reason.
The host checks the entire reply before submitting any legs and records the allocation trace.
For example, with 52 cash, no positions, no offsets and a first target of +1 costing 10 margin
and 3 fees, 39 remains. A second target of −2 at 20 margin per lot and zero fees can reach
−1.95. A pending order in its managed scope can instead produce a refusal.

## Discovery and imports

Owners register in `joseph_oms.owners`; use `discover_order_owners()` to discover factories and
`open_order_owner(name, session=..., planner=...)` to open one. Among Joseph packages,
`joseph_mini.oms` imports only `joseph_api`, no other `joseph_mini` module, and no owner plugin.
An owner plugin imports no algorithm plugin (`joseph_exec_*`) and no gateway plugin
(`joseph_trading_gw_*`).

## Admission vectors

`joseph-mini` ships `joseph_mini/oms/vectors/baseline.json` and
`joseph_mini/oms/vectors/extensions.json`. Each case digest is SHA-256 of the RFC 8785 canonical
JSON object containing exactly `kind`, `required_features`, `input`, and `expect`. The digests
live only in each suite's packaged `digests` field, and `verify_vector_digests` checks them.
