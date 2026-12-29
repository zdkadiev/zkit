# Encapsulate Collection

Инкапсуляция коллекции · [Fowler, ch. 8](../chapters.md#f8) · p. 226

A mutable list lets callers bypass uniqueness. Move the existing insertion check behind one owner.

**Steps.** Find mutations through aliases, introduce insertion and removal operations as needed, redirect callers and return a snapshot or read-only borrow. Retire direct mutable access.

**Check and reconsider.** The initial IDs are 0 and 1. Verify repeated insertions preserve order and count. Copies of pointers still share elements.

**Compare** [Encapsulate Field](encapsulate-field.md), [Change Unidirectional Association to Bidirectional](change-unidirectional-association-to-bidirectional.md).

## Go

```go
package example

import (
	"slices"
	"testing"
)

func before(candidate int) int {
	ids := []int{0, 1}
	for _, v := range ids {
		if v == candidate {
			return len(ids)
		}
	}
	ids = append(ids, candidate)
	return len(ids)
}

type group struct{ ids []int }

func (g *group) add(id int) {
	for _, v := range g.ids {
		if v == id {
			return
		}
	}
	g.ids = append(g.ids, id)
}

func (g group) snapshot() []int { return slices.Clone(g.ids) }

func after(candidate int) int {
	g := group{[]int{0, 1}}
	g.add(candidate)
	g.add(candidate)
	ids := g.snapshot()
	if !slices.Equal(ids[:2], []int{0, 1}) || len(ids) > 2 && ids[2] != candidate {
		panic("order")
	}
	ids[0] = 99
	if g.snapshot()[0] != 0 {
		panic("alias")
	}
	return len(ids)
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 2}, {1, 2}, {4, 3}} {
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
fn before(candidate: i32) -> i32 {
    let mut ids = vec![0, 1];
    if !ids.contains(&candidate) {
        ids.push(candidate);
    }
    ids.len() as i32
}

struct Group(Vec<i32>);

impl Group {
    fn ids(&self) -> &[i32] {
        &self.0
    }
    fn add(&mut self, id: i32) {
        if !self.0.contains(&id) {
            self.0.push(id);
        }
    }
}

fn after(candidate: i32) -> i32 {
    let mut g = Group(vec![0, 1]);
    g.add(candidate);
    g.add(candidate);
    let ids = g.ids();
    assert_eq!(&ids[..2], &[0, 1]);
    if ids.len() > 2 {
        assert_eq!(ids[2], candidate);
    }
    ids.len() as i32
}

#[test]
fn behavior() {
    for (input, want) in [(0, 2), (1, 2), (4, 3)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
