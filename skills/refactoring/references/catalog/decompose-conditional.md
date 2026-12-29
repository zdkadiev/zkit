# Decompose Conditional

Декомпозиция условного оператора · [Fowler, ch. 9](../chapters.md#f9) · p. 256

A schedule blends peak-hour selection and two price formulas. Name the interval and the alternatives.

**Steps.** Extract the predicate without altering endpoints. Extract each branch on its own and keep branch selection lazy.

**Check and reconsider.** Eight is included and eighteen excluded. Keep a direct conditional if the new names merely restate operators.

**Compare** [Consolidate Conditional Expression](consolidate-conditional-expression.md), [Replace Nested Conditional with Guard Clauses](replace-nested-conditional-with-guard-clauses.md).

## Go

```go
package example

import "testing"

func before(hour int) int {
	if hour < 8 || hour >= 18 {
		return hour * 2
	}
	return hour
}

func offHours(h int) bool { return h < 8 || h >= 18 }
func premium(h int) int   { return h * 2 }
func standard(h int) int  { return h }

func after(hour int) int {
	if offHours(hour) {
		return premium(hour)
	}
	return standard(hour)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{7, 14}, {8, 8}, {17, 17}, {18, 36}} {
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
fn before(hour: i32) -> i32 {
    if !(8..18).contains(&hour) {
        hour * 2
    } else {
        hour
    }
}

fn off_hours(h: i32) -> bool {
    !(8..18).contains(&h)
}
fn premium(h: i32) -> i32 {
    2 * h
}
fn standard(h: i32) -> i32 {
    h
}

fn after(hour: i32) -> i32 {
    if off_hours(hour) {
        premium(hour)
    } else {
        standard(hour)
    }
}

#[test]
fn behavior() {
    for (input, want) in [(7, 14), (8, 8), (17, 17), (18, 36)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
