# Trading gateway protocol (joseph-trading-gw)

## TL;DR
Scope: Gateway commands, reports, sessions and bar behavior.
Not covered: Order owner and algorithm implementation.
Dependencies: Shared execution types and gateway plugins.
Audience: Gateway and order owner authors.
See [Glossary](glossary.md) for defined terms.

Status: released in `joseph-trading-gw` 0.1.2; Mini runs its orders through it from 0.5.0.
Companion contracts: [data model](data-model.md), [repo map](repo-map.md),
[L2 snapshot simulator](../packages/joseph-trading-gw/contracts/l2-snapshot-simulator.md).

How an order owner hands orders to a gateway and reads what happened to them. `joseph-trading-gw`
implements the host side; the bar plugin is distributed as `joseph-trading-gw-bar` and uses
`NaiveBarGateway` for registration and discovery. `gw-bar` is the pre-migration identifier.

## Terms

| Term | Meaning |
| --- | --- |
| order owner | admits orders and keeps their state, positions and accounting; the OMS of `joseph-mini` |
| host | the process that configures a run and opens the session |
| gateway | turns order commands into execution reports: bar fills, tick fills or a venue |
| session | what the order owner calls |
| plugin | what a gateway implements |

## Two layers

```python
class GatewaySession(Protocol):                      # what the order owner calls
    def submit(self, command: OrderCommand) -> None: ...
    def cancel(self, order_id: str) -> None: ...
    def reports(self) -> Iterator[ExecutionReport]: ...   # checked

class GatewayPlugin(Protocol):                       # what a plugin implements
    gateway_id: str
    def submit(self, command: OrderCommand) -> None: ...
    def cancel(self, order_id: str) -> None: ...
    def poll(self) -> Iterator[ExecutionReport]: ...      # raw reports
```

- The owner calls the session and never a plugin; the session is the only caller of a plugin.
  A plugin never receives the owner, the host or the account.
- Exactly one plugin is attached to a session, and its `gateway_id` is on every report.
- A gateway keeps no positions, balances or margin and decides no admission. Which plugin is
  attached is run configuration, recorded with the run.
- The same report identifier applied twice changes nothing.

## The command

`OrderCommand` is a DTO of `joseph-api` (see the [data model](data-model.md)): `order_id`,
`symbol`, `side`, `offset`, `type`, `quantity`, `price`, `as_of`, `after`. It carries no fill policy.

| Field | Rule |
| --- | --- |
| `as_of` | the information clock of the decision: the latest moment the submitter had seen |
| `after` | orders that must fill before this one is placed; they reach the session first |

Each bar session explicitly configures one `fill_timing`: `same_close`, `next_open` or `next_close`.
Missing or unsupported values fail before matching. Different policies require different sessions;
the decision layer owns look-ahead metadata independently of this setting.

The owner submits an order once and never reschedules it or hands it over again. It builds the
command from its own order; intent fields stay on the owner's side.

## The report

`ExecutionReport` is a DTO of `joseph-api`: `report_id`, `order_id`, `kind`, `gateway_id`,
`venue_clock`, `reason`, and on a fill `price`, `quantity`, `trading_day`.

| Kind | Meaning | Venue clock from `NaiveBarGateway` |
| --- | --- | --- |
| `received` | the gateway took the command | the command's `as_of` |
| `placed` | the order was placed | `as_of` for `same_close`; the eligible fill bar's close for `next_open` and `next_close` |
| `fill` | a fill; price, quantity and trading day required, the numbers positive | the fill bar's close |
| `reject` | the gateway refused the command | `as_of` |
| `cancel` | a cancellation, by the owner's request or by the gateway | the latest bar seen |

A gateway may report several fills for one order; together they do not exceed its quantity.

## What the session checks

The session fails the run, naming the report or command, on: a report about an order it never
submitted; a command whose order identifier it already received or whose `after` names an order it
has not received, before the plugin sees the command; a cancellation of an unknown order; a report
whose `gateway_id` is not the attached plugin's; a report whose venue clock is earlier than the
order's receipt or the previous report of the same order. It passes a repeated report identifier and
a report that follows a terminal one through unchanged. The session does not check that a report
identifier is new or that fills stay within an order's quantity; those are the owner's
responsibilities: the owner applies a report once and refuses a fill beyond the remaining quantity.

## Placement

- `same_close`: filled at the decision bar's close. This fill setting alone does not set
  look-ahead metadata.
- `next_open`: held by the bar gateway and placed at the open of the next eligible bar for the
  order's contract: the next bar inside the session, or the first bar of the next trading day
  across a session boundary. It fills on the admission of its decision; nothing is admitted again.
- `next_close`: held and filled from the following trading session's admitted daily close row.
- Window end: an order still unfilled is cancelled with the reason "window end". Valued open
  positions remain open and publish a structured warning, without a closing order, extra fill,
  fee or terminal session. Missing valuation inputs still fail the run.
- A cut after a decision leaves the command unchanged; only the placement and the fill may differ.

## Reading the reports

One call to `reports()` does three things in order: the bars the feed holds (held orders are
placed and filled at their open), the commands submitted since the last call, then the
cancellations of the window end. The owner's discipline:

1. Push the bars of one moment together, then read the reports, before anything else happens at
   that moment. Never two bars of one symbol between two reads.
2. Decide, admit and submit, then read the reports again.
3. At the window end, close the feed and read once more. Unresolved orders cancel; valued open
   positions remain and are reported through the result warning, with no finalization order.

A fill reported before an order's cancellation report is applied; one reported after it is
reconciled, never applied. The published reason is the owner's when it requested the
cancellation, and the gateway's otherwise.

## Orders that wait for other orders

An opening leg names the closing legs of its decision in `after`. At its own eligible bar it is
placed only after each of them filled at that bar or earlier; otherwise it is cancelled with
"dependency unfilled" and never fills at a later bar. An order waiting on another order is not
placed yet and holds no share of the bar's participation budget.

## Market data and the window end

Bars and the window end are the bar plugin's construction inputs, not protocol methods, so a
venue plugin implements the same protocol. The feed is an object the owner implements:

| Member | Meaning |
| --- | --- |
| `fetch()` | the next waiting bar, or `None` when nothing is waiting |
| `ended` | true once the owner closed the feed and every pushed bar was fetched |

A bar carries `symbol`, `timestamp` (its close, the moment it becomes knowable), `trading_date`,
`open`, `high`, `low`, `close`, `volume`, `limit_up` and `limit_down`. A fill report carries the
bar's trading day back.

## Estimation snapshots

A plugin may implement `snapshot_estimates(symbols=..., trading_day=..., at=...)`. The session
forwards that request and returns a read-only estimation snapshot scoped to one decision and its
symbols. A plugin without the optional operation fails explicitly when a snapshot is requested.

The snapshot freezes the required price, commission, rounding, cost values and Decimal context.
It retains no owner, mutable day context, session or plugin and performs no order or accounting
side effects. Price and
continuous-quantity fee calculations are deterministic, including previously unseen parameters.
A new decision uses a new snapshot without changing an earlier one. Bar snapshots use the same
slippage, fee and rounding calculations as live bar estimates; requests outside the declared scope
fail instead of reading a live cost source.

## Discovery

- Entry-point group: `joseph_trading_gw.gateways`. The entry-point name is the gateway id; the
  object is a callable that takes the run's inputs and returns a `GatewayPlugin`.
- The host opens a session with `joseph_trading_gw.open_session(name, **inputs)`. An unknown id
  fails naming the installed ids. A duplicate entry-point name fails discovery.
- Neither the host package nor an owner imports a plugin module; each carries a test that fails on
  such an import.

Batch uses `NaiveBarGateway` as the selected default and in execution protocol admission and safe run
output. Admission checks instrument and account capabilities rather than
inferring assets from a Universe container. The existing ETF `CashBarGateway` path remains until
independent migration reconciliation passes; a rename alone does not unify execution.

## Layering with the L2 snapshot simulator contract

| Concern | Authority | Who implements it |
| --- | --- | --- |
| who owns orders; commands and reports; clocks; plugin discovery; placement | this contract | every gateway |
| how an order is matched against a book or a bar; the vectors | [L2 snapshot simulator contract](../packages/joseph-trading-gw/contracts/l2-snapshot-simulator.md) | `NaiveBarGateway` passes the bar class; the tick kernel passes all |

## Resting limit capability

A gateway that supports resting limits accepts a priced `LIMIT` under its documented placement
policy. An eligible order stays open after a zero or partial fill. The owner sends
`session.cancel(order_id)` at its execution deadline, and the gateway cancels the remaining
quantity once. The gateway does not schedule the deadline or submit a replacement. Closing the
market data feed retains its separate window-end behavior. The capability adds no command or
report fields. Market IOC and L2 limit IOC retain their existing semantics.

See the [resting-limit session vector](../packages/joseph-trading-gw/contracts/l2-vector-bar-004.md#resting-limit-session-vector).
The bar gateway described below does not support this capability.

## What `gw-bar` 0.1.2 does

- Price: the configured policy's close or open. Optional slippage, on binary floats.
  Optional participation: at most `floor(volume × participation)` of a bar, shared by the orders
  filling at it. A buy at or above the bar's upper price limit, or a sell at or below its lower
  limit, does not fill.
- A `same_close` session rejects an order whose symbol has no bar at `as_of` with "no bar at as_of".
  A `next_close` session also rejects without its required decision bar; otherwise it holds for the
  following session close. A `next_open` session holds for its next eligible bar. An order that cannot fill at its bar is
  cancelled with "no fill at the bar"; a partial fill is followed by a cancellation of the rest
  with "participation".
- A limit order fills only at or inside its limit on the slipped price. A limit order without a
  price is rejected with "limit order without a price".
- Identifiers: `"<order_id>_RECEIVED"`, `_PLACED`, `_FILL`, `_CANCEL`, `_REJECT`.
- Not implemented: the `typical` price and resting limits.
