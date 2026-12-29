# Split Temporary Variable

Расщепление временной переменной · [Fowler, ch. 6](../chapters.md#f6) · p. 149

One scratch slot describes both sides of a rectangle. Separate bindings expose which measurement enters each term.

**Steps.** Rename the first assignment and its uses up to the next independent definition. Repeat for the next lifetime and remove mutability.

**Check and reconsider.** Use unequal sides to expose a swapped read. Keep an accumulator when each write deliberately depends on its predecessor.

**Compare** [Introduce Explaining Variable](introduce-explaining-variable.md), [Remove Assignments to Parameters](remove-assignments-to-parameters.md).

## Go

```go
package example

import "testing"

func before(side int) int {
	v := side + 2
	a := v
	v = 2 * side
	return a + v
}

func after(side int) int {
	width := side + 2
	height := 2 * side
	return width + height
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 2}, {1, 5}, {4, 14}} {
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
fn before(side: i32) -> i32 {
    let mut v = side + 2;
    let a = v;
    v = 2 * side;
    a + v
}

fn after(side: i32) -> i32 {
    let width = side + 2;
    let height = 2 * side;
    width + height
}

#[test]
fn behavior() {
    for (input, want) in [(0, 2), (1, 5), (4, 14)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
