# L2 vector book-015

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-015-recv-regression",
  "title": "A receive-time regression inside one contract stops the run at that step",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["regression", "fail-closed"],
  "assumptions": ["A9"],
  "context": {
    "participation": "0.10",
    "latency_ns": 0,
    "max_staleness_ns": null,
    "symbols": ["SYN2601"]
  },
  "snapshots": [
    {"seq": 0, "source_row": 10, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.200Z",
     "recv_ts": "2026-01-05T01:30:00.200513000Z",
     "asks": [["6320.000000", 1000], ["6320.200000", 500], ["6320.400000", 300], null, null],
     "bids": [["6319.800000", 900], null, null, null, null],
     "last_price": "6320.000000", "upper_limit": "6912.000000", "lower_limit": "5728.000000"},
    {"seq": 1, "source_row": 11, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.700Z",
     "recv_ts": "2026-01-05T01:30:00.701013000Z",
     "asks": [["6320.000000", 1000], ["6320.200000", 500], ["6320.400000", 300], null, null],
     "bids": [["6319.800000", 900], null, null, null, null],
     "last_price": "6320.000000", "upper_limit": "6912.000000", "lower_limit": "5728.000000"},
    {"seq": 2, "source_row": 12, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.900Z",
     "recv_ts": "2026-01-05T01:30:00.500000000Z",
     "asks": [["6320.100000", 1000], ["6320.300000", 500], ["6320.500000", 300], null, null],
     "bids": [["6319.700000", 900], null, null, null, null],
     "last_price": "6320.100000", "upper_limit": "6912.000000", "lower_limit": "5728.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 50,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200513000Z", "submit_step": 1,
     "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 200,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200513000Z", "submit_step": 1,
     "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 50,
       "price": "6320.000000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 50,
       "price": "6320.000000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 50,
       "price": "6320.200000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 30,
       "price": "6320.400000", "step": 1, "recv_ts": "2026-01-05T01:30:00.701013000Z", "snapshot_seq": 1}
    ],
    "rejections": [{"order_id": "o2", "quantity": 70, "reason": "IOC_UNFILLED"}],
    "resting": [],
    "error": {"code": "RECV_REGRESSION", "seq": 2, "symbol": "SYN2601"},
    "digest": "sha256:2fb297bffbd77d0ca4ce4332e608107bb5cb99f8075e70647b536786915ed093"
  }
}
```

Reading: steps 0 and 1 are normal. At step 1 the budgets at the three ask levels are 100, 50 and
30: `o1` fills 50 at 6320.0; `o2` takes the remaining 50 at 6320.0, then 50 at 6320.2 and 30 at
6320.4, so 130 fill and 70 are cancelled before the error. `seq` 2 carries a `recv_ts` earlier
than `seq` 1 for the same contract: the context stops there, before any matching at step 2, keeps
the four fills and the rejection, and emits nothing for step 2. The digest covers those five
records, which is the rule section 5 states. The book in `seq` 2 (6320.1) is never used.
