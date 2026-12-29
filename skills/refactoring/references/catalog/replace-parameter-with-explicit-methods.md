# Replace Parameter with Explicit Methods

Замена параметра явными методами · [Fowler, ch. 10](../chapters.md#f10) · p. 302

A boolean hides whether a ledger entry is a debit or a credit. Named calls expose intent.

**Steps.** Add one operation per stable mode, move each branch and redirect literal callers. Keep dispatch where the mode arrives as data.

**Check and reconsider.** Confirm both signs including zero. Many dynamic combinations favor a parameter or strategy.

**Compare** [Parameterize Method](parameterize-method.md), [Replace Conditional with Polymorphism](replace-conditional-with-polymorphism.md).

## Go

```go
package example

import "testing"

func entry(n int, debit bool) int {
	if debit {
		return -n
	}
	return n
}

func before(amount int) int { return entry(amount, false) - entry(amount, true) }

func credit(n int) int { return n }
func debit(n int) int  { return -n }

func after(amount int) int {
	if debit(amount) != -amount {
		panic("sign")
	}
	return credit(amount) - debit(amount)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 2}, {4, 8}} {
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
fn entry(n: i32, debit: bool) -> i32 {
    if debit {
        -n
    } else {
        n
    }
}

fn before(amount: i32) -> i32 {
    entry(amount, false) - entry(amount, true)
}

fn credit(n: i32) -> i32 {
    n
}
fn debit(n: i32) -> i32 {
    -n
}

fn after(amount: i32) -> i32 {
    assert_eq!(debit(amount), -amount);
    credit(amount) - debit(amount)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 2), (4, 8)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
