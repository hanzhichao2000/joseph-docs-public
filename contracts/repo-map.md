# Package map (target)

Eleven packages by runtime role. The frozen monolith is the transitional source of extraction; once dismantled it is archived together with its frozen research.

| Package | Visibility | Role | Delegates to |
|---|---|---|---|
| joseph-api | public | shared data model and API: Instrument/Future/Option/Exchange, bar/tick/settlement/margin/fee DTOs, revision record DTOs, canonical `OrderCommand`, `LogicalOrder`, `PhysicalOrder`, `OrderBookSnapshot`, `ExecutionReport` | nothing (bottom of the DAG) |
| joseph-dal (host + plugins) | public | data boundary, capabilities, preflight, revisions; Universe filter plugins (`joseph_dal.universe_filters` entry points) and their admitted input contracts: the daily main-contract selection from admitted previous-session inputs | cnequity, akshare, vn.py (sources); the private vendor provider |
| joseph-alpha (host + alpha-lite) | public | factor/model/strategy definitions, batch and incremental backends | the private accelerated backend |
| joseph-mini | public | generic trading core and reference order owner: runtime, portfolio, account, OMS, hard-risk, day-engine, and the `joseph_mini.oms` order owner contract submodule (`joseph_oms.owners` discovery, guards, admission vectors); no strategy-specific code | DAL revisions and Universe filter plugins; injects `joseph-exec` planning port and `joseph-trading-gw` checked session into the active order owner; single JO execution authority |
| joseph-pilot | public | experiment layer on open-source packages only (pluggable engines, notebooks); example and textbook strategy replications with a cited `SOURCE.md`; never a proprietary strategy | open-source engines; unrelated to the trading core |
| joseph-exec (host + immediate) | public | execution seam: host and reference algorithm `immediate`; the host injects the planning port into the order owner, and algorithms import no order owner | joseph-api only |
| joseph-trading-gw (host + gw-bar) | public | trading gateway: the session the order owner calls, the plugin protocol, entry-point discovery; `gw-bar` fills from bars and holds a `next_open` order across a session boundary | joseph-api only; venue adapters are plugin repositories (undecided) |
| the private tick kernel | private | tick simulator kernel | implements the public trading gateway protocol as a plugin; passes the L2 snapshot simulator contract's vectors |
| the private accelerated backend | private | accelerated alpha backend | implements alpha's public backend protocol |
| the private sandbox | private | private factors and strategies; adopts mini module by module | the public packages; never a dependency of one |
| the private observability package | private | observability and monolith-era tooling: trace consumers, analytics, dashboard (first); app shell, governance, orchestration, research tooling (later) | joseph-api; consumes traces and artifacts; never imported by a public package |

Conventions:

- Proprietary strategies, tuned results and research live in the private sandbox, which may depend on the public packages and is never a dependency of one.
  Public repositories may carry only example strategies and replications of published strategies
  with their published parameters and a cited source.

- `joseph-api` imports nothing from other joseph packages; every package (dal, alpha, pilot, mini, exec, trading-gw and the private backends) may import it. The DAL interface, preflight and Universe filter plugins live in joseph-dal; the execution seam lives in joseph-exec; the order owner contract submodule `joseph_mini.oms` lives in joseph-mini (importing only `joseph-api` among joseph packages and no other `joseph-mini` module or owner plugin, with `joseph-mini` as the reference owner); the trading gateway protocol lives in joseph-trading-gw; canonical order commands, logical orders, physical orders, book snapshots and execution reports live in joseph-api; factor definitions live in joseph-alpha. Owner plugins import neither algorithm nor gateway plugins, and algorithms import no owner.

- `-native` = private repository implementing a public host contract, admitted only after passing
  the host's public equivalence vectors (exact for discrete outputs, declared tolerance for floats).
  A live gateway is admitted on live evidence, not on the equivalence vectors.
- Tracing emission lives in joseph-mini; the private observability package consumes traces (analytics, dashboard). A public
  package never imports a private package: the private observability package, the private sandbox, the -native backends, the private vendor provider.
- pilot and mini share no code; the only shared substrate is a pinned revision. Promotion is
  re-implementation through a migration skill, never an equivalence claim.
- Public claims stand on public layers only; results produced with a private backend are private.
