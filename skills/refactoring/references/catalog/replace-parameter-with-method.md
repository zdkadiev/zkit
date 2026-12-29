# Replace Parameter with Method

Замена параметра вызовом метода · [Fowler, ch. 10](../chapters.md#f10) · p. 308

Callers pass a subtotal already derivable from the same order. Computing it inside removes inconsistent pairs.

**Steps.** Prove every caller uses the same pure calculation and snapshot. Extract the query, replace the parameter read, then remove the argument.

**Check and reconsider.** Check zero items and a nonzero order. Keep explicit values for negotiated prices, expensive lookups or externally fixed timestamps.

**Compare** [Add Parameter](add-parameter.md), [Preserve Whole Object](preserve-whole-object.md).

## Go

```go
package example

import "testing"

type order struct{ qty int }

func (o order) bill(base int) int { return base + o.qty }

func before(quantity int) int {
	o := order{quantity}
	return o.bill(2 * o.qty)
}

func (o order) base() int  { return o.qty * 2 }
func (o order) total() int { return o.base() + o.qty }

func after(quantity int) int { return order{quantity}.total() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {2, 6}, {5, 15}} {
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
struct Order {
    qty: i32,
}

impl Order {
    fn bill(&self, base: i32) -> i32 {
        base + self.qty
    }
}

fn before(quantity: i32) -> i32 {
    let o = Order { qty: quantity };
    o.bill(o.qty * 2)
}

impl Order {
    fn base(&self) -> i32 {
        2 * self.qty
    }
    fn total(&self) -> i32 {
        self.base() + self.qty
    }
}

fn after(quantity: i32) -> i32 {
    Order { qty: quantity }.total()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 6), (5, 15)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
