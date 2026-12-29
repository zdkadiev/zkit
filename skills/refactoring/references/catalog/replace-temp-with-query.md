# Replace Temp with Query

Замена временной переменной запросом · [Fowler, ch. 6](../chapters.md#f6) · p. 141

A subtotal local ties discounts to one routine. A pure query lets another calculation reuse the rule.

**Steps.** Freeze the binding, separate effects, extract its initializer and replace reads one at a time. Measure repeated evaluation on a hot path.

**Check and reconsider.** Verify discount starts at subtotal ten. A clock read, database fetch or expensive fold should usually stay a single snapshot.

**Compare** [Introduce Explaining Variable](introduce-explaining-variable.md), [Inline Temp](inline-temp.md), [Extract Method](extract-method.md).

## Go

```go
package example

import "testing"

func before(count int) int {
	total := 2 * count
	if total >= 10 {
		return total - 1
	}
	return total
}

func subtotal(n int) int { return 2 * n }

func after(count int) int {
	if subtotal(count) >= 10 {
		return subtotal(count) - 1
	}
	return subtotal(count)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {4, 8}, {5, 9}, {6, 11}} {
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
fn before(count: i32) -> i32 {
    let total = 2 * count;
    if total >= 10 {
        total - 1
    } else {
        total
    }
}

fn subtotal(n: i32) -> i32 {
    2 * n
}

fn after(count: i32) -> i32 {
    if subtotal(count) >= 10 {
        subtotal(count) - 1
    } else {
        subtotal(count)
    }
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (4, 8), (5, 9), (6, 11)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
