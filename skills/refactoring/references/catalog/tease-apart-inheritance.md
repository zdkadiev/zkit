# Tease Apart Inheritance

Разделение наследования · [Fowler, ch. 12](../chapters.md#f12) · p. 378

Size and express delivery form a cross product of parcel types. Separating the dimensions lets either change without duplicating the other.

**Steps.** Tabulate legal combinations and outputs. Pick the more stable axis, delegate the other to a value or policy and migrate one row at a time. Delete combined variants after checking the matrix.

**Check and reconsider.** The example uses a closed four-code domain. Verify all cells, unknown-code policy and any forbidden combinations before opening construction.

**Compare** [Extract Hierarchy](extract-hierarchy.md), [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md).

## Go

```go
package example

import "testing"

func before(code int) int {
	switch code {
	case 0:
		return 10
	case 1:
		return 15
	case 2:
		return 20
	case 3:
		return 25
	}
	panic("code")
}

type parcel struct {
	base    int
	express bool
}

func (p parcel) cost() int {
	if p.express {
		return p.base + 5
	}
	return p.base
}

func after(code int) int {
	if code < 0 || code > 3 {
		panic("code")
	}
	return parcel{10 * (1 + code/2), code%2 == 1}.cost()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 10}, {1, 15}, {2, 20}, {3, 25}} {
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
enum Rate {
    Small,
    SmallFast,
    Large,
    LargeFast,
}

fn before(code: i32) -> i32 {
    let r = match code {
        0 => Rate::Small,
        1 => Rate::SmallFast,
        2 => Rate::Large,
        3 => Rate::LargeFast,
        _ => panic!("code"),
    };
    match r {
        Rate::Small => 10,
        Rate::SmallFast => 15,
        Rate::Large => 20,
        Rate::LargeFast => 25,
    }
}

struct Parcel {
    base: i32,
    express: bool,
}

impl Parcel {
    fn cost(&self) -> i32 {
        self.base + if self.express { 5 } else { 0 }
    }
}

fn after(code: i32) -> i32 {
    assert!((0..=3).contains(&code));
    Parcel {
        base: 10 * (1 + code / 2),
        express: code % 2 == 1,
    }
    .cost()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 10), (1, 15), (2, 20), (3, 25)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
