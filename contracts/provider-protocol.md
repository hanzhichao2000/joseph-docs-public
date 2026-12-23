# Provider protocol (joseph-dal)

## TL;DR
Scope: Provider discovery, capabilities, replay and proposed preflight.
Not covered: Implementation details of each data source.
Dependencies: The DAL host and provider plugins.
Audience: Provider and host authors.
See [Glossary](glossary.md) for defined terms.

How a DAL provider plugin is discovered, what it declares, and how the host treats replay and
strict-local mode. joseph-dal implements the host side; `dal-cnequity` is the first plugin.

## Discovery

- Entry-point group: `joseph_dal.providers`. The entry-point name is the provider id
  (for example, `cnequity`, `akshare`, `vnpy`); the object implements `DataProvider`.
- The host never imports a provider module by name and contains no provider literal (guard test).

## Development and migration

This is a target/proposed development and migration contract, not a claim of current implementation
or acceptance.

Target row providers use the standard installed entry. Before adding a capability, review existing
projections for reuse against the [DAL capability registry](https://github.com/hanzhichao2000/joseph-dal/blob/main/src/joseph_dal/schemas.py).
The registry is the public identity source and defines canonical IDs, fields, time and minute
semantics. The maintainer-owned migration table is not published here. During cutover, contributors
who need baseline-to-canonical mapping must stop and obtain the authoritative mapping from the DAL
maintainer; do not infer or reconstruct it.
Providers acquire source data, convert it to canonical fields and units, and supply source identity
and availability-time evidence. DAL owns admission, cache completion, publication and revision reads
through the common contract. Explicitly scoped module discovery and migration-period legacy full
providers remain governed by their existing contracts.

The host selects behavior from generic declarations, not provider or capability names: neither may
select a special batch, research, asset or execution route. Data demands and schema validation may
name capabilities. A rename updates the registry, declarations, callers, configuration and tests
together; do not dual-register an old ID. Retired IDs must not be registered or published for new
writes; reject them with the canonical replacement before acquisition or publication. Old cache
entries may miss. Historical pins retain their original capability, schema, source and digest and
use an explicit verified read-only path, without rewriting or republishing receipts or payloads.

Verification covers discovery, schema, boundary, cache and historical reads. For a positive example,
install a provider through the standard entry with persistent caching and historical pins enabled:
a cold read fetches only missing cells, a warm read makes zero source calls, an expanded window
fetches only the added gap, and a pinned read does not rewrite or republish history. The existing
`cache=False` contract still applies when caching is disabled. Negative examples are retired-ID
registration or publication and host branches selected by provider or capability name. Later
evidence must identify the actual automated check or documented manual review for each applicable
example; do not assume an existing guard covers it or require a new scanner.

## `DataProvider` (protocol)

| Member | Type | Meaning |
|---|---|---|
| `capabilities` | `tuple[CapabilityDeclaration, ...]` | datasets the provider can produce |
| `replay_policy` | `"never_replay_dispatched" \| "idempotent_refetch"` | see Replay |
| `transports` | `tuple["live", "file"]` | what it needs at run time |
| `export(capability, window, out_dir)` | `RevisionRecord` | materializes files or references existing files under `out_dir` as documented below |
| `locate(record, root)` | `Path` | resolves a record under a revision root |
| `auth` (optional) | credential declaration | fields the provider needs; see Credentials in runtime conventions |

The host resolves a declared credential set after admission and before construction; a provider
without the member is constructed as before.

## Export

A materializing export obtains data from its upstream, writes revision files under `out_dir`,
and returns their verifiable record.

A file-only provider can opt in to in-place export by documenting the supported requests and
revision root requirements. For a supported request, `out_dir` must resolve to the existing
revision root accepted by the provider. The provider returns a record that verifies against
the existing files contained under that root. In-place export makes no writes to the root,
copies no files, and contacts no upstream. The caller can save the receipt outside the root.

## `CapabilityDeclaration`

`capability_id` (e.g. `option_bars`), `schema_version`, `source`, `history_mode`,
optional `window_limits`, `coverage_start` and `derived_from` declare the export contract.
`coverage_start` is the source's earliest data date, not a completeness guarantee.
`derived_from` names input capabilities when applicable. A receipt may record `calendar_unverified`
as an inclusive date range at the start of the window preceding the source calendar's first date;
coverage validation applies only from the calendar start and makes no coverage promise for that prefix.

A `by_date` export requires a window; `snapshot_only` rejects a window; and
`snapshot_with_backfill` accepts either. An inverted window or a start before the declared
`coverage_start` is rejected before contacting the source. All current cnequity declarations have
`window_limits = None`; enforcement of non-empty limits is not implemented and is future work.

For calendar-checked exports with an interval covered by the calendar, the source calendar must
include every natural day in that interval. The provider checks calendar continuity, then Parquet
footer boundaries, then reads actual distinct dates from the date column; footer bounds alone
cannot prove completeness. Missing calendar days, missing trading dates, and windows extending
beyond the calendar end fail closed. A prefix before the calendar's first date is not
calendar-verified and carries no coverage promise. The revision lists a digest-protected
`<capability>.coverage.json` containing `calendar_unverified: {start, end}` with inclusive prefix
dates. If the entire window precedes the calendar start, `calendar_unverified` covers the entire
window; no completeness is promised and neither footer nor date-column checks are performed.
A receipt window records the request, not a completeness guarantee.

## Publication

- A staging-only provider writes only into the `out_dir` the host supplies and returns a
  `RevisionRecord`; it never chooses the final path, writes a receipt or keeps a publish index.
- The host recomputes every file digest, writes the receipt, re-verifies, and places the revision
  atomically without replacing an existing one; a pre-existing target is admitted only when its
  complete record and files verify, otherwise the publish fails.
- Providers that publish themselves (`cne storage export`) keep their existing path unchanged.

## Replay

- `never_replay_dispatched`: a dispatched, in-flight or unknown-completion request is never
  replayed. A fresh request recomputed from coverage after an interruption is a new request. An
  undispatched rejection may adopt one successor.
- `idempotent_refetch`: an idempotent re-fetch is a new request. (cnequity, akshare.)
- The host planner's `on_gap` is `dispatch` or `reject`; `dispatch` is only allowed when the
  provider's policy permits a fresh request; otherwise the gap is reported, never filled silently.

## Proposed preflight and incremental read contract

The following is a **proposed breaking change**, not a claim of current implementation or
acceptance. `preflight(demand, SourceSpec)` replaces the prior signature without compatibility.
Success requires complete demanded coverage under applicable source and gap policies and returns
scoped revisions, a journal and a manifest. Once evidence has been initialized, failure preserves
the original error and attempts to attach the available journal and manifest; evidence construction
or persistence must not mask that error. Input validation or initialization can fail before evidence
exists, so not every failure has a journal or manifest. Explicit revision or manifest replay requires
no caller-supplied trusted pin or trust callback.

The manifest records the ordered revisions, their applicable scopes, revision IDs, content hashes
and corresponding file hashes, so validated replay reconstructs the same sequence and scopes.
Callers supplying a durable `work_dir` receive crash-safe atomic manifest persistence (`fsync`) by
default (`persist_manifest=True`). Callers whose `work_dir` is an ephemeral in-process staging
directory may pass `persist_manifest=False` to skip temporary manifest writes and `fsync` while
retaining identical in-memory `PreflightResult` manifests, failure attachments, and managed-cache
verification guarantees.
Opt-in automatic cache discovery uses the provider's closed-week boundary and compatibility
callback to select demanded cells. The provider is responsible for a reliable boundary and for
checking value-affecting semantics such as fields, adjustment, point-in-time/as-of and trading
calendar; the host checks source, schema and capability. Dates and symbols are coverage coordinates,
not exact-match requirements. The closed-week restriction does not apply to explicit replay or
normal acquisition. The new preflight does not check `replay_policy` before gap acquisition;
strict-local gaps fail without constructing or dispatching a live transport.

`open_stream(revisions, capability)` reads only the supplied revisions in input order and emits only
records whose provider-decoded cells are within their carried scopes. The provider is responsible for
correctly deriving those cells; the reader cannot independently verify their meaning. The reader
checks scoped revision types, capability and file integrity, but does not itself guarantee semantic
compatibility. Preflight admission checks applicable compatibility; the provider decoder is responsible
for interpreting revision content. Unsupported capabilities fail explicitly. Emitted event
times must be timezone-aware UTC and nondecreasing within and across revisions; equal times are
allowed, invalid times or decreases fail explicitly. The reader does not sort, merge, compare or
deduplicate records, or select a newer revision. `peek()` returns the next event time without advancing, or
`None` at exhaustion; `next()` advances once or raises `StopIteration` at exhaustion. Under any
read policy, a later failure does not roll back events already delivered. An early close is not
complete consumption.

Before delivery, each file is safely opened and verified in chunks against its corresponding hash
from an internal manifest or receipt; missing, inconsistent or mismatched metadata or content
fails explicitly. The reader supports incremental decoding, but providers may buffer or materialize
data, and coverage extraction is provider-defined; bounded incremental operation is not guaranteed.
Internal hashes check integrity against that evidence but do not authenticate origin or restore the former independent-pin trust
guarantee. The caller must prevent concurrent in-place mutation during verification and reading;
verification is not a snapshot or protection against a hostile concurrent writer. Chunking does
not guarantee reduced disk I/O or a strict total-memory bound.

## Strict-local

`read_policy = strict_local` refuses any provider whose `transports` include `"live"` at
construction time (`LiveTransportRefused`). Only receipt-listed files are read; a missing file
fails by name; no partial read. The historical whole-revision check rejects a revision if any
receipt-listed file is missing; this statement does not guarantee transactional event delivery.

The proposed preflight accepts an already constructed provider and does not perform host provider
admission. Under strict-local it rejects incomplete demanded coverage and makes no host-side live
construction or dispatch calls. This does not guarantee that provider callbacks, such as coverage
extraction, avoid network access; their nested activity is not monitored. Host discovery and
admission retain the transport restrictions above.

The proposed incremental reader can still deliver events before a later decoding, ordering or file
verification failure, including under strict-local.

## Record

Every `export` returns a `joseph_api.RevisionRecord` (capability, schema version, source, revision
id, content digest, ordered file list with per-file digests, optional window). Paths are relative;
the digest is independent of the root directory.

The ordered file list relative to the revision root defines revision membership. A
single-path result from `locate` is insufficient to identify a multi-file revision.
