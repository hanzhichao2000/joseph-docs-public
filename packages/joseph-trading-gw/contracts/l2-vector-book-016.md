# L2 vector book-016

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-016-cross-contract-recv-regression",
  "title": "A global receive-time regression stops the run",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["cross-contract", "regression", "fail-closed"],
  "assumptions": ["A4", "A9"],
  "context": {
    "participation": "0.10",
    "latency_ns": 0,
    "max_staleness_ns": null,
    "symbols": ["SYN2601", "SYN2602"]
  },
  "snapshots": [
    {"seq": 0, "source_row": 10, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.200Z",
     "recv_ts": "2026-01-05T01:30:00.200000000Z", "asks": [["100.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "100.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 1, "source_row": 20, "symbol": "SYN2602", "event_ts": "2026-01-05T01:30:00.400Z",
     "recv_ts": "2026-01-05T01:30:00.400000000Z", "asks": [["200.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "200.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 2, "source_row": 25, "symbol": "SYN2602", "event_ts": "2026-01-05T01:30:00.800Z",
     "recv_ts": "2026-01-05T01:30:00.800000000Z", "asks": [["200.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "200.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 3, "source_row": 30, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.500Z",
     "recv_ts": "2026-01-05T01:30:00.500000000Z", "asks": [["90.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "90.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 8,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 5,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o3", "symbol": "SYN2601", "side": "buy", "type": "limit", "quantity": 4,
     "limit_price": "95.000000", "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "DAY"},
    {"order_id": "o4", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 2,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 3, "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 8, "price": "100.000000",
       "step": 0, "recv_ts": "2026-01-05T01:30:00.200000000Z", "snapshot_seq": 0},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 2, "price": "100.000000",
       "step": 0, "recv_ts": "2026-01-05T01:30:00.200000000Z", "snapshot_seq": 0}
    ],
    "rejections": [{"order_id": "o2", "quantity": 3, "reason": "IOC_UNFILLED"}],
    "resting": [{"order_id": "o3", "quantity": 4}],
    "error": {"code": "RECV_REGRESSION", "seq": 3, "symbol": "SYN2601"},
    "digest": "sha256:4bdf401da5dc1b4119e7958e7e750a2b677fbe530cbbdddd847db6d2f5eb4a26"
  }
}
```

Reading: at step 0, `o1` and `o2` share a 10-contract ask budget: 8 and 2 fill, and 3 are
cancelled. The unmarketable `o3` rests at 95.000000. Steps 1 and 2 update only SYN2602; `o3`
remains unmarketable against the last SYN2601 book. SYN2601 receive times 0.200 and 0.500 and
SYN2602 receive times 0.400 and 0.800 each increase, yet the delivered stream goes from 0.800 to
0.500. The context reports `RECV_REGRESSION` at `seq` 3. It keeps the earlier fills, rejection
and resting remainder; the new 90.000000 book and `o4` are never applied. The digest excludes the error and
resting state.
