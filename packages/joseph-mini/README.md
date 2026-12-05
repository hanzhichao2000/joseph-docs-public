# joseph-mini

Mini is a generic trading and batch replay core. A batch config chooses plugins, data sources,
strategy instances and a portfolio account with capital, commission and an allocation policy.
Weight strategies express product weights and use portfolio sizing; direct-quantity strategies
provide quantity targets directly. See the [configuration and strategy contract](contracts/weight-strategies.md)
and the [batch invocation and result contract](contracts/batch-results.md).

- `architecture/`: public architecture notes and designs
- `adr/`: public ADRs
- `contracts/`: public contracts owned by this package
