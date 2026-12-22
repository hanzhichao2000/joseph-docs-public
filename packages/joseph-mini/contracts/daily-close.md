# Daily close for ETFs and futures

**Partially implemented Batch contract.** Mini supports `next_close` for a single ETF
and for a single fixed futures contract, subject to the respective daily strategy and account
constraints. The gateway applies configured slippage to fill prices; Mini updates funds and
positions from actual execution reports. The broader capabilities and synthetic examples
below remain proposed. The existing [cash adapter and CashBarGateway](weight-strategies.md#factor-and-cash-inputs)
remain supported. Capability support does not establish research acceptance. Pin each dependency
independently and select the DAL provider explicitly for the input demand; a package pin does not
select a provider or establish its coverage.

Dynamic futures rolls, multi-instrument historical windows and corporate actions are not complete
on this path. Full multi-strategy and benchmark curve reconciliation is not complete. The old
cash path has not been retired.

## One execution path

This section describes the target contract and proposed behavior, not a claim that every
capability below is currently implemented. In particular, historical contract costs, dividend
and split handling, and dynamic rolls remain subject to implementation and qualification.

Both runs use the same Batch parser and plugins, DAL admission and trading calendar.
Alpha combines strategy targets sharing an account before Mini budgets that account once.
Independent runs each start with their own capital. Keep the existing named account bindings.
Mini admits orders and manages them through TradingDayEngine and the order owner. Exec sends
orders to NaiveBarGateway. Mini applies each fill report once to positions and funds, settles
the account and writes standard results. Estimates never debit the account.

Instrument and account capabilities determine sizing, funding and settlement. Neither
`trading_gateway.klass` nor the shape of `universe` selects an engine. The gateway validates
`trading_gateway.params`. DAL supplies historical contract terms and costs. Reject unknown
`execution` or `order_owner`, unsupported `required_execution_features`, invalid cutoffs and
misplaced `execution_params` by field before requesting market data.

- ETFs require whole shares, available cash and sellable holdings. Reserve cash for pending
  buys. Track dividend receivables until payment and adjust holdings for splits.
- Futures require whole lots, separate today and previous positions, margin checks, rolls
  and daily marking to market. Use the unadjusted close for matching and the settlement
  price for settlement.

## Daily weight strategy clock

The strategy declares `decision_timing = "next_close"`. This adds no YAML switch and leaves
existing clocks unchanged. After session T closes, submit using only information available
then. Changing later prices, volumes or tradability must leave the submitted order unchanged.

Match only at the next applicable session close on the instrument's trading calendar.
Check expiry, suspension, price limits and participation against that session's bar.
At session end cancel any unfilled balance and release reservations, including on partial
fills, suspension or a missing bar with no callback. Existing data admission checks still
apply. Size the next valid target from actual holdings. At window end cancel outstanding
orders, value and retain remaining positions, and publish their standard summary warning. Never
create a finalization order, substitute a signal close or open, or invent a liquidation bar.

## Synthetic acceptance examples

These YAML fragments show selected fields only. Both tests require the same installed
versions, the same execution settings and a registered daily strategy and data source.
Each strategy references its declared portfolio and binds to `accounts: [simulation]`.

### ETF

```yaml
execution: immediate
order_owner: mini-reference
trading_gateway:
  klass: NaiveBarGateway
  params: {fill_timing: same_close, participation: 1.0, commission_bp: 0, slippage_bp: 0}
accounts:
  - {id: simulation, initial_capital: 1000}
universe:
  - {symbol: NYSE_ARCA.SPY, name: Synthetic ETF}
```

Assume sufficient volume and no corporate actions. A prior close supplies the first signal.
At three consecutive execution closes of 10, 10 and 20, buy 50 shares, buy another 50,
then hold. Final equity is 2000. Changing the second target from 100% to 99% buys 49 more
shares and leaves 10 cash. Final equity is 1990.

### Fixed futures contract

```yaml
execution: immediate
order_owner: mini-reference
trading_gateway:
  klass: NaiveBarGateway
  params: {fill_timing: next_close, bar_class: daily, participation: 1.0, commission_bp: 0, slippage_bp: 0}
accounts:
  - {id: simulation, initial_capital: 3000000}
strategies:
  - id: future
    klass: ExampleWeights
    portfolio: equal
    accounts: [simulation]
    params: {primary_instrument: CFFEX.IF2502, weight: 0.30}
```

`ExampleWeights` is a placeholder. Choose contract terms and prices so 30% exposure sizes
to one lot. Signal entry after T closes. Fill at the next session close and mark the lot
at a distinct settlement price. Signal zero exposure after that close and exit at the
following session close. Verify released margin and a flat position.

## Cash compatibility

The existing cash CLI, gateway and result writers remain supported. Historical cash results
remain readable under their original contract; they do not use the futures manifest reader.

Retiring them requires all of the following first. Run both examples with the old cash entry
blocked. Trace both through the same engine and gateway interfaces. Compare daily targets,
orders, reports, holdings, funds and settlements with the expected ledgers. Then migrate all
active consumers, including benchmark readers and examples, and reconcile independently day by
day against the historical cash ledger. Only then remove the separate cash CLI, loops, quote
gateway registration and result writers. Preserve historical files for reading only. Keep a
single configuration format throughout.
