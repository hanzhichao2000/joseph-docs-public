# Glossary

Entries match exact case-sensitive phrases with identifier boundaries in contract text.
The first matched use in a contract body follows that contract's TL;DR glossary link.

## pinned revision
An identified, fixed revision used as a reproducible data input.

## submodule pointer
The commit hash a parent Git repository records for a nested repository checkout. The recorded commit remains fixed until the pointer is updated; a [pinned revision](#pinned-revision) similarly fixes a data input.

## revision record
A record identifying a data revision and its provenance, receipt, files and digests.

## preflight
A check that required data capabilities, instruments and coverage are admitted before use.

## Universe filter plugins
Plugins that select a universe of instruments from admitted inputs through the DAL host.

## order owner
The component responsible for order admission and lifecycle, using injected execution and gateway ports.

## execution seam
The boundary between an order owner and an execution algorithm that plans physical orders.

## planning port
The injected interface through which an order owner requests execution plans.

## checked session
A gateway session that validates commands and exposes execution reports to its caller.

## equivalence vectors
Public test cases used to check whether an implementation satisfies a host contract.

## hypothesis_only
A claim label for exploratory results that are not claim-grade evidence.

## OrderCommand
The shared command carrying a physical order's submission fields to a gateway.

## LogicalOrder
A shared order representing decision intent rather than a direct gateway submission.

## PhysicalOrder
A shared executable order with its own identifier that can be converted to an order command.

## OrderBookSnapshot
A shared representation of the visible market book at a point in time.

## ExecutionReport
A shared report describing a gateway order event or outcome.

## JO
The single execution authority responsible for execution decisions in the described order flow.

## -native
A naming convention for a repository implementing a public host contract and subject to its admission rules.

## L2 snapshot simulator
A simulator that models order matching against level-two order book snapshots under a defined contract.

## next_open
An order timing that places an order at the open of the next eligible bar.

## gw-bar
The reference gateway plugin that processes orders using bar data.

## immediate
The reference execution algorithm provided alongside the execution host.

## alpha-lite
The built-in reference backend for the public factor and model host.

## DAL
The data access layer that hosts provider plugins and manages data capabilities and revisions.

## Copilot
Joseph Copilot is an entry point for generic evaluation and examples using available components.

## synthetic data
Artificially generated data used for demonstrations or tests rather than observed market data.

## SOURCE.md
A source citation file accompanying an example or replication of a published strategy.
