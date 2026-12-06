# L2 vector book-003

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-003-shared-budget-walk",
  "title": "Two buys share one budget; the second walks deeper",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["market", "walk", "shared-budget", "ioc"],
  "assumptions": ["A3", "A4", "A5", "A10"],
  "context": {
    "participation": "0.10",
    "latency_ns": 0,
    "max_staleness_ns": null,
    "symbols": ["SYN2601"]
  },
  "snapshots": [
    {
      "seq": 0,
      "source_row": 10,
      "symbol": "SYN2601",
      "event_ts": "2026-01-05T01:30:00.200Z",
      "recv_ts": "2026-01-05T01:30:00.200513000Z",
      "asks": [["6320.000000", 1000], ["6320.200000", 500], ["6320.400000", 300], null, null],
      "bids": [["6319.800000", 900], ["6319.600000", 400], null, null, null],
      "last_price": "6320.000000",
      "upper_limit": "6912.000000",
      "lower_limit": "5728.000000"
    },
    {
      "seq": 1,
      "source_row": 11,
      "symbol": "SYN2601",
      "event_ts": "2026-01-05T01:30:00.700Z",
      "recv_ts": "2026-01-05T01:30:00.701013000Z",
      "asks": [["6320.000000", 1000], ["6320.200000", 500], ["6320.400000", 300], null, null],
      "bids": [["6319.800000", 900], ["6319.600000", 400], null, null, null],
      "last_price": "6320.000000",
      "upper_limit": "6912.000000",
      "lower_limit": "5728.000000"
    }
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 120,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200513000Z", "submit_step": 1,
     "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 120,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200513000Z", "submit_step": 1,
     "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 100,
       "price": "6320.000000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 20,
       "price": "6320.200000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 30,
       "price": "6320.200000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 30,
       "price": "6320.400000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1}
    ],
    "rejections": [{"order_id": "o2", "quantity": 60, "reason": "IOC_UNFILLED"}],
    "resting": [],
    "error": null,
    "digest": "sha256:bc08bcd2eaf6e4a6404e881395b87b8db8f2980c2cf056c1c919214894d9a749"
  }
}
```

Reading: at step 1 the snapshot re-derives the budget as 100, 50 and 30 contracts at the three
ask levels. `o1` takes 100 at 6320.0 and 20 at 6320.2, leaving 0, 30 and 30. `o2` takes 30 at
6320.2 and 30 at 6320.4; its remaining 60 is cancelled. Without the shared budget both orders
would fill 120 against the same displayed sizes, which is the invariant this vector exists to pin.
