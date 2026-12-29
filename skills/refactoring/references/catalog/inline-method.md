# Inline Method

Встраивание метода · [Fowler, ch. 6](../chapters.md#f6) · p. 139

A private forwarding predicate obscures the only retry limit. Putting the check at its sole use reveals the boundary.

**Steps.** Check for overrides, function values and instrumentation. Substitute the body at one call, preserving single evaluation of arguments. Remove the definition after the last reference.

**Check and reconsider.** At three retries processing continues. Retain a named predicate when several clients must track one policy or dispatch may select another body.

**Compare** [Extract Method](extract-method.md), [Inline Class](inline-class.md).

## Go

```go
package example

import "testing"

func tooMany(n int) bool { return n > 3 }

func before(retries int) int {
	if tooMany(retries) {
		return 1
	}
	return 0
}

func after(retries int) int {
	if retries > 3 {
		return 1
	}
	return 0
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{0, 0}, {3, 0}, {4, 1}} {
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
fn too_many(n: i32) -> bool {
    n > 3
}

fn before(retries: i32) -> i32 {
    i32::from(too_many(retries))
}

fn after(retries: i32) -> i32 {
    i32::from(retries > 3)
}

#[test]
fn behavior() {
    for (input, want) in [(0, 0), (3, 0), (4, 1)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
