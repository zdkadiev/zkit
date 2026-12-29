# Remove Control Flag

Удаление управляющего флага · [Fowler, ch. 9](../chapters.md#f9) · p. 262

A flag suppresses later work after the first matching slot. Exit at the match to show precedence.

**Steps.** Identify which loop the flag controls and trace cleanup after it. Replace the first terminal assignment with break or return, then remove redundant guards.

**Check and reconsider.** Value two appears twice. Check the first occurrence and the no-match sentinel. Do not exit if the remaining iteration consumes a stream or releases resources.

**Compare** [Replace Nested Conditional with Guard Clauses](replace-nested-conditional-with-guard-clauses.md), [Split Temporary Variable](split-temporary-variable.md).

## Go

```go
package example

import "testing"

func before(target int) int {
	done := false
	result := 0
	for i, v := range []int{1, 2, 2} {
		if !done && v == target {
			result = i + 1
			done = true
		}
	}
	return result
}

func after(target int) int {
	for i, v := range []int{1, 2, 2} {
		if v == target {
			return i + 1
		}
	}
	return 0
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {1, 1}, {2, 2}, {3, 0}, {9, 0}} {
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
fn before(target: i32) -> i32 {
    let mut done = false;
    let mut result = 0;
    for (i, v) in [1, 2, 2].into_iter().enumerate() {
        if !done && v == target {
            result = i as i32 + 1;
            done = true;
        }
    }
    result
}

fn after(target: i32) -> i32 {
    for (i, v) in [1, 2, 2].into_iter().enumerate() {
        if v == target {
            return i as i32 + 1;
        }
    }
    0
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (1, 1), (2, 2), (3, 0), (9, 0)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
