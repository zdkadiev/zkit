# Inline Temp

Встраивание временной переменной · [Fowler, ch. 6](../chapters.md#f6) · p. 140

A single-use alias for the tile width hides a direct calculation.

**Steps.** Check that the initializer is pure and assigned once. Replace its read with the parenthesized expression, then remove the binding.

**Check and reconsider.** Keep parentheses around a sum. Retain a snapshot if another call can change the value or taking it again could consume a resource.

**Compare** [Introduce Explaining Variable](introduce-explaining-variable.md), [Replace Temp with Query](replace-temp-with-query.md).

## Go

```go
package example

import "testing"

func before(height int) int {
	width := height + 1
	return width * height
}

func after(height int) int { return (height + 1) * height }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 2}, {4, 20}} {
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
fn before(height: i32) -> i32 {
    let width = height + 1;
    width * height
}

fn after(height: i32) -> i32 {
    (height + 1) * height
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 2), (4, 20)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
