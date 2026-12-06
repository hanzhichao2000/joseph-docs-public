# joseph-docs-public

> Status (2026-11-27): this repository is **public**. Its public-layer rules (allowlist, 200-line cap,
> keyword scan) keep growth explicit; private material lives in the private docs repository.

Public architecture authority, cross-repository contracts and shared agent rules for the
joseph-* package family.

- Public packages mount this repository as a submodule at `docs/` and keep a thin `AGENTS.md`.
  Generation from `rules/` is planned but not wired; current package files are maintained manually.
  There is no prose documentation inside code repositories.
- The private docs repository pins this repository as a submodule at `public/` and holds only the
  internal delta (vendor, research and control-plane material). Public claims stand on public
  layers only.

Status: scaffold created 2026-11-26. Content lands under the `extract-joseph-docs` change (L1).

## Layout (target)

```
architecture/   principles, invariants, platform boundary profile, package map
contracts/      revision and receipt format, intent contract, engine-equivalence protocol,
                claim labels, data-source qualification
guides/         install, quickstart, testing thresholds, how to add a strategy or a source
rules/          shared-public agent rules; repos/<package>/local.md per package
```

## Strategy research

The [regular strategy workspace contract](contracts/regular-strategy-workspace.md) defines the target
form for configuration, data admission, execution trace and business notebook delivery. Pilot
exploration remains outside that contract.

## For consumers

```bash
git submodule add https://github.com/hanzhichao2000/joseph-docs-public.git docs
```

`AGENTS.md` generation from this repository's `rules/` is planned but not wired. Maintain the current
package files manually; when generation is introduced, the generated file should record the pinned
commit in its header. Contract changes land here first; consumers bump the submodule pointer in
the same code PR.

## Local hooks

```bash
python3 -m pip install pre-commit && pre-commit install && pre-commit install --hook-type pre-push
```

Private-term scanning runs in the private hub on the PR head.

## Enforcement

Run the private dev CLI public-layer check from the repository checkout; the pre-push hook runs it when the tool is installed.
Add each new public document and its entry in `public-layer.allow` in the same PR. Public Markdown,
including the root README, is limited to 200 lines.

The automated keyword check reads tracked paths and text using
`keywords/public-boundary.txt`, which contains only publishable markers. Missing or empty policy
inputs fail the check. Its diagnostics report match counts. Keep internal plans, tracker
references, and project-specific review material in the appropriate private channel. Approval
also requires private review of the same candidate revision.

Run the checker from a clean checkout to reproduce CI. It reads paths from the
Git index and content from the working tree. A run with local changes cannot
verify the staged snapshot.

The installed private dev CLI can run the keyword check against another public checkout using `keywords/public-boundary.txt`.
