# Replace Magic Number with Symbolic Constant

Замена магического числа символической константой · [Fowler, ch. 8](../chapters.md#f8) · p. 223

A multiplier could mean hours or batch capacity. Name the unit conversion so unrelated occurrences can evolve separately.

**Steps.** Identify the meaning at each use, name the constant at the narrowest shared scope and replace only matching uses.

**Check and reconsider.** A fixed 24-hour duration differs from a local calendar day. Prefer a library unit when its semantics match.

**Compare** [Replace Data Value with Object](replace-data-value-with-object.md), [Introduce Explaining Variable](introduce-explaining-variable.md).

## Go

```go
package example

import "testing"

func before(days int) int { return days * 24 }

func after(days int) int {
	const hoursPerDay = 24
	return days * hoursPerDay
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 24}, {7, 168}} {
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
fn before(days: i32) -> i32 {
    days * 24
}

fn after(days: i32) -> i32 {
    const HOURS_PER_DAY: i32 = 24;
    days * HOURS_PER_DAY
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 24), (7, 168)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
