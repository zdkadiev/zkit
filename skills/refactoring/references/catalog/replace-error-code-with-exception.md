# Replace Error Code with Exception

Замена кода ошибки исключением · [Fowler, ch. 10](../chapters.md#f10) · p. 327

A sentinel occupies the value channel. Use a distinct failure path internally and map it back at the compatibility boundary.

**Steps.** Identify who handles failure, introduce an error-returning operation, migrate checks to explicit propagation and retain legacy translation at egress.

**Check and reconsider.** Negative inputs fail and zero succeeds. In Go use error, in Rust Result. Panic would change recovery and cleanup. An ambiguous legacy sentinel needs contract clarification.

**Compare** [Replace Exception with Test](replace-exception-with-test.md), [Encapsulate Downcast](encapsulate-downcast.md).

## Go

```go
package example

import (
	"errors"
	"testing"
)

func before(count int) int {
	if count < 0 {
		return -1
	}
	return count
}

func parseCount(n int) (int, error) {
	if n < 0 {
		return 0, errors.New("negative count")
	}
	return n, nil
}

func after(count int) int {
	v, err := parseCount(count)
	if err != nil {
		return -1
	}
	return v
}

func TestBehavior(t *testing.T) {
	for _, tc := range []struct{ input, want int }{{-1, -1}, {0, 0}, {3, 3}} {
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
fn before(count: i32) -> i32 {
    if count < 0 {
        -1
    } else {
        count
    }
}

fn parse_count(n: i32) -> Result<i32, &'static str> {
    if n < 0 {
        Err("negative count")
    } else {
        Ok(n)
    }
}

fn after(count: i32) -> i32 {
    parse_count(count).unwrap_or(-1)
}

#[test]
fn behavior() {
    for (input, want) in [(-1, -1), (0, 0), (3, 3)] {
        assert_eq!(before(input), want, "before({input})");
        assert_eq!(after(input), want, "after({input})");
    }
}
```
