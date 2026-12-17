# Regular strategy workspace contract

## TL;DR
Scope: The target regular strategy workspace contract.
Not covered: Pilot exploration and claims of current support.
Dependencies: Configuration, admitted data, execution traces and results.
Audience: Strategy workspace authors and reviewers.
See [Glossary](glossary.md) for defined terms.

This document describes the target form for a Joseph regular strategy research workspace. It is not
a claim that every current component already supports it.

It applies to new workspaces and existing workspaces submitted as regular strategies. Existing
strategies may migrate gradually and must identify unmet requirements until conformant. Pilot is an
exploration environment outside this contract; its results retain their existing
[fidelity and claim boundaries](fidelity-tiers.md).

## Workspace and configuration

Each distinct strategy research mode has one discoverable workspace directory. Parameter sets,
research windows and runs of that mode can share the workspace; each run must be identifiable and
its results distinguishable. Shared framework code need not be copied into the workspace.

One maintained batch configuration identifies the strategy entry point and parameters, instrument
selection, capital and trading conventions, and required data capabilities and source selection.
It must make the run's economic meaning understandable without embedding implementation code.
Credentials and machine-specific paths are not hardcoded in the configuration or exposed in output.

The research start and end dates are run inputs, not fields the researcher must maintain in the
workspace's main configuration. A runtime adapter may combine dates with that configuration for a
batch implementation that requires them there. The effective inputs must be saved with each run;
they must not disclose credentials. Record the strategy and factor identities and versions, relevant
software versions, and actual data provenance and revisions needed to identify the run.

## Execution and data admission

A regular strategy can be run from the command line with `joseph batch`, identifying the batch
configuration, output location and research dates through the supported invocation or a runtime
adapter. A notebook may start a run, but is not required to. The existing batch invocation and result
format are described by the [Mini package](../packages/joseph-mini/README.md) and its
[batch result contract](../packages/joseph-mini/contracts/batch-results.md); date handling and the
complete trace required here are target capabilities, not claims about the current CLI.

The strategy declares all data demands required for a run independently of source selection. DAL
preflight must admit the instruments, capabilities and coverage actually used, including dynamically
selected instruments and supporting data where required. Record the actual admitted revisions.
A dynamic selection must have a checkable demand scope and an auditable record of what was used;
data cannot be consumed outside admitted coverage. For a gap in the selected source, acquisition
is permitted only under the applicable [provider protocol](provider-protocol.md#replay) and
[replay policy](provider-replay-policy.md); it is distinct from switching sources. Batch may try a
lower-priority source for the whole demand only when the selected source explicitly reports it as
unsupported or its coverage as insufficient. It must not stitch sources within a demand. Strict-local
mode refuses live transports; an unmet demand fails explicitly. Authentication, operational and
invalid-data failures must not trigger source fallback or be reported as successful results. These
requirements do not adopt or require the separately proposed preflight API in the provider protocol.

Factors used for strategy decisions are implemented and executed through the Joseph Alpha factor
framework and its [factor kernel protocol](../packages/joseph-alpha/contracts/factor-kernel-protocol.md).
Strategy decisions are implemented through the applicable Joseph strategy framework, described by
its [strategy protocol](../packages/joseph-alpha/contracts/strategy-protocol.md), and loaded by batch.
A thin integration adapter may bridge interfaces but must not implement a second strategy or factor.
Date handling, unit conversion, result aggregation and plotting are not themselves required to be
factors. The strategy emits economic intent; target and execution authority remain with the
appropriate framework components.

## Trace and run results

A regular strategy run preserves a trace linking strategy intent to capital allocation or target-position
decisions, orders, order status and execution reports or fills, and the resulting positions and
accounting. Identifiers and relationships must support following the chain in both directions,
including from an order or fill back to the originating intent and allocation. Capture relevant
decision inputs and reasons, including no-order outcomes, rejections and partial fills. An absent
stage must be distinguishable from an unrecorded stage. This contract does not mandate a storage
format or presentation interface.

Results and trace must identify their run and link to its effective inputs, dates and admitted data
revisions. A failed or incomplete run must not be represented as a complete successful result.
Existing result tables alone do not establish conformance with the complete trace requirement.

## Business notebook

Each workspace provides a business notebook that reads and presents a complete batch result,
including one produced by the CLI. It identifies the strategy, actual run dates, key parameters and
data provenance; presents strategy-appropriate business results and key metrics, including capital
or returns, fees, positions and trading activity where applicable; and provides an entry point to
inspect the trace behind important trades and exceptions. The chosen metrics and presentation must
be appropriate to the strategy and must not overstate the evidence or claim level.

Research dates must be easy to find and change for a new run. A notebook may launch batch with its
date parameters, or the researcher may run batch from the CLI and select its output in the notebook.
When reading an existing output, the notebook displays the dates recorded in that output; changing a
parameter alone must not imply that a new run occurred. Interactive widgets and buttons are optional.
The notebook must not duplicate the production factor or strategy decision logic.

Synthetic or fixture results are identified as such and cannot by themselves establish research or
live performance. Existing evidence, safety and [claim rules](evidence-and-claims.md) continue to
apply.
