# Execution seam protocol (joseph-exec)

## TL;DR
Scope: The execution planning seam and algorithm contract.
Not covered: Order ownership and gateway implementation details.
Dependencies: Shared execution types, an order owner and gateway.
Audience: Execution algorithm and host authors.
See [Glossary](glossary.md) for defined terms.

The execution seam mediates between the order owner and an execution algorithm. See the
[package map](repo-map.md), [order owner protocol](order-owner-protocol.md),
[gateway protocol](trading-gateway-protocol.md) and
[execution vectors](../packages/joseph-exec/contracts/execution-vectors.md).

## Two layers

The host injects the execution planning port into the order owner; the order owner asks the seam
for physical orders via `Execution.plan` (with `Execution.execute` kept as the legacy
command-submission path). The seam package discovers an algorithm by entry point, drives it and
provides its sink. Neither the host nor an order owner imports an algorithm plugin, and an
algorithm imports no order owner.
The algorithm implements `on_order(order, context)` and receives one planned (logical) order, the
information available in the decision's as-of view (`context.data`), and the sink
(`context.sink`). It never receives positions, balances, margin, the order owner or a gateway.

## Orders, identifiers and sink

A `PlannedOrder` carries the logical order for one leg of a decision: `command` (`OrderCommand`
with the host-assigned logical identifier), `decision_id` and `leg`. The corresponding shared
records in `joseph-api` are `LogicalOrder` and `PhysicalOrder` (see [data model](data-model.md)).
A `ChildOrder` carries `symbol`, `side`, `offset`, `type`, `quantity`, `price`, `as_of`,
`after`, plus optional physical `order_id`, `logical_order_id` and `deadline`. It carries no fill
policy: gateway session configuration owns matching time, independently of the decision clock. The algorithm
assigns each physical order's `order_id` deterministically from its inputs without using venue
identifiers; the link to its logical order is `logical_order_id`, never parsed from either ID.

The planned command's `as_of` is the decision's information clock: the latest moment the
submitter had seen. `context.data.as_of` is the cutoff of the view supplied by the caller for
that decision. On capability-enabled later calls, a physical order's `as_of` equals the supplied
call cutoff and the view is bounded by that cutoff.

The sink holds all emissions until `on_order` returns. Under `single-physical` (the current host
admission path), the seam admits exactly one `ChildOrder` matching the planned command in type and
value of every command field, including clock representation and `after`, with `logical_order_id`
matching the planned ID and finite numeric values. Algorithms declaring `features` must provide
both `order_id` and `logical_order_id`; legacy algorithms without `features` default missing IDs
to the planned ID. On refusal `ExecutionRefused` fails the run and nothing is submitted. `plan`
returns the validated child orders to the owner; `execute` forwards the planned command to `submit`.

## Capabilities and features

An algorithm declares `algo_id`, view `capabilities`, and execution `features` separately:

| Kind | Name | Meaning / compatibility rule |
| --- | --- | --- |
| Algorithm feature | `single-physical` | emits one physical order identical to the logical order at the decision; mutually exclusive with `split` |
| Algorithm feature | `split` | emits several physical orders over time; requires owner feature `stepping`; refused under `same_close` and dependent legs |
| Algorithm feature | `gap-fill` | answers confirmed deadline remainders (`delta`); requires both `split` and owner feature `deadline-cancel` |
| Owner feature | `stepping` | schedules algorithm wake-ups strictly after cutoff and drives later calls |
| Owner feature | `deadline-cancel` | cancels working physical orders at their algorithm-declared `deadline` and publishes the action |
| Owner feature | `bar` | bar-granularity book and release-point ownership |
| Owner feature | `tick` | tick-granularity book and step-level ownership |

Every algorithm provides exactly one of `single-physical` and `split`. Configuration checks fail
by name before data admission when declarations are invalid or an owner/gateway lacks a required
capability; missing capabilities are never worked around or silently fallen back. A caller also
calls `check_capabilities(execution, admitted)` before admitting market data for declared view
`capabilities`. When no view was supplied, reading `context.data` itself is allowed, but reading
`context.data.as_of` or calling `context.data.rows(...)` raises `ExecutionError`.
`ExecutionRefused` is a subclass of `ExecutionError` for rejected algorithm output.

## Discovery and reference algorithm

The entry-point group is `joseph_exec.algos`; the entry-point name is the registered id and its
object is a callable factory. `discover_execution_algos()` loads the factories and rejects
duplicate names and non-callables. `open_execution(name, **inputs)` opens one algorithm and
rejects unknown ids and objects that do not implement the protocol. The reference algorithm
`immediate` declares `features = ("single-physical",)`, no view `capabilities`, and emits one
child order carrying the planned ID as both `order_id` and `logical_order_id` with no `deadline`.

## Equivalence vectors

The [public vector record](../packages/joseph-exec/contracts/immediate-001.md) and
[format and case index](../packages/joseph-exec/contracts/execution-vectors.md) define cases
for the reference algorithm. Each case gives an input and expected submission or refusal; its
digest is SHA-256 of the RFC 8785 canonical JSON encoding of `input`. The runner checks the
digest and the actual outcome for each case.
