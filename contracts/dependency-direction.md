# Dependency direction

## TL;DR
Scope: Permitted import and plugin dependency directions.
Not covered: Implementation details of individual plugins.
Dependencies: Shared models, hosts and injected ports.
Audience: Package and plugin authors.
See [Glossary](glossary.md) for defined terms.

- Imports flow one way: models → dal → backtest → execution → strategies. New reverse imports are
  rejected by a guard test.
- The exception list only shrinks. Every exception names its owning issue and removal condition.
- Every host package carries its own guard: a host imports no provider plugin, no alpha backend and
  no strategy-specific implementation. The DAL host's guard forbids any provider literal in batch,
  preflight and manifest modules.
- The host injects the `joseph-exec` planning port and the checked `joseph-trading-gw` session
  into the active order owner; the owner imports neither algorithm plugins nor gateway plugins, and
  an algorithm imports no order owner. `joseph-exec` depends on `joseph-api`.
- The order owner contract submodule (`joseph_mini.oms`) lives inside `joseph-mini` (with
  `joseph-mini` as the reference owner, symmetric with the private native engine) and is guarded by
  module-level AST import checks: among Joseph packages it imports only `joseph-api`, no other
  `joseph-mini` module and no owner plugin.
- Moving a package out while core still imports it in reverse does not count as a split.
- Public packages and the planned free Copilot installation must work without
  private packages. Optional providers and backends implement public protocols.
  Mini emits traces for internal consumers that read artifacts independently.
  See [Copilot and optional services](repo-map.md#copilot-and-optional-services).
