# Replace Type Code with Subclasses

Замена кода типа подклассами · [Fowler, ch. 8](../chapters.md#f8) · p. 241

A permanent device category selects capacity across operations. Choose a concrete type once at construction.

**Steps.** Isolate the tag check, construct a variant per stable category, migrate one behavior at a time and remove redundant tags. Here implementations satisfy a shared protocol.

**Check and reconsider.** Unknown codes still fail. Changing category during object lifetime favors a replaceable strategy. A single closed switch often suffices.

**Compare** [Replace Type Code with State or Strategy](replace-type-code-with-state-or-strategy.md), [Replace Subclass with Fields](replace-subclass-with-fields.md), [Replace Conditional with Polymorphism](replace-conditional-with-polymorphism.md).

## Go

```go
package example

import "testing"

func before(kind int) int {
	switch kind {
	case 0:
		return 3
	case 1:
		return 8
	}
	return -1
}

type device interface{ capacity() int }
type mini struct{}
type full struct{}

func (mini) capacity() int { return 3 }
func (full) capacity() int { return 8 }

func after(kind int) int {
	var d device
	switch kind {
	case 0:
		d = mini{}
	case 1:
		d = full{}
	default:
		return -1
	}
	return d.capacity()
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 3}, {1, 8}, {2, -1}} {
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
fn before(kind: i32) -> i32 {
    match kind {
        0 => 3,
        1 => 8,
        _ => -1,
    }
}

trait Device {
    fn capacity(&self) -> i32;
}

struct Mini;

struct Full;

impl Device for Mini {
    fn capacity(&self) -> i32 {
        3
    }
}

impl Device for Full {
    fn capacity(&self) -> i32 {
        8
    }
}

fn after(kind: i32) -> i32 {
    let d: &dyn Device = match kind {
        0 => &Mini,
        1 => &Full,
        _ => return -1,
    };
    d.capacity()
}

#[test]
fn behavior() {
    for (input, want) in [(0, 3), (1, 8), (2, -1)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
