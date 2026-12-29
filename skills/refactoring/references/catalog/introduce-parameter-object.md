# Introduce Parameter Object

Введение объекта параметра · [Fowler, ch. 10](../chapters.md#f10) · p. 312

A pair of bounds travels through filters. A range value gives the exclusive end one meaning.

**Steps.** Group parameters sharing a lifecycle, construct a value at callers, replace individual reads and move membership behavior to it.

**Check and reconsider.** Check both sides of each boundary. Resist a generic options bag or new validation that rejects previously accepted reversed bounds.

**Compare** [Preserve Whole Object](preserve-whole-object.md), [Extract Class](extract-class.md).

## Go

```go
package example

import "testing"

func inside(v, lo, hi int) bool { return lo <= v && v < hi }

func before(point int) int {
	if inside(point, 1, 5) {
		return 1
	}
	return 0
}

type window struct{ start, end int }

func (w window) contains(v int) bool { return w.start <= v && v < w.end }

func after(point int) int {
	if (window{1, 5}).contains(point) {
		return 1
	}
	return 0
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {4, 1}, {5, 0}} {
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
fn inside(v: i32, lo: i32, hi: i32) -> bool {
    lo <= v && v < hi
}

fn before(point: i32) -> i32 {
    i32::from(inside(point, 1, 5))
}

fn after(point: i32) -> i32 {
    let window = 1..5;
    i32::from(window.contains(&point))
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (4, 1), (5, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
