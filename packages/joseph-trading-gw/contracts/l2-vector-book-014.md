# L2 vector book-014

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-014-same-time-last-snapshot",
  "title": "The last same-time snapshot defines the book and budget",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["same-time", "last-snapshot", "budget", "ioc"],
  "assumptions": ["A4", "A5", "A9"],
  "context": {
    "participation": "0.10",
    "latency_ns": 0,
    "max_staleness_ns": null,
    "symbols": ["SYN2601"]
  },
  "snapshots": [
    {"seq": 0, "source_row": 10, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.200Z",
     "recv_ts": "2026-01-05T01:30:00.200000000Z", "asks": [["100.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "100.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 1, "source_row": 20, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.700Z",
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["100.000000", 1000], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "100.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 2, "source_row": 21, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.700Z",
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["101.000000", 30], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "101.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 5,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 1, "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 3, "price": "101.000000",
       "step": 1, "recv_ts": "2026-01-05T01:30:00.700000000Z", "snapshot_seq": 2}
    ],
    "rejections": [{"order_id": "o1", "quantity": 2, "reason": "IOC_UNFILLED"}],
    "resting": [],
    "error": null,
    "digest": "sha256:48223d7f9a31b1edf6c39a53e987016d6115bdbc40582b48486d5b6e5d507432"
  }
}
```

Reading: step 1 contains `seq` 1 and 2 in ascending `source_row` order. The later snapshot
replaces the earlier 100.000000/1000 ask with 101.000000/30: the latter's budget is
`floor(30 × 0.10) = 3`. The order fills 3 at 101.000000 with `snapshot_seq` 2, and its remaining
2 are cancelled. Using the first snapshot would instead fill all 5 at 100.000000.
