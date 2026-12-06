# L2 vector book-017

See [vector specification](l2-snapshot-simulator-vectors.md).

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-017-event-time-regression",
  "title": "An event-time regression leaves output unchanged",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["event-time", "no-reorder", "byte-identity"],
  "assumptions": ["A8", "A9", "A13"],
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
    {"seq": 1, "source_row": 20, "symbol": "SYN2601", "event_ts": "2026-01-05T01:30:00.100Z",
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["101.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "101.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 3,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 4,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 1, "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 3, "price": "100.000000",
       "step": 0, "recv_ts": "2026-01-05T01:30:00.200000000Z", "snapshot_seq": 0},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 4, "price": "101.000000",
       "step": 1, "recv_ts": "2026-01-05T01:30:00.700000000Z", "snapshot_seq": 1}
    ],
    "rejections": [],
    "resting": [],
    "error": null,
    "digest": "sha256:c92969e09d2e37ab7ca5e8baf4547c2510d6013af2fbab4bc133b6ec32868c61"
  }
}
```

Reading: `event_ts` goes from 0.200 to 0.100 while `recv_ts` goes from 0.200 to 0.700. The
context uses delivered receive order: `o1` fills 3 at 100.000000 and `o2` fills 4 at 101.000000.
The following complete control changes only the vector metadata and `seq` 1's `event_ts` to
0.700. The execution inputs otherwise match, and both expected canonical output streams are
byte-for-byte identical, including the digest. The upstream converter may reject the regression;
this is a direct simulator-boundary test (Part 1, LE1).

Control (full file):

```json
{
  "schema_version": "1.0-draft",
  "vector_id": "book-017-monotone-event-time-control",
  "title": "Control with monotone event time and identical output",
  "class": "exact",
  "snapshot_kind": "book",
  "tags": ["event-time", "no-reorder", "byte-identity"],
  "assumptions": ["A8", "A9", "A13"],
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
     "recv_ts": "2026-01-05T01:30:00.700000000Z", "asks": [["101.000000", 100], null, null, null, null],
     "bids": [["80.000000", 100], null, null, null, null], "last_price": "101.000000", "upper_limit": "300.000000", "lower_limit": "50.000000"}
  ],
  "orders": [
    {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 3,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 0, "time_in_force": "IOC"},
    {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "type": "market", "quantity": 4,
     "limit_price": null, "as_of": "2026-01-05T01:30:00.200000000Z", "submit_step": 1, "time_in_force": "IOC"}
  ],
  "expected": {
    "fills": [
      {"order_id": "o1", "symbol": "SYN2601", "side": "buy", "quantity": 3, "price": "100.000000",
       "step": 0, "recv_ts": "2026-01-05T01:30:00.200000000Z", "snapshot_seq": 0},
      {"order_id": "o2", "symbol": "SYN2601", "side": "buy", "quantity": 4, "price": "101.000000",
       "step": 1, "recv_ts": "2026-01-05T01:30:00.700000000Z", "snapshot_seq": 1}
    ],
    "rejections": [],
    "resting": [],
    "error": null,
    "digest": "sha256:c92969e09d2e37ab7ca5e8baf4547c2510d6013af2fbab4bc133b6ec32868c61"
  }
}
```
