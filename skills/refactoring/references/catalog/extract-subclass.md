# Extract Subclass

Извлечение подкласса · [Fowler, ch. 11](../chapters.md#f11) · p. 347

A subset of parcels requires insured handling. A specialized role keeps that rule away from standard parcels.

**Steps.** Identify stable membership, centralize construction, move only the exceptional fields and operations, then route clients through the common capability.

**Check and reconsider.** The zero code selects standard service. Prefer a strategy when insurance can be added later without replacing the parcel.

**Compare** [Collapse Hierarchy](collapse-hierarchy.md), [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md).

## Go

```go
package example

import "testing"

func before(value int) int {
	if value == 0 {
		return 1
	}
	return 2 * value
}

type parcel interface{ fee() int }
type plain struct{}
type insured struct{ value int }

func (plain) fee() int     { return 1 }
func (p insured) fee() int { return p.value * 2 }

func after(value int) int {
	var p parcel = plain{}
	if value != 0 {
		p = insured{value}
	}
	return p.fee()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {1, 2}, {3, 6}} {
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
fn before(value: i32) -> i32 {
    if value == 0 {
        1
    } else {
        2 * value
    }
}

enum Parcel {
    Plain,
    Insured(i32),
}

impl Parcel {
    fn fee(&self) -> i32 {
        match self {
            Self::Plain => 1,
            Self::Insured(v) => v * 2,
        }
    }
}

fn after(value: i32) -> i32 {
    let p = if value == 0 {
        Parcel::Plain
    } else {
        Parcel::Insured(value)
    };
    p.fee()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (1, 2), (3, 6)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
