# Which test could catch the failure?

Hombergs, ch. 7 (pp. 58–69).

Martin, ch. 4 (PDF pp. 47–51), ch. 23 (PDF pp. 241–246), ch. 28 (PDF pp. 279–283) and James Grenning's ch. 29 (PDF pp. 291–306).

Break a broad claim into behaviors a counterexample could disprove. Use small tests where they answer the question and broader tests where the behavior depends on real integration. A pass provides evidence for the cases and environment exercised. There is no prescribed ratio.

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

## Rust example — keep the hard-to-test edge small

The Humble Object pattern puts as little behavior as possible in the code that must talk to a display, framework or device. A presenter can turn an application result into values the view can render directly. Here the application has already decided whether a failed export may be retried. The presenter knows how to display that decision.

```rust
enum Export {
    Pending,
    Failed { may_retry: bool },
    Saved,
}

struct Row {
    label: &'static str,
    retry_enabled: bool,
}

fn present(result: Export) -> Row {
    let (label, retry_enabled) = match result {
        Export::Pending => ("Exporting", false),
        Export::Failed { may_retry } => ("Export failed", may_retry),
        Export::Saved => ("Saved", false),
    };
    Row {
        label,
        retry_enabled,
    }
}

#[test]
fn retry_follows_the_application_decision() {
    for may_retry in [true, false] {
        let row = present(Export::Failed { may_retry });
        assert_eq!(row.label, "Export failed");
        assert_eq!(row.retry_enabled, may_retry);
    }
    let pending = present(Export::Pending);
    assert_eq!((pending.label, pending.retry_enabled), ("Exporting", false));
    let saved = present(Export::Saved);
    assert_eq!((saved.label, saved.retry_enabled), ("Saved", false));
}
```

This runs without a UI. A separate integration test can check that the view actually disables the control. The application still enforces the rule when a retry arrives. A disabled button cannot protect against a second caller.

The same split helps on embedded targets. Keep register reads, operating system calls and physical writes at the edge. Test the decision on the host with representative sequences. Reserve target tests for properties the host cannot establish, such as pin polarity, interrupt timing and recovery after power loss. Introduce a hardware or OS abstraction only around capabilities that need it.

## Let test friction inform the design

If every policy test needs a router, a database and a clock, try passing the relevant facts to a pure decision. If the code merely delegates a query, one adapter test may provide more confidence than mock-based tests at every hop. Assert interactions when the interaction itself matters, such as never sending on rejection. Avoid pinning incidental helper order.

Tests are clients of the system too. When private refactors repeatedly break setup, let test helpers express stable operations such as opening a session with one free seat. Keep special state injection inside test code. Avoid widening the production API or introducing a privileged runtime switch just to construct fixtures.

After an escaped defect, identify which assumption the suite missed and add the smallest test that fails for that reason. Line coverage alone cannot show whether a stale read, a bad conversion or a miswired dependency was exercised.
