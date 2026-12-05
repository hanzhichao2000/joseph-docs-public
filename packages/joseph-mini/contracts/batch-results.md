# Batch invocation and result format

## Invocation

`joseph batch --path-config <config.json|config.yaml> --dir-output <dir> [--start <date> --end <date>]`

The command imports the configured plugins, plans sessions, admits every demand through DAL
preflight, replays through Mini and publishes a result directory. The inclusive research dates come
from `--start`/`--end` when both are supplied, otherwise from the configuration; the flags must be
supplied together and the result records which source supplied the dates. See
[batch configuration and weight strategies](weight-strategies.md) for portfolio and target setup.

A strategy opts into calendar planning with `planning = "calendar"` and an integer
`warmup_sessions`. Before its data demands are evaluated, the command admits a `trading_calendar`
demand for every civil date from a deterministic lookback (`max(21, 3 x count)` days before the
start; none when the count is zero) to the end. Calendar events carry no symbol; an event is a
trading date when its `is_trading` is true or absent, with the date in `trade_date` or `day`. The
replay sessions are the trading dates inside the interval and the warm-up sessions are the trading
dates before it, up to the count. The strategy receives them through `plan(sessions, warmup)`
when it defines the method, otherwise in `sessions` and `warmup_dates`. A calendar that cannot
supply the interval or the warm-up fails before data demands with the missing dates named.

## Reading a result

Read a result with `joseph_mini.batch_results.read_results(Path("output"))`. The reader verifies
the complete manifest and loads each instance's JSON summary and tables. The returned
`PublishedBatch` includes `manifest`, `instances` and, for format `v2`, `run`. Look up an instance
by its ID and access its `summary` or `tables` using the file stem, such as
`instances["strategy-1"].tables["fills"]`.

## Manifest

`manifest.json` is published after the required files have been written. It reports
`format_version` (`v1` or `v2`), `status: "complete"`, the effective inclusive `start` and `end`
dates, and an ordered `instances` list. A `v2` manifest also records `date_source` (`cli` or
`config`) and `run: "run.json"`. Each instance entry records `instance_id`, registered `klass`,
`decision_timing`, `look_ahead_sensitive`, `provenance` and a `files` mapping relative to the
manifest; a `v2` entry also records `decisions_recorded`. IDs follow configuration order. Two
instances of the same class have different IDs. A `same_close` decision uses the same close for
signal and execution and is marked look-ahead-sensitive.

Provenance records the actual DAL capability and provider used for each demand, planning demands
first. Each revision includes its source, revision ID, content digest and covered data cells.
Provenance identifies the selected data independently of cache location.

## Run metadata (v2)

`run.json` records the effective configuration as a safe projection, `date_source`, the Python and
package versions of the run, and one entry per strategy: `instance_id`, `klass`, its self-described
`identity` when the strategy provides `describe()` (empty otherwise), the derived `sessions` and
`warmup_dates`, the `planning` provenance, and `universe`. The latter has one record per weight
target, with `day`, per-day target `index`, `product`, DAL universe `decision_id`, `version`,
`status`, effective `contract`, `gaps`, and rule `name` and `version`. Its DAL decision ID is
distinct from the trace decision ID (`day#index`). In the projection, a path outside the
configuration's base directory is reduced to its file name and the value of any key containing
TOKEN, KEY, SECRET or PASSWORD is replaced by `[REDACTED]`.

## Tables

| File per instance | Fields |
| --- | --- |
| `summary.json` | `terminal_equity`, `total_fees`, `fill_count` over all replayed days |
| `daily.parquet` | `trading_date`, `equity`, `settlement_pnl`, `account_margin`, `fees`, `fill_count` at daily settlement |
| `fills.parquet` | `trading_date`, `timestamp`, `fill_id`, `order_id`, `symbol`, `side`, `offset`, `fill_price`, `fill_quantity`, `fee`, nullable `submitted_at`, `filled_at` |
| `positions.parquet` | `trading_date`, `symbol`, `direction`, `quantity`, `avg_price`, `margin` for positions after daily settlement |
| `ledger.parquet` | `trading_date`, `timestamp`, `entry_id`, `entry_type`, signed `amount`, `balance_after`, nullable `source_id` and `symbol` |
| `orders.parquet` (v2) | `trading_date`, `order_id`, nullable `decision_id`, `kind`, `symbol`, `side`, `offset`, `quantity`, `status`, `filled_quantity`, nullable `average_fill_price`, `reason`, `submitted_at`, `filled_at` |
| `decisions.parquet` (v2) | `trading_date`, `decision_id`, `timestamp`, `symbol`, nullable `target_quantity`, nullable `weight`, nullable `payload` |
| `allocations.parquet` (v2) | `trading_date`, `decision_id`, nullable `requested_quantity`, `admitted_quantity`, `share`, `notional`, `reason` |

Parquet dates use `date32`. Timestamps are ISO 8601 strings preserving the input UTC offset when
present. An offset-free timestamp carries the engine's local wall-clock time. Counts are integers.
Quantities are fractional-capable lots. Prices are in the contract's quote units. Monetary values
use the account currency and retain float64 precision. Equity is the engine's settled ledger
balance before deducting reserved margin. Fees are positive costs obtained from commission ledger
entries. The ledger contains each cumulative entry once, on the replay day that generated it.
Columns are non-nullable except where noted. Empty tables retain the schema. An explicitly planned
day with no signals and no open positions still has a daily row with zero fills and carried equity.

## Trace (v2)

`orders.parquet` holds every terminal order snapshot: filled, partial, rejected or cancelled, with
the rejection or cancellation reason. A decision order has an ID of the form
`target-<date>-<opportunity-index>-<attempt>` and `kind` is `decision`. For a weight target,
`decision_id` is `<date>#<target-index>`: the index is its order among that day's weight targets,
not its opportunity index, which can differ when a universe gap is skipped. Direct-quantity orders
use the opportunity index. Engine forced closes at the end of the window have IDs starting with
`backtest-finalize-`, `kind` `finalization` and no decision. Any other order has `kind` `other` and
no decision.

`decisions.parquet` holds the records a strategy appends to its `decisions` attribute while it
prepares replay days. A strategy that records decisions must record exactly one per opportunity
(or per weight target, including gaps) of each replay day, in order and including zero targets,
with the explicit trading date;
the command verifies that equality before publication and fails the run when it does not hold.
When a strategy records nothing the table is empty and the manifest states that decisions were not
recorded, so an unrecorded stage is distinguishable from a recorded empty one.

`allocations.parquet` holds, for every opportunity, the requested quantity, the quantity admitted
after capital, fee and margin allocation and a reason when they differ; opportunities skipped by the
session admission window carry no admitted quantity. Weight allocations also record the instance
`share` and target `notional` (`share * abs(weight)`). A universe gap with no effective contract
has null quantities, share and notional, and a gap reason. A fill links to its order by `order_id`
(the fills table has no `decision_id` column); the order links to its decision by `decision_id`,
and a decision to its allocation by `decision_id`.

## Execution timing

`same_close` is the default timing and is look-ahead-sensitive: the decision and execution use the
same bar close. Strategies declare their `decision_timing` explicitly. Weight strategies may instead specify `next_open`: an order is submitted at the decision
bar and filled at the next tradable bar's open. Pending orders can cross a session boundary; when
no next bar is available within the replay window, they are cancelled with reason `window end`.
The `submitted_at` and `filled_at` fields distinguish the clocks; fill `timestamp` is the fill
clock. Direct-quantity strategies currently accept `same_close` only.

## Compatibility and failure

The reader accepts complete `v1` and `v2` results. A `v1` result has the first four tables and no
run metadata, orders, decisions or allocations; writers publish `v2`.

Choose a new or empty directory for every run. A failed run can leave files in the reserved
directory; its output is not marked complete and the reader requires the complete manifest and all
files.
