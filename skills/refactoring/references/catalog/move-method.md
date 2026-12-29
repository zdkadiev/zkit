# Move Method

Перенос метода · [Fowler, ch. 7](../chapters.md#f7) · p. 162

Pricing reads only shipment weight. Moving it to the shipment keeps the rate beside its units.

**Steps.** Map receiver dependencies, copy the operation to the data owner and forward from the old entry. Switch callers, then drop the bridge when safe.

**Check and reconsider.** Check zero weight and several shipments. Keep customer-specific discounts outside if they change independently.

**Compare** [Move Field](move-field.md), [Extract Method](extract-method.md).

## Go

```go
package example

import "testing"

type shipment struct{ kg int }
type desk struct{}

func (desk) fee(s shipment) int { return s.kg * 3 }

func before(weight int) int { return desk{}.fee(shipment{weight}) }

func (s shipment) fee() int { return s.kg * 3 }

func after(weight int) int { return shipment{weight}.fee() }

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
struct Shipment {
    kg: i32,
}

struct Desk;

impl Desk {
    fn fee(&self, s: &Shipment) -> i32 {
        s.kg * 3
    }
}

fn before(weight: i32) -> i32 {
    Desk.fee(&Shipment { kg: weight })
}

impl Shipment {
    fn fee(&self) -> i32 {
        self.kg * 3
    }
}

fn after(weight: i32) -> i32 {
    Shipment { kg: weight }.fee()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 6), (5, 15)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
