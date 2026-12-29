# Replace Nested Conditional with Guard Clauses

Замена вложенных условных операторов граничным оператором · [Fowler, ch. 9](../chapters.md#f9) · p. 267

Exceptional denominators hide the ordinary division. Guard clauses reveal priority and the valid path.

**Steps.** Lift one exceptional branch at a time. Preserve original evaluation order and check deferred cleanup before flattening the next branch.

**Check and reconsider.** Zero must never reach division. Keep symmetric alternatives together when both are normal outcomes.

**Compare** [Decompose Conditional](decompose-conditional.md), [Remove Control Flag](remove-control-flag.md).

## Go

```go
package example

import "testing"

func before(denominator int) int {
	if denominator >= 0 {
		if denominator != 0 {
			return 10 / denominator
		}
		return 0
	}
	return -1
}

func after(denominator int) int {
	if denominator < 0 {
		return -1
	}
	if denominator == 0 {
		return 0
	}
	return 10 / denominator
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, -1}, {0, 0}, {1, 10}, {3, 3}} {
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
fn before(denominator: i32) -> i32 {
    if denominator >= 0 {
        if denominator != 0 {
            10 / denominator
        } else {
            0
        }
    } else {
        -1
    }
}

fn after(denominator: i32) -> i32 {
    if denominator < 0 {
        return -1;
    }
    if denominator == 0 {
        return 0;
    }
    10 / denominator
}

#[test]
fn behavior() {
    for (input, want) in [(-1, -1), (0, 0), (1, 10), (3, 3)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
