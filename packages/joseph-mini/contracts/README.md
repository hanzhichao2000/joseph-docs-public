# Contracts

Short, field-level, at most 200 lines each.

- [Order owner protocol](../../../contracts/order-owner-protocol.md): `joseph_mini.oms` owner
  protocol, six quantities, run clock, owner timers, discovery (`joseph_oms.owners`), import
  guards and admission vectors; strategy timers are in the [package notes](../README.md#timer-subscriptions)
- [Batch invocation and result format](batch-results.md)
- [Batch configuration and weight strategies](weight-strategies.md)
- [Daily close for ETFs and futures (proposed)](daily-close.md)
- [Strategy account binding](strategy-binding.md): which strategies the batch binds to their
  share of the account, when, and what a strategy never receives

## Snapshot simulator

A DAY order's remaining quantity continues matching against the current order book at each valid
processing step, with snapshots sharing a receive time grouped together, including at an exchange
price limit. For each symbol in a group, matching uses the order book from its last snapshot.
After a partial fill, current displayed liquidity is subject to the available shared
liquidity budget and the order's own limit price. All orders may fill exactly at an exchange price
limit. Preflight rejects only the current remaining quantity if its eligible liquidity would require
a buy strictly above the upper limit or a sell strictly below the lower limit; prior fills remain.
IOC fills consume the shared liquidity budget; any
unfilled IOC quantity is canceled immediately without further reducing that budget.
