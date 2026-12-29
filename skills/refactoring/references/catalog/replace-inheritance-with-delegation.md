# Replace Inheritance with Delegation

Замена наследования делегированием · [Fowler, ch. 11](../chapters.md#f11) · p. 369

A read-only handle accidentally exposes the underlying reset operation. Compose a private store and forward only supported reads.

**Steps.** Audit substitutability and promoted methods. Introduce a field, reroute internal calls and migrate legitimate base users before removing promotion. Rust uses a restricted wrapper around an explicit inner type.

**Check and reconsider.** Reads must match. Removing publicly used operations is an API change. Verify the narrowed surface separately with compile-time consumer checks.

**Compare** [Replace Delegation with Inheritance](replace-delegation-with-inheritance.md), [Hide Delegate](hide-delegate.md).

## Go

```go
package example

import "testing"

type store int

func (s store) read() int { return int(s) }
func (s *store) reset()   { *s = 0 }

type open struct{ store }

func before(initial int) int { return open{store(initial)}.read() }

type handle struct{ source store }

func (h handle) read() int { return h.source.read() }

func after(initial int) int { return handle{store(initial)}.read() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {5, 5}} {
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
struct Store(i32);

impl Store {
    fn read(&self) -> i32 {
        self.0
    }
}

struct Open(Store);

impl std::ops::Deref for Open {
    type Target = Store;
    fn deref(&self) -> &Store {
        &self.0
    }
}

fn before(initial: i32) -> i32 {
    Open(Store(initial)).read()
}

struct Handle {
    source: Store,
}

impl Handle {
    fn read(&self) -> i32 {
        self.source.read()
    }
}

fn after(initial: i32) -> i32 {
    Handle {
        source: Store(initial),
    }
    .read()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (5, 5)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
