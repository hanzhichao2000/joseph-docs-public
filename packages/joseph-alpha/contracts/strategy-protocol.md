# Strategy protocol

`joseph_alpha.Strategy` is a base for strategy definitions. It does not import an executor or data-access package; execution and data access belong to the executor and concrete strategy.

## Identity and factors

A subclass declares a non-empty registered `name`. `decision_timing` defaults to `next_open`; a strategy may declare another executor-supported timing. `factors` is a tuple of factor kernels, empty by default. `describe()` returns the name, timing, planning mode, warm-up count, each kernel's factor ID, kernel ID, algorithm version and parameters, and the strategy parameters. Override `parameters()` to supply strategy-specific parameters; its default is an empty mapping.

## Execution attributes

A strategy declares `initial_capital`, `commission_config` and whether `session_admission` applies. The base leaves capital and commission configuration unset and does not construct executor-specific configuration. The executor validates the supplied values. Session admission defaults to false.

## Calendar planning

`planning` defaults to `none`; set it to `calendar` to request executor-derived sessions. `warmup_sessions` is a non-negative integer, defaulting to zero. The executor supplies session dates and warm-up dates to `plan(sessions, warmup_sessions)`, which stores them in `sessions` and `warmup_dates`. A subclass can override the method for further preparation and call the base method to retain the lists. Both lists start empty.

## Decisions

`record_decision(trading_date, timestamp, symbol, target_quantity, weight=None, **inputs)` appends to `decisions`. A record retains these fields, with additional inputs in an `inputs` mapping. Its `decision_id` is `<trading_date>#<index>`, where the index counts records for that trading date from zero. Dates are explicit rather than inferred from timestamps. The list starts empty and is available for executor publication.

A strategy that records decisions must record exactly one for each target opportunity it hands to execution, in opportunity order for each date, including zero targets. Thus the record index equals the opportunity index, including opportunities later skipped by admission. Executors may verify that correspondence.

## Data demands and preparation

Concrete strategies implement `demands(start, end)` to declare their dated data requirements and `prepare(start, end, events)` to prepare replay days from admitted events. The base methods raise `NotImplementedError` naming the missing implementation. The concrete strategy supplies any executor- or data-access-specific types.
