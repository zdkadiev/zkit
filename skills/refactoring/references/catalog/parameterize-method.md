# Parameterize Method

Параметризация метода · [Fowler, ch. 10](../chapters.md#f10) · p. 300

Two scale operations differ only by a coefficient. One formula avoids drifting arithmetic.

**Steps.** Align the two bodies, expose the differing literal, delegate existing entry points with their constants and migrate uses.

**Check and reconsider.** Check both coefficients individually. Keep named operations if they authorize distinct actions or only a closed set of inputs is legal.

**Compare** [Replace Parameter with Explicit Methods](replace-parameter-with-explicit-methods.md), [Add Parameter](add-parameter.md).

## Go

```go
package example

import "testing"

func twice(n int) int  { return 2 * n }
func triple(n int) int { return 3 * n }

func before(units int) int { return twice(units) + triple(units) }

func scale(n, factor int) int { return n * factor }

func after(units int) int {
	if scale(units, 2) != twice(units) {
		panic("double")
	}
	return scale(units, 2) + scale(units, 3)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 5}, {4, 20}} {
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
fn twice(n: i32) -> i32 {
    2 * n
}
fn triple(n: i32) -> i32 {
    3 * n
}

fn before(units: i32) -> i32 {
    twice(units) + triple(units)
}

fn scale(n: i32, factor: i32) -> i32 {
    n * factor
}

fn after(units: i32) -> i32 {
    assert_eq!(scale(units, 2), twice(units));
    scale(units, 2) + scale(units, 3)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 5), (4, 20)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
