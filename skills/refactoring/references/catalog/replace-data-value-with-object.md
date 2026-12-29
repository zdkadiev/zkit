# Replace Data Value with Object

Замена значения данных объектом · [Fowler, ch. 8](../chapters.md#f8) · p. 194

An integer amount carries an implicit unit and repeated rounding policy. A cents value can own conversion.

**Steps.** Introduce the value around existing storage, preserve old access through conversion and move whole-unit queries to it. Migrate one caller at a time.

**Check and reconsider.** Check 99 and 100. Preserve truncation for refunds if supported. Avoid a wrapper that silently changes serialization or arithmetic width.

**Compare** [Change Reference to Value](change-reference-to-value.md), [Replace Type Code with Class](replace-type-code-with-class.md).

## Go

```go
package example

import "testing"

func before(amount int) int { return amount / 100 }

type cents int

func (c cents) whole() int { return int(c) / 100 }

func after(amount int) int { return cents(amount).whole() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {99, 0}, {100, 1}, {199, 1}} {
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
fn before(amount: i32) -> i32 {
    amount / 100
}

struct Cents(i32);

impl Cents {
    fn whole(&self) -> i32 {
        self.0 / 100
    }
}

fn after(amount: i32) -> i32 {
    Cents(amount).whole()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (99, 0), (100, 1), (199, 1)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
