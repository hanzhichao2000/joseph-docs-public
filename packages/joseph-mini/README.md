# joseph-mini

Generic trading core; single JO execution authority; no strategy-specific code.

Mini is also a batch replay core. A batch configuration chooses plugins, data sources, strategy
instances and a portfolio account with capital, commission and an allocation policy. Weight
strategies express product weights and use portfolio sizing; direct-quantity strategies provide
quantity targets themselves. Weight strategies use a declared clock and `decide(as_of, data)`;
direct-quantity strategies use `prepare`. See the
[configuration and weight strategy contract](contracts/weight-strategies.md#factor-and-cash-inputs) and the
[batch invocation and result contract](contracts/batch-results.md).

Orders travel through a trading gateway, `joseph-trading-gw`
([protocol](../../contracts/trading-gateway-protocol.md)); the batch setting `trading_gateway.klass` names
the plugin and defaults to the bar gateway `NaiveBarGateway`, distributed as
`joseph-trading-gw-bar`. The ETF `CashBarGateway` path remains until its
independent migration reconciliation passes. The typed configuration's `execution` field
names an execution algorithm by its registered id; when none is named it uses `immediate`.
An unknown id fails at configuration load, and the run record's configuration carries the field.

Public package. Private material lives in the private docs repository under the same path.

- `architecture/`: public architecture notes and designs
- `adr/`: public ADRs (global numbering, `Scope: joseph-mini`)
- `contracts/`: public contracts owned by this package (≤200 lines each)
