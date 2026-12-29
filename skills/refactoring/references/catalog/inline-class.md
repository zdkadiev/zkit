# Inline Class

Встраивание класса · [Fowler, ch. 7](../chapters.md#f7) · p. 174

A wrapper around a private row position has lost its own lifecycle. Absorb it into its sole owner.

**Steps.** Expose the needed operation on the owner, migrate clients, move the field and delete the empty shell.

**Check and reconsider.** Check row zero. Keep a distinct type when it prevents mixing rows with byte offsets, or when callers share the wrapper by identity.

**Compare** [Extract Class](extract-class.md), [Collapse Hierarchy](collapse-hierarchy.md).

## Go

```go
package example

import "testing"

type position struct{ row int }
type cursor struct{ pos position }

func before(row int) int { return cursor{position{row}}.pos.row }

type marker struct{ row int }

func after(row int) int { return marker{row}.row }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {7, 7}} {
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
struct Position {
    row: i32,
}

struct Cursor {
    pos: Position,
}

fn before(row: i32) -> i32 {
    Cursor {
        pos: Position { row: row },
    }
    .pos
    .row
}

struct Marker {
    row: i32,
}

fn after(row: i32) -> i32 {
    Marker { row: row }.row
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (7, 7)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
