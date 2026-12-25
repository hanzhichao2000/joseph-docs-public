# Batch invocation and result format

## Invocation

`joseph batch --path-config <config.json|config.yaml> --dir-output <dir> [--start <date> --end <date>]`

For futures, the command imports the configured plugins, plans sessions and checks demands via DAL
preflight. Mini replays sessions and publishes a result directory. The inclusive research dates come
from `--start`/`--end` when both are supplied, otherwise from the configuration; the flags must be
supplied together and the result records which source supplied the dates. See
[batch configuration and weight strategies](weight-strategies.md) for the portfolio and target
setup.

A strategy opts into calendar planning with `planning = "calendar"` and an integer
`warmup_sessions`. Before its data demands are evaluated, the command admits a `trading_calendar`
demand for every civil date from a deterministic lookback (`max(21, 3 x count)` days before the
start; none when the count is zero) to the end. Calendar events carry no symbol; an event is a
trading date when its `is_trading` is true or absent, with the date in `trade_date` or `day`. The
replay sessions are the trading dates inside the interval and the warm-up sessions are the trading
dates before it, up to the count. The strategy receives them through `plan(sessions, warmup)`
when it defines the method, otherwise in `sessions` and `warmup_dates`. A calendar that cannot
supply the interval or the warm-up fails before data demands with the missing dates named.

## Cash results

The daily cash adapter publishes `cash_daily.json` with trading date, equity, cash,
receivable and fees by series. `cash_run.json` identifies strategy accounts, benchmark
series, sources and effective gateway parameters. Its `configuration.strategies` lists each
strategy’s `id`, `klass`, `portfolio` and `accounts` ID list; it omits strategy parameters and is
not a full configuration echo. The `accounts` mapping also lists strategies for each account.
Exclude benchmarks from account totals. Cash results do not use the futures manifest reader below.

## Reading a futures result

Read a result with `joseph_mini.batch_results.read_results(Path("output"))`. The reader verifies
the complete manifest and loads each instance's JSON summary and tables. The returned
`PublishedBatch` includes `manifest`, `instances` and, for formats `v2` and `v3`, `run`. Look up an
instance by its ID and access its `summary` or `tables` using the file stem, such as
`instances["strategy-1"].tables["fills"]`. For `v3` manifests, call
`joseph_mini.batch_results.resolve_manifest_receipts(batch.manifest)` to obtain a resolved view in
which every `receipt_ref` is expanded to its inline `receipt` payload.

## Manifest

`manifest.json` is published after the required files have been written. It reports
`format_version` (`v1`, `v2` or `v3`), `status: "complete"`, the effective inclusive `start` and
`end` dates, and an ordered `instances` list. `v2` and `v3` manifests also record `date_source`
(`cli` or `config`) and `run: "run.json"`. Each instance entry records `instance_id`, registered
`klass`, `decision_timing`, `look_ahead_sensitive`, `provenance` and a `files` mapping relative to
the manifest; `v2` and `v3` entries also record `decisions_recorded`. IDs follow configuration
order. Two instances of the same class have different IDs. Decision-layer metadata, not the fill policy,
marks a `same_close` decision look-ahead-sensitive and stays fixed for equivalent decisions across fill policies.

A `v3` manifest adds a top-level `receipts` object mapping canonical receipt keys to admitted
revision receipt documents. Provenance entries replace repeated inline `receipt` objects with
`receipt_ref` referencing top-level `receipts`; every `receipt_ref` must resolve to an entry in
`receipts`. `v1` and `v2` manifests forbid top-level `receipts` and `receipt_ref`.

Provenance records the actual DAL capability and provider used for each demand, planning demands
first. Each revision includes its source, revision ID, content digest and covered data cells.
Provenance identifies the selected data independently of cache location.

## Run metadata

Named-account builds include `account_daily`, `total_daily`, `total_metrics` and
`effective_gateway_params` in `run.json`. Combine only simultaneous valuations and compute
metrics from total equity. Do not add strategy subledgers again. A missing or mismatched
valuation omits that date from `total_daily`. `total_metrics` is null for an incomplete or
empty series or nonpositive starting or daily total equity. Sharpe is null at zero volatility.

`run.json` records the effective configuration as a safe projection, `date_source`, the Python and
package versions of the run, and one entry per strategy: `instance_id`, `klass`, its self-described
`identity` when the strategy provides `describe()` (empty otherwise), the derived `sessions` and
`warmup_dates`, the `planning` provenance, `universe`, `input_bounds`, and `timers` when the config declares [timers](../README.md#timer-strategies). The configuration
projection retains each strategy’s `accounts` list; its strategy result records the single
`account` ID. For a weight strategy,
`input_bounds` is `{"bounded": true, "clock": <capability>, "lookback_sessions": <count>}`;
for a direct-quantity strategy it is `{"bounded": false}`. This describes Mini's retained input
window and does not claim a bound on provider memory. On a null selection day, `universe` has one
record regardless of target count and no weight targets are built; on a resolved day, it has one
record per weight target that reaches target building; a target whose resolved contract has no bar
at decision time goes to allocation gaps without a record, and decisions without weights produce
none. Each record contains `day`, per-day target `index`, `product`, null `decision_id` and
`version`, `status` (`resolved` or `null`), `contract` (normally selected or fixed; null on a null
day or when the product has no effective mapping, followed by an allocation gap in the latter case),
empty `gaps`, `rule` (selection `name` and
`version`), and `receipt` (plugin, rule, selector, instance, filters, input identities, day,
previous day, cutoff and plugin version); `rule` and `receipt` are null for a fixed contract.
Composite universe records instead include `contributions` (signal, as_of, selector and weight)
and `receipts` for the contributing resolutions; their singular `rule` and `receipt` are null.
The index identifies the first contribution to that contract.
In the projection, a path outside the configuration's
base directory is reduced to its file name and the value of any key containing TOKEN, KEY, SECRET
or PASSWORD is replaced by `[REDACTED]`.

## Tables

| File per instance | Fields |
| --- | --- |
| `summary.json` | `terminal_equity`, `total_fees`, `fill_count` over all replayed days; deterministic `warnings` list, including `window_end_open_positions` with every retained position's `symbol`, `direction` and `quantity`, or an empty list |
| `daily.parquet` | `trading_date`, `equity`, `settlement_pnl`, `account_margin`, `fees`, `fill_count` at daily settlement |
| `fills.parquet` | `trading_date`, `timestamp`, `fill_id`, `order_id`, `symbol`, `side`, `offset`, `fill_price`, `fill_quantity`, `fee`, nullable `submitted_at`, `filled_at` |
| `positions.parquet` | `trading_date`, `symbol`, `direction`, `quantity`, `avg_price`, `margin` for positions after daily settlement |
| `ledger.parquet` | `trading_date`, `timestamp`, `entry_id`, `entry_type`, signed `amount`, `balance_after`, nullable `source_id` and `symbol` |
| `orders.parquet` (v2) | `trading_date`, `order_id`, nullable `decision_id`, `kind`, `symbol`, `side`, `offset`, `quantity`, `status`, `filled_quantity`, nullable `average_fill_price`, nullable `reason`, nullable `submitted_at`, nullable `filled_at`, nullable `placed_at` (plus nullable `logical_order_id` on `split` runs only) |
| `decisions.parquet` (v2) | `trading_date`, `decision_id`, `timestamp`, `symbol`, nullable `target_quantity`, nullable `weight`, nullable `payload` |
| `allocations.parquet` (v2) | `trading_date`, `decision_id`, nullable `requested_quantity`, nullable `admitted_quantity`, nullable `share`, nullable `notional`, nullable `reason` |
| `actions.parquet` (v2) | `trading_date`, `timestamp`, `order_id`, `decision_id`, `action`, `reason`, `required_margin`, `available_margin` |
| `logical_orders.parquet` (`split` only) | `logical_order_id`, `decision_id`, `requested_quantity`, `filled_quantity`, `remaining_quantity`, `in_flight_quantity`, nullable `average_fill_price`, `status`, nullable `terminal_reason`, `physical_order_count` |
| `remainders.parquet` (`split` only) | `logical_order_id`, `physical_order_id`, `ended_quantity`, `chased_quantity`, `abandoned_quantity`, `reason` |
Parquet dates use `date32`. Timestamps are ISO 8601 strings preserving the input UTC offset when
present. An offset-free timestamp carries the engine's local wall-clock time. Counts are integers.
Quantities can store fractional lots for diagnostic accounts. Prices are in the contract's quote units. Monetary values
use the account currency and retain float64 precision. Equity is the engine's settled ledger
balance before deducting reserved margin. Fees are positive costs obtained from commission ledger
entries. The ledger contains each cumulative entry once, on the replay day that generated it.
Columns are non-nullable except where noted. Empty tables retain the schema. An explicitly planned
day with no signals and no open positions still has a daily row with zero fills and carried equity.

## Trace (v2)

`orders.parquet` holds every terminal order snapshot: filled, partial, rejected or cancelled, with
the rejection or cancellation reason. A decision order has an ID of the form
`target-<date>-<index>-<attempt>` and `kind` is `decision`. For a direct-quantity order its
`decision_id` is `<date>#<index>`, the opportunity index. For a weight target it is
`<date>#<target-index>`, the order of that target among the day's weight targets, which differs
from the opportunity index when a universe gap is skipped.
At window end, unresolved orders cancel and valued open positions remain open under every fill
policy. The summary's `window_end_open_positions` warning identifies each retained position without
adding an order, fill or fee; empty positions publish no such warning. A symbol without its required
terminal mark or visible bar fails the run (`missing final bar` or `invisible final bar`) and no
complete warning-only result is published. Any other order has `kind` `other` and no decision.

`decisions.parquet` holds the records a strategy appends to its `decisions` attribute while it
prepares replay days. A strategy that records decisions must record exactly one per opportunity of
each replay day, in opportunity order and including zero targets, with the explicit trading date;
the command verifies that equality before publication and fails the run when it does not hold.
When a strategy records nothing the table is empty and the manifest states that decisions were not
recorded, so an unrecorded stage is distinguishable from a recorded empty one.

`allocations.parquet` holds, for every opportunity, the requested quantity, the quantity admitted
after capital, fee and margin allocation and a reason when they differ; opportunities skipped by the
session admission window carry no admitted quantity. A weight allocation also records the instance
`share` and the target `notional` (`share * abs(weight)`); a universe gap with no effective contract
has null quantities, share and notional, and a gap reason. A fill links to its order by `order_id`,
an order to its decision by `decision_id`, and a decision to its allocation by `decision_id`.

Orders travel through a trading gateway ([protocol](../../../contracts/trading-gateway-protocol.md))
and an order owner ([protocol](../../../contracts/order-owner-protocol.md)).
The batch setting `trading_gateway.klass` names the gateway plugin (`NaiveBarGateway` when unset), `trading_gateway.params.fill_timing` is its required session fill policy (`same_close`, `next_open` or `next_close`), `order_owner` names the
registered order owner (`mini-reference` when unset), `execution` names the execution algorithm
(`immediate` when unset), and `required_execution_features` lists execution features required by
the run (empty when unset). `execution_params` is an optional mapping passed to the selected
algorithm factory; unknown or malformed parameters and capital or commission inputs fail before
dependent data admission. `NaiveBarGateway` is the registration and discovery identity, distributed
as `joseph-trading-gw-bar`. See [daily close compatibility](daily-close.md#cash-compatibility). Only documented safe scalar parameters appear in `run.json`; all other
parameter values are recursively redacted. The Native `twap-bar` and `twap-tick` parameters are:
`slices` (positive platform-sized integer, default `1`), `interval_seconds` (positive finite number, default `1`),
`deadline_offset_seconds` (non-negative finite number, default unset), and `chase_remainder`
(boolean, default `true`). Durations must fit both Python's `timedelta` and the execution signed
64-bit nanosecond range; out-of-range values fail as configuration errors. Direct-quantity
strategies currently reject non-empty `execution_params` before data admission. For example:

```yaml
execution: twap-bar
execution_params:
  slices: 3
  interval_seconds: 2.5
  deadline_offset_seconds: 4
  chase_remainder: false
```

Unknown IDs fail with safe diagnostics before data admission; invalid
declarations and incompatible owner, gateway or feature combinations fail by name before data
admission (timing- and view-dependent incompatibilities fail by name before market-data admission,
after calendar admission when needed), and `run.json` records these settings. Default
`single-physical` (`immediate`) runs publish no `logical_orders.parquet` or `remainders.parquet`
and leave `orders.parquet` unchanged; `split` runs publish both tables and add explicit
`logical_order_id` to `orders.parquet` so readers join decisions, logical orders, physical orders,
remainders and fills in both directions without parsing IDs. An order row's `submitted_at` is the decision's `as_of`; `placed_at` is the
gateway's placement clock propagated by the owner and is null for an unplaced order; a fill row's `timestamp` is the gateway's fill clock. Daily `next_open` requires the participation-enforcing
`NaiveBarGateway` with `participation` in (0, 1]. An order decided on a trading day's last bar is held by the gateway and filled at the next trading day's first bar on its
decision-time admission. In current futures runs the strategy declares its `decision_timing`: `same_close` is
look-ahead-sensitive, a weight strategy may declare `next_open` instead, and a direct-quantity
strategy accepts `same_close` only, unless it uses timers, which require `next_open`. A cancelled order's reason is the owner's when it requested the
cancellation, and otherwise the gateway's: `window end`, `no fill at the bar`, `participation` or
`dependency unfilled`. `actions.parquet` holds one row for each waiting opening order cancelled by a risk re-check,
including its required and available margin and the cancellation reason. On the timer path it also holds `cancel` rows with reason `deadline` and `wakeup` rows from the owner.

## Compatibility and failure

The reader accepts complete `v1`, `v2` and `v3` results, including older `v2` run metadata without
`input_bounds`; absence does not establish that inputs were bounded. A `v1` result has the first
four tables and no run metadata, orders, decisions or allocations. Traced writers publish `v3`
with deduplicated `receipts` and `receipt_ref`, while readers reject dangling `receipt_ref` keys or
malformed `receipts` tables.

Choose a new or empty directory for every run. A failed run can leave files in the reserved
directory; its output is not marked complete and the reader requires the complete manifest and all
files.
