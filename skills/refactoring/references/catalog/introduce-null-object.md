# Introduce Null Object

Введение нулевого объекта · [Fowler, ch. 9](../chapters.md#f9) · p. 276

Missing sponsorship always contributes zero. Model that single neutral behavior once.

**Steps.** Identify all absence policies. Substitute a neutral implementation at the lookup boundary and migrate only callers agreeing on that policy.

**Check and reconsider.** Here negative means missing. Preserve explicit zero separately if its presence matters. Never convert a lookup failure or denial into success.

**Compare** [Replace Conditional with Polymorphism](replace-conditional-with-polymorphism.md), [Replace Nested Conditional with Guard Clauses](replace-nested-conditional-with-guard-clauses.md).

## Go

```go
package example

import "testing"

func before(amount int) int {
	var p *int
	if amount >= 0 {
		p = &amount
	}
	if p == nil {
		return 0
	}
	return *p
}

type sponsor interface{ credit() int }
type missing struct{}
type paid int

func (missing) credit() int { return 0 }
func (p paid) credit() int  { return int(p) }

func after(amount int) int {
	var s sponsor = missing{}
	if amount >= 0 {
		s = paid(amount)
	}
	return s.credit()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 0}, {0, 0}, {3, 3}} {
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
    let sponsor = (amount >= 0).then_some(amount);
    match sponsor {
        Some(v) => v,
        None => 0,
    }
}

enum Sponsor {
    Missing,
    Paid(i32),
}

impl Sponsor {
    fn credit(&self) -> i32 {
        match self {
            Self::Missing => 0,
            Self::Paid(v) => *v,
        }
    }
}

fn after(amount: i32) -> i32 {
    let s = if amount < 0 {
        Sponsor::Missing
    } else {
        Sponsor::Paid(amount)
    };
    s.credit()
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 0), (0, 0), (3, 3)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
