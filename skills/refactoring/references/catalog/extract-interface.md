# Extract Interface

Извлечение интерфейса · [Fowler, ch. 11](../chapters.md#f11) · p. 357

A reader needs only the current tick. Isolate that capability so scheduling can be tested independently.

**Steps.** List operations actually used together, define the smallest meaningful protocol at the consumer, adapt the real clock and test a second implementation.

**Check and reconsider.** Both sources must agree about units and monotonicity. Prefer a function for one simple callback when a protocol buys nothing.

**Compare** [Extract Superclass](extract-superclass.md), [Remove Middle Man](remove-middle-man.md).

## Go

```go
package example

import "testing"

type clock int

func (c clock) tick() int { return int(c) }
func read(c clock) int    { return c.tick() }

func before(tick int) int { return read(clock(tick)) }

type ticker interface{ tick() int }
type fixed int

func (f fixed) tick() int { return int(f) }
func now(t ticker) int    { return t.tick() }

func after(tick int) int {
	if now(fixed(tick)) != now(clock(tick)) {
		panic("clock")
	}
	return now(clock(tick))
}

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
struct Clock(i32);
fn read(c: Clock) -> i32 {
    c.0
}

fn before(tick: i32) -> i32 {
    read(Clock(tick))
}

trait Tick {
    fn tick(&self) -> i32;
}

impl Tick for Clock {
    fn tick(&self) -> i32 {
        self.0
    }
}

struct Fixed(i32);

impl Tick for Fixed {
    fn tick(&self) -> i32 {
        self.0
    }
}
fn now(t: &impl Tick) -> i32 {
    t.tick()
}

fn after(tick: i32) -> i32 {
    assert_eq!(now(&Fixed(tick)), now(&Clock(tick)));
    now(&Clock(tick))
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (2, 2), (7, 7)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
