# Package map (target)

Ten packages by runtime role. The frozen monolith is the transitional source of extraction; once dismantled it is archived together with its frozen research.

| Package | Visibility | Role | Delegates to |
|---|---|---|---|
| joseph-api | public | shared data model and API: Instrument/Future/Option/Exchange, bar/tick/settlement/margin/fee DTOs, revision record DTOs | nothing (bottom of the DAG) |
| joseph-dal (host + plugins) | public | data boundary, capabilities, preflight, revisions | cnequity, akshare, vn.py (sources); the private vendor provider |
| joseph-alpha (host + alpha-lite) | public | factor/model/strategy definitions, batch and incremental backends | the private accelerated backend |
| joseph-mini | public | generic trading core: runtime, portfolio, account, OMS, hard-risk, day-engine, simulator contract; no strategy-specific code | none; single JO execution authority |
| joseph-pilot | public | experiment layer on open-source packages only (pluggable engines, notebooks); example and textbook strategy replications with a cited `SOURCE.md`; never a proprietary strategy | open-source engines; unrelated to the trading core |
| joseph-live | public | live runtime on mini's live-engine | vn.py EventEngine, gateways, report normalization (never the order owner) |
| the private tick kernel | private | tick simulator kernel | implements mini's public simulator contract |
| the private accelerated backend | private | accelerated alpha backend | implements alpha's public backend protocol |
| the private sandbox | private | private factors and strategies; adopts mini module by module | the public packages; never a dependency of one |
| the private observability package | private | observability and monolith-era tooling: trace consumers, analytics, dashboard (first); app shell, governance, orchestration, research tooling (later) | joseph-api; consumes traces and artifacts; never imported by a public package |

Conventions:

- Proprietary strategies, tuned results and research live in the private sandbox, which may depend on the public packages and is never a dependency of one.
  Public repositories may carry only example strategies and replications of published strategies
  with their published parameters and a cited source.

- `joseph-api` imports nothing from other joseph packages; every package (dal, alpha, pilot, mini, live and the private backends) may import it. The DAL interface and preflight live in joseph-dal; canonical JO order commands live in joseph-mini; factor definitions live in joseph-alpha.

- `-native` = private repository implementing a public host contract, admitted only after passing
  the host's public equivalence vectors (exact for discrete outputs, declared tolerance for floats).
- Tracing emission lives in joseph-mini; the private observability package consumes traces (analytics, dashboard). A public
  package never imports a private package: the private observability package, the private sandbox, the -native backends, the private vendor provider.
- pilot and mini share no code; the only shared substrate is a pinned revision. Promotion is
  re-implementation through a migration skill, never an equivalence claim.
- Public claims stand on public layers only; results produced with a private backend are private.
