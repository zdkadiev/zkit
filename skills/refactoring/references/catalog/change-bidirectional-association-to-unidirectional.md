# Change Bidirectional Association to Unidirectional

Замена двунаправленной связи однонаправленной · [Fowler, ch. 8](../chapters.md#f8) · p. 219

A seldom-used reverse map doubles updates. Compute that lookup from the single authoritative mapping.

**Steps.** Inventory reverse reads, pass an existing owner where possible or derive it on demand, remove reverse writes and finally drop storage.

**Check and reconsider.** Here each item has one owner. A nonunique relation needs a collection or explicit selection rule. Check lookup cost before removing a hot index.

**Compare** [Change Unidirectional Association to Bidirectional](change-unidirectional-association-to-bidirectional.md), [Move Field](move-field.md).

## Go

```go
package example

import "testing"

func before(owner int) int {
	reverse := map[int]int{8: owner}
	return reverse[8]
}

func after(owner int) int {
	forward := map[int]int{owner: 8}
	for owner, item := range forward {
		if item == 8 {
			return owner
		}
	}
	return -1
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {4, 4}, {7, 7}} {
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
    let reverse = HashMap::from([(8, owner)]);
    reverse[&8]
}

fn after(owner: i32) -> i32 {
    let forward = HashMap::from([(owner, 8)]);
    forward
        .into_iter()
        .find(|(_, v)| *v == 8)
        .map_or(-1, |(owner, _)| owner)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (4, 4), (7, 7)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
