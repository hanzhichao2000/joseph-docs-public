# Dependency direction

- Imports flow one way: models → dal → backtest → execution → strategies. New reverse imports are
  rejected by a guard test.
- The exception list only shrinks. Every exception names its owning issue and removal condition.
- Every host package carries its own guard: a host imports no provider plugin, no alpha backend and
  no strategy-specific implementation. The DAL host's guard forbids any provider literal in batch,
  preflight and manifest modules.
- The order owner calls the `joseph-exec` host, not an algorithm plugin; the host imports no
  algorithm plugin. The seam depends on `joseph-api`.
- Moving a package out while core still imports it in reverse does not count as a split.
- A public package imports no private package: not the private observability package, the private sandbox, the -native backends
  or the private vendor provider. Observability emission (tracing) is part of joseph-mini; its consumers (analytics,
  dashboard) live in the private observability package and read traces and artifacts only.
