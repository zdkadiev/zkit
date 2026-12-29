# Extract Method

Извлечение метода · [Fowler, ch. 6](../chapters.md#f6) · p. 132

The dispatch bill hides a packing rule. A named calculation lets a reader check the surcharge independently.

**Steps.** Mark the contiguous calculation. List reads and writes, pass the item count, return the one changed amount and replace only that span. Name the call after its purpose.

**Check and reconsider.** Check just below and above the two-item threshold. Multiple live outputs suggest splitting a temporary first. A name that repeats the expression adds a jump.

**Compare** [Inline Method](inline-method.md), [Replace Method with Method Object](replace-method-with-method-object.md), [Move Method](move-method.md).

## Go

```go
package example

import "testing"

func before(items int) int {
	fee := 0
	if items > 2 {
		fee = 1
	}
	return 3*items + fee
}

func packing(items int) int {
	if items > 2 {
		return 1
	}
	return 0
}

func after(items int) int { return 3*items + packing(items) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 3}, {2, 6}, {3, 10}} {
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
fn before(items: i32) -> i32 {
    let mut fee = 0;
    if items > 2 {
        fee = 1;
    }
    3 * items + fee
}

fn packing(items: i32) -> i32 {
    if items > 2 {
        1
    } else {
        0
    }
}

fn after(items: i32) -> i32 {
    3 * items + packing(items)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 3), (2, 6), (3, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
