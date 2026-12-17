# Environment fidelity

Status: draft  ·  Date: 2026-12-03  ·  Scope: principle for the joseph-* package family (api, dal,
mini, pilot, live). Companion contracts: [fidelity tiers](../contracts/fidelity-tiers.md),
[repo map](../contracts/repo-map.md).

## Two kinds of fidelity

Research software is usually judged by **data fidelity**: no future information in the table. That
is enough for supervised research — prepare a dataset, fit a predictor. The joseph-* family is
built for three things that need more:

- **Reinforcement learning.** A policy learns from interaction. The gap between training and the
  real venue is a property of the environment, not the model: a policy trained where fills always
  succeed and nothing expires learns to rely on those fictions.
- **Derivatives.** Expiry, rollover, settlement, margin and forced close are rules of the world,
  not columns of a dataset. A simulator unaware of expiry values an option as if it were a stock.
- **Risk control.** Hard limits and HALT are part of the environment a policy learns in; a check
  applied after training is one the policy never learned to satisfy.

So the family is judged by **environment fidelity**: the world responds like the venue.
External research, data and execution tools can be used behind the relevant interfaces. The family
keeps three definitions of its own.

## Three owned definitions

1. **Universe — what to trade.** A declaration resolved per trading day against contract
   revisions, not a hardcoded symbol list; contracts expire and list. For a policy this is the
   action space, and its membership changes daily.
2. **Revision — which bytes.** Capability, revision id, window and content digest; preflight
   proves coverage or declares the unverified prefix. This is what makes a run reproducible.
3. **Order, account and risk semantics — how the world responds.** Intent → plan → order → fill
   under plan-first execution, with hard risk, HALT and forced close inside the environment.

Everything else is an engine or a tool behind a boundary adapter: Joseph's definitions do not leak
into engines, engine semantics do not leak into Joseph, and the claim label is applied at the
boundary.

## Environment tiers

| Tier | Dynamics | Claim label |
|---|---|---|
| vector | precomputed features + vectorized evaluation; ideal fills | hypothesis_only |
| day (bar fidelity) | the joseph-mini day-engine with fills from the bar gateway `NaiveBarGateway`: close and next-open | claim-grade with a qualified source |
| tick | L2 snapshot simulator contract: shared liquidity budget, deterministic stream | claim-grade; private evidence |
| live | a real venue through a venue adapter of `joseph-trading-gw`; none is planned | live evidence |

Pilot is the playground: light, open-source tools, pinned revisions. Its results are hypotheses
whatever engine it uses, and no engine-equivalence protocol exists between pilot and mini.

```mermaid
flowchart LR
    C["Contract revisions"] --> U["Universe declaration"]
    U -->|resolved per date| S["Tradable set"]
    S --> O["Observation / action space"]
    O --> P["pilot: vector"]
    O --> D["mini: day (bar fidelity)"]
    O --> T["mini: tick"]
    O --> L["mini: live"]
```

Caption: each question selects an appropriate branch from common inputs; pilot and mini are
independent, and no progression between branches is required.

## Consistency across tiers is attribution, not equality

Comparable platform runs can share invariants under explicitly matched assumptions: the accounting
identity (`equity == cash + unrealized PnL`), universe resolution, intent semantics, cost rules from
the same point-in-time tables, determinism under the same revision and seed, and constraints inside
the environment. These are not guarantees for every tier or for live trading.

A vector result is an ideal-fill reference, not a guaranteed bound: partial fills can cut either
way. When comparable platform runs explicitly match all other relevant assumptions, differences
can be attributed to execution — slippage, partial fills or queueing. Otherwise, differences may
also reflect unmatched assumptions, data or implementation behavior.

## Mode switching is per question

| Question | Mode |
|---|---|
| Does this signal carry information? | vector |
| Does this strategy survive platform rules? | day (bar fidelity) |
| Does this execution survive the book? | tick |
| Does it make money? | live |

A strategy that emits intent can be reused across compatible modes, subject to their interfaces and
explicitly matched assumptions. Reinforcement learning is a possible future use of these
environments, not a prescribed execution curriculum.
