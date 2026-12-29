# Collapse Hierarchy

Свертывание иерархии · [Fowler, ch. 11](../chapters.md#f11) · p. 360

A specialized wrapper adds no constraints or behavior to its base. Removing it reduces construction paths.

**Steps.** Choose the surviving type, move any useful operations, migrate creation sites and update type-based dispatch before removing the redundant layer.

**Check and reconsider.** Check zero and a populated record. Preserve a distinct type if required by serialization, capability restrictions or public overload resolution.

**Compare** [Extract Subclass](extract-subclass.md), [Extract Superclass](extract-superclass.md).

## Go

```go
package example

import "testing"

type record struct{ id int }
type special struct{ record }

func before(identifier int) int { return special{record{identifier}}.id }

func after(identifier int) int { return record{identifier}.id }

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
struct Record {
    id: i32,
}

struct Special(Record);

fn before(identifier: i32) -> i32 {
    Special(Record { id: identifier }).0.id
}

fn after(identifier: i32) -> i32 {
    Record { id: identifier }.id
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (5, 5)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
