# Singleton · Одиночка

GoF pp. 158–159 · Head First pp. 208–212 · Shvets pp. 138–141

**Evidence.** Separate “create once” from “accessible everywhere.” Establish the exact scope first. An embedded runtime permits one registration of a process-wide callback table, even when independent entry points race on startup. A tenant-specific cache or a single current caller does not establish that requirement.

**Collaboration.** An owner hides construction and exposes a shared accessor. Use a language primitive for safe publication. It governs initialization only. Later mutation still needs coordination. Check reentrant calls, failure, shutdown and tests needing different settings. A process-local instance cannot enforce uniqueness across workers in separate processes.

**Simplify when** the startup path can construct one value and inject it. Prefer constants for fixed data. Compared with [Flyweight](flyweight.md) there is one chosen instance in scope, without a key per kind. Unnecessary global access hides dependencies and extends lifetime.

**Refactor.** First put existing access behind a function. Exercise concurrent calls against one owner, then remove competing constructors. To unwind a global, pass the current value explicitly to one consumer at a time and finally move ownership to startup. Test two isolated owners if scope changes.

These examples share one immutable table across threads. They assume infallible initialization. Go’s `sync.OnceValue` repeats a panic on later calls. Rust’s `OnceLock` remains uninitialized after a panic.

```go
package runtimehooks

import (
	"sync"
	"testing"
)

type table struct{ slots int }

var callbacks = sync.OnceValue(func() *table { return &table{slots: 8} })

func TestPublishedOnce(t *testing.T) {
	results := make(chan *table, 8)
	for i := 0; i < cap(results); i++ {
		go func() { results <- callbacks() }()
	}
	first := <-results
	if first.slots != 8 {
		t.Fatal(first)
	}
	for i := 1; i < cap(results); i++ {
		if <-results != first {
			t.Fatal("different tables")
		}
	}
}
```

```rust
use std::{sync::OnceLock, thread};

struct Table {
    slots: usize,
}

fn callbacks() -> &'static Table {
    static TABLE: OnceLock<Table> = OnceLock::new();
    TABLE.get_or_init(|| Table { slots: 8 })
}

#[test]
fn published_once() {
    let workers: Vec<_> = (0..8).map(|_| thread::spawn(callbacks)).collect();
    let first = callbacks();
    assert_eq!(first.slots, 8);
    for worker in workers {
        assert!(std::ptr::eq(first, worker.join().unwrap()));
    }
}
```
