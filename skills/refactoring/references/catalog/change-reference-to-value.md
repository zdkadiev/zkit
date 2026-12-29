# Change Reference to Value

Замена ссылки значением · [Fowler, ch. 8](../chapters.md#f8) · p. 202

Clients care only about immutable offsets. Copying an offset removes the need to manage shared identity.

**Steps.** Prove reads depend only on content. Freeze mutation, define content equality and matching hashing, then replace shared handles with values.

**Check and reconsider.** Compare two independently created equal offsets. Keep references if updates must propagate or identity is a cache key.

**Compare** [Change Value to Reference](change-value-to-reference.md), [Remove Setting Method](remove-setting-method.md).

## Go

```go
package example

import "testing"

type offset struct{ v int }

func before(distance int) int {
	p := &offset{distance}
	return p.v + 2
}

func after(distance int) int {
	v := offset{distance}
	if v != (offset{distance}) {
		panic("equality")
	}
	return v.v + 2
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 1}, {0, 2}, {4, 6}} {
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
use std::rc::Rc;

fn before(distance: i32) -> i32 {
    let p = Rc::new(distance);
    *p + 2
}

#[derive(PartialEq, Eq, Hash, Clone, Copy)]
struct Offset(i32);

fn after(distance: i32) -> i32 {
    let v = Offset(distance);
    assert!(v == Offset(distance));
    v.0 + 2
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 1), (0, 2), (4, 6)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
