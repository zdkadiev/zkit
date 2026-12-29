# Replace Delegation with Inheritance

Замена делегирования наследованием · [Fowler, ch. 11](../chapters.md#f11) · p. 371

A wrapper forwards the complete stable reader protocol. Go promotion or a Rust trait default can remove boilerplate when all guarantees apply.

**Steps.** Inventory the full exposed surface and override semantics. Promote only a safe embedded capability or factor a trait default. Remove forwards one by one.

**Check and reconsider.** Test through the consumer contract. Neither language gains Java subtype inheritance here. Retain forwarding when future methods could leak authority or self-calls require dynamic dispatch.

**Compare** [Replace Inheritance with Delegation](replace-inheritance-with-delegation.md), [Pull Up Method](pull-up-method.md).

## Go

```go
package example

import "testing"

type source int

func (s source) read() int { return int(s) }

type manual struct{ s source }

func (m manual) read() int { return m.s.read() }

func before(initial int) int { return manual{source(initial)}.read() }

type promoted struct{ source }

func consume(r interface{ read() int }) int { return r.read() }

func after(initial int) int { return consume(promoted{source(initial)}) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {2, 2}, {7, 7}} {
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
struct Source(i32);

impl Source {
    fn read(&self) -> i32 {
        self.0
    }
}

struct Manual(Source);

impl Manual {
    fn read(&self) -> i32 {
        self.0.read()
    }
}

fn before(initial: i32) -> i32 {
    Manual(Source(initial)).read()
}

trait Reader {
    fn source(&self) -> &Source;
    fn read(&self) -> i32 {
        self.source().read()
    }
}

struct View(Source);

impl Reader for View {
    fn source(&self) -> &Source {
        &self.0
    }
}
fn consume(v: &impl Reader) -> i32 {
    v.read()
}

fn after(initial: i32) -> i32 {
    consume(&View(Source(initial)))
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 2), (7, 7)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
