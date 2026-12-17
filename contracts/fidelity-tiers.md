# Fidelity tiers and promotion

## TL;DR
Scope: Engine fidelity tiers and promotion boundaries.
Not covered: An equivalence guarantee between engines.
Dependencies: A pinned revision, engine and qualified source.
Audience: Readers interpreting results and claims.
See [Glossary](glossary.md) for defined terms.

| Tier | Engine | Guarantees | Claim label |
|---|---|---|---|
| pilot | open-source experiment engine on a pinned revision | none from the platform profile; experiment accounting only | hypothesis_only |
| day | joseph-mini day-engine with the bar gateway `NaiveBarGateway` | full platform profile at bar fidelity | claim-grade with a qualified source |
| tick | the private tick kernel via mini's contract | simulator invariants (shared liquidity budget, determinism) | claim-grade; private evidence only |
| live | a venue adapter of `joseph-trading-gw`; none is planned | account, HALT, single execution authority | live evidence |

No engine-equivalence protocol exists between pilot and mini. A pilot result enters the platform
only through re-implementation and an independent mini run, whose result is a new result rather
than a confirmation of the pilot number.
