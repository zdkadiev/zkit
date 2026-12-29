# Replace Subclass with Fields

Замена подкласса полями · [Fowler, ch. 8](../chapters.md#f8) · p. 250

Two plans differ solely by a fixed limit. Store that difference as immutable configuration.

**Steps.** Find methods returning constants, introduce named constructors for valid combinations, substitute fields and retire variant implementations.

**Check and reconsider.** Check both limits. Retain distinct types for incompatible operations or when runtime type is observable in persistence.

**Compare** [Replace Type Code with Subclasses](replace-type-code-with-subclasses.md), [Collapse Hierarchy](collapse-hierarchy.md).

## Go

```go
package example

import "testing"

type small struct{}
type large struct{}

func (small) limit() int { return 4 }
func (large) limit() int { return 9 }

func before(kind int) int {
	if kind == 0 {
		return small{}.limit()
	}
	return large{}.limit()
}

type plan struct{ limit int }

func after(kind int) int {
	p := plan{4}
	if kind != 0 {
		p = plan{9}
	}
	return p.limit
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 4}, {1, 9}, {2, 9}} {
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
struct Small;

struct Large;

impl Small {
    fn limit(&self) -> i32 {
        4
    }
}

impl Large {
    fn limit(&self) -> i32 {
        9
    }
}

fn before(kind: i32) -> i32 {
    if kind == 0 {
        Small.limit()
    } else {
        Large.limit()
    }
}

struct Plan {
    limit: i32,
}

fn after(kind: i32) -> i32 {
    let p = if kind == 0 {
        Plan { limit: 4 }
    } else {
        Plan { limit: 9 }
    };
    p.limit
}

#[test]
fn behavior() {
    for (input, want) in [(0, 4), (1, 9), (2, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
