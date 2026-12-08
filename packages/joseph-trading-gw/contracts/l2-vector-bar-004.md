# L2 vector bar-004

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "bar-004-next-open",
  "title": "An order based on one minute bar fills at the next bar's open",
  "class": "exact",
  "snapshot_kind": "bar",
  "tags": ["minute-bar", "next_open", "limit"],
  "assumptions": ["A4", "A14"],
  "context": {
    "participation": "0.10",
    "latency_ns": 0,
    "max_staleness_ns": null,
    "symbols": ["SYN2601"],
    "bar_fill": "next_open",
    "slippage": "0"
  },
  "snapshots": [
    {"seq": 0, "symbol": "SYN2601", "recv_ts": "2026-01-05T01:31:00Z",
     "open": "100.000000", "high": "100.500000", "low": "99.800000", "close": "100.200000",
     "volume": 10000, "upper_limit": "110.000000", "lower_limit": "90.000000"},
    {"seq": 1, "symbol": "SYN2601", "recv_ts": "2026-01-05T01:32:00Z",
     "open": "100.300000", "high": "100.600000", "low": "100.100000", "close": "100.400000",
     "volume": 8000, "upper_limit": "110.000000", "lower_limit": "90.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "limit", "quantity": 150,
     "limit_price": "100.500000", "as_of": "2026-01-05T01:31:00Z", "submit_step": 0,
     "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 150,
       "price": "100.300000", "step": 1, "recv_ts": "2026-01-05T01:32:00Z", "snapshot_seq": 1}
    ],
    "rejections": [],
    "resting": [],
    "error": null,
    "digest": "sha256:7a4258ff5417d2a78986a80df958cc9ed023928cc1ff45c0ac6325df5487b2ee"
  }
}
```

Reading: the order is based on the 01:31 bar and is submitted at step 0, so A is 0. Under
`next_open` it cannot fill at that bar; it fills at step 1 at the 01:32 bar's open, 100.30, which
is at or below its 100.50 limit. The budget is `floor(8000 × 0.10) = 800`, so all 150 fill.

## Resting-limit session vector

`resting-limit-session-001` exercises a gateway that supports resting limits. It uses the
public gateway session with one instrument, zero latency and full liquidity participation.
All prices are inside the exchange limits. Submit one buy `LIMIT` for 150 at 10.50 with
`next_open`. Use one book snapshot at the decision clock and two strictly later snapshots.

| Step | Best ask | Expected reports |
| --- | --- | --- |
| Submit | — | One `received` |
| Decision snapshot | 10.00 × 150 | No placement or fill |
| First later snapshot | 10.00 × 60 | One `placed`, one `fill` for 60 at 10.00, no cancellation |
| Final snapshot, no cancellation requested | 10.30 × 150 | One `fill` for the remaining 90 at 10.30, no second placement |
| Final snapshot, owner cancels beforehand | 10.30 × 150 | The cancellation yields one `cancel`. The snapshot produces no further fill |

Run the last two rows as separate continuations of the same prefix. In the cancellation
continuation, the earlier fill remains valid and repeating the request produces no second
cancellation. In a zero-fill variation, set the first later ask above 10.50. The order is
placed with no fill or cancellation and is still eligible for the final snapshot.

The original bar-004 vector above remains the limit IOC example. This session vector specifies
report and cancellation behavior for the resting-limit capability.
