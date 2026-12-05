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

## Data demands and preparation

Concrete strategies implement `demands(start, end)` to declare their dated data requirements and `prepare(start, end, events)` from admitted events. A weight strategy yields, per replay day, ordered `(timestamp, product, weight)` targets and records one decision per target. A direct-quantity strategy prepares replay days for execution. Money and execution inputs are not the strategy's. The base methods raise `NotImplementedError` naming the missing implementation. The concrete strategy supplies any executor- or data-access-specific types.
