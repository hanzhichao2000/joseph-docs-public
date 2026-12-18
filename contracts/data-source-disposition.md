# Data source disposition

## TL;DR
Scope: Source datasets, revision records and their stated status.
Not covered: A guarantee that every source is claim-grade.
Dependencies: DAL revisions and source qualification.
Audience: Data consumers evaluating source suitability.
See [Glossary](glossary.md) for defined terms.

Every source produces revisions in the host's record shape (capability id, version, source,
revision id, content digest, receipt plus immutable relative-path file list with per-file
digests). Engines read revisions, never live sources, for replay.

| Source | Datasets | Status | Gap |
|---|---|---|---|
| Private market data provider | 5-minute bars, per-day metadata, settlement, margin, fees | maintenance and retirement only; no new capabilities | vendor-bound; cold path unreliable |
| cnequity | A-share daily, constituents, industry, calendar; CFE futures_bars, futures_contracts | candidate governed after qualification | no futures minute history; no margin |
| akshare / Sina | CFFEX 5-minute by contract, fees table, contract info, daily | diagnostic until qualified | expired-contract availability to verify; no margin |
| vn.py / CTP | ticks, realtime, query_history | gateway; history depth account-gated | broker account required |
| L2 snapshots | Five-level order book snapshots | diagnostic; source qualification is required | no tick trades or queue position; per-contract ordering does not establish global order |
| (none) | margin and commission PIT history | — | hard gap; prerequisite for any physical-account claim |

A fixed physical-contract SHFE daily adapter exposes raw fields only and requires an explicit
unit profile. It does not provide dynamic rolls or imply multi-instrument historical coverage.

Until a margin/commission source is qualified, physical-account scenarios remain diagnostic
regardless of engine. Strict-local runs must make zero live calls. Assess independence from
the private provider separately for each input family. Margin and commission inputs still
depend on that provider.
