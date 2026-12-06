# joseph-mini

Generic trading core; single JO execution authority; no strategy-specific code.

Orders travel through a trading gateway, `joseph-trading-gw`
([protocol](../../contracts/trading-gateway-protocol.md)); the batch setting `gateway` names
the plugin and defaults to the bar gateway `gw-bar`.

Public package. Private material lives in the private docs repository under the same path.

- `architecture/`: public architecture notes and designs
- `adr/`: public ADRs (global numbering, `Scope: joseph-mini`)
- `contracts/`: public contracts owned by this package (≤200 lines each)
