# Extract Hierarchy

Выделение иерархии · [Fowler, ch. 12](../chapters.md#f12) · p. 390

One pricing type contains mutually exclusive fixed and metered calculations. Separate the coherent variants behind one operation.

**Steps.** Make a decision table for construction, isolate shared behavior, move the clearest variant first and preserve the fallback. Repeat until impossible field combinations disappear.

**Check and reconsider.** Compare both modes for each usage. Keep the table if the difference is only constants. Use a closed Rust enum or small Go interface according to who adds variants.

**Compare** [Tease Apart Inheritance](tease-apart-inheritance.md), [Extract Subclass](extract-subclass.md), [Replace Conditional with Polymorphism](replace-conditional-with-polymorphism.md).

## Go

```go
package example

import "testing"

type fee struct {
	fixed bool
	units int
}

func (f fee) cost() int {
	if f.fixed {
		return 5
	}
	return f.units * 3
}

func before(units int) int {
	if (fee{true, units}).cost() != 5 {
		panic("fixed")
	}
	return fee{false, units}.cost()
}

type rate interface{ cost() int }
type flat struct{}
type usage int

func (flat) cost() int    { return 5 }
func (u usage) cost() int { return int(u) * 3 }
func charge(r rate) int   { return r.cost() }

func after(units int) int {
	if charge(flat{}) != 5 {
		panic("fixed")
	}
	return charge(usage(units))
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 3}, {2, 6}, {3, 9}} {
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
struct Fee {
    fixed: bool,
    units: i32,
}

impl Fee {
    fn cost(&self) -> i32 {
        if self.fixed {
            5
        } else {
            self.units * 3
        }
    }
}

fn before(units: i32) -> i32 {
    assert_eq!(
        Fee {
            fixed: true,
            units: units
        }
        .cost(),
        5
    );
    Fee {
        fixed: false,
        units: units,
    }
    .cost()
}

enum Rate {
    Flat,
    Usage(i32),
}

impl Rate {
    fn cost(&self) -> i32 {
        match self {
            Self::Flat => 5,
            Self::Usage(n) => n * 3,
        }
    }
}

fn after(units: i32) -> i32 {
    assert_eq!(Rate::Flat.cost(), 5);
    Rate::Usage(units).cost()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 3), (2, 6), (3, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
