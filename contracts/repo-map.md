# Package map (target)

## TL;DR
Scope: Public package roles and explicit delegation relationships.
Not covered: A complete import graph or availability guarantee.
Dependencies: Public package contracts and plugin boundaries.
Audience: Readers choosing Joseph components.
See [Glossary](glossary.md) for defined terms.

## Copilot and optional services

Joseph Copilot is the free entry point for both public users and
subscribers, installable from the
[joseph-copilot](https://github.com/hanzhichao2000/joseph-copilot) repository
with no private repository access, subscription, vendor account or historical
cache. The same agent skill and CLI use the components you have installed and
the data you are authorized to access. [Install Copilot or try a public
example](../README.md#try-joseph).

| Capability | Availability | How it fits |
|---|---|---|
| Public packages | Available without a Joseph subscription | Use the packages below directly with synthetic data or data you may use. |
| Advanced market data | Subscription planned | Optional providers connect through DAL. Data access depends on the provider. |
| Tick simulation | Subscription planned | A gateway plugin implements the public trading gateway protocol and must pass the L2 snapshot simulator vectors. |
| Accelerated factor computation | Subscription planned | An optional backend implements the public Alpha protocol. |
| Research workspace and advanced strategies | Subscription planned | A workspace uses the public packages and can integrate Mini one module at a time. |
| Observability and governance | Internal | Trace consumers, analytics, dashboards and orchestration use artifacts and the API. |

Subscription plans cover optional capabilities. Copilot itself will be free.
Pricing, release dates and access instructions for these services have not
been announced.

## Public packages

| Package | Visibility | Role | Delegates to |
|---|---|---|---|
| joseph-api | public | shared data model and API: Instrument/Future/Option/Exchange, bar/tick/settlement/margin/fee DTOs, revision record DTOs, canonical `OrderCommand`, `LogicalOrder`, `PhysicalOrder`, `OrderBookSnapshot`, `ExecutionReport` | nothing (bottom of the DAG) |
| joseph-dal (host + plugins) | public | data boundary, capabilities, preflight, revisions; Universe filter plugins (`joseph_dal.universe_filters` entry points) and their admitted input contracts: the daily main-contract selection from admitted previous-session inputs | configured providers such as cnequity, akshare and vn.py |
| joseph-alpha (host + alpha-lite) | public | factor/model/strategy definitions, batch and incremental backends | the built-in reference backend or a compatible optional backend |
| joseph-mini | public | generic trading core and reference order owner: runtime, portfolio, account, OMS, hard-risk, day-engine, and the `joseph_mini.oms` order owner contract submodule (`joseph_oms.owners` discovery, guards, admission vectors); no strategy-specific code | joseph-dal revisions and Universe filter plugins; injects `joseph-exec` planning port and `joseph-trading-gw` checked session into the active order owner; single JO execution authority |
| joseph-pilot | public | experiment layer on open-source packages only (pluggable engines, notebooks); example and textbook strategy replications with a cited `SOURCE.md`; never a proprietary strategy | open-source engines; unrelated to the trading core |
| joseph-exec (host + immediate) | public | execution seam: host and reference algorithm `immediate`; the host injects the planning port into the order owner, and algorithms import no order owner | joseph-api only |
| joseph-trading-gw (host + bar plugin) | public | trading gateway: the session the order owner calls, the plugin protocol, entry-point discovery; `NaiveBarGateway` fills from bars and holds a `next_open` order across a session boundary | joseph-api only; venue adapters are plugin repositories (undecided) |
| joseph-copilot | public | free Copilot entry: offline CLI and Skill for generic paired evaluation, a synthetic demo, and optional standard Mini batch evaluation | pandas/numpy; optional joseph-mini and joseph-dal extras |

The graph shows only package names explicitly mentioned in the delegation column.

```mermaid
flowchart TD
joseph-api
joseph-dal
joseph-alpha
joseph-mini
joseph-pilot
joseph-exec
joseph-trading-gw
joseph-copilot
joseph-mini --> joseph-dal
joseph-mini --> joseph-exec
joseph-mini --> joseph-trading-gw
joseph-exec --> joseph-api
joseph-trading-gw --> joseph-api
joseph-copilot --> joseph-mini
joseph-copilot --> joseph-dal
```

## Dependency boundaries

- Proprietary strategies, tuned results and research stay in private workspaces. These workspaces can depend on public packages.
  Public repositories may carry only example strategies and replications of published strategies
  with their published parameters and a cited source.

- `joseph-api` imports nothing from other joseph packages; every package (dal, alpha, pilot, mini, exec, trading-gw and the private backends) may import it. The DAL interface, preflight and Universe filter plugins live in joseph-dal; the execution seam lives in joseph-exec; the order owner contract submodule `joseph_mini.oms` lives in joseph-mini (importing only `joseph-api` among joseph packages and no other `joseph-mini` module or owner plugin, with `joseph-mini` as the reference owner); the trading gateway protocol lives in joseph-trading-gw; canonical order commands, logical orders, physical orders, book snapshots and execution reports live in joseph-api; factor definitions live in joseph-alpha. Owner plugins import neither algorithm nor gateway plugins, and algorithms import no owner.

- `-native` = private repository implementing a public host contract, admitted only after passing
  the host's public equivalence vectors (exact for discrete outputs, declared tolerance for floats).
  A live gateway is admitted on live evidence, not on the equivalence vectors.
- Mini emits traces. Internal observability tools consume them. Public packages
  never import private implementations. [Dependency direction](dependency-direction.md)
  describes the plugin boundaries.
- pilot and mini share no code; the only shared substrate is a pinned revision. Promotion is
  re-implementation through a migration skill, never an equivalence claim.
- Public claims stand on public layers only; results produced with a private backend are private.
