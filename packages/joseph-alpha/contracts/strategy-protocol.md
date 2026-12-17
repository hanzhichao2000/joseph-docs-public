# Strategy protocol

`joseph_alpha.Strategy` is a base for strategy definitions. It does not import an executor or data-access package; execution and data access belong to the executor and concrete strategy.

## Identity and factors

A subclass declares a non-empty registered `name`. `decision_timing` defaults to `next_open`; a strategy may declare another executor-supported timing. `factors` is a tuple of factor kernels, empty by default. `describe()` returns the name, timing, planning mode, warm-up count, each kernel's factor ID, kernel ID, algorithm version and parameters, and the strategy parameters. Override `parameters()` to supply strategy-specific parameters; its default is an empty mapping.

## Execution attributes

A strategy does not declare capital or commission settings: these belong to the portfolio account. The executor rejects a strategy that declares either before data access. A strategy may declare whether `session_admission` applies; it defaults to false.

## Calendar planning

`planning` defaults to `none`; set it to `calendar` to request executor-derived sessions. `warmup_sessions` is a non-negative integer, defaulting to zero. The executor supplies session dates and warm-up dates to `plan(sessions, warmup_sessions)`, which stores them in `sessions` and `warmup_dates`. A subclass can override the method for further preparation and call the base method to retain the lists. Both lists start empty.

## Decisions

`record_decision(trading_date, timestamp, symbol, weight=None, quantity=None, **inputs)` appends to `decisions`. Exactly one of weight and quantity is required. A weight record identifies a product by `symbol` and carries `weight` without quantity; a direct-quantity record identifies a contract by `symbol` and carries `quantity` without weight. Additional inputs are in an `inputs` mapping. Its `decision_id` is `<trading_date>#<index>`, where the index counts records for that trading date from zero. Dates are explicit rather than inferred from timestamps. The list starts empty and is available for executor publication.

A strategy that records decisions must record exactly one for each target opportunity it hands to execution, in opportunity order for each date, including zero targets. Thus the record index equals the opportunity index, including opportunities later skipped by admission. Executors may verify that correspondence.

## Data demands and decisions

Concrete strategies implement `demands(start, end)` to declare their dated data requirements. The concrete strategy supplies any executor- or data-access-specific types; money and execution inputs belong to the executor or portfolio account.

A `WeightStrategy` declares a non-empty tuple of non-empty `products`, a non-empty `timezone`, and a non-empty `clock` identifying its decision schedule. `lookback_sessions` is a non-negative integer, defaults to zero, and declares the session lookback needed by the strategy; booleans are not accepted. It implements `decide(as_of, data)`, accepting both arguments positionally and returning an ordered sequence of `(product, weight)` pairs from the injected as-of data. It records one decision per target opportunity as described above.

The inherited `build_targets(as_of, weights, context)` resolves each product to its effective contract and delegates quantity sizing to the injected allocation. A missing contract produces a target with a reason instead of a quantity. Subclasses cannot override `build_targets`. Existing weight strategies that implement only `prepare()` must migrate to `decide(as_of, data)` and declare `clock`; they are no longer compatible with `WeightStrategy`.

Direct-quantity strategies continue to implement `prepare(start, end, events)` to prepare replay days from admitted events; their decision records carry quantities and contract symbols. The base `demands`, `decide`, and `prepare` methods raise `NotImplementedError` when called without an implementation.

## Ranking and composite targets

`positive_top_k`, `TopK.select`, and `long_short_weights` require callers to migrate from
implicit symbol interpretation: declare homogeneous `granularity="asset"`, `"product"`, or
`"contract"`, or provide complete `FuturesIdentity` mappings and an aware `as_of`, without
a granularity declaration. Each identity states kind, product, executable contract and that
instant. Futures scores are rekeyed to contracts; equal aliases collapse, distinct contracts
remain distinct. Missing or stale identities, conflicting product mappings or alias scores,
and conflicting risk values are rejected. No symbol spelling determines identity.

`SignalTarget(signal, as_of, contract, weight)` and `compose_targets` combine finite weights
only for the same instant and contract while retaining contributions. Duplicate signal, instant
and contract combinations fail. The inherited final `build_composite_targets(as_of, signals,
products, context)` requires an explicit product for each contract, positive finite prices and
multipliers, and a finite allocated quantity. It calls the injected allocation once per contract;
it does not combine strategies or accounts. `decide` remains required even when an executor
supports an optional composite hook. These interfaces require an Alpha build that provides them;
older builds cannot run this composite path.
