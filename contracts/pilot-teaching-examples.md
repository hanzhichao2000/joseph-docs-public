# Pilot teaching examples contract

## TL;DR
Scope: The target form for Joseph Pilot teaching examples.
Not covered: Claims of current support or exact strategy reproduction.
Dependencies: Joseph DAL for market data and notebooks for presentation.
Audience: Pilot example authors and reviewers.
See [Glossary](glossary.md) for defined terms.

This contract describes the target form for Joseph Pilot teaching examples. It does not claim
that every existing example already supports it.

## Market data

An example that uses market data obtains it through Joseph DAL. Keep the reader's input simple:
let them specify familiar information such as instruments and dates, without requiring them to
understand or manage DAL revisions. When data cannot be obtained, show a clear message and do not
present the failed run as a result.

## Teaching notebook

Present the example's business results in a notebook and make its teaching purpose explicit.
Identify the data source and distinguish published rules and parameters from proxies and example
assumptions. Do not describe a proxy example as an exact reproduction, or its results as evidence
of investment performance.

Pilot remains an exploration environment outside the
[regular strategy workspace contract](regular-strategy-workspace.md). Its results retain their
existing [fidelity and claim boundaries](fidelity-tiers.md). This contract does not require the
regular strategy framework, Alpha, batch execution, a full trading trace, or offline replay.
