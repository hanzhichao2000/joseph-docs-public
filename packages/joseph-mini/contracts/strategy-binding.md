# Strategy account binding (joseph-mini)

The binding hook dates from Mini v0.6.1. Named accounts require a matching build. See [batch results](batch-results.md),
[trading gateway protocol](../../../contracts/trading-gateway-protocol.md).

## Purpose

A direct-quantity strategy sizes orders on a share of its account. Set capital in
`accounts` and provide pricing inputs to the gateway. The batch supplies the strategy's
share before planning sessions or admitting data.

## Who is bound

- A strategy that sizes its own targets may define `bind_account(share)`. The batch calls it when
  the method exists.
- A weight strategy is never bound: its sizing stays under the allocation the host injects.
- A strategy that declares `initial_capital` or `commission_config` is rejected by the batch,
  whether or not it defines the method.

## What it receives

| Argument | Meaning |
| --- | --- |
| `share` | the account's capital over the number of strategy instances bound to that account, in the account's currency units |

Nothing else. The account object and the commission schedule are the host's and are never handed
to a strategy.

## When

After the batch has validated the strategy and before planning, data admission and `prepare`. The
strategy can rely on the share in `demands`, in `prepare` and in the day plans they return.

## Errors

An exception raised by `bind_account` stops the batch before planning, data admission and
`prepare`. The batch does not wrap it: the error propagates as the strategy raised it. A strategy
that cannot size on the share it is given should raise there, naming the strategy. By then the batch
has imported the plugins and read the DAL replay manifests; it has not requested market data.

## What the strategy owes

It sizes its targets on the share it was bound to and keeps no capital of its own. Under the
batch, a share that does not suit the strategy is a configuration error, not something the
strategy corrects by scaling.

## Transitional

The method is read by name; it is not part of the `Strategy` protocol. It exists so that
strategies written before capital moved into `accounts` keep sizing on the right amount.
