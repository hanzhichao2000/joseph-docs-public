# joseph-mini

Generic trading core; single JO execution authority; no strategy-specific code.

Mini is also a batch replay core. A batch configuration chooses plugins, data sources, strategy
instances and a portfolio account with capital, commission and an allocation policy. Weight
strategies express product weights and use portfolio sizing; direct-quantity strategies provide
quantity targets themselves. Weight strategies use a declared clock and `decide(as_of, data)`;
direct-quantity strategies use `prepare`. Either can opt in to [timers](#timer-strategies). See the
[configuration and weight strategy contract](contracts/weight-strategies.md#factor-and-cash-inputs) and the
[batch invocation and result contract](contracts/batch-results.md).

Orders travel through a trading gateway, `joseph-trading-gw`
([protocol](../../contracts/trading-gateway-protocol.md)); the batch setting `trading_gateway.klass` names
the plugin and defaults to the bar gateway `NaiveBarGateway`, distributed as
`joseph-trading-gw-bar`. The ETF `CashBarGateway` path remains until its
independent migration reconciliation passes. The typed configuration's `execution` field
names an execution algorithm by its registered id; when none is named it uses `immediate`.
An unknown id fails at configuration load, and the run record's configuration carries the field.

Public package. Private material lives in the private docs repository under the same path.

- `architecture/`: public architecture notes and designs
- `adr/`: public ADRs (global numbering, `Scope: joseph-mini`)
- `contracts/`: public contracts owned by this package (≤200 lines each)

## Timer subscriptions

Timers are an opt-in host path of `joseph_mini.oms`; strategies hold no clock and bar callbacks
cannot request timers. Each `TimerSubscription` has a unique `subscription_id`. A `once` timer
fires at a timezone-aware `at`, a `periodic` one every `every` on a grid from the first window open
of each session, and a `session_relative` one at `offset` from the trading day's open or close.
Window edges, including those next to a break, follow `include_open` and `include_close`. By
default periodic timers exclude every window open, other kinds include it, and all kinds include
every window close. Boundaries inside a break are skipped unless `fire_in_breaks`; those after
`expires_at` cancel.

The host derives boundaries from the admitted trading calendar and a `TradingSessions` template of
exchange-local windows. Gaps between windows of one session, such as lunch, are breaks. A
previous-evening night session belongs to the next trading day. It is held only when every day
since the previous trading day is a weekend, so it is not held across a holiday. Non-trading days
and unheld night sessions are recorded as skips with a reason. The calendar is not checked
point-in-time; each record keeps the row's `known_at` as provenance only.

An invocation is identified by `(subscription_id, boundary)`, and one boundary is planned once.
Timers enter the [run clock
queue](../../contracts/order-owner-protocol.md#run-clock-and-event-queue) as `timer` events with
their declaration index as `source_sequence`. A bar enters as `bar-known-at` at its `known_at`,
else its period end; ingest time never decides visibility, and a bar known before its period end is
refused. Batch input is complete, so every clock's bucket closes before its timers run.

An `InputRequirement` names one symbol and interval. After the bucket closes, the bar for the
latest period end at or before the boundary must be visible. No other contract, interval or
aggregate substitutes, even across a roll. A missing bar fails the run, or with
`on_missing_input="skip"` skips the boundary with the reason. A host `resolve` may map required,
target and `scope` symbols to the contract each names that day. With `target_interval` each target
also needs its contract's bar ending at the boundary. The decision sees only bars visible then and
returns targets, subscriptions to `cancel`, whose later boundaries are recorded as cancelled, and
new subscriptions to `schedule`.

A subscription requested through `schedule` needs an id unused in the run, including cancelled and
expired ids, and the decision that requests it cannot also cancel it. Only boundaries strictly
after the request fire, so a `once` at or before it is invalid. Requests take sequences after the
initial subscriptions, in request order, and follow the same rules. A raising decision fails the
run. Invalid targets, cancels or requests are recorded as failed before anything fires, and a
restart fails again and submits nothing.

Targets decided at one clock are submitted together at that owner step. Two subscriptions whose
targets or `scope` manage one contract at one clock fail the run. A persistable ledger keyed by
invocation records times, targets, cancels, requests and any skip, cancel or failure reason. A
restart never decides a boundary twice and submits targets at most once. It re-registers recorded
requests before draining, with identical ids, sequences and boundaries. Recorded cancels also reach
boundaries the ledger does not hold, so a replay can run window by window.

## Timer strategies

A direct-quantity strategy opts in with `timer_subscriptions` and `decide_timer(invocation, view)`,
which returns a `TimerDecision` or a mapping of symbol to target quantity. It uses `planning =
"calendar"` and `decision_timing = "next_open"`, defines neither `on_opportunity` nor `decisions`,
and its `prepare` returns execution bars without opportunities. The run config needs a
`trading_sessions` template. Bars reach replay when visible; one fire's targets become next-open
orders admitted together at the fire time against only those bars. Orders reach the gateway after
every earlier-opened bar, so each fills at the first open at or after the fire time, even a late
bar's. Without such a bar that day, the target is recorded as `not_placed`. A contract with no
visible bar by then follows `on_missing_input`: fail by default, or skip.

A weight strategy opts in with the `future-bar-minute` clock, `decision_timing = "next_open"` and
the same `trading_sessions`. It is asked only at fired boundaries, over its usual decision view as
of the fire time, and returns `(symbol, weight)` pairs, a mapping or a `TimerDecision` of weights.
A product or Universe selector resolves through the day's admitted selection, the same daily
snapshot clock decisions use, which is not re-resolved at the fire time; any other symbol is a
physical contract. Required, target and scope symbols are checked against the resolved contract,
and a target also needs its contract's clock bar ending at the boundary to be visible, else
`on_missing_input` applies. Every boundary must be a clock-bar period end, so the decision fills at
the next bar's open; an off-grid boundary fails the run. All weights of one fire form one decision.
The strategy must not define `decisions`, `decide_composite` or selection evidence, and security
markets are unsupported.

A run config can add timers to one strategy instance through `strategies[].timers`. Entries take
the `TimerSubscription` fields with `id`, ISO 8601 durations such as `PT30M` and aware instants.
New ids follow the strategy's own in config order. A declared id fails unless the entry sets
`replace: true`, which replaces it in place; `replace` on an undeclared id or a repeated id fails.
Configured timers need `decide_timer`, and the merged set must be nonempty. When a config declares
timers, the run record lists the merged set under `strategies[].timers`, each with `source`
`strategy`, `config` or `config-replace`. Decision records carry the subscription, boundary and
scheduled, fired, event and visible times. Skipped, cancelled and unplaced boundaries appear with
reasons in the `timer_boundaries_not_executed` summary warning.

The bundled `mini-reference` owner declares only `bar`, so it refuses timer-path deadlines and
wake-ups; [owner timers](../../contracts/order-owner-protocol.md#stepping-deadlines-and-remainders)
need an owner declaring `stepping` and `deadline-cancel`.
