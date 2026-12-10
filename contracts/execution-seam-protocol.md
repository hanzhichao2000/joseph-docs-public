# Execution seam protocol (joseph-exec)

The execution seam mediates between the order owner and an execution algorithm. See the
[package map](repo-map.md), [gateway protocol](trading-gateway-protocol.md) and
[execution vectors](../packages/joseph-exec/contracts/execution-vectors.md).

## Two layers

The order owner calls `Execution.execute`; the seam package drives the attached algorithm and
provides its sink. The host discovers an algorithm by entry point and imports no algorithm plugin.
The algorithm implements `on_order(order, context)` and receives one planned order, the
information available in the decision's as-of view (`context.data`), and the sink
(`context.sink`). It never receives positions, balances, margin, the order owner, the host or a
gateway. No market event is pushed to an algorithm yet.

## Orders and sink

A `PlannedOrder` is the host's order for one leg of a decision: `command` is an
`OrderCommand` with an identifier assigned by the host, `decision_id` identifies the decision,
and `leg` is the leg index. The owner retains the plan of the target's legs. A `ChildOrder` has
the command's fields without `order_id`: `symbol`, `side`, `offset`, `type`, `quantity`, `price`,
`timing`, `as_of` and `after`.

The sink holds all emissions until `on_order` returns. The host admits exactly one `ChildOrder`
identical to the planned command in type and value of every field, including its clock
representation and waits (`after`), and refuses any other result. Numbers must be finite and
`after` must be a tuple of strings. On refusal `ExecutionRefused` fails the run and nothing for
that planned order is submitted. On success the host calls the owner's `submit` with the original
command, preserving its identifier. An algorithm exception also prevents submission.

## Capabilities and errors

An algorithm declares `algo_id` and its tuple of `capabilities`. Before data access, the caller
checks the execution's requirements against admitted capabilities using
`check_capabilities(execution, admitted)`; missing capabilities raise `ExecutionError`. An as-of
view exposes `as_of` and `rows(capability)`; when no view was supplied, accessing it raises
`ExecutionError`. `ExecutionRefused` is a subclass of `ExecutionError` for rejected algorithm
output. `ExecutionError` also reports discovery, capability and vector errors.

## Discovery and reference algorithm

The entry-point group is `joseph_exec.algos`; the entry-point name is the registered id and its
object is a callable factory. `discover_execution_algos()` loads the factories and rejects
duplicate names and non-callables. `open_execution(name, **inputs)` opens one algorithm and
rejects unknown ids and objects that do not implement the protocol. The reference algorithm
`immediate` declares no capabilities and emits a child matching the planned command.

## Equivalence vectors

The [public vector record](../packages/joseph-exec/contracts/immediate-001.md) and
[format and case index](../packages/joseph-exec/contracts/execution-vectors.md) define cases
for the reference algorithm. Each case gives an input and expected submission or refusal; its
digest is SHA-256 of the RFC 8785 canonical JSON encoding of `input`. The runner checks the
digest and the actual outcome for each case.
