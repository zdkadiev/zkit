# Replace Type Code with State or Strategy

Замена кода типа состоянием/стратегией · [Fowler, ch. 8](../chapters.md#f8) · p. 245

The rate on an existing meter can change. Keeping the meter and swapping its pricing behavior preserves identity.

**Steps.** Route tag writes through one operation. Map each rate to a function, delegate the calculation and remove the old branch. Keep transition authority with the owner.

**Check and reconsider.** Test the old and new tariff on the same meter. A free choice of strategy is inappropriate when transitions require authorization.

**Compare** [Replace Type Code with Subclasses](replace-type-code-with-subclasses.md), [Replace Conditional with Polymorphism](replace-conditional-with-polymorphism.md).

## Go

```go
package example

import "testing"

type meter struct{ peak bool }

func (m meter) cost(n int) int {
	if m.peak {
		return n * 2
	}
	return n
}

func before(units int) int {
	m := meter{}
	if m.cost(units) != units {
		panic("base")
	}
	m.peak = true
	return m.cost(units)
}

type tariff struct{ cost func(int) int }

func after(units int) int {
	m := tariff{func(n int) int { return n }}
	if m.cost(units) != units {
		panic("base")
	}
	m.cost = func(n int) int { return n * 2 }
	return m.cost(units)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 2}, {5, 10}} {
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
struct Meter {
    peak: bool,
}

impl Meter {
    fn cost(&self, n: i32) -> i32 {
        if self.peak {
            2 * n
        } else {
            n
        }
    }
}

fn before(units: i32) -> i32 {
    let mut m = Meter { peak: false };
    assert_eq!(m.cost(units), units);
    m.peak = true;
    m.cost(units)
}

struct Tariff {
    cost: fn(i32) -> i32,
}

fn after(units: i32) -> i32 {
    let mut m = Tariff { cost: |n| n };
    assert_eq!((m.cost)(units), units);
    m.cost = |n| 2 * n;
    (m.cost)(units)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 2), (5, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
