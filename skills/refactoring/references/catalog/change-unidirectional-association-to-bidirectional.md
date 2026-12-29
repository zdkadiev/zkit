# Change Unidirectional Association to Bidirectional

Замена однонаправленной связи двунаправленной · [Fowler, ch. 8](../chapters.md#f8) · p. 216

Repeated reverse navigation scans all owners. Maintain a reverse index alongside the forward relation.

**Steps.** Select one updater, backfill from authoritative links and route every attach, transfer and detach through it. Publish both directions atomically.

**Check and reconsider.** Check reassignment removes the old reverse entry. A scan is safer for rare lookups. Prefer IDs or weak links where strong references would cycle.

**Compare** [Change Bidirectional Association to Unidirectional](change-bidirectional-association-to-unidirectional.md), [Encapsulate Collection](encapsulate-collection.md).

## Go

```go
package example

import "testing"

func before(owner int) int {
	links := map[int]int{owner: 7}
	for id, item := range links {
		if item == 7 {
			return id
		}
	}
	return -1
}

type links struct{ byOwner, byItem map[int]int }

func (l links) assign(owner, item int) {
	if old, ok := l.byOwner[owner]; ok {
		delete(l.byItem, old)
	}
	if prev, ok := l.byItem[item]; ok {
		delete(l.byOwner, prev)
	}
	l.byOwner[owner] = item
	l.byItem[item] = owner
}

func after(owner int) int {
	l := links{map[int]int{}, map[int]int{}}
	l.assign(owner, 6)
	l.assign(owner, 7)
	if _, ok := l.byItem[6]; ok {
		panic("stale")
	}
	v, ok := l.byItem[7]
	if !ok || l.byOwner[owner] != 7 {
		panic("missing link")
	}
	l.assign(owner+1, 7)
	if _, exists := l.byOwner[owner]; exists || l.byItem[7] != owner+1 {
		panic("transfer")
	}
	return v
}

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
use std::collections::HashMap;

fn before(owner: i32) -> i32 {
    let links = HashMap::from([(owner, 7)]);
    links.iter().find(|(_, v)| **v == 7).map_or(-1, |(&k, _)| k)
}

#[derive(Default)]
struct Links {
    owners: HashMap<i32, i32>,
    items: HashMap<i32, i32>,
}

impl Links {
    fn assign(&mut self, owner: i32, item: i32) {
        if let Some(old) = self.owners.insert(owner, item) {
            self.items.remove(&old);
        }
        if let Some(prev) = self.items.insert(item, owner) {
            self.owners.remove(&prev);
        }
    }
}

fn after(owner: i32) -> i32 {
    let mut l = Links::default();
    l.assign(owner, 6);
    l.assign(owner, 7);
    assert!(!l.items.contains_key(&6));
    let id = l.items[&7];
    assert_eq!(l.owners[&owner], 7);
    l.assign(owner + 1, 7);
    assert!(!l.owners.contains_key(&owner));
    assert_eq!(l.items[&7], owner + 1);
    id
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (9, 9)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
