# Replace Exception with Test

Замена исключения проверкой · [Fowler, ch. 10](../chapters.md#f10) · p. 332

Missing positions are expected. Check bounds directly instead of recovering from a failed indexing operation.

**Steps.** Isolate the failing expression, prove a stable precondition and move the former fallback to the missing branch. Remove broad recovery only after checking other failures.

**Check and reconsider.** Check negative and just-past-end indices. A remote existence check races concurrent removal. Use one atomic try operation there.

**Compare** [Replace Error Code with Exception](replace-error-code-with-exception.md), [Replace Nested Conditional with Guard Clauses](replace-nested-conditional-with-guard-clauses.md).

## Go

```go
package example

import "testing"

func lookup(i int) (v int) {
	defer func() {
		if recover() != nil {
			v = 0
		}
	}()
	return [2]int{4, 8}[i]
}

func before(index int) int { return lookup(index) }

func after(index int) int {
	a := [2]int{4, 8}
	if index < 0 || index >= len(a) {
		return 0
	}
	return a[index]
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, 0}, {0, 4}, {1, 8}, {2, 0}} {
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
fn before(index: i32) -> i32 {
    std::panic::catch_unwind(|| [4, 8][index as usize]).unwrap_or(0)
}

fn after(index: i32) -> i32 {
    [4, 8].get(index as usize).copied().unwrap_or(0)
}

#[test]
fn behavior() {
    for (input, want) in [(-1, 0), (0, 4), (1, 8), (2, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
