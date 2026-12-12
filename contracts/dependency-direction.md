# Dependency direction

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
- A public package imports no private package: not the private observability package, the private sandbox, the -native backends
  or the private vendor provider. Observability emission (tracing) is part of joseph-mini; its consumers (analytics,
  dashboard) live in the private observability package and read traces and artifacts only.
