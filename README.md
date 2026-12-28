# Joseph public documentation

## Try Joseph

**Joseph Copilot** is the free research assistant for public users and
subscribers. Install it with no private repository access, subscription, vendor
account or historical cache (Python 3.11+):

```sh
pip install "git+https://github.com/hanzhichao2000/joseph-copilot.git"
joseph-copilot doctor
joseph-copilot evaluate --demo --output ./demo-results
```

To reproduce a verified dependency combination, pin a release tag, for example
`git+https://github.com/hanzhichao2000/joseph-copilot.git@v0.1.1`.

Open `./demo-results/report.html` (synthetic data), then evaluate your own
forecasts with `joseph-copilot evaluate predictions.csv --labels outcomes.csv`.

To learn how a momentum signal becomes a trade, [enable the Copilot Skill in
your project](https://github.com/hanzhichao2000/joseph-copilot#guided-research)
and ask your agent to walk through the four ETF notebooks. Choose the synthetic
route to practice without a market account.

The [Copilot package](https://github.com/hanzhichao2000/joseph-copilot) documents
the input schemas and optional Mini support. See
[Copilot and optional services](contracts/repo-map.md#copilot-and-optional-services)
for what is free and what is planned. The example below is another way to try
Joseph without a subscription. If your team already has access to internal
enhanced paths, follow **Install Joseph Copilot** in its Joseph documentation.

Start with the [offline factor example](https://github.com/hanzhichao2000/joseph-alpha#offline-factor-evaluation).
It uses synthetic data and needs no market account. With Git, uv and Python 3.12,
run these commands in a new directory on Linux or macOS.

```sh
git clone https://github.com/hanzhichao2000/joseph-alpha.git
cd joseph-alpha
uv sync --locked --extra dev --python 3.12
.venv/bin/python -m joseph_alpha.factor_example
```

Look for `synthetic-sma2-v1` in the JSON output. Ask your agent to explain how
the signal turns into a portfolio and which dates were excluded.

## Start here

Choose a component from the [package map](contracts/repo-map.md#public-packages), then follow its
explicit dependencies in the table and graph. For example, start with
[Mini](packages/joseph-mini/README.md), then read its
[order owner](contracts/order-owner-protocol.md#order-levels),
[execution seam](contracts/execution-seam-protocol.md#two-layers) and
[trading gateway](contracts/trading-gateway-protocol.md#terms) contracts.
Look up unfamiliar terms in the [glossary](contracts/glossary.md#logicalorder).

| If you need | Read |
|---|---|
| Architecture principles and runtime boundaries | [Architecture](architecture/README.md) |
| Package roles and dependency rules | [Package map](contracts/repo-map.md) · [Dependency direction](contracts/dependency-direction.md) |
| Data models and source integration | [Data model](contracts/data-model.md) · [Provider protocol](contracts/provider-protocol.md) |
| Strategy configuration, data admission, execution trace, and notebook delivery | [Regular strategy workspace](contracts/regular-strategy-workspace.md) (Pilot exploration is outside this contract) |
| Pilot teaching examples | [Pilot teaching examples](contracts/pilot-teaching-examples.md) |
| Package documentation | [API](packages/joseph-api/README.md) · [DAL](packages/joseph-dal/README.md) · [Alpha](packages/joseph-alpha/README.md) · [Mini](packages/joseph-mini/README.md) · [Pilot](packages/joseph-pilot/README.md) · [Trading gateway](packages/joseph-trading-gw/README.md) |
| Shared agent rules and contribution requirements | [Shared rules](rules/shared-public.md) · [Contributing](contributing/README.md) |

## For consumers

If your code checkout mounts this repository at `docs/`, read the pinned version there. Otherwise,
follow your package's README to the documentation matching the checkout or release. The indexes
above describe the revision of this repository you are currently reading.

Set `DOCS_URL` to this repository’s clone URL. In the consuming repository, run

```bash
git submodule add "${DOCS_URL:?Set DOCS_URL to the public documentation clone URL}" docs
```

`AGENTS.md` generation from `rules/` is not wired here. Follow the consuming repository's own
instructions. Land contract changes here first, then update the consumer's pin with the code that
requires them.

## Checks before publication

Add each new document and its entry in [`public-layer.allow`](public-layer.allow) in the same PR.
Public Markdown, including this README, is limited to 200 lines.

```bash
python3 -m pip install pre-commit && pre-commit install && pre-commit install --hook-type pre-push
```

- **Local and CI checks** run both `pre-commit run --all-files` and
  `pre-commit run --hook-stage pre-push --all-files`. The public file check uses
  Python 3 and Git to read the index, including this README. It requires the allowlist
  and a nonempty [publishable keyword list](keywords/public-boundary.txt).
- **Review:** publication also requires a private boundary scan and semantic review of the exact
  PR head. Keep internal plans, tracker links, and review evidence out of the public repository.
