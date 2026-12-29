# Remove Assignments to Parameters

Удаление присваиваний параметрам · [Fowler, ch. 6](../chapters.md#f6) · p. 152

Reusing a signed input for a clamped quantity erases the original meaning during debugging.

**Steps.** Create a result binding, redirect later reads and writes and make the input immutable. Trace object writes separately from rebinding.

**Check and reconsider.** Negative quantities yield zero. Copying a slice descriptor or borrowing a mutable object still permits changes visible to the caller.

**Compare** [Split Temporary Variable](split-temporary-variable.md), [Replace Method with Method Object](replace-method-with-method-object.md).

## Go

```go
package example

import "testing"

func before(quantity int) int {
	if quantity < 0 {
		quantity = 0
	}
	return quantity * 2
}

func after(quantity int) int {
	billable := max(0, quantity)
	return billable * 2
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-2, 0}, {0, 0}, {3, 6}} {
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
fn charge(mut qty: i32) -> i32 {
    if qty < 0 {
        qty = 0;
    }
    qty * 2
}

fn before(quantity: i32) -> i32 {
    charge(quantity)
}

fn bill(qty: i32) -> i32 {
    let billable = qty.max(0);
    billable * 2
}

fn after(quantity: i32) -> i32 {
    bill(quantity)
}

#[test]
fn behavior() {
    for (input, want) in [(-2, 0), (0, 0), (3, 6)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
