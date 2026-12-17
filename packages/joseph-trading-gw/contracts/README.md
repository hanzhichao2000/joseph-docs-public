# Contracts

Short, field-level, at most 200 lines each.

- [Trading gateway protocol](../../../contracts/trading-gateway-protocol.md): the session, the
  plugin protocol, commands, reports, placement and discovery. It lives with the shared contracts.
- [L2 snapshot simulator](l2-snapshot-simulator.md): ordering adjudication and the assumption set.
- [Contract semantics](l2-snapshot-simulator-semantics.md): orders, steps, the shared budget, the
  bar policies, fidelity and invariants.
- Vectors: [envelope, snapshots, outcome, digest](l2-snapshot-simulator-vectors.md) and
  [invariants, coverage, authoring rules](l2-snapshot-simulator-vectors-2.md).
- Complete vector files: [bar-004](l2-vector-bar-004.md), [book-003](l2-vector-book-003.md),
  [book-014](l2-vector-book-014.md), [book-015](l2-vector-book-015.md),
  [book-016](l2-vector-book-016.md), [book-017](l2-vector-book-017.md),
  [book-018](l2-vector-book-018.md).

The bar gateway `NaiveBarGateway` passes the bar class; the tick kernel is admitted after passing all vectors.

The registration and discovery identity is `NaiveBarGateway`, distributed as
`joseph-trading-gw-bar`. See the protocol for admission boundaries.
