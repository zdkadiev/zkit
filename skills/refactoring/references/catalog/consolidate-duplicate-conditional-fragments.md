# Consolidate Duplicate Conditional Fragments

Консолидация дублирующихся условных фрагментов · [Fowler, ch. 9](../chapters.md#f9) · p. 260

Both branches finalize a revision after selecting a base. A single join prevents missed updates.

**Steps.** Compare the common suffix including inputs and exit paths. Keep branch-specific writes in place, then move the shared action after the join.

**Check and reconsider.** Check finalization occurs exactly once after selection. An early return, thrown error or cleanup scope can invalidate the move.

**Compare** [Consolidate Conditional Expression](consolidate-conditional-expression.md), [Extract Method](extract-method.md).

## Go

```go
package example

import "testing"

func finalize(base int) int { return base + 1 }

func before(revision int) int {
	if revision < 0 {
		return finalize(-1)
	}
	return finalize(revision)
}

func after(revision int) int {
	base := revision
	if revision < 0 {
		base = -1
	}
	return finalize(base)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 0}, {0, 1}, {2, 3}} {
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
fn finalize(base: i32) -> i32 {
    base + 1
}

fn before(revision: i32) -> i32 {
    if revision < 0 {
        finalize(-1)
    } else {
        finalize(revision)
    }
}

fn after(revision: i32) -> i32 {
    let base = if revision < 0 { -1 } else { revision };
    finalize(base)
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 0), (0, 1), (2, 3)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
