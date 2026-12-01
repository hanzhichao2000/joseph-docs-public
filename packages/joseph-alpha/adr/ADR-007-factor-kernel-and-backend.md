# ADR-007: Factor kernel and backend boundary

Status: accepted  ·  Date: 2026-11-30  ·  Deciders: project owner
Scope: joseph-alpha  ·  Visibility: public

The contract text requires owner approval before publication.

## Context

Factor consumers need a portable kernel contract and a reference execution backend without
coupling factor definitions to data access, scheduling, persistence or a particular implementation.
Both fixed-window and recursive calculations must fit the same one-shot interface.

## Decision

Use Arrow tables for kernel input and output. A kernel declares a frozen capability and one of two
context modes: `bounded`, with a leading-bar window, or `incremental_state`, which starts from its
initial state and runs over the whole input in each call. State does not carry between calls.

Rows have bar-close semantics: `end` identifies the row, the current bar is visible, and future
bars are not. The host supplies strictly increasing `end` values; backend order checking is
optional and off by default. The backend validates declarations and returns `end` plus factor
columns. Identity and public equivalence vectors permit alternative implementations to be checked
against the same contract.

The private accelerated backend surface is deferred: incremental primitives, cross-call state carry, checkpoints,
and the numerical equivalence rules for carry versus recomputation are not specified here. A later
change owns that additive surface and its equivalence proof.

## Consequences

Stateful computation recomputes from the initial state per call; hosts own segmentation and any
lifecycle outside a call. Fixed-width, single-chunk factor output supports zero-copy numeric views.
The host must supply ordered input when backend order checking is disabled.

## Alternatives

A bounded-only protocol would exclude recursive calculations without a fixed context window.
Separate state initialization and step primitives are deferred until carry, checkpoint and numerical
equivalence rules can be specified together. Requiring every bar field would burden kernels that
need only a subset; the backend instead validates the declared inputs and mandatory `end`.

## Links

- [Kernel contract](../contracts/factor-kernel-protocol.md)
- [Backend contract](../contracts/alpha-backend-protocol.md)
