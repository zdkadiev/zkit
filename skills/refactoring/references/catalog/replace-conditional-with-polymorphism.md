# Replace Conditional with Polymorphism

Замена условной инструкции полиморфизмом · [Fowler, ch. 9](../chapters.md#f9) · p. 271

Each renderer already has a distinct representation. Moving size calculation to it removes a repeated type decision.

**Steps.** Start with an existing protocol or create one at the selection point. Move one branch at a time, keeping fallback until coverage is complete. Require every renderer to implement size.

**Check and reconsider.** Test both representations and the default selection. Keep a local exhaustive match for a closed set with one operation.

**Compare** [Replace Type Code with Subclasses](replace-type-code-with-subclasses.md), [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md), [Replace Subclass with Fields](replace-subclass-with-fields.md).

## Go

```go
package example

import "testing"

func before(mode int) int {
	if mode == 0 {
		return 2
	}
	return 2 * 3
}

type renderer interface{ size() int }
type mono struct{}
type rgb struct{}

func (mono) size() int { return 2 }
func (rgb) size() int  { return 2 * 3 }
func selectRenderer(mode int) renderer {
	if mode == 0 {
		return mono{}
	}
	return rgb{}
}

func after(mode int) int { return selectRenderer(mode).size() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 2}, {1, 6}, {3, 6}} {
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
fn before(mode: i32) -> i32 {
    if mode == 0 {
        2
    } else {
        2 * 3
    }
}

trait Renderer {
    fn size(&self) -> i32;
}

struct Mono;

struct Rgb;

impl Renderer for Mono {
    fn size(&self) -> i32 {
        2
    }
}

impl Renderer for Rgb {
    fn size(&self) -> i32 {
        2 * 3
    }
}
fn select_renderer(mode: i32) -> &'static dyn Renderer {
    if mode == 0 {
        &Mono
    } else {
        &Rgb
    }
}

fn after(mode: i32) -> i32 {
    select_renderer(mode).size()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 2), (1, 6), (3, 6)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
