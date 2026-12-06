# L2 vector book-018

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-018-source-row-regression",
  "title": "Descending source rows reject the entire same-time step",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["same-time", "source-row", "fail-closed"],
  "assumptions": ["A4", "A9"],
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
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["90.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "90.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"},
    {"seq": 2, "source_row": 19, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.700Z",
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["89.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "89.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 8,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 5,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o3", "symbol": "SYN2601", "side": "buy", "type": "limit", "quantity": 4,
     "limit_price": "95.000000", "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "DAY"},
    {"order_id": "o4", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 2,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 1, "time_in_force": "IOC"}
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
    "error": {"code": "ORDER_INVALID", "seq": 2, "symbol": "SYN2601"},
    "digest": "sha256:4bdf401da5dc1b4119e7958e7e750a2b677fbe530cbbdddd847db6d2f5eb4a26"
  }
}
```

Reading: step 0 produces the same shared-budget fills, rejection and resting order as book-016.
At step 1, `seq` 1 and 2 share `recv_ts`, but their `source_row` values are 20 then 19. LE5
requires `ORDER_INVALID` at `seq` 2, not a sort. The entire step is rejected before matching:
neither the 90.000000 book from the first row nor the 89.000000 book from the offending row may
produce a fill; `o4` is not submitted, and `o3` stays resting. Earlier fills and the rejection are
retained in the digest; the error and resting state are not encoded. This exercises whole-step
failure as already stated in Part 2 section 5.
