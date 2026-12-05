# Public architecture

The public authority for the joseph-* package family. Public packages may depend on public layers
only; a private layer may extend but never complete public evidence.

The public layer is deliberately thin: short canonical contracts in `../contracts/`, the shared
rules in `../rules/`, and this index. Full-length architecture documents, vendor material, research
programs and the control plane live in the private docs repository, which pins this repository as a
submodule. Do not copy long documents here; write the contract down in a few lines instead.

## Principles

- [Environment fidelity](environment-fidelity.md): why the family is organized around the trading
  environment — the three owned definitions, the environment tiers and cross-tier consistency.
- [Runtime boundaries](runtime-boundaries.md): how data, decisions and orders move — data only
  through admission and delivered by the host, orders only in the OMS, execution algorithms and
  gateways as plugins around it, and the vocabulary the family uses for them.

Two executable rules, enforced locally by the pre-push hook (the private dev CLI public-layer check)
when the private dev CLI is installed; otherwise the hook warns and skips. CI does not run the public-layer or line-cap check:

- every public markdown file is listed in `../public-layer.allow`;
- no public markdown file exceeds 200 lines.
