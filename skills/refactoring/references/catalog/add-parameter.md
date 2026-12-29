# Add Parameter

Добавление параметра · [Fowler, ch. 10](../chapters.md#f10) · p. 292

A batch operation depends on an implicit pack size. Making it explicit allows a caller to supply the established value.

**Steps.** Choose the owner of the input, introduce a sibling accepting it, call with the original default and migrate clients before removal.

**Check and reconsider.** Check the default for every legacy path. Supporting different sizes is separate work. Avoid parameters added for hypothetical future use.

**Compare** [Remove Parameter](remove-parameter.md), [Introduce Parameter Object](introduce-parameter-object.md).

## Go

```go
package example

import "testing"

func units(packs int) int { return packs * 5 }

func before(packs int) int { return units(packs) }

func count(packs, size int) int { return packs * size }

func after(packs int) int { return count(packs, 5) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 5}, {4, 20}} {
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
fn units(packs: i32) -> i32 {
    packs * 5
}

fn before(packs: i32) -> i32 {
    units(packs)
}

fn count(packs: i32, size: i32) -> i32 {
    packs * size
}

fn after(packs: i32) -> i32 {
    count(packs, 5)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 5), (4, 20)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
