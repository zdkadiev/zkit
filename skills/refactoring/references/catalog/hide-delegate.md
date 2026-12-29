# Hide Delegate

Сокрытие делегирования · [Fowler, ch. 7](../chapters.md#f7) · p. 176

Callers traverse a queue to discover capacity. A focused operation hides the path and allows a different backend.

**Steps.** Identify the one answer clients need, add a forwarding query and migrate those reads. Narrow access to the delegate when no remaining caller needs it.

**Check and reconsider.** Zero capacity must survive. Forwarding every operation recreates the entire backend API and signals a weak boundary.

**Compare** [Remove Middle Man](remove-middle-man.md), [Move Method](move-method.md).

## Go

```go
package example

import "testing"

type buffer struct{ limit int }
type queue struct{ store buffer }

func before(capacity int) int { return queue{buffer{capacity}}.store.limit }

func (q queue) capacity() int { return q.store.limit }

func after(capacity int) int { return queue{buffer{capacity}}.capacity() }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {9, 9}} {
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
struct Buffer {
    limit: i32,
}

struct Queue {
    store: Buffer,
}

fn before(capacity: i32) -> i32 {
    Queue {
        store: Buffer { limit: capacity },
    }
    .store
    .limit
}

impl Queue {
    fn capacity(&self) -> i32 {
        self.store.limit
    }
}

fn after(capacity: i32) -> i32 {
    Queue {
        store: Buffer { limit: capacity },
    }
    .capacity()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (9, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
