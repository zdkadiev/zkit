# Consolidate Conditional Expression

Консолидация условного выражения · [Fowler, ch. 9](../chapters.md#f9) · p. 258

Several guards reject the same invalid slot for one reason. A single range conveys the admission rule.

**Steps.** Confirm identical exits and effects. Combine alternatives with short-circuit OR, required conditions with AND. Name the rule if helpful.

**Check and reconsider.** Keep separate checks for different diagnostics or visible probes. Test both endpoints and one step outside each.

**Compare** [Decompose Conditional](decompose-conditional.md), [Consolidate Duplicate Conditional Fragments](consolidate-duplicate-conditional-fragments.md).

## Go

```go
package example

import "testing"

func before(slot int) int {
	if slot < 0 {
		return 0
	}
	if slot >= 8 {
		return 0
	}
	return 1
}

func after(slot int) int {
	if slot < 0 || slot >= 8 {
		return 0
	}
	return 1
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 0}, {0, 1}, {7, 1}, {8, 0}} {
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
fn before(slot: i32) -> i32 {
    if slot < 0 {
        return 0;
    }
    if slot >= 8 {
        return 0;
    }
    1
}

fn after(slot: i32) -> i32 {
    i32::from((0..8).contains(&slot))
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 0), (0, 1), (7, 1), (8, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
