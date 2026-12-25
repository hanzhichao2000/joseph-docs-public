# Batch configuration and weight strategies

## Configuration

The named-account configuration below requires a matching Mini build. JSON and YAML use
the same model. Set both inclusive dates in the configuration or pass both on the command line.
Declare named `portfolios`, `accounts` and `strategies`. Each strategy references a portfolio
and explicitly lists one declared account ID as `accounts: [demo]`, even if only one account
exists. Omitted, null, non-list, empty, duplicate or unknown account references, the old singular
`account` key, and mixed old and new keys are rejected before data access. Multiple valid account
IDs in one strategy raise `NotImplemented` before data access. Use distinct strategy IDs for
independent runs on different accounts. The old singular portfolio block and account commission
fields are rejected.

An account has an ID, initial capital and optional kind (default `virtual`). A `physical`
account is a local simulation only. In the execution environment, map its logical ID to a
unique simulator name in the JSON object `JOSEPH_MINI_SIMULATED_ROUTES`. Missing or duplicate
bindings fail before market data is read. Do not supply credentials or broker identifiers.
Keep routes out of configuration and results.

A weight strategy names a `primary_instrument`: a fixed contract or a ranked selector such as
`%1`, `@1`, `$1`, or `*2`. Use a positive rank supported by the strategy and its filter. A selector requires an activated DAL Universe filter plugin. When `universe`
is declared, `plugins` must list at least one plugin, and `filters` may configure only activated
plugins. The futures filter optionally accepts `min_volume`, `min_open_interest`, and
`min_days_before_expiry`. Use `min_sessions_before_expiry` with an admitted trading calendar
for a session-based threshold. Conflicting aliases of a single contract fail selection.

The following illustrates the configuration shape. The plugin, class and provider names are
placeholders; configure actual registered plugins and sources for the strategy's own demands too.

```yaml
plugins: [example_strategy, example_provider]
start: '2025-01-02'
end: '2025-01-03'
portfolios:
  - {id: equal, klass: EqualNotional}
accounts:
  - {id: demo, initial_capital: 3000000}
trading_gateway:
  klass: NaiveBarGateway
  params: {fill_timing: next_open, commission_bp: 1, slippage_bp: 0}
universe:
  plugins: [futures]
  filters:
    futures: {min_volume: 100, min_open_interest: 100, min_days_before_expiry: 5}
strategies:
  - id: strategy-1
    klass: ExampleWeights
    portfolio: equal
    accounts: [demo]
    params: {primary_instrument: 'CFFEX.IF*1', weight: 0.6}
dal:
  sources:
    trading_calendar: [example]
    execution-costs: [example]
    contract-bars-5m: [example]
    contract-day: [example]
    contract-catalog: [example]
    contract-observation: [example]
```

The example uses `NaiveBarGateway`, the registration and discovery identity and default selection,
provided by the `joseph-trading-gw-bar` distribution. `gw-bar` is the pre-migration identifier.
Admission must check the capabilities of the instrument and account, not infer the asset from
the shape of `universe`.

Mini supports multiple explicit modules extending strategies and providers. Duplicate registrations
are rejected before strategy or provider activation with a generic message that does not echo keys;
later modules cannot overwrite earlier ones. `dal.sources` determines data source priority. `batch-fixture` and `cash_batch` are for tests.

Futures strategy parameters cannot set capital or commissions. The gateway validates
`trading_gateway.params` and reports effective costs. Supply the required historical
economics via DAL; strategies must not hard-code settlement prices, multipliers or margin rates.
The gateway receives orders and produces execution reports, Exec handles execution algorithms,
and Mini/OMS owns orders, whole lots, pending-order reserves, margin, mark-to-market and
settlement. Explicit zero overrides a rate. Fill prices already include slippage.

Use one allocation policy per futures account. `EqualNotional` reserves a fixed share per
bound instance. `ActiveEqualNotional` splits the weight budget among eligible instances.
Each futures strategy has an independent execution ledger. A shared physical simulation
rejects overlapping or unverified product sets. There is no same-contract order netting.
The reference owner uses whole lots and allows a positive account `leverage_limit`.
Only a virtual futures simulation may request `fractional_diagnostic: true`.
Before opening, reserve losses per position and costs of remaining pending orders.
Unsettled gains on one position cannot fund another.

## Factor and cash inputs

A named factor has `id`, `klass` and optional `params`. Install compatible Alpha components.
A futures strategy consuming a factor implements `bind_factors(registry)`.
For `ExternalForecast`, select `model_id` and `horizon` and supply a CSV `path` relative
to the configuration. Columns are `date,available_at,symbol,score,horizon,model_id,fold`.
Reject duplicate model, symbol, horizon and date keys, even across folds. Use the trading
calendar to check that availability is known by decision time and strictly before entry.

The current cash path uses an instrument list as `universe`, a single registered daily adapter under
`dal.sources.daily_bars`, and `CashBarGateway` with next-close execution. The adapter
supplies the review calendar and previous-close inputs. Shared strategies must review
together. Their target weights receive equal budgets before settlement. Cash accounts
use positive initial capital, whole units and no leverage override. This path does not
accept cache or replay overrides. See the [proposed daily close contract](daily-close.md)
for the shared execution path and the independent reconciliation required before retirement.

The following cash Batch admission contract requires matching Mini and daily adapter versions;
compatible versions are pinned to main commits, with no tagged release yet. Each `DAILY_INPUTS` entry remains a callable
builder. Attach a synchronous `validate_cash_universe(config)` function to that callable. It receives
a separate normalized configuration dictionary and must use an authoritative local catalog to
confirm cash daily support for every requested instrument and any dataset restrictions. It must
perform no data requests or credential access. Return `True` only on complete success. Missing
hooks, exceptions and all other results fail before the builder runs. Keep the existing
`build(config, factors, strategies, portfolios)` call and return tuple. Every strategy and benchmark
weight key must belong to the configured universe. Registering only a DAL provider does not satisfy
this contract.

For a plain function, assign `build.validate_cash_universe = validate_cash_universe` before
registration. A callable object can expose the same method. A wrapper must expose the check for the
dataset it actually builds. Legacy builders without the hook must migrate before upgrading Mini.

## Weight target protocol

A weight strategy declares `target_kind = "weights"`, a nonempty tuple of `products`, a valid
`timezone`, `planning = "calendar"`, and a nonnegative integer `warmup_sessions`. It supplies the
usual data demands and `session_admission`, a nonempty `clock` naming a capability in its own
demands, and a nonnegative integer `lookback_sessions` (default zero, excluding booleans). It
implements `decide(as_of, data)`, accepting both arguments positionally and returning ordered
`(product, weight)` pairs. Mini invokes it at the admitted clock events. A strategy with [timers](../README.md#timer-strategies) is instead asked through `decide_timer` only at fired boundaries. Strategies that only
implement weight `prepare()` must migrate to `clock` and `decide`. The framework
also declares `contract-day` demands for each product over warm-up and replay sessions and
`contract-bars-5m` demands over replay sessions; calendar planning declares `trading_calendar`.
Configure a source for each of these and any strategy-specific demands.

The read-only `data.rows(capability)` view covers only capabilities the strategy demanded, for the
current trading session and up to `lookback_sessions` earlier planned sessions. Rows require an
explicit trading `day` and a timezone-aware `timestamp` no later than `as_of`. Contract-day rows
require a timezone-aware `known_at` no later than `as_of`; when other rows declare `known_at` or
field `availability`, the same cutoff applies, and fields not yet available are hidden.

Before any of a replay day's targets are built, Mini fixes that day's selection. For a selector,
an activated DAL Universe filter plugin determines one selection per replay day and strategy instance, from the
previous session's admitted contract catalog and the observations its selector needs, each field with its availability clock,
at a cutoff no later than any of that day's decision times; a fixed primary instrument is used as is
and needs no plugin. A target decided that day uses that snapshot and cannot precede its cutoff.
The framework sizes a target as `share * weight / (close * multiplier)`,
retaining the previous quantity for a product while its contract and weight are unchanged. Allocation then admits the
quantity subject to engine constraints. A null selection produces a null universe record and no
weight targets are built for that day. A target whose resolved contract has no bar at its decision
time, or whose built target carries no contract, is visible as a gap in the allocation table; a built
target that names a contract without a quantity is an error.

## Optional composite decisions

A compatible weight strategy can implement `decide_composite(as_of, data)` alongside the
required `decide`. When present, Mini calls the composite hook at each admitted clock event.
It returns an ordered sequence of mappings with exactly `signal`, `as_of`, `selector`, and
`weight`: a nonempty signal ID, an aware timestamp equal to the decision instant, an instrument
reference, and a finite numeric weight. For example, a strategy can return
`[{"signal": "fast", "as_of": as_of, "selector": "CFFEX.IF%1", "weight": 0.4},
 {"signal": "slow", "as_of": as_of, "selector": "CFFEX.IF%1", "weight": -0.1}]`.
It records one decision per contribution if recording decisions.

Declare the ordered `primary_instrument` and optional unique tuple `additional_instruments` on
the strategy; additional instruments require the composite hook. Every selector needs an
activated Universe filter. Each instrument resolves independently before decisions, using the
previous session's admitted catalog and needed observations at the day's cutoff. For fixed
composite legs Mini also admits catalog evidence: explicitly declare a unique nonempty
`catalog_products` tuple when needed; all-fixed declarations default to `products`, while mixed
declarations can use the dynamic selectors' catalog scopes. Those scopes must actually cover
each fixed contract. A fixed contract must have one unambiguous eligible catalog match, known
by the cutoff, listed by the previous session and not expired on the replay day. This catalog
requirement is specific to composite fixed legs; the ordinary single fixed path remains as above.

Mini resolves each contribution against its snapshot and visible product evidence, then combines
only the same contract at the same instant and allocates once per resulting contract. Different
contracts remain separate even within one product. Allocation uses the instance's account share;
this does not net orders or combine separate strategy instances or accounts. Duplicate signal
contributions to one contract, missing or ambiguous mappings, conflicting authority, unavailable
or late evidence, absent prices, invalid sizing inputs and invalid builder results fail the run.
Multiple declared instruments require every resolution to succeed. The output retains each
contribution and its selection evidence; see [batch results](batch-results.md).

This optional path requires compatible Mini and Alpha builds providing `SignalTarget`,
`compose_targets` and `build_composite_targets`; an older Alpha dependency without these APIs
cannot execute it. Ordinary single-target strategies do not need the composite hook.

Direct-quantity strategies retain their existing protocol: `prepare` maps replay dates to callables
that receive positions and return replay days containing quantity opportunities and settlement
inputs. Their target quantities are not sized by the portfolio; the batch binds each
direct-quantity instance to its share of the account before planning
([strategy account binding](strategy-binding.md)), and the gateway prices the fills.
Keep the strategy, data revision, economics, execution and Bar gateway fixed when switching
`order_owner` from `mini-reference` to a compatible [weight-target owner](../../../contracts/order-owner-protocol.md#weight-target-admission).
Compare allocations, orders, fills, fees, positions and equity. Owners can apply different
collateral policies, so inspect resizing reasons alongside results.

See [batch results](batch-results.md) for timing and trace details.

For a fixed sequence of weights, replaying with data after a decision time altered should leave the
universe decision, allocation, submission and other history up to that time unchanged; later
execution and outcomes can differ. This is a point-in-time property, not a promise that a strategy
will emit the same weights when its inputs change.
