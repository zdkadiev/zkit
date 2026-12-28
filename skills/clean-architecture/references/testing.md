# Which test could catch the failure?

Hombergs, ch. 7 (pp. 58–69). The examples below apply the test pyramid to the risk in a change. Use many small tests where they answer the question and broader tests where the behavior depends on real integration. There is no prescribed ratio.

| Claim under review | Useful evidence | What remains unproved |
|---|---|---|
| A closed session rejects every reservation | Exercise the transition directly, including zero, exact capacity and rejection without mutation | Callers may bypass it or act on stale data |
| The use case never reports success after a failed save | Exercise the actual operation with a controllable failing store and observe the outcome and effects | The real adapter might commit only half the work |
| A protocol conveys the intended edit | Pass real payloads through routing, decoding, validation and response mapping. Verify missing, zero, invalid and forbidden fields as applicable. | A hand-built command skips the very transformation in question |
| A store preserves an invariant | Run the adapter against an isolated instance of the target engine with representative schema and isolation settings | A mock or a different SQL dialect cannot establish locking or rollback behavior |
| The components work together in a given configuration | Exercise a critical path through the actual assembly in a test environment and inspect the resulting state | A successful main path says little about rare failures or other configurations |

## Test the promise, including failure

For the [seat reservation](use-cases.md), start with one seat. Release two independent requests for different attendees together against the same session. Use separate database connections. Verify that only one booking commits, capacity is zero and exactly the winning attendee is present. Force the second write to fail in a separate run and check that capacity remains unchanged. Observe committed state from outside the transaction.

A simultaneous start alone can miss a race. Where the implementation allows it, force the conflicting reads before either write, or hold the first writer open while the second attempts to proceed. Avoid waiting for a second reader behind a lock the first is holding. Try the test against a deliberately weakened guard in an isolated test copy if the evidence is uncertain. A passing run establishes only the schedules exercised.

For interchangeable implementations, run the same contract examples against each, including a fake when its behavior matters. A fake that acknowledges before durable commit cannot stand in for storage in a crash test. It may still be sufficient to test formatting a rejection.

## Let test friction inform the design

If every policy test needs a router, a database and a clock, try passing the relevant facts to a pure decision. If the code merely delegates a query, one adapter test may provide more confidence than mock-based tests at every hop. Assert interactions when the interaction itself matters, such as never sending on rejection. Avoid pinning incidental helper order.

After an escaped defect, identify which assumption the suite missed and add the smallest test that fails for that reason. Line coverage alone cannot show whether a stale read, a bad conversion or a miswired dependency was exercised.
