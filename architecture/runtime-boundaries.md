# Runtime boundaries

Status: draft · Date: 2026-12-05 · Scope: principle for the joseph-* package family (api, alpha,
mini, exec, gw, native). Companion contracts: [provider protocol](../contracts/provider-protocol.md),
[dependency direction](../contracts/dependency-direction.md), [repo map](../contracts/repo-map.md),
[environment fidelity](environment-fidelity.md).

## Terms

Two words carry the execution side; older names are retired so that one word never means two things.

- **execution** — an execution algorithm: receives one planned order for a target's leg; the
  order owner keeps the plan of the target's legs. Package family `joseph-exec`. Not "executor".
- **gw** — a trading gateway: turns order commands into execution reports (bar fills, tick fills, a
  venue). Package family `joseph-trading-gw`. Not "simulator contract" in the transport sense
  or "live engine". An internal fill seam, such as Mini used before 0.5.0, is not a gateway.
- **backend** — a factor kernel runner behind the Alpha backend protocol.
- **OMS / order owner** — the component that owns logical and physical order lifecycle, admission,
  reservations and risk behind the `joseph_mini.oms` contract (`joseph_oms.owners`); `joseph-mini`
  supplies the reference owner, symmetric with the private native engine.
- **host** — the process that admits data, loads strategies and plugins, drives days and publishes
  results.
- **trading day** — the unit of atomicity and settlement: bar events at any frequency are filled in
  order, then settled once at the settlement timestamp. "Day" names the settlement unit, not the
  bar frequency.

## Data comes in, decisions and orders go out

- **Data only through admission.** Market, contract and reference data enter a run as admitted
  revisions under the provider protocol. Nothing downstream opens a source; a gap is an explicit
  failure or an authorized acquisition, never a silent fetch.
- **Delivery is push, not pull.** The host delivers admitted events to strategies, to the target
  builder and to the day loop. A strategy reads an as-of view bounded by its decision time; the
  day loop receives the inputs of the day it is asked to run. Neither queries a store for more.
- **Orders exist only in the order owner, and the owner talks to injected ports, not plugins.** One
  order owner is attached per run; the host hands it logical orders and injects the planning port
  (`joseph-exec`) and the checked gateway session (`joseph-trading-gw`). The owner asks the
  planning port for physical orders, admits them against held positions, reservations and risk, and
  is the only caller of the checked gateway session. An algorithm or gateway plugin never sees the
  owner, the host or Mini; an owner plugin imports neither algorithm nor gateway plugins.
- **Nobody knows the gateway.** Neither the host nor an algorithm branches on bar, tick or live;
  `joseph-trading-gw` attaches the configured plugin and the owner sees one session either way.
  Which plugin and owner are attached is host configuration recorded with the run, checked for
  compatibility before data access.
- **One decision function, one cutoff.** Weights are decided at a decision time from the as-of view,
  targets are built at the same time with the same cutoff, and an algorithm sees the same frozen
  decision view at the decision call. Only capability-enabled later calls (`stepping` or `gap-fill`)
  may read a separate same-source view bounded by their own cutoff. Altering data after a call's
  cutoff leaves decisions and physical orders emitted at or before it identical; a later placement,
  fill or cancellation may differ.
- **Account management stays in one host implementation.** Ledger, accounting, margin parameters and
  settlement remain in `joseph-mini`, consuming accepted fills and read-only owner projections
  (`OrderBookSnapshot`) rather than maintaining a competing mutable trading book.

## Packages and seams

| Package | Role | Imports |
| --- | --- | --- |
| `joseph-api` | DTOs: order command, logical and physical orders, order book snapshot, execution report, account and position snapshots. No behaviour, no plugin registration. | nothing joseph |
| `joseph-alpha` | strategy base and factor kernels; turns decided weights into sized targets through the allocation the host injects | api |
| `joseph-mini` | batch host, deterministic core (reference OMS, admission, positions, ledger, settlement, day loop), and the `joseph_mini.oms` order owner contract submodule (`joseph_oms.owners` discovery, guards, admission vectors) | api, dal, exec, gw; no plugin (`joseph_mini.oms` imports api only) |
| `joseph-exec` | the execution seam on both sides: the protocol a plugin implements, the context and order sink it hands the plugin, entry-point group, discovery, reference algorithms | api |
| `joseph-trading-gw` | the gateway seam on both sides: the protocol a plugin implements, the session the OMS calls, entry-point group, discovery; attaches the configured plugin and ships no fill logic itself | api |
| gateway plugins | bar fills (`joseph-trading-gw-bar`, public), tick fills and venues (`-native` modules, private) | api, gw |

Each seam follows the provider precedent and has two layers, as between the batch and a provider:
the package that consumes a kind of plugin defines its protocol and entry-point group, discovers
it and mediates; the OMS calls that host and never a plugin, and a plugin never sees the OMS.
Plugins import their host and `joseph-api`. As the batch talks to DAL and never to a provider, the
OMS talks to `joseph-trading-gw` and never to a gateway plugin.
A gateway keeps no positions or balances and decides no admission. Its command carries the
information clock of the decision; its reports carry identifiers, the gateway identity and a venue
clock. Bars and the window-end signal reach the bar plugin through its own construction; they are
not protocol methods, so a venue plugin implements the same protocol. The owner pushes the
bars of one moment together, reads the reports, then decides and submits, and reads the reports
again; see the [trading gateway protocol](../contracts/trading-gateway-protocol.md).

## Trading day

The host plans trading days from the admitted calendar and hands the day loop each day's targets and
economics (settlement prices, margin rates, multipliers) from admitted data. Inside the day, orders
are filled in event order at whatever bar frequency the host supplied; at the settlement timestamp
positions are marked once; a day is settled whole or not at all. Under `next_open` an order is
submitted at its decision bar and filled at the next tradable bar's open, carried across the
session boundary when the day has no next bar, and cancelled with a stated reason at the window end.

## Status

These are invariants of the target form. `joseph-trading-gw` is released with its bar gateway and
Mini's 0.5.0 release runs its orders through it; weight strategies decide from a bounded as-of
view, while direct-quantity strategies still receive a whole window of admitted events. The
execution seam package (`joseph-exec`) provides both legacy `execute` and the compatible `plan`
port with child/parent identifiers and algorithm features (`immediate` declares
`single-physical`). The order owner contract submodule (`joseph_mini.oms`) and its RFC 8785/SHA-256
admission vectors are present in `joseph-mini`, and Mini's day loop now runs behind that contract
through the registered `mini-reference` owner (`order_owner` configuration defaults to
`mini-reference`). See the [order owner protocol](../contracts/order-owner-protocol.md).
Each package's documentation states what its
current release supports; a component that does not yet satisfy a boundary is named there, not
assumed.
