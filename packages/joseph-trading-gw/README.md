# joseph-trading-gw

Trading gateway for the joseph-* family: a plugin host plus gateway plugins. The order owner
submits order commands to a gateway session and receives execution reports. A plugin (bar fills,
tick fills or a venue) is discovered by entry point and never sees the order owner, the host or
the account. The host ships no fill logic.

Contracts: the [trading gateway protocol](../../contracts/trading-gateway-protocol.md) and, in
this directory, the public edition of the L2 snapshot simulator contract ([index](contracts/README.md)).

Source repository: https://github.com/hanzhichao2000/joseph-trading-gw

- `architecture/`: public architecture notes and designs
- `adr/`: public ADRs (global numbering, `Scope: joseph-trading-gw`)
- `contracts/`: public contracts owned by this package (≤200 lines each)
