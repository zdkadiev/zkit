# Decide what will make the next change safer

*Clean Code*, ch. 1 (pp. 1–15) and ch. 12 (pp. 171–176).

## Start with the maintenance task

The opening chapter describes how small shortcuts accumulate, slow changes and make a replacement tempting (pp. 3–6). A rewrite has to rediscover the old behavior while that behavior keeps changing. Identify a concrete recurring difficulty first. Trace a recent correction from the entry point to its effects. Where would a second maintainer plausibly miss part of the change?

The authors offer several views of clarity (pp. 7–12). Their shared concern is the person who must read and change the code (pp. 13–15). Improve the affected area incrementally. A local name or a test that records a surprising contract can be enough. Keep unrelated cleanup out of a focused fix. A broader migration needs its own case, compatibility strategy and scope.

## Resolve competing goals

The order in chapter 12 matters. Here is how to apply the priorities on pp. 172–176.

1. Establish that required behavior works. A green suite with no failing counterexample for the bug offers weak protection. Check the test against the old or deliberately broken behavior when practical.
2. Remove multiple implementations of **one decision**. Ask who would request a change, and whether both sites must change in the same release. The same rule can hide behind different syntax.
3. Make intent visible. Read the resulting call site aloud. If understanding it now requires decoding flags, callbacks and defaults, reconsider what the two sites actually share.
4. Remove unnecessary machinery. A useful type that rules out invalid states earns its place. A forwarding type with no independent promise may only lengthen the path.

## Go — two views of the same decision

A retry button and an automatic retry must disappear together at the attempt budget. One path counted attempts from zero and another compared the index of the last attempt. Agree on completed attempts and put that comparison in one place. The behavior of an already exhausted job matters even if some callers guard it first.

```go
package jobs

import "testing"

type budget struct {
	completed, limit uint
}

func (b budget) canRetry() bool {
	return b.completed < b.limit
}

func TestRetryBudget(t *testing.T) {
	for _, tc := range []struct {
		b    budget
		want bool
	}{
		{budget{0, 0}, false},
		{budget{2, 3}, true},
		{budget{3, 3}, false},
		{budget{4, 3}, false},
	} {
		if got := tc.b.canRetry(); got != tc.want {
			t.Errorf("budget %+v: canRetry = %v, want %v", tc.b, got, tc.want)
		}
	}
}
```

This tests the decision on a snapshot. Check that both callers use it. If two workers can spend the last attempt, the owner must also enforce the limit when it reserves the attempt. See [concurrency](concurrency.md).

## Rust — similar expressions, independent policies

A server rejects oversized uploads. A thumbnailer skips expensive previews but still accepts the file. Both once used the same limit. Tying the checks together would let a preview optimization change the upload contract.

```rust
const MAX_UPLOAD_BYTES: u64 = 8_000_000;
const MAX_PREVIEW_BYTES: u64 = 2_000_000;

fn accepts_upload(bytes: u64) -> bool {
    bytes <= MAX_UPLOAD_BYTES
}

fn offers_preview(bytes: u64) -> bool {
    bytes <= MAX_PREVIEW_BYTES
}

#[test]
fn skipping_a_preview_does_not_reject_the_upload() {
    assert!(offers_preview(2_000_000));
    assert!(!offers_preview(2_000_001));
    assert!(accepts_upload(2_000_001));
    assert!(accepts_upload(8_000_000));
    assert!(!accepts_upload(8_000_001));
}
```

Keep the policies separate even when their values happen to coincide. If they later share a complex unit conversion, share just that conversion.

## Investigate a claim

“Smaller functions reduce defects” is a hypothesis here. The book suggests why extraction might help. The size of any local benefit remains unknown. Compare similar changes to the same rule with and without the proposed extraction. Look for missed edits, wrong assumptions and the number of unrelated places a reviewer must inspect. Record extra wiring, unfamiliarity, simultaneous test changes and differences in task difficulty. A lower line count or a single successful edit cannot establish causation. If the current path is clear and changes stay local, keep it.
