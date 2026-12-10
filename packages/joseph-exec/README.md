# joseph-exec

Execution for the joseph-* family: an algorithm host plus reference algorithms. The order owner
calls the host with one planned order; the attached algorithm emits through the host's sink. The
host validates the output before calling the owner's submission function. Algorithms are
registered by entry point and do not receive the order owner, the host, the account or a gateway.

Install `joseph-exec` and `joseph-exec-immediate` to discover the reference algorithm:

```python
from datetime import datetime, timezone
from joseph_api.execution import OrderCommand
from joseph_exec import PlannedOrder, open_execution

command = OrderCommand(order_id="one", symbol="ABC", side="BUY", offset="OPEN", type="MARKET",
                       quantity=1, timing="same_close", as_of=datetime.now(timezone.utc))
execution = open_execution("immediate")
execution.execute(PlannedOrder(command, "decision", 0), data=None, submit=print)
```

See the [execution seam protocol](../../contracts/execution-seam-protocol.md) and the
[contracts index](contracts/README.md) for the public equivalence vectors.
