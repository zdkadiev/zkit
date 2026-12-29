# Remove Parameter

Удаление параметра · [Fowler, ch. 10](../chapters.md#f10) · p. 294

An obsolete mode argument implies variation that no implementation supports. Removing it shrinks the contract.

**Steps.** Check every implementation, callback type and call site. Preserve effects of discarded argument expressions, migrate clients and retire the old signature.

**Check and reconsider.** Verify results across former modes. A fixed callback signature or published interface may still require an adapter.

**Compare** [Add Parameter](add-parameter.md), [Replace Parameter with Method](replace-parameter-with-method.md).

## Go

```go
package example

import "testing"

func square(n int, legacy bool) int { return n * n }

func before(side int) int { return square(side, side > 0) }

func area(n int) int { return n * n }

func after(side int) int { return area(side) }

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {5, 25}} {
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
fn square(n: i32, _legacy: bool) -> i32 {
    n * n
}

fn before(side: i32) -> i32 {
    square(side, side > 0)
}

fn area(n: i32) -> i32 {
    n * n
}

fn after(side: i32) -> i32 {
    area(side)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (5, 25)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
