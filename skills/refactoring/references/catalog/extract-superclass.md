# Extract Superclass

Извлечение суперкласса · [Fowler, ch. 11](../chapters.md#f11) · p. 352

Two unrelated exports implement the same bytes-per-page contract. Share that cohesive implementation.

**Steps.** Identify truly common state and behavior. Extract a reusable core, move initialization and operations one at a time and compose it into both formats.

**Check and reconsider.** Check both formats including empty input. Shared representation alone does not establish substitutability. Use an interface for independent implementations.

**Compare** [Extract Interface](extract-interface.md), [Collapse Hierarchy](collapse-hierarchy.md).

## Go

```go
package example

import "testing"

type pdf struct{ pages int }
type raw struct{ pages int }

func (p pdf) bytes() int { return p.pages * 2 }
func (r raw) bytes() int { return r.pages * 2 }

func before(pages int) int {
	if (pdf{pages}).bytes() != (raw{pages}).bytes() {
		panic("formats")
	}
	return pdf{pages}.bytes()
}

type export struct{ pages int }

func (e export) bytes() int { return e.pages * 2 }

type printDoc struct{ export }
type rawDoc struct{ export }

func after(pages int) int {
	p, r := printDoc{export{pages}}, rawDoc{export{pages}}
	if p.bytes() != r.bytes() {
		panic("formats")
	}
	return p.bytes()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {3, 6}, {5, 10}} {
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
struct Pdf(i32);

struct Raw(i32);

impl Pdf {
    fn bytes(&self) -> i32 {
        2 * self.0
    }
}

impl Raw {
    fn bytes(&self) -> i32 {
        2 * self.0
    }
}

fn before(pages: i32) -> i32 {
    assert_eq!(Pdf(pages).bytes(), Raw(pages).bytes());
    Pdf(pages).bytes()
}

struct Export {
    pages: i32,
}

impl Export {
    fn bytes(&self) -> i32 {
        2 * self.pages
    }
}

struct PrintDoc(Export);

struct RawDoc(Export);

fn after(pages: i32) -> i32 {
    let p = PrintDoc(Export { pages: pages });
    let r = RawDoc(Export { pages: pages });
    assert_eq!(p.0.bytes(), r.0.bytes());
    p.0.bytes()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (3, 6), (5, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
