# Convert Procedural Design to Objects

Преобразование процедурного проекта в объектный · [Fowler, ch. 12](../chapters.md#f12) · p. 383

Many callers check inventory before deducting two items. Move the decision and mutation together to protect the stock invariant.

**Steps.** Turn records into values, group reads and writes for one use case, move the rule and redirect each writer. Keep persistence and transaction ownership explicit.

**Check and reconsider.** At one item the request fails without changing stock. Check the acceptance result too. A pure stateless transform may need only a function.

**Compare** [Replace Record with Data Class](replace-record-with-data-class.md), [Move Method](move-method.md), [Encapsulate Collection](encapsulate-collection.md).

## Go

```go
package example

import "testing"

func before(available int) int {
	stock := available
	if stock >= 2 {
		stock -= 2
	}
	return stock
}

type stock struct{ left int }

func (s *stock) reserve(n int) bool {
	if s.left < n {
		return false
	}
	s.left -= n
	return true
}

func after(available int) int {
	s := stock{available}
	if s.reserve(2) != (available >= 2) {
		panic("decision")
	}
	return s.left
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {2, 0}, {3, 1}} {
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
fn before(available: i32) -> i32 {
    let mut stock = available;
    if stock >= 2 {
        stock -= 2;
    }
    stock
}

struct Stock {
    left: i32,
}

impl Stock {
    fn reserve(&mut self, n: i32) -> bool {
        if self.left < n {
            return false;
        }
        self.left -= n;
        true
    }
}

fn after(available: i32) -> i32 {
    let mut s = Stock { left: available };
    assert_eq!(s.reserve(2), available >= 2);
    s.left
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (2, 0), (3, 1)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
