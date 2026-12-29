# Substitute Algorithm

Замена алгоритма · [Fowler, ch. 6](../chapters.md#f6) · p. 159

Counting pairs by repeated subtraction obscures rounding. Integer arithmetic gives a constant number of operations.

**Steps.** Isolate the old loop. Specify the domain, compare both implementations on even and odd counts, then replace the body. Measure separately before claiming a speedup.

**Check and reconsider.** The input is a nonnegative count. Adding one before division may overflow at the maximum. Recheck signed inputs before widening the domain.

**Compare** [Extract Method](extract-method.md), [Decompose Conditional](decompose-conditional.md).

## Go

```go
package example

import "testing"

func before(count int) int {
	pairs := 0
	for count > 0 {
		count -= 2
		pairs++
	}
	return pairs
}

func after(count int) int { return count/2 + count%2 }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {2, 1}, {3, 2}, {10, 5}} {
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
fn before(count: i32) -> i32 {
    let mut left = count;
    let mut pairs = 0;
    while left > 0 {
        left -= 2;
        pairs += 1;
    }
    pairs
}

fn after(count: i32) -> i32 {
    count / 2 + count % 2
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (2, 1), (3, 2), (10, 5)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
