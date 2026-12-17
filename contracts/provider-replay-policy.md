# Provider replay policy

## TL;DR
Scope: Provider replay policy and strict-local behavior.
Not covered: A general guarantee of live source availability.
Dependencies: DAL host and provider replay policies.
Audience: Provider authors and data consumers.
See [Glossary](glossary.md) for defined terms.

Every DAL provider plugin declares `replay_policy`; the host's `on_gap` honors it.

- The private market data provider never replays a dispatched, in-flight or unknown-completion request. A fresh request
  recomputed from coverage after an interruption is a new request, not a replay. An undispatched
  rejection may adopt one successor.
- cnequity / akshare: an idempotent re-fetch is a new request.
- The host's strict-local mode constructs no live provider: it reads only receipt-listed files and
  refuses live transports at construction.
