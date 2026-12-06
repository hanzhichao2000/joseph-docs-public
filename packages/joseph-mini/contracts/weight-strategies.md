# Batch configuration and weight strategies

## Configuration

Batch accepts JSON or YAML. Configure plugins, inclusive `start` and `end` dates, a portfolio,
strategy instances, and DAL sources for every demand. Both dates may instead be supplied together
on the command line. The portfolio contains exactly one account with nonnegative `initial_capital`,
a `commission` schedule (`rate` and `fixed_per_lot`, both defaulting to zero), and an optional
`kind` (`virtual`, the default, or `physical`). Its allocation policy is `equal_notional`.

A weight strategy also requires `universe.rule`, with a rule `name`, `version`, and `metric`
(`open_interest` or `volume`). Optional rule parameters include `min_open_interest`, `min_volume`,
`min_days_before_expiry`, and `ratio`. `universe.initial` optionally maps each product to its
initial main contract when earlier history is unavailable; it defaults to an empty mapping.

The following illustrates the configuration shape. The plugin, class and provider names are
placeholders; configure actual registered plugins and sources for the strategy's own demands too.

```yaml
plugins: [example_strategy, example_provider]
start: '2025-01-02'
end: '2025-01-03'
portfolio:
  accounts:
    - initial_capital: 3000000
      commission: {rate: 0.0001, fixed_per_lot: 0}
  allocation: equal_notional
universe:
  rule: {name: main, version: '1', metric: open_interest}
  initial: {PRODUCT: CONTRACT}
strategies:
  - klass: ExampleWeights
    params: {products: [PRODUCT], weight: 0.6}
dal:
  sources:
    trading_calendar: [example]
    contract-bars-5m: [example]
    contract-day: [example]
```

A strategy entry supplies `klass` and optional `params`, not money. Parameters declaring capital,
commission, or `fixed_per_lot` are rejected, as are strategy instances declaring `initial_capital`
or `commission_config`. The account's commission applies to replay. Equal-notional divides initial
capital equally by the number of configured strategy instances, including direct-quantity instances.

## Weight target protocol

A weight strategy declares `target_kind = "weights"`, a nonempty tuple of `products`, a valid
`timezone`, `planning = "calendar"`, and a nonnegative integer `warmup_sessions`. It supplies the
usual data demands and `session_admission`, a nonempty `clock` naming a capability in its own
demands, and a nonnegative integer `lookback_sessions` (default zero, excluding booleans). It
implements `decide(as_of, data)`, accepting both arguments positionally and returning ordered
`(product, weight)` pairs. Mini invokes it at the admitted clock events. Strategies that only
implement weight `prepare()` must migrate to `clock` and `decide`. The framework
also declares `contract-day` demands for each product over warm-up and replay sessions and
`contract-bars-5m` demands over replay sessions; calendar planning declares `trading_calendar`.
Configure a source for each of these and any strategy-specific demands.

The read-only `data.rows(capability)` view covers only capabilities the strategy demanded, for the
current trading session and up to `lookback_sessions` earlier planned sessions. Rows require an
explicit trading `day` and a timezone-aware `timestamp` no later than `as_of`. Contract-day rows
require a timezone-aware `known_at` no later than `as_of`; when other rows declare `known_at` or
field `availability`, the same cutoff applies, and fields not yet available are hidden.

At each target's decision time, DAL Universe resolves the effective main contract using the
configured rule, previous resolution and only contract-day rows and fields known by that time.
The framework sizes a target as `share * weight / (close * multiplier)`, retaining the previous
quantity for a product while its contract and weight are unchanged. Allocation then admits the
quantity subject to engine constraints. If no effective main contract exists, the decision remains
visible as a gap in the allocation table and the per-decision universe record.

Direct-quantity strategies retain their existing protocol: `prepare` maps replay dates to callables
that receive positions and return replay days containing quantity opportunities and settlement
inputs. Their target quantities are not sized by the portfolio; the batch binds each
direct-quantity instance to its share of the account before planning
([strategy account binding](strategy-binding.md)), and the account's commission funds its replay.
See [batch results](batch-results.md) for timing and trace details.

For a fixed sequence of weights, replaying with data after a decision time altered should leave the
universe decision, allocation, submission and other history up to that time unchanged; later
execution and outcomes can differ. This is a point-in-time property, not a promise that a strategy
will emit the same weights when its inputs change.
