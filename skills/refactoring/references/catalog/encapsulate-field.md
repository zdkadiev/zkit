# Encapsulate Field

Инкапсуляция поля · [Fowler, ch. 8](../chapters.md#f8) · p. 224

Clients update a sequence number directly. A narrow operation gives the owner control over writes.

**Steps.** Introduce a read path and a transition, migrate all writers, then restrict access. Keep persistence adapters aware of old field names.

**Check and reconsider.** Check existing increment semantics and overflow policy. Removing a published field breaks clients. Stage that migration separately.

**Compare** [Self Encapsulate Field](self-encapsulate-field.md), [Remove Setting Method](remove-setting-method.md).

## Go

```go
package example

import "testing"

type oldCounter struct{ Value int }

func before(initial int) int {
	c := oldCounter{initial}
	c.Value++
	return c.Value
}

type counter struct{ value int }

func (c *counter) next() int {
	c.value++
	return c.value
}

func after(initial int) int {
	c := counter{initial}
	return c.next()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {1, 2}, {9, 10}} {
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
struct Counter {
    pub value: i32,
}

fn before(initial: i32) -> i32 {
    let mut c = Counter { value: initial };
    c.value += 1;
    c.value
}

mod seq {
    pub struct Counter(i32);
    impl Counter {
        pub fn new(n: i32) -> Self {
            Self(n)
        }
        pub fn next(&mut self) -> i32 {
            self.0 += 1;
            self.0
        }
    }
}

fn after(initial: i32) -> i32 {
    seq::Counter::new(initial).next()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (1, 2), (9, 10)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
