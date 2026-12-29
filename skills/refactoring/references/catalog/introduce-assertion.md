# Introduce Assertion

Введение утверждения · [Fowler, ch. 9](../chapters.md#f9) · p. 284

An internal helper relies on a verified frame length. Make the invariant executable where it matters.

**Steps.** Trace every producer and prove the bound. Express it without effects. In Go put the assertion in a test harness, in Rust use a debug assertion. Keep external validation unconditional.

**Check and reconsider.** Check zero and a full frame. An assertion that rejects a formerly valid call changes behavior. Production logic must still work when assertions are disabled.

**Compare** [Replace Nested Conditional with Guard Clauses](replace-nested-conditional-with-guard-clauses.md), [Replace Exception with Test](replace-exception-with-test.md).

## Go

```go
package example

import "testing"

func before(used int) int { return 8 - used }

func remaining(used int) int { return 8 - used }

func after(used int) int {
	if used < 0 || used > 8 {
		panic("invalid fixture length")
	}
	return remaining(used)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 8}, {3, 5}, {8, 0}} {
		if got := before(tc.input); got != tc.want {
			t.Errorf("before(%d) = %d, want %d", tc.input, got, tc.want)
		}
		if got := after(tc.input); got != tc.want {
			t.Errorf("after(%d) = %d, want %d", tc.input, got, tc.want)
		}
	}
}
```

## Rust

```rust
fn before(used: i32) -> i32 {
    8 - used
}

fn after(used: i32) -> i32 {
    debug_assert!((0..=8).contains(&used));
    8 - used
}

#[test]
fn behavior() {
    for (input, want) in [(0, 8), (3, 5), (8, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
