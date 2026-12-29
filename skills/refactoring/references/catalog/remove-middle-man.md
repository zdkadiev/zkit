# Remove Middle Man

Удаление посредника · [Fowler, ch. 7](../chapters.md#f7) · p. 179

A view mirrors every read of a stable immutable scale. Clients can query that value directly.

**Steps.** Expose a safe value or shared borrow. Move one call at a time, then delete unused forwarding functions.

**Check and reconsider.** Check that no conversion, access check or synchronization disappears. Retain the boundary if exposing the delegate grants mutation rights.

**Compare** [Hide Delegate](hide-delegate.md), [Inline Method](inline-method.md).

## Go

```go
package example

import "testing"

type scale int

func (s scale) width() int { return int(s) * 2 }

type view struct{ s scale }

func (v view) width() int { return v.s.width() }

func before(factor int) int { return view{scale(factor)}.width() }

func after(factor int) int { return view{scale(factor)}.s.width() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 2}, {7, 14}} {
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
struct Scale(i32);

impl Scale {
    fn width(&self) -> i32 {
        self.0 * 2
    }
}

struct View(Scale);

impl View {
    fn width(&self) -> i32 {
        self.0.width()
    }
}

fn before(factor: i32) -> i32 {
    View(Scale(factor)).width()
}

fn after(factor: i32) -> i32 {
    View(Scale(factor)).0.width()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 2), (7, 14)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
