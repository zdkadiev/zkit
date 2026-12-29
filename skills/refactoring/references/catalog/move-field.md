# Move Field

Перенос поля · [Fowler, ch. 7](../chapters.md#f7) · p. 166

A retry budget describes the connection, yet the worker stores it separately. Moving it prevents mismatched lifetimes.

**Steps.** Encapsulate reads, initialize the destination at construction, redirect writers and readers, then remove the original storage.

**Check and reconsider.** Zero retries still means one attempt. Moving a per-worker budget to a shared connection would pool quotas. Verify cardinality first.

**Compare** [Move Method](move-method.md), [Encapsulate Field](encapsulate-field.md).

## Go

```go
package example

import "testing"

type worker struct{ retries int }

func before(retries int) int { return worker{retries}.retries + 1 }

type connection struct{ retries int }
type runner struct{ conn connection }

func after(retries int) int { return runner{connection{retries}}.conn.retries + 1 }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 1}, {2, 3}, {7, 8}} {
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
struct Worker {
    retries: i32,
}

fn before(retries: i32) -> i32 {
    Worker { retries: retries }.retries + 1
}

struct Connection {
    retries: i32,
}

struct Runner {
    conn: Connection,
}

fn after(retries: i32) -> i32 {
    Runner {
        conn: Connection { retries: retries },
    }
    .conn
    .retries
        + 1
}

#[test]
fn behavior() {
    for (input, want) in [(0, 1), (2, 3), (7, 8)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
