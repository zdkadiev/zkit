# Introduce Explaining Variable

Введение поясняющей переменной · [Fowler, ch. 6](../chapters.md#f6) · p. 145

A packed protocol word hides which bits select the lane. Give the intermediate fact a name in its smallest scope.

**Steps.** Select the mask, bind it once immediately before the check and substitute just that occurrence. Keep short-circuited work inside its branch.

**Check and reconsider.** Eight has a clear low lane. Hoisting a read across a guard can evaluate an invalid address. Extract a query if multiple sites need this meaning.

**Compare** [Inline Temp](inline-temp.md), [Extract Method](extract-method.md).

## Go

```go
package example

import "testing"

func before(word int) int {
	if word&7 != 0 {
		return 1
	}
	return 0
}

func after(word int) int {
	lane := word & 7
	if lane != 0 {
		return 1
	}
	return 0
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {7, 1}, {8, 0}} {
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
fn before(word: i32) -> i32 {
    i32::from(word & 7 != 0)
}

fn after(word: i32) -> i32 {
    let lane = word & 7;
    i32::from(lane != 0)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (7, 1), (8, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
